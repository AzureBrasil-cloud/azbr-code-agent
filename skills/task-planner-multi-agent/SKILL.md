---
name: task-planner-multi-agent
description: "Break complex development tasks into focused, non-overlapping subtasks and route each subtask to the matching specialized custom agent discovered in the repository (or Default Agent fallback), ending with a mandatory Code Review subtask. Aligns with AzBrCodeAgent MultiAgent mode."
argument-hint: "Describe the complex task or feature to decompose across specialist agents"
---

# Task Planner (Multi-Agent)

Decompose a complex task into focused, independent subtasks and route each subtask to the most appropriate **specialized custom agent** defined in the repository (falling back to **Default Agent** when no specialist matches).

Matches AzBrCodeAgent's `Copilot__AgentExecutionFlow=MultiAgent` workflow and works with repositories that define custom agents (for example under `.github/agents/`, `.claude/agents/`, `.opencode/agents/`, or `.codex/agents/`).

## Prerequisites & Dependencies

None. Works with any host capable of invoking custom agents/subagents (and gracefully falls back to **Default Agent** if the target repository defines no custom agents).

## 1. Discover Available Agents

Inspect the host repository's custom agent directory before decomposing:
- `.github/agents/*.agent.md` (GitHub Copilot / AzBrCodeAgent Worker)
- `.claude/agents/*.md` (Claude Code)
- `.opencode/agents/*.md` (OpenCode)
- `.codex/agents/*.toml` (Codex)

For each discovered agent definition:
- Read its `name` and `description` metadata.
- Note its exact specialty and boundaries.
- Use **Default Agent** as fallback only when no discovered specialist's description covers the subtask.

## 2. Decomposition & Routing Strategy

1. **Understand the demand & inspect the codebase** — locate affected layers, existing patterns, and dependencies.
2. **Split along agent boundaries** — never combine work belonging to two different specialist agents into a single subtask; split into sequential subtasks with explicit handoff artifacts.
3. **Route to the most specific specialist** whose description explicitly matches the subtask. Never invent agent names that do not exist in the repository.
4. **Order prerequisites first** — each subtask must be completable in isolation once its listed dependencies finish.
5. **Mandatory Final Code Review** — always end with `### Final Subtask: Code Review`, assigned to a discovered code-review specialist agent if one exists, otherwise **Default Agent**. Review runs after all implementation subtasks and again after any fixes; fixes found during review are delegated back to the responsible specialist agents following the same subagent rules.

## Rules

- Never combine subtasks across agent boundaries.
- Never invent or reference agents not discovered in the repository (except the **Default Agent** fallback).
- Never include unrelated testing infrastructure or deployment steps unless explicitly requested.
- Every subtask must declare **Assigned to**, **Boundary** (includes/excludes), **Dependencies**, a concrete **Action** (plus short **Rationale** when helpful), and a **Done when**: the artifact that proves it (a file, a command and its expected result, a report path). "Implemented" is not evidence.
- Include every validation stage the task requests (QA, visual check, a test run) as its own subtask, assigned to the agent that owns it (e.g. a QA agent for visual QA of a frontend delivery), after the implementation it validates, with the handoff artifact (delivery summary) it needs.
- Frontend work: at most ~8 subtasks — context (Figma discovery, the analogous screen), implementation by group of files, verification, the requested QA, review.

## Output Format

```markdown
## Task Plan: <Task Title>

### Subtask 1: <Name>
- **Assigned to**: <Discovered Agent Name, or Default Agent>
- **Boundary**: Includes <...>. Excludes <...>.
- **Dependencies**: None
- **Action**: <Concrete prompt/instructions for the assigned agent, including expected handoff artifacts and checks.>
- **Done when**: <The file, command result or report that proves this subtask>

### Subtask 2: <Name>
- **Assigned to**: <Discovered Agent Name, or Default Agent>
- **Boundary**: Includes <...>. Excludes <...>.
- **Dependencies**: Subtask 1
- **Action**: <Concrete prompt/instructions for the assigned agent.>
- **Done when**: <The file, command result or report that proves this subtask>

### Final Subtask: Code Review
- **Assigned to**: <Discovered code-review agent, or Default Agent>
- **Boundary**: Review all code, test, and documentation changes introduced by prior subtasks. No new unrequested features — only findings and verification of fixes.
- **Dependencies**: All previous subtasks
- **Action**: Review all changes for correctness, requirement alignment, security, performance, test coverage, and adherence to project patterns. Delegate every identified fix back to the appropriate specialist agent as a subagent, then re-verify until clean.
- **Done when**: the review reports zero unresolved findings and the validations re-run green.

### Hard Rules
- Every subtask in this plan MUST be executed by invoking its assigned agent as a subagent (whether a custom agent from the repository or the Default Agent). The orchestrator must not bypass delegation and implement assigned subtasks directly.
- Respect subtask boundaries and dependency order; pass handoff artifacts explicitly between agents.
- Always complete `### Final Subtask: Code Review` after implementation and re-verify after fixes before finishing.

### Next Steps
- Confirm every subtask and handoff completed cleanly.
- Confirm builds/tests pass across touched areas.
- Confirm Final Subtask: Code Review resolved all findings.
```
