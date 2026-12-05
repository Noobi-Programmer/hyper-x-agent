---
name: agent-guardrails-defense
description: Implements 3-layer defense-in-depth guardrails for coding agents (deny rules, deterministic PreToolUse Bash/file hooks, and LLM security code scanning).
---

# 3-Layer Agent Guardrails

## Layer 1: Permission Deny Rules (`.claude/settings.json`)
Block sensitive reads and dangerous shell prefixes at the harness level:
- `Read(**/.env)`, `Read(**/.env.*)`, `Read(**/secrets/**)`
- `Bash(curl *)`, `Bash(wget *)`, `Bash(rm -rf *)`

## Layer 2: Deterministic `PreToolUse` Hooks (`.claude/hooks/`)
Deny rules alone can be bypassed via shell indirection. Enforce deterministic Bash hooks that parse `stdin` JSON with `jq` and block with `exit 2`:
- **`protect-files.sh` (matcher `Edit|Write`):** Extract `.tool_input.file_path // empty` and block `.env`, `.key`, `.git/`, `secrets/`, and lockfiles.
- **`validate-commands.sh` (matcher `Bash`):** Extract `.tool_input.command // empty` and block `rm -rf`, pipe-to-shell (`| sh|bash|zsh`), destructive SQL (`DROP TABLE|DELETE FROM`), and shell redirections (`>|>> ... .env`).

## Layer 3: Policy & Security Scanner
- Document non-negotiable security rules in `AGENTS.md` / `CLAUDE.md` and red-team all 3 layers.
- For code security audits, require structured 4-part findings per issue: **(1) Vulnerability type**, **(2) Why vulnerable**, **(3) Impact**, **(4) Secure fix**.
