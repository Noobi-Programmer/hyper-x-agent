---
name: local-boilerplate-offload
description: Master-Slave harness keeping Gemini Antigravity (2x AI Pro) as orchestrator while offloading boilerplate to dual-instance Ollama configured in local-models.json.
---

# Master-Slave Boilerplate Offload

## 1. Master Brain (2x Gemini AI Pro — Antigravity)
Keep on Gemini Pro:
- Multi-file architecture, `SPEC.md` / `contracts.ts` locks, Remotion/Resolve storyboarding
- Tasks > 16k tokens, multimodal frame/UI inspection, or any subtask failing Tier-2 twice

## 2. Live Config (`C:\Users\abini\Assets\hyperx-vault\local-models.json`)
`freeLlmRouter.ts` and `worker_classifier.py` read model tags and `num_ctx` dynamically from `local-models.json` (and always pass `options: { num_ctx }` so Ollama never silently defaults to `4096`):
- **Tier 1 — Hyper-Fast (`127.0.0.1:11435`, AMD Radeon 780M Vulkan, `CUDA_VISIBLE_DEVICES=-1`):**
  - `primary`: `qwen3.5:4b` (3.4 GB) | `fast`: `qwen3:1.7b` (1.4 GB) | `num_ctx`: `8192`
  - Tasks: Git commits, JSON/YAML transforms, log filtering, TangoFlux SFX prompt tagging
- **Tier 2 — Smarter Reasoning (`127.0.0.1:11434`, RTX 5060 8GB CUDA, `OLLAMA_KV_CACHE_TYPE=q8_0`):**
  - `primary`: `hf.co/mradermacher/Qwen3.5-9B-heretic-v2-GGUF:Q4_K_M` (~5.5 GB) | `fast`: `igorls/gemma-4-E4B-it-heretic-GGUF:Q4_K_M` (5.0–5.3 GB) | `vision`: `qwen3-vl:4b` | `num_ctx`: `16384`
  - Tasks: Remotion/TypeScript/Python boilerplate, regex/SQL, stack-trace debugging
  - **VRAM Guardrail:** If `nvidia-smi` reports `< 6.2 GB` free (Resolve/TangoFlux active), skip Tier 2 and route to Tier 1 or Gemini Master.

## 3. Router Usage (`templates/freeLlmRouter.ts`)
- Launch listeners with `scripts/start-ollama-dual.ps1`.
- Call `freeLlmRouter.chat({ messages, localTier: "fast" | "smart" })` and verify output with `tsc --noEmit` + `audit-static.mjs`.
