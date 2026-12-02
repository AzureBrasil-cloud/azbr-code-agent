# Host Formats

Where each host keeps its agent setup, and the file formats used on both sides of a migration.

## Locations

| | GitHub Copilot | Claude Code | OpenCode | Codex |
|---|---|---|---|---|
| Root instructions | `.github/copilot-instructions.md` (+ `.github/instructions/*.instructions.md`) | `CLAUDE.md` (+ `.claude/rules/*.md`) | `.opencode/AGENTS.md` | `AGENTS.md` |
| Skills | `.github/skills/<name>/SKILL.md` | `.claude/skills/<name>/SKILL.md` | `.opencode/skills/<name>/SKILL.md` | `.agents/skills/<name>/SKILL.md` |
| Custom agents | `.github/agents/<name>.agent.md` | `.claude/agents/<name>.md` | `.opencode/agents/<name>.md` | `.codex/agents/<name>.toml` |
| Task planner | `.github/prompts/task-planner.prompt.md` | `.claude/skills/task-planner/SKILL.md` | `.opencode/commands/task-planner.md` | `.agents/skills/task-planner/SKILL.md` |
| MCP servers | `.vscode/mcp.json`; Copilot CLI and Worker: `~/.copilot/mcp-config.json` | `.mcp.json` | `opencode.json` | `.codex/config.toml` |

The AzBrCodeAgent Worker runs Copilot CLI: it reads `.github/` only.

## Skill frontmatter

```markdown
---
name: frontend-qa                      # equals the folder name
description: "Use when: ... Runs on the main thread with the default agent."
argument-hint: "..."                   # Copilot, Claude, OpenCode; omit in Codex
---
```

Keep any convention the repository already applies per host (for example OpenCode `metadata`, Claude `disable-model-invocation: true` on user-only skills).

## Agent definitions

Copilot (`.github/agents/qa-agent.agent.md`):
```markdown
---
name: qa-agent
description: "Use when: ..."
tools: [read, search, execute, figma/*, figma-mcp/*, primevue/*]   # omit to allow all; no `edit` = read-only
---
```

Claude Code (`.claude/agents/code-review-agent.md`):
```markdown
---
name: code-review-agent
description: "Use when: ..."
tools: Read, Grep, Glob, Bash, Skill   # omit to inherit all tools (MCP included); no Edit/Write = read-only
model: inherit
---
```

OpenCode (`.opencode/agents/code-review-agent.md`, the file name is the agent name):
```markdown
---
description: "Use when: ..."
mode: subagent
permission:
  edit: deny                           # read-only roles only
---
```

Codex (`.codex/agents/code-review.toml`):
```toml
name = "code_review"
description = "Use when: ..."
sandbox_mode = "read-only"             # or "workspace-write"
developer_instructions = '''
...
'''
```
Some setups also declare `[agents]` with `enabled = true` in `.codex/config.toml`: remove it in SingleAgent; add it in MultiAgent only if the repository used it before.

## MCP allowlists

An agent allowlist names servers (`figma/*`). The same capability can come from different servers in different environments: a repository OAuth server locally, a global API-key server on a headless Worker. Either omit the allowlist, or list every server name that may provide the capability.
