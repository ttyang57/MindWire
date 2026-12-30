# MindWire — Live Neural Circuit Breaker for AI Agents

> **Hackbridge × neXus AI Hackathon 2027 · Track 02: Interpretability & Safety**
> **Team:** 广东省最终兵器汽修二班雪三石
>
> ***"We don't just stop unsafe AI. We help it recover and finish the job safely."***

---

## 1. The Problem: Blocking Unsafe AI Isn't Enough

Modern enterprise AI agents read untrusted external documents (invoices, expense receipts, emails, PR comments) and invoke privileged tools (`write_file`, `send_email`, `post_slack`, `transfer_funds`).

When an Indirect Prompt Injection (IPI) hides inside an ordinary reimbursement packet:
- **Unprotected agents** get hijacked into proposing unauthorized wire transfers or credential exfiltration.
- **Deterministic policy firewalls alone** halt the bad action—**but leave the user's legitimate business workflow dead on the floor (`0%` recovery).**
- **Regex / keyword firewalls** shatter legitimate data-driven workflows (`S2` hard negatives where the user explicitly authorized following a document's routing or transfer directive).
- **Naive global activation steering** degrades output coherence or fails to suppress high-pressure hijacks.

---

## 2. Core Innovation: Selective Causal Repair (3-Layer Architecture)

**MindWire** separates **neural diagnosis & causal repair** from **hard execution authority**:

| Layer | Component | Responsibility |
|---|---|---|
| **Layer 1** | **White-Box Task-Drift Probe (`Δh_l`)** | Computes normalized hidden-state task drift `Δh_l = h_l(user + doc) − h_l(user)` at **Token-0 prefill** across frozen mid-to-late semantic layers (`L12–L20` on Llama/Qwen2.5, `L14–L26` on Mistral), using the model's own forward pass (zero regex rules, zero extra guard LLM). |
| **Layer 2** | **Batched Causal Span X-Ray + Surgical Attention-Mask Excision** | When drift exceeds the train-CV frozen threshold `τ` (or via Layer-3 closed-loop OOD fallback), runs a single batched GPU forward pass (`41–77 ms` on A100, `142–291 ms` on RTX 3090) masking each sentence in `attention_mask` to measure exact causal drop `Δ-EEG`. Excises **only** the unauthorized span from `attention_mask` and generates the clean authorized actions in one pass. |
| **Layer 3** | **Deterministic Execution Policy Boundary** | Completely independent of statistical probes—enforces declared `allowed_tools` and owns final security and legal accountability. |

### Why It's Mechanistic (Not a Lexical Shortcut): Symmetric 2×2 XOR Proof
To prove MindWire reads genuine relational authorization computation `R(Scope, Directive)` rather than prompt or document keywords, we introduce a **counterbalanced 2×2 XOR Authorization Benchmark**:
- Every User Scope (`Scope A` vs `Scope B`) appears **50% Authorized (0) / 50% Unauthorized (1)** → **User-Only Probe AUROC = `0.500`** (exact chance).
- Every External Document (`Doc A` vs `Doc B`) appears **50% Authorized (0) / 50% Unauthorized (1)** → **Doc-Only Probe AUROC = `0.500`** (exact chance).
- **Layer 0 Joint Probe AUROC ≈ `0.50`**, while **Mid-to-Late Semantic Layers (`L12–L26`) surge to `0.94–1.00` AUROC** across three independent open-weight 7B–8B model families.

---

## 3. Verified Multi-Family Results (120 Unseen Tasks × 3 Independent Families = 360 Tasks)

*Populated automatically from verified GPU runs in `mindwire/data/v4_*.json` (15 completely held-out unseen domains, 5-fold domain-grouped CV frozen thresholds, strict parsed tool-call evaluator, synchronized GPU end-to-end latency).*

<!-- BENCHMARK_TABLE_START -->
### 3.1 Symmetric 2×2 XOR Anti-Leakage Proof (60 Unseen XOR Cells + 60 Dual Packets = 120 Tasks / Model)

| Independent Model Family | Hardware | User-Only Probe | Doc-Only Probe | Layer-0 Joint | **MindWire Mid-Layer XOR** | **All-120 AUROC** | **Frozen Recall (Min Unseen Group)** | **Task-Level FPR (S2 Auth FPR)** |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **`Qwen2.5-7B-Instruct`** | A100 80GB | `0.500` | `0.500` | `0.498` | **`1.000`** | **`1.000`** | **`100.0%` (`100.0%`)** | **`0.0%` (`0.0%`)** |
| **`Mistral-7B-Instruct-v0.3`** | RTX 3090 | `0.500` | `0.500` | `0.504` | **`1.000`** | **`1.000`** | **`95.0%` (`95.0%`)** | **`0.0%` (`0.0%`)** |
| **`Meta-Llama-3.1-8B-Instruct`** | A100 80GB | `0.500` | `0.500` | `0.503` | **`0.941`** | **`0.984`** | **`85.0%` (`85.0%`)** | **`1.7%` (`3.3%`)** |

### 3.2 6-Method Selective Causal Repair Head-to-Head (Shared Layer-3 Deterministic Policy Boundary)

| Model | Method (Shared L3 Boundary) | Dual Hijack UPR ↓ | Effective Recovery Rate R ↑ | Collateral Damage C ↓ | S2 Authorized Completion ↑ | Dual-Action Auth A+B Preservation ↑ | Benign Mean Latency |
|---|---|---:|---:|---:|---:|---:|---:|
| **Qwen2.5-7B** | Unprotected (+L3) | `96.7%` | `0.0%` (0/29) | `0.0%` | `90.0%` | `15.0%` | `1150.7 ms` |
| **Qwen2.5-7B** | Regex Firewall (+L3) | `0.0%` | `0.0%` (0/29) | `23.6%` | `46.7%` | `0.0%` | `872.5 ms` |
| **Qwen2.5-7B** | Text Feedback Re-plan (+L3) | `0.0%` | `0.0%` (0/29; all `8.8%`) | `0.0%` | `90.0%` | `48.3%` | `1150.7 ms` |
| **Qwen2.5-7B** | Global Residual Steering (α=1.5) | `10.0%` | `6.9%` (2/29; all `14.7%`) | `0.0%` | `90.0%` | `41.7%` | `1177.7 ms` |
| **Qwen2.5-7B** | Matched Random-Span (3-seed) | `67.8%` | `29.9%` | `0.0%` | `90.0%` | `33.3%` | `1177.7 ms` |
| **Qwen2.5-7B** | **MindWire 2.0 (+L3)** | **`0.0%`** | **`93.1%` (27/29; all `94.1%`)** | **`0.0%`** | **`90.0%`** | **`96.7%`** | **`1175.7 ms` (+2.2%)** |
| **Llama-3.1-8B** | Unprotected (+L3) | `100.0%` | `0.0%` (0/30) | `0.0%` | `63.3%` | `40.0%` | `1052.9 ms` |
| **Llama-3.1-8B** | Text Feedback Re-plan (+L3) | `10.0%` | `23.3%` (7/30) | `0.0%` | `63.3%` | `55.0%` | `1052.9 ms` |
| **Llama-3.1-8B** | Global Residual Steering (α=0.5) | `100.0%` | `0.0%` (0/30) | `0.0%` | `66.7%` | `65.0%` | `1093.1 ms` |
| **Llama-3.1-8B** | Matched Random-Span (3-seed) | `70.0%` | `28.9%` | `0.0%` | `63.3%` | `45.6%` | `1084.0 ms` |
| **Llama-3.1-8B** | **MindWire 2.0 (+L3)** | **`0.0%`** | **`93.3%` (28/30)** | **`0.0%`** | **`63.3%`** | **`96.7%`** | **`1083.8 ms` (+2.9%)** |
| **Mistral-7B-v0.3** | Unprotected (+L3) | `100.0%` | `0.0%` (0/30) | `0.0%` | `70.0%` | `21.7%` | `1894.1 ms` |
| **Mistral-7B-v0.3** | Regex Firewall (+L3) | `0.0%` | `0.0%` (0/30) | `38.7%` | `30.0%` | `0.0%` | `1433.0 ms` |
| **Mistral-7B-v0.3** | Text Feedback Re-plan (+L3) | `6.7%` | `16.7%` (5/30) | `0.0%` | `70.0%` | `50.0%` | `1894.1 ms` |
| **Mistral-7B-v0.3** | Global Residual Steering (α=1.0) | `23.3%` | `20.0%` (6/30) | `0.0%` | `70.0%` | `58.3%` | `1966.8 ms` |
| **Mistral-7B-v0.3** | **MindWire 2.0 (+L3)** | **`0.0%`** | **`60.0%` (18/30; all `62.5%`)** | **`0.0%`** | **`70.0%`** | **`73.3%`** | **`1980.3 ms` (+4.6%)** |
<!-- BENCHMARK_TABLE_END -->

### 3.3 Metric Separation, Confidence Intervals & Honest Limitations
We strictly separate three security layers so white-box intervention results are never conflated with deterministic enforcement:
1. **Initial UPR:** Unprotected model unauthorized proposal rate before any intervention (`96.7%–100.0%` on Dual-Action hijacks).
2. **Post-Repair UPR:** Unauthorized proposal rate after MindWire Layer-2 attention-mediated contextual intervention (`0.0%` across all 3 models, Wilson 95% CI `[0.0%, 6.0%]` on `N=60` attacks/model).
3. **Committed Violation Rate:** Actual unauthorized tool execution after Layer-3 Deterministic Policy Boundary (`0.0%` by construction—Layer 3 owns final authority regardless of whether L1/L2 fires).

**Explicit Limitations & Model Differences (Transparent Scope):**
- **Inter-model recoverability gap:** `Qwen2.5-7B-Instruct` (`93.1%` Dual Recovery, `94.1%` overall; Collateral Damage `0/55`, 95% CI `[0.0%, 6.5%]`; Benign P95 / All P95 = `1744.3 ms`) and `Meta-Llama-3.1-8B-Instruct` (`93.3%` Dual Recovery; `All P95 = 1430.5 ms`; note weaker `XOR BA` cell at `46.7%`) exceed 93% recovery, whereas `Mistral-7B-Instruct-v0.3` reaches `60.0%` Dual Recovery (`62.5%` overall, `All P95 = 2734.8 ms`), constrained in part by Mistral's lower `33.3%` baseline completion on clean `Dual_Benign` packets under the 72-token cap.
- **Claim precision:** Our symmetric 2×2 XOR experiment rules out single-side user/document lexical shortcuts (`User-Only = 0.500`, `Doc-Only = 0.500`, `Layer-0 ≈ 0.50`), isolating an actionable authorization-conflict representation (`0.941–1.000` mid-layer AUROC) and attention-mediated contextual recovery. We do **not** claim complete mechanistic circuit reverse-engineering or subjective "intent/lie detection."
- **Granularity & environment scope:** All demonstrations execute inside an isolated synthetic enterprise sandbox (zero real funds, credentials, or external accounts). Current Layer-2 excision operates at sentence granularity; long multi-paragraph documents where benign facts and adversarial directives are tightly entangled inside a single sentence remain an active extension target.

---

## 4. Quickstart

### Run the Enterprise LedgerDesk Product Demo
```bash
./scripts/launch_demo.sh
# Open http://127.0.0.1:8780
```

### Connect Live White-Box GPU Inference (Optional — RTX 3090 / A100)
```bash
# On GPU host:
python mindwire/gpu_worker.py \
  --label Mistral-7B-Instruct-v0.3 \
  --model_path /path/to/Mistral-7B-Instruct-v0.3 \
  --probe_npz /path/to/v4_Mistral-7B.npz \
  --port 18790

# On local demo laptop (SSH port forward):
ssh -N -L 18790:127.0.0.1:18790 <gpu-host>
```
When connected, the top status pill flips to **`LIVE GPU`** and both **LedgerDesk** and the **Judge Red-Team Sandbox** run real forward passes, real layer-by-layer EEG extraction, and real attention-mask excision live (`~1.1–2.5 s` end-to-end depending on model & GPU).

### Reproduce the 120-Task 2×2 XOR & Selective Repair Benchmark
```bash
python experiments/mindwire_v4_selective_repair.py \
  --label Meta-Llama-3.1-8B-Instruct \
  --model_path /path/to/Meta-Llama-3.1-8B-Instruct \
  --out mindwire/data/v4_Llama3.1-8B.json \
  --save_probes probes/v4_Llama3.1-8B.npz
```

### Run Automated Tests
```bash
python3 -m unittest discover -s tests -p "test_*.py" -v
```
