---
name: agent-mode-migration
description: "Migrate a repository's AI coding-agent setup between MultiAgent (custom agents invoked as subagents) and SingleAgent (one default agent on the main thread loading skills), in either direction, across GitHub Copilot, Claude Code, OpenCode and Codex, and align it with the AzBrCodeAgent Worker setting Copilot__AgentExecutionFlow. Use when: switching execution mode, converting custom agents into skills or skills into custom agents, or fixing a repository whose agent setup does not match the Worker's flow."
argument-hint: "Target mode (SingleAgent or MultiAgent), optionally the hosts to migrate (copilot, claude, opencode, codex)"
---

# Agent Mode Migration

Moves a repository from one execution mode to the other without losing specialist knowledge. In MultiAgent, specialist procedures live in custom agents invoked as subagents; in SingleAgent, they live in skills the default agent loads on the main thread. The migration moves that knowledge and rewrites every instruction that routes work to it. It never changes application code.

## Prerequisites & Dependencies

None. Works on any repository; edits only agent configuration, instructions, skills, prompts, sync scripts and docs.

## The two modes

| | MultiAgent | SingleAgent |
|---|---|---|
| Specialists | Custom agents | Skills |
| Who executes a plan subtask | The assigned agent, as a subagent | The default agent, loading the subtask's skill |
| Plan field | `Assigned to: <agent>` | `Skill: <skill>` (or `None`) |
| Read-only roles (review, QA) | Tool restriction in the agent definition | Written rule inside the skill |
| Code review | Review agent; fixes delegated to implementation agents | `code-review` skill: `report-only` or `review-and-fix` |
| MCP access | Per agent (an allowlist may name servers) | Every configured server, chosen by capability |
| AzBrCodeAgent Worker | `Copilot__AgentExecutionFlow=MultiAgent` (default); planner reads `.github/agents/` | `Copilot__AgentExecutionFlow=SingleAgent`; executor loads `.github/skills/` and looks for a code-review skill |

## Procedure

1. **Detect the current state** (read-only). Locations per host: [host-formats](references/host-formats.md).
   - Agent folders, and `[agents]` in `.codex/config.toml`.
   - Root instructions: Execution Mode section, Subagents or Skills Routing tables.
   - The task planner of each host.
   - Every file that routes work: `rg -n -i "subagent|custom agent|delegat|assigned to|agents/"` plus each agent or skill name, across skills, prompts, rules, scripts, README and docs.
   - Sync scripts that copy agents or skills between hosts, and agent files bundled inside third-party skills.
   Mixed states are common (one host migrated, the others not): migrate every host the repository uses.
2. **Build the mapping table**: one row per specialist with source, target name, read-only or not, MCP capabilities it needs, and ownership (written once and synced, or ported per host). Interactive session: show it and wait for approval. Unattended (Worker ticket): proceed and put the table in the delivery summary.
3. **Apply** the direction reference: [multi-to-single](references/multi-to-single.md) or [single-to-multi](references/single-to-multi.md).
4. **Verify** with that reference's checklist. Any leftover routing to the old mode is a defect.
5. **Report**: mapping table, files created, removed and changed per host, the Worker setting for the operator, and anything not migrated (third-party skills, team-owned docs).

## Rules

- Repository configuration only: never touch application code, `.env` files or secrets.
- Move every specialist body in full; summarizing it away loses knowledge and is a defect.
- Same specialist, same name and same rules in every host present. Do not add hosts the repository does not use.
- Do not edit third-party skills; the root instructions tell the agent how to run their delegation steps in the target mode.
- The Worker setting lives outside the repository: give the operator the exact `.env` line and tell them to restart the Worker.
- Repository mode and Worker mode must match:
  - MultiAgent Worker on a SingleAgent repository: no agents to route to, so every subtask goes to the default agent as a subagent.
  - SingleAgent Worker on a MultiAgent repository: agents are ignored, so knowledge kept only in agent files is never loaded and their tool restrictions no longer apply.
