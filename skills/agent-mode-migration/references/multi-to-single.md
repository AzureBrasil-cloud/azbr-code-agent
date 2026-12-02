# MultiAgent → SingleAgent

Every custom agent becomes a skill; every instruction that delegated work now loads a skill on the main thread.

## 1. Convert each agent into a skill

- **Name** the work, not the role, the same in every host: `backend-agent` → `backend-development`, `frontend-agent` → `frontend-development`, `qa-agent` → `frontend-qa`, `logs-troubleshooter` → `logs-troubleshooting`, `code-review-agent` → `code-review`.
- **Check `.gitignore`** before creating the folder (`git check-ignore -v <path>`): a pattern such as `code-review/` silently ignores `skills/code-review/`. Anchor the pattern (`/code-review/`) if needed.
- **Frontmatter**: `name`; `description` = the agent's description (keep its "Use when:" triggers, they drive automatic loading) + "Runs on the main thread with the default agent."; `argument-hint` where supported ([host-formats](host-formats.md)).
- **Body**: move the whole agent body, then rewrite:
  - Delegation ("delegate to X", "invoke X as a subagent") → "run the `X` skill as its own step on the main thread" or "hand back to the `X` stage".
  - Tool restrictions → written rules. A read-only agent gets: "DO NOT modify files; do not work around it with shell redirects, `sed -i`, `tee` or patches." If it may write somewhere (QA evidence, reports), add an explicit **Write scope**.
  - MCP allowlists → capability wording: "use the <type> MCP server that answers in the session; one that needs sign-in counts as unavailable".
- **Hosts**: identical bodies are written once and copied (or added to the repository's sync script); bodies that differ per host are ported from each host's own agent file.

## 2. Code review becomes a two-mode skill

`code-review` has two modes:
- `report-only` (default; standalone, PR and branch reviews): read-only, findings with evidence.
- `review-and-fix` (the plan's final subtask): the full report first, then each fix as its own step under the implementation skill that owns the code, then another review until no finding remains.

The AzBrCodeAgent SingleAgent executor looks for this skill under `.github/skills/`.

## 3. Remove the agents

- Delete `.github/agents/`, `.claude/agents/`, `.opencode/agents/`, `.codex/agents/` and the Codex `[agents]` table.
- Agent files bundled inside third-party skills: delete them only if the skill has an inline or degraded mode that works without them; otherwise keep them and report it.

## 4. Root instructions (every host)

Add this section near the top, and replace the Subagents table with a **Skills Routing** table (area or task → skill):

```markdown
## Execution Mode (SingleAgent)
- Work sequentially on the **main thread** as the default coding agent. This repository defines **no custom agents**: never delegate planning, implementation, QA, review, diagnostics or fixes to a custom agent or subagent.
- Complete every task with these instructions, the skills under `<skills folder>` and the configured MCP servers. Pick the matching skill (see **Skills Routing**), load it and follow it on the main thread.
- When a third-party skill asks to dispatch or spawn a sub-agent, do that step yourself on the main thread.
- Non-delegation is a rule of these instructions, not a tool restriction. Read-only skills stay read-only because their skill says so.
```

Also remove the agents row from any configuration-layout table.

## 5. Task planner

Rewrite each host's planner, or install `task-planner-single-agent`:
- Discover the skills folder (`name`, `description`) instead of the agents folder.
- Subtask field `**Skill**: <name>` (or `None`); "do not combine subtasks across skill boundaries".
- Final subtask: `code-review` in `review-and-fix`.
- Hard Rules: "Every subtask is executed sequentially by the default agent on the main thread, loading its assigned skill. Never select custom agents or delegate to subagents."

## 6. Everything else that routes work

- Orchestrator skills and prompts (tickets, implement → QA loops): "invoke `qa-agent`" → "run the `frontend-qa` stage on the main thread after the implementation stage". Keep the handoff artifacts (delivery summary, findings) and the round limits.
- Prompt files that pin a custom agent in their frontmatter: remove that field.
- Sync scripts: drop agent copy steps, add the new skills.
- README, onboarding and docs: replace agent tables with the skills table.

## 7. Worker

Operator: set `Copilot__AgentExecutionFlow=SingleAgent` in the Worker `.env` and restart the Worker.

## Verification checklist

- [ ] `rg -n -i "subagent|custom agent|assigned to|\.(github|claude|opencode|codex)/agents"` returns only intentional mentions (the Execution Mode rule, third-party skills).
- [ ] No old agent name remains outside changelogs or history.
- [ ] Agent folders and the Codex `[agents]` table are gone.
- [ ] Every new skill exists in every host, `name` equals the folder, and `git check-ignore` does not ignore it.
- [ ] Every root instruction file has the same Execution Mode and Skills Routing.
- [ ] The planner emits `Skill:` and ends with `code-review` in `review-and-fix`.
