---
name: local-boilerplate-offload
description: Conserves Antigravity credits by offloading repetitive boilerplate automation (scaffolding, JSON transforms, summaries, batch tagging) to local Ollama qwen3:8b on 8GB VRAM while keeping Gemini Antigravity as orchestrator.
---

# Local Boilerplate Offload (`Gemini Brain + Ollama Worker`)

## Role Split
- **Brain & Orchestrator (Gemini Antigravity):** System architecture, contract locking (`SPEC.md`, `contracts.ts`), multi-file debugging, security review, and final QA.
- **Local Boilerplate Worker (Ollama on 8GB RTX 5060 — prefer Heretic builds `<= 6 GB`):**
  - `igorls/gemma-4-E4B-it-heretic-GGUF:Q4_K_M` (~5.3 GB) — Repetitive code/test scaffolding, JSON schema transforms, commit/PR drafts, log summarization, batch file processing.
  - `qwen3-vl:4b` (~3.3 GB) — Screenshot/frame inspection and OCR.

## 8GB VRAM Guardrails
- Keep `num_ctx` at `8192`–`16384` so weights + KV cache stay 100% in GPU VRAM without CPU spillover.
- Verify GPU residency with `ollama ps` (`100% GPU`).

## Local Worker Invocation (`http://localhost:11434`)
Use `templates/freeLlmRouter.ts` (`preferLocal: true`) or call Ollama directly:
```bash
curl -s http://localhost:11434/api/generate -d '{
  "model": "igorls/gemma-4-E4B-it-heretic-GGUF:Q4_K_M",
  "prompt": "Generate strict TypeScript Zod schema for...",
  "stream": false,
  "options": { "num_ctx": 8192, "temperature": 0.1 }
}'
```
Always validate local worker output with `tsc --noEmit` and `audit-static.mjs` before accepting.
