---
name: openmausbot-setup
description: Vets, installs, and configures milind-soni/OpenMausBot (local-first multi-agent computer-control & chat workspace) wired to free-tier LLM routers and Ollama.
---

# OpenMausBot (`MausBot`) Setup & Free-Tier Wiring

## 1. Quarantine & Safety Vetting First
Before running `milind-soni/OpenMausBot` on a host machine with file/computer access:
1. Clone into a quarantine directory first (`git clone https://github.com/milind-soni/OpenMausBot /tmp/openmausbot`).
2. Run `mcp-skill-safety-vetting` (`skillspector scan /tmp/openmausbot --no-llm --format json`) and inspect `package.json` / `.env.example` for outbound endpoints.
3. Prefer running computer-control workers inside a **Docker container or dedicated non-privileged user** so host `.env` and `~/.ssh` remain isolated.

## 2. Free-Tier & Local Model Wiring
Connect OpenMausBot's custom OpenAI-compatible provider config to zero-cost backends:
- **Local Offline:** Ollama (`http://localhost:11434/v1`, `qwen2.5-coder:7b` or `glm4` / `deepseek-r1`).
- **Free-Tier Cloud Pool:** Use `templates/freeLlmRouter.ts` (Groq, Cerebras, OpenRouter `:free`, NVIDIA NIM, Gemini Flash) or `templates/geminiPool.ts` (3-key round-robin).
- **Security Guardrail:** Keep all API keys in `.env` (gitignored) and apply `agent-guardrails-defense` (`protect-files.sh` + `validate-commands.sh`).

## 3. Upstream Reference
- Repository: `https://github.com/milind-soni/OpenMausBot` (Apache-2.0)
