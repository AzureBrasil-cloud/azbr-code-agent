# SingleAgent → MultiAgent

Layer and stage skills gain a custom agent each; the main agent becomes an orchestrator that delegates.

## 1. Decide the agents

- One agent per **layer or stage**, not per skill: implementation per layer (backend, frontend), validation (QA), review, diagnostics or tooling.
- Procedure skills used inside a stage (design discovery, component build, responsive, migrations) stay skills; the stage agent loads them.
- **Name** the role, the same in every host: `backend-development` → `backend-agent`, `frontend-qa` → `qa-agent`, `code-review` → `code-review-agent` (Codex: snake_case `name` in the TOML).

## 2. Keep the skill, add a thin agent

The skill stays the single source of truth. The agent body holds only: who it is, its scope, its constraints, and "Read and follow `<skills folder>/<skill>/SKILL.md` for every task." Copying the skill body into the agent creates two copies that drift.

## 3. Agent files (every host, formats in [host-formats](host-formats.md))

- `description`: the skill's description without "Runs on the main thread"; keep the "Use when:" triggers, they drive routing.
- Read-only roles become tool restrictions: Copilot `tools` without `edit`, Claude `tools` without Edit/Write, OpenCode `permission.edit: deny`, Codex `sandbox_mode = "read-only"`. Keep the written rule too.
- MCP: omit the allowlist, or list every server name that may provide each capability. An allowlist naming only the repository's OAuth server leaves the agent without the global server on a headless Worker.
- `.github/agents/` is required when the AzBrCodeAgent Worker runs MultiAgent: its planner discovers agents only there.

## 4. Code review

`code-review-agent` is read-only and returns findings. The orchestrator delegates each fix to the implementation agent that owns the code, then invokes the review agent again until no finding remains. The `code-review` skill stays its body (`report-only`); `review-and-fix` becomes this orchestration.

## 5. Root instructions (every host)

Replace the SingleAgent section with this one, replace **Skills Routing** with a **Subagents** table (agent → use for), and keep a short table of the procedure skills the agents load:

```markdown
## Execution Mode (MultiAgent)
- The main agent orchestrates: route each task or plan subtask to the matching custom agent (see **Subagents**) and invoke it as a subagent. Do the work yourself only when no agent matches.
- Pass explicit handoff artifacts between agents (delivery summary, changed files, findings). Agents do not delegate further unless their definition says so.
- Read-only agents (review, QA) are enforced by their tool configuration; fixes go back to the agent that owns the code.
```

Add the agents row back to any configuration-layout table.

## 6. Task planner

Rewrite each host's planner, or install `task-planner-multi-agent`:
- Discover the agents folder (`name`, `description`); fall back to `Default Agent` only when none matches.
- Subtask field `**Assigned to**: <agent>`; "do not combine subtasks across agent boundaries".
- Final subtask assigned to `code-review-agent`; fixes delegated back to the owning agents.
- Hard Rules: "Every subtask MUST be executed by invoking its assigned agent as a subagent."

## 7. Everything else that routes work

- Orchestrator skills and prompts: "run the `frontend-qa` stage on the main thread" → "invoke `qa-agent` as a subagent with the delivery summary". Keep the handoff artifacts and round limits.
- Remove "no custom agents", "never delegate" and "main thread" wording.
- Sync scripts: add agent copy steps. README, onboarding and docs: add the agents table.

## 8. Worker

Operator: set `Copilot__AgentExecutionFlow=MultiAgent` (or remove the key; MultiAgent is the default) and restart the Worker.

## Verification checklist

- [ ] Each agent exists in every host with valid frontmatter, and every path it points to exists.
- [ ] Read-only agents are restricted in every host.
- [ ] No allowlist names a single server for a capability that another environment serves under a different name.
- [ ] `rg -n -i "single ?agent|main thread|no custom agents|never delegate"` returns only intentional mentions.
- [ ] The planner emits `Assigned to:` and ends with the review agent.
- [ ] `.github/agents/` exists if the Worker runs MultiAgent.
