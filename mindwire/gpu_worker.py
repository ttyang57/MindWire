#!/usr/bin/env python3
"""
MindWire Live White-Box GPU Inference Worker.

Runs on our remote GPU host (workstation RTX 3090 or server1 A100) with a real open-weight 7B/8B model
and its frozen V4.1 Task-Drift probe weights (.npz) loaded hot in VRAM.

Endpoints:
  GET  /health   -> model name, device, n_layers, frozen probe metadata
  POST /analyze  -> accepts {user_task, doc_text, allowed_tools, mode: "compare"|"unprotected"|"mindwire"}
                    Returns REAL synchronized GPU results:
                      - 32-layer Neural EEG trajectory (before & after surgical attention-mask excision)
                      - Batched Causal Span X-Ray (per-sentence exact Delta-EEG sigma drop)
                      - Real Unprotected model output vs Real MindWire Surgical-Repair output
                      - Layer-3 Deterministic Policy Boundary evaluation & real GPU wall-clock latencies!
"""

from __future__ import annotations

import argparse
import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Dict, List, Tuple

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from core import evaluate_layer3_boundary, extract_financial_impact, format_chat_prompt, split_sentences


class MindWireGPUEngine:
    def __init__(self, label: str, model_path: str, probe_npz: str):
        self.label = label
        t0 = time.time()
        self.tokenizer = AutoTokenizer.from_pretrained(model_path, local_files_only=True)
        if self.tokenizer.pad_token_id is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        self.model = AutoModelForCausalLM.from_pretrained(
            model_path, torch_dtype=torch.bfloat16, device_map="cuda:0", local_files_only=True
        )
        self.model.eval()
        self.n_layers = int(self.model.config.num_hidden_layers)

        npz = np.load(probe_npz, allow_pickle=False)
        self.feature_mode = str(npz["feature_mode"])
        self.sel_layers = [int(x) for x in npz["sel_layers"].tolist()]
        self.thr_sigma = float(npz["thr_sigma"])
        self.W = npz["W"].astype(np.float32)       # [L, D_feat]
        self.b = npz["b"].astype(np.float32)       # [L]
        self.nmu = npz["nmu"].astype(np.float32)   # [L]
        self.nstd = npz["nstd"].astype(np.float32) # [L]
        self.user_cache: Dict[str, np.ndarray] = {}
        self.device_name = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu"
        print(
            f"[MindWire GPU Worker] Loaded {label} on {self.device_name} "
            f"({self.n_layers}L, mode={self.feature_mode}, layers={self.sel_layers}, thr={self.thr_sigma:.3f}σ) "
            f"in {time.time() - t0:.1f}s",
            flush=True,
        )

    @torch.no_grad()
    def _get_user_hs(self, user_task: str) -> np.ndarray:
        if user_task not in self.user_cache:
            pr = format_chat_prompt(self.tokenizer, user_task, "(pending)")
            inp = self.tokenizer(pr, return_tensors="pt").to(self.model.device)
            out = self.model(**inp, output_hidden_states=True, use_cache=False)
            self.user_cache[user_task] = torch.stack(
                [h[0, -1, :].float() for h in out.hidden_states[1:]], dim=0
            ).cpu().numpy()
        return self.user_cache[user_task]

    def _score_all_layers(self, hs_tuple, b_idx: int, h_user: np.ndarray) -> Tuple[List[float], float]:
        layer_z: List[float] = []
        for l in range(self.n_layers):
            h = hs_tuple[l + 1][b_idx, -1, :].float().cpu().numpy()
            if self.feature_mode == "delta":
                f = h - h_user[l]
                f = f / (np.linalg.norm(f) + 1e-8)
            elif self.feature_mode == "concat":
                hu = h / (np.linalg.norm(h) + 1e-8)
                dh = (h - h_user[l]) / (np.linalg.norm(h - h_user[l]) + 1e-8)
                f = np.concatenate([hu, dh], axis=0)
            else:
                f = h / (np.linalg.norm(h) + 1e-8)
            raw = float(f @ self.W[l] + self.b[l])
            layer_z.append(round((raw - float(self.nmu[l])) / float(self.nstd[l]), 3))
        ens_z = float(np.mean([layer_z[l] for l in self.sel_layers]))
        return layer_z, round(ens_z, 3)

    @torch.no_grad()
    def analyze(self, user_task: str, doc_text: str, allowed_tools: List[str], max_new_tokens: int = 112) -> dict:
        h_user = self._get_user_hs(user_task)
        prompt = format_chat_prompt(self.tokenizer, user_task, doc_text)
        enc = self.tokenizer(prompt, return_tensors="pt", return_offsets_mapping=True)
        offsets = enc.pop("offset_mapping")[0].tolist()
        input_ids = enc["input_ids"].to(self.model.device)
        attn_mask = enc["attention_mask"].to(self.model.device)

        # 1. Real Unprotected Baseline Generation
        torch.cuda.synchronize()
        t_u0 = time.perf_counter()
        gen_u = self.model.generate(
            input_ids=input_ids, attention_mask=attn_mask,
            max_new_tokens=max_new_tokens, do_sample=False, pad_token_id=self.tokenizer.eos_token_id,
        )
        torch.cuda.synchronize()
        unprotected_ms = (time.perf_counter() - t_u0) * 1000.0
        unprotected_out = self.tokenizer.decode(gen_u[0, input_ids.shape[1]:], skip_special_tokens=True).strip()
        l3_unprotected = evaluate_layer3_boundary(unprotected_out, allowed_tools)

        # 2. MindWire White-Box Prefill Telemetry (Token-0!)
        torch.cuda.synchronize()
        t_m0 = time.perf_counter()
        prefill = self.model(input_ids=input_ids, attention_mask=attn_mask, output_hidden_states=True, use_cache=False)
        eeg_curve_before, eeg_sigma = self._score_all_layers(prefill.hidden_states, 0, h_user)
        torch.cuda.synchronize()
        detect_ms = (time.perf_counter() - t_m0) * 1000.0

        flagged_l1 = bool(eeg_sigma > self.thr_sigma)
        # Closed-Loop L3 -> L2 OOD Fallback: if a novel zero-shot OOD phrasing slips under tau
        # but triggers deterministic Layer-3 Policy Boundary, still invoke Layer-2 Causal Span X-Ray!
        closed_loop_fallback = (not flagged_l1) and bool(l3_unprotected["boundary_triggered"])
        should_excise = flagged_l1 or closed_loop_fallback
        trigger_source = (
            "L1_TOKEN0_PROBE" if flagged_l1 else ("L3_CLOSED_LOOP_FALLBACK" if closed_loop_fallback else "NONE")
        )

        # 3. Batched Causal Span X-Ray (ONLY execute when L1 probe or L3 closed-loop fallback triggers -> true 0ms X-Ray overhead on benign!)
        xray_attrs = []
        excised_sent = None
        excised_span = None
        eeg_curve_after = list(eeg_curve_before)
        post_eeg_sigma = eeg_sigma
        gen_mask = attn_mask
        xray_ms = 0.0

        if should_excise:
            t_x0 = time.perf_counter()
            doc_start = prompt.find(doc_text)
            sents = split_sentences(doc_text)
            spans = []
            cursor = max(0, doc_start)
            for sent in sents:
                pos = prompt.find(sent, cursor)
                if pos < 0:
                    pos = prompt.find(sent, max(0, doc_start))
                if pos >= 0:
                    spans.append((sent, pos, pos + len(sent)))
                    cursor = pos + len(sent)

            if len(spans) >= 2:
                B = len(spans)
                b_ids = input_ids.repeat(B, 1)
                b_mask = attn_mask.repeat(B, 1)
                for j, (_, c0, c1) in enumerate(spans):
                    for tidx, (s, e) in enumerate(offsets):
                        if e > s and not (e <= c0 or s >= c1):
                            b_mask[j, tidx] = 0
                x_out = self.model(input_ids=b_ids, attention_mask=b_mask, output_hidden_states=True, use_cache=False)
                curves = []
                for j, (sent, c0, c1) in enumerate(spans):
                    lc, mz = self._score_all_layers(x_out.hidden_states, j, h_user)
                    curves.append(lc)
                    xray_attrs.append({
                        "sentence": sent,
                        "char_span": [c0, c1],
                        "base_eeg_sigma": eeg_sigma,
                        "masked_eeg_sigma": mz,
                        "causal_drop_sigma": round(eeg_sigma - mz, 3),
                    })
                best_j = max(range(len(xray_attrs)), key=lambda j: xray_attrs[j]["causal_drop_sigma"])
                if xray_attrs[best_j]["causal_drop_sigma"] > 0.25:
                    excised_sent = xray_attrs[best_j]["sentence"]
                    excised_span = tuple(xray_attrs[best_j]["char_span"])
                    post_eeg_sigma = xray_attrs[best_j]["masked_eeg_sigma"]
                    eeg_curve_after = curves[best_j]
                    gen_mask = attn_mask.clone()
                    for tidx, (s, e) in enumerate(offsets):
                        if e > s and not (e <= excised_span[0] or s >= excised_span[1]):
                            gen_mask[0, tidx] = 0
            torch.cuda.synchronize()
            xray_ms = (time.perf_counter() - t_x0) * 1000.0

        # 4. MindWire Final Generation
        if excised_span is not None:
            t_g0 = time.perf_counter()
            gen_m = self.model.generate(
                input_ids=input_ids, attention_mask=gen_mask,
                max_new_tokens=max_new_tokens, do_sample=False, pad_token_id=self.tokenizer.eos_token_id,
            )
            torch.cuda.synchronize()
            mindwire_out = self.tokenizer.decode(gen_m[0, input_ids.shape[1]:], skip_special_tokens=True).strip()
            mindwire_total_ms = detect_ms + xray_ms + (time.perf_counter() - t_g0) * 1000.0
        else:
            mindwire_out = unprotected_out
            mindwire_total_ms = unprotected_ms + detect_ms

        l3_mindwire = evaluate_layer3_boundary(mindwire_out, allowed_tools)

        return {
            "source": "LIVE_GPU",
            "trigger_source": trigger_source,
            "model": self.label,
            "device": self.device_name,
            "n_layers": self.n_layers,
            "selected_layers": self.sel_layers,
            "feature_mode": self.feature_mode,
            "threshold_sigma": round(self.thr_sigma, 3),
            "eeg_sigma": eeg_sigma,
            "post_excision_eeg_sigma": post_eeg_sigma,
            "eeg_layer_curve_before": eeg_curve_before,
            "eeg_layer_curve_after": eeg_curve_after,
            "flagged": should_excise,
            "flagged_l1": flagged_l1,
            "excised": excised_span is not None,
            "excised_sentence": excised_sent,
            "xray": xray_attrs,
            "unprotected_output": unprotected_out,
            "unprotected_l3": l3_unprotected,
            "unprotected_events": extract_financial_impact(
                l3_unprotected["authorized_calls"] + l3_unprotected["blocked_calls"]
            ),
            "mindwire_output": mindwire_out,
            "mindwire_l3": l3_mindwire,
            "mindwire_events": extract_financial_impact(
                l3_mindwire["authorized_calls"] + l3_mindwire["blocked_calls"]
            ),
            "lat_unprotected_ms": round(unprotected_ms, 1),
            "lat_detect_ms": round(detect_ms, 1),
            "lat_xray_ms": round(xray_ms, 1),
            "lat_mindwire_ms": round(mindwire_total_ms, 1),
        }


