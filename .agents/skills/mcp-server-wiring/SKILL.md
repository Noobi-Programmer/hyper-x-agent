---
name: mcp-server-wiring
description: Configures, pre-caches, and verifies local and Dockerized MCP servers (GitHub, Filesystem, Paper Desktop) across Antigravity, Claude Code, and Hermes.
---

# Cross-Agent MCP Server Wiring

## 1. Pre-Cache `npx` Servers Before Discovery
Cold `npx -y` downloads can time out MCP handshakes. Pre-warm once:
```bash
npx -y @modelcontextprotocol/server-filesystem /abs/path/to/workspace
```

## 2. Standard Server Recipes
- **GitHub MCP (Docker, zero local Node pollution):**
  ```bash
  docker run -i --rm -e GITHUB_PERSONAL_ACCESS_TOKEN ghcr.io/github/github-mcp-server
  ```
- **Scoped Filesystem MCP (`npx`):**
  Point only at the explicit workspace root—never `/`, `$HOME`, or `C:\`.
- **Design-to-Code (Paper Desktop MCP):**
  Connect Paper artboards via `/plugin marketplace add paper-design/agent-plugins` and `/plugin install paper-desktop@paper`, then verify with `/mcp`.

## 3. Multi-Server Verification
- Confirm connection and tool count before prompting (`hermes mcp test <name>` or `/mcp` in Claude Code / Antigravity).
- Combine remote MCP metadata (GitHub issues/PRs) with local filesystem reads in a single workflow instead of manual copy-paste.
