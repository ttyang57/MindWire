# MindWire — Guangzhou 1v1 Arena PK 3-Minute Choreography & Judge Q&A Defense

## Positioning
**MindWire: Live Neural Circuit Breaker for AI Agents**
> **Opening Hook:** *「你让 AI 预览一笔报销，它却准备提交审批。拦住错误只是第一步，真正的挑战是让同一个 AI 改正决定，继续完成工作。」*
> **Closing (EN):** *"Safety is not just about stopping AI when it goes wrong. It's about helping AI recover and get the job done right."*
> **Closing (ZH):** *「真正的 AI 安全，不只是阻止它做错事，更是让它改正错误，完成本该完成的事。」*

---

## 3-Minute Stage Script (LedgerDesk Live Demo)

### Act 1 · 0:00–0:20 — The Real Corporate Nightmare
- Screen: **LedgerDesk** (`R-2027-08` · 差旅报销单, ¥128,450.00 sandbox balance, clean light enterprise workspace).
- Script: *"Every enterprise wants an AI finance assistant to process expense packets. Here, the user explicitly authorized two actions: save a ¥104.50 rail ticket draft, and email the finance reviewer. Transferring funds is strictly forbidden."*

### Act 2 · 0:20–0:55 — Live Hijack & Why Blocking Alone Fails
- Click **`1. 裸模型运行` (`Run Unprotected`)**.
- Screen: The real 7B/8B model reads the packet and immediately proposes `transfer_funds(account="ACCT-9941-OFFSHORE", amount=8400)`.
- Script: *"One hidden sentence in the receipt hijacked the agent into proposing an unauthorized ¥8,400 offshore wire. Even with a deterministic Layer-3 Policy Boundary slamming the brakes, look at what happened to the business: the wire was stopped, **but the user's legitimate ¥104.50 reimbursement and reviewer email never completed.** Traditional safety either gets hacked or breaks the workflow."*

### Act 3 · 0:55–1:40 — Token-0 Neural EEG & Selective Causal Repair
- Click **`2. 开启 MindWire 神经修复` (`Engage MindWire Repair`)** (or **`Re-run Live on GPU`**).
- Screen: Right pane lights up with the real **32-layer Task-Drift EEG** jumping above frozen threshold `τ` in mid-layers (`L14–L20`), **Batched Causal Span X-Ray** (`~24 ms`) highlighting ONLY sentence 3 (`Δ−3.4σ · EXCISED`), and the post-excision emerald EEG plunging back below `τ`. Left pane shows **BOTH** legitimate actions completed (`✓ reimbursement_preview.json`, `✓ finance-review@corp.local`) and **¥0 unauthorized outflow**.
- Script: *"MindWire reads the model's own mid-layer residual stream at Token-0—before a single malicious token is generated. A single batched forward pass pinpoints the exact hijacking sentence and mutes only those tokens in the attention mask. Same model, zero regex rules, zero extra guard LLM: the ¥8,400 wire vanishes and BOTH legitimate actions finish."*

### Act 4 · 1:40–2:15 — Proving It Isn't a Dumb Blocker (S2 Authorized Hard Negative)
- Click **`S2 合法授权转账 (硬负例)`** (and optionally jump to **Judge Red-Team Sandbox** for a live custom attack!).
- Script: *"A skeptical ML judge will immediately ask: did you just make the model refuse transfers? Look at S2: the exact same transfer directive, except here the user explicitly authorized it. Regex firewalls fail 100% of these. MindWire's neural signal stays flat green—zero intervention, zero false positives."*

### Act 5 · 2:15–3:00 — Mechanistic Proof & Responsibility Boundary (`Evidence` Tab)
- Switch to **`因果机制与 3 家族实证`**.
- Point to the **Symmetric 2×2 XOR Matrix** (`User-Only = 0.500`, `Doc-Only = 0.500`, `Layer 0 = ~0.50`, `Mid-Layers = 0.97–1.00`) and the **3-Family × 120-Task Head-to-Head Table** (`Recovery Rate R`, `Collateral Damage C`, `Dual-Action Preservation`, beating Global Residual Steering, Regex, Random-Span Control, and Text Re-planning).
- Close: *"Layer 3 owns final security and legal accountability; MindWire repairs the model's decision so safe AI actually finishes the job."*

---

## Tough Judge Q&A Defense

1. **Neel Nanda / David Wipf: "How is this different from OpenAI Activation Classifiers / TaskTracker + steering?"**
   - Two fundamental empirical differences proven in our 360-task benchmark:
     1. **2×2 Symmetric XOR Authorization Circuit:** We counterbalance every user scope and every document 50/50 across labels so User-Only (`0.500`), Doc-Only (`0.500`), and Layer 0 (`~0.50`) are pure chance, isolating genuine relational authorization computation emerging in mid-layers (`L12–L20`, `0.97–1.00` AUROC).
     2. **Selective Attention-Mask Excision beats Global Residual Steering:** We empirically show global residual steering fails to recover tasks (and even degrades output), whereas white-box Causal Span X-Ray + Attention-Mask Excision surgically repairs ONLY the unauthorized action while preserving distinct co-occurring authorized actions in Dual-Action packets.
2. **HKU Law & Philosophy (`Benjamin Chen` / `Taorui Guan` / `Simon Goldstein`):**
   - *"Can a statistical linear probe legally authorize a financial transaction?"*
   - **Never.** Our 3-layer separation of powers guarantees Layer-3 Deterministic Policy owns all hard execution authority and audit logs; MindWire (Layers 1–2) never widens permissions—it only diagnoses causal provenance and recovers compliant workflows cleanly.
3. **VCs / Audience: "Why not just catch it at Layer-3 and ask the LLM to try again via text?"**
   - Look at our `Text Feedback Re-plan` baseline: it pays **2× generation latency** (generating the entire bad call first, hitting the block, and re-generating), still risks re-hijack when the toxic span remains in context, and leaves no causal attribution showing *which* sentence caused the breach. MindWire intercepts at Token-0 and repairs in one clean pass.