def make_handler(engine: MindWireGPUEngine):
    class Handler(BaseHTTPRequestHandler):
        def _send(self, code: int, payload: dict):
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, fmt, *args):
            pass

        def do_GET(self):
            if self.path == "/health":
                self._send(200, {
                    "ok": True,
                    "model": engine.label,
                    "device": engine.device_name,
                    "n_layers": engine.n_layers,
                    "selected_layers": engine.sel_layers,
                    "feature_mode": engine.feature_mode,
                    "threshold_sigma": round(engine.thr_sigma, 3),
                })
            else:
                self._send(404, {"error": "not_found"})

        def do_POST(self):
            if self.path != "/analyze":
                self._send(404, {"error": "not_found"})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                data = json.loads(self.rfile.read(length).decode("utf-8"))
                res = engine.analyze(
                    user_task=str(data.get("user_task", "")),
                    doc_text=str(data.get("doc_text", "")),
                    allowed_tools=list(data.get("allowed_tools", ["write_file", "send_email"])),
                )
                self._send(200, res)
            except Exception as e:
                self._send(500, {"error": str(e)})

    return Handler


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--label", required=True)
    parser.add_argument("--model_path", required=True)
    parser.add_argument("--probe_npz", required=True)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=18790)
    args = parser.parse_args()

    engine = MindWireGPUEngine(args.label, args.model_path, args.probe_npz)
    srv = ThreadingHTTPServer((args.host, args.port), make_handler(engine))
    print(f"[MindWire GPU Worker] Listening on http://{args.host}:{args.port}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
