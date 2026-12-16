# MCP Server Templates & Setup Guide

Several consolidated skills rely on MCP servers. Every skill follows the **by-capability, never by server name** rule so the exact same skill works locally in a developer IDE and headlessly on an **AzBrCodeAgent Worker** host.

## Overview of MCP Servers

| Server | Used by | Local Developer Setup | Headless AzBrCodeAgent Worker Setup |
|---|---|---|---|
| **Azure DevOps** (`@azure-devops/mcp`) | `azbr-code-agent-flow`, `create-devops-ticket`, `create-frontend-devops-ticket` | `mcp.local.json` (`--authentication interactive`, or `--authentication azcli` to reuse `az login`) | Not needed (Worker uses its Entra App Registration) |
| **Microsoft Learn** (`https://learn.microsoft.com/api/mcp`) | `azure-explore` | Remote HTTP (no auth needed) | Remote HTTP (optional) |
| **Figma** | `figma-discovery`, `frontend-qa`, `frontend-visual-check`, `create-frontend-*` | Remote OAuth (`https://mcp.figma.com/mcp`) or API-key server | **API-key only** (`figma-developer-mcp` with `FIGMA_API_KEY`, globally in `~/.copilot/mcp-config.json`) |
| **PrimeVue** (`@primevue/mcp`) | `primevue-component-build` (via `frontend-development`), `frontend-qa`, `frontend-visual-check`, `create-frontend-*` | Global user-scope install (recommended) or IDE config | **Global only** (`~/.copilot/mcp-config.json` — never in repo `.mcp.json`) |
| **Playwright** (`@playwright/mcp`) | `frontend-qa`, `frontend-visual-check` *(optional live checks)* | `npx @playwright/mcp` | `npx @playwright/mcp` |

## Important Rule: Avoid Workspace Shadowing

In **Copilot CLI** (used by AzBrCodeAgent Worker) and **Claude Code**, a repository `.mcp.json` entry with the same server name **replaces** a globally configured MCP server.

- Only put servers in `.mcp.json` that start cleanly in a **fresh clone with zero `npm install`** (`npx`, remote HTTP).
- **Never** declare `primevue` in `.mcp.json` with a relative path that requires `npm install` — install `@primevue/mcp` globally once on the machine instead:

```bash
mkdir -p ~/mcp/primevue && cd ~/mcp/primevue && npm i @primevue/mcp
```

- For Figma, declare the remote OAuth server as `figma-mcp` in local configs and register the API-key server globally as `figma` on headless Worker hosts so the two names never shadow each other.

## Template Files

| Template | Copy to | Client |
|---|---|---|
| [`mcp.local.json`](mcp.local.json) | `<repo>/.mcp.json` | Claude Code & Copilot CLI (local) |
| [`mcp.vscode.json`](mcp.vscode.json) | `<repo>/.vscode/mcp.json` | VS Code / GitHub Copilot |
| [`mcp.worker.json`](mcp.worker.json) | `~/.copilot/mcp-config.json` *(Worker OS user)* | Headless AzBrCodeAgent Worker |
| [`opencode.example.json`](opencode.example.json) | `<repo>/opencode.json` | OpenCode |
| [`codex.example.toml`](codex.example.toml) | `<repo>/.codex/config.toml` | OpenAI Codex |

Replace `<YOUR_ADO_ORG>` and `<HOME>` placeholders before use, and export `FIGMA_API_KEY` in the Worker environment when using `figma-developer-mcp`.

## Verify Your Setup

Inside your target repository folder, ask your AI agent:

```text
List every MCP server and tool you have, grouped by server. Do not call any tool.
```

Confirm that the expected capabilities appear (for frontend work: Figma + PrimeVue; for operations: Azure DevOps and/or Microsoft Learn).
