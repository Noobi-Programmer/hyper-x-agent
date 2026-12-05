---
name: mcp-skill-safety-vetting
description: Vets untrusted MCP servers and agent skills in quarantine before installation using a 6-point safety audit and NVIDIA SkillSpector deterministic scanning.
---

# MCP & Skill Safety Vetting

## 1. Quarantine First
- Never clone untrusted MCP servers or skill repos directly into `.agents/skills/` or `~/.claude/skills/`.
- Clone into a temporary quarantine path (`/tmp/` or scratch) first and inspect before promoting.

## 2. 6-Point Structured Safety Review
Evaluate every candidate skill/MCP across all 6 dimensions:
1. **PERMISSIONS:** File read/write scope, shell execution, and tool access.
2. **DEPENDENCIES:** External packages, trusted registries, typosquatting checks.
3. **NETWORK ACCESS:** Outbound hosts/APIs contacted and data-flow paths.
4. **DATA EXPOSURE:** Risk of exfiltrating conversation history, `.env`, API keys, or PII.
5. **AUTHOR TRUST:** Publisher reputation, commit history, maintenance status.
6. **RED FLAGS:** Obfuscated code, `eval`/`exec`, pipe-to-shell, overly broad permissions.

End with: `TRUST VERDICT: SAFE | CAUTION | DO NOT INSTALL`.

## 3. Deterministic Scan (NVIDIA SkillSpector)
```bash
uv tool install git+https://github.com/NVIDIA/skillspector.git
skillspector scan /tmp/candidate-skill --no-llm --format json
```
- Map `risk_assessment.recommendation`: `SAFE` -> `PASS` (`exit 0`), `CAUTION` -> `REVIEW` (`exit 1`), `DO_NOT_INSTALL` -> `BLOCKED` (`exit 1`).
