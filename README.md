# hyper-x-agent

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Antigravity Plugin](https://img.shields.io/badge/Antigravity-Superpowers-teal.svg)](./plugin.json)
[![Cross-Agent](https://img.shields.io/badge/Agents-Antigravity%20%7C%20Claude%20%7C%20Cursor%20%7C%20Codex-indigo.svg)](./AGENTS.md)

**Antigravity-first superpowers harness** packaged as clean, portable Markdown (`AGENTS.md`, `CLAUDE.md`, `.cursorrules`, `.agents/skills/*/SKILL.md`) so switching between **Google Antigravity**, **Claude Code**, **Cursor**, or **Codex** works seamlessly with zero rewrites.

## Superpowers Included

### Subagents (`.agents/agents/`)
- `architect` — Contract-first `plans/SPEC.md` & `src/types/contracts.ts` lock
- `backend-voice` — API routes, Sarvam STT/TTS, 3-key `geminiPool.ts`
- `frontend-ui` — `390x844` mobile-first accessible UI
- `research-scout` — Low-credit Google AI Mode (`udm=50`) + `context7` research
- `qa-adversarial` — Static secret/type audit + `tsc` + `390x844` Playwright gate

### Skills (`.agents/skills/`)
- `hackathon-motion-director` & `remotion-resolve-overlays` — Remotion MP4 explainers & transparent DaVinci Resolve overlays
- `ppt-creator` — 16:9 interactive HTML & native `.pptx` slide decks
- `media-asset-harvester` — Zero-login PNG/video/audio/Lottie harvesting + FFmpeg
- `local-sfx-generator` — 8GB VRAM local `TangoFlux` / `MMAudio` SFX -> 48kHz 24-bit WAV
- `blender-motion-vfx` — Blender 5.2+ MCP, voxel/cloud reveals & RGBA alpha overlays for Resolve
- `visual-scout` — High-res Pinterest/Bing scraper + SigLIP2 watermark gate + BiRefNet FP16 cutouts
- `vfx-scout` — Procedural FFmpeg CRT/RGB-split generator, ProRes 4444 alpha keyer & GameVerse stacks
- `mcp-skill-safety-vetting` — 6-point MCP/skill audit & NVIDIA SkillSpector quarantine gate
- `agent-guardrails-defense` — 3-layer permission deny rules, `PreToolUse` hooks & security scanner
- `mcp-server-wiring` — Cross-agent GitHub, Filesystem & Paper Desktop MCP setup
- `local-rag-fastapi` — `$0`-tier Ollama + ChromaDB + FastAPI RAG pipeline
- `structured-prompt-patterns` — Role, Iterative, Chain-of-Thought & Adversarial prompting
- `openmausbot-setup` — Quarantine-vetted `OpenMausBot` setup with free-tier/local routing (`templates/freeLlmRouter.ts`)
- `local-boilerplate-offload` — Conserve Antigravity credits by routing boilerplate to local Ollama `qwen3:8b`
- `contract-architect`, `sarvam-voice-pipeline`, `accessible-clinical-ui`, `google-ai-search`, `adversarial-qa`

## Quickstart

### 1. Install Globally for Antigravity
```bash
agy plugin validate .
agy plugin install .
```

### 2. Link into Any Repo (Antigravity + Claude + Cursor + Codex)
```bash
bun run install:target /path/to/target-repo
```
This links `.agents/`, `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, and `.antigravity/mcp_config.json` in one step.

### 3. Validate Harness & Security Gates
```bash
bun run plugin:check
bun run audit
```
