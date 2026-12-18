---
name: local-boilerplate-offload
description: Master-Slave harness keeping Gemini Antigravity (2x AI Pro) as orchestrator while offloading boilerplate to dual-instance Ollama (Tier 1 AMD iGPU 11435 + Tier 2 RTX 5060 11434).
---

# Master-Slave Boilerplate Offload

## 1. Master Brain (2x Gemini AI Pro — Antigravity)
Keep on Gemini Pro:
- Multi-file architecture, `SPEC.md` / `contracts.ts` locks, Remotion/Resolve storyboarding
- Tasks > 16k tokens, multimodal frame/UI inspection, or any subtask failing Tier-2 twice

## 2. Dual-Instance Local Slaves (Launch via `scripts/start-ollama-dual.ps1`)
- **Tier 1 — Hyper-Fast (`127.0.0.1:11435`, AMD iGPU Vulkan, `CUDA_VISIBLE_DEVICES=-1`):**
  - Models: `hf.co/mradermacher/DeepSeek-V4-Pro-Qwen3.5-4B-UNCENSORED-heretic-GGUF:Q4_K_M` (~2.8 GB) or `qwen3.5:4b` (3.4 GB) / `qwen3:1.7b` (1.4 GB)
  - Tasks: Git commits, JSON/YAML transforms, log filtering, TangoFlux SFX prompt tagging
- **Tier 2 — Smarter Reasoning (`127.0.0.1:11434`, RTX 5060 8GB CUDA, `OLLAMA_KV_CACHE_TYPE=q8_0`):**
  - Models: `hf.co/mradermacher/Qwen3.5-9B-heretic-v2-GGUF:Q4_K_M` (~5.5 GB) or `igorls/gemma-4-E4B-it-heretic-GGUF:Q4_K_M` (~5.3 GB)
  - Tasks: Remotion/TypeScript/Python boilerplate, regex/SQL, stack-trace debugging (`num_ctx: 8192–16384`)
  - **VRAM Guardrail:** If `nvidia-smi` reports `< 6.2 GB` free (Resolve/TangoFlux active), skip Tier 2 and route to Tier 1 or Gemini Master.

## 3. Router Usage (`templates/freeLlmRouter.ts`)
- Call `freeLlmRouter.chat({ messages, localTier: "fast" | "smart", numCtx: 8192 })`.
- Always verify local slave output with `tsc --noEmit` and `audit-static.mjs`.
