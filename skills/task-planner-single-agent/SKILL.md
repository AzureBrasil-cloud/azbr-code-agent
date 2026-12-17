---
name: task-planner-single-agent
description: "Break complex development tasks into ordered, non-overlapping subtasks for a single default agent to execute sequentially on the main thread — with clear scope boundaries, dependencies, and a mandatory final Code Review subtask, without custom agents or subagent delegation. Aligns with AzBrCodeAgent SingleAgent mode."
argument-hint: "Describe the complex task or feature to decompose (e.g., 'Add a complexity filter to the Orders screen')"
---

# Task Planner (Single Agent)

Decompose a complex task into focused, ordered, non-overlapping subtasks for **one default coding agent** to execute sequentially on the main thread — no custom agents and no subagent delegation.

Matches AzBrCodeAgent's `Copilot__AgentExecutionFlow=SingleAgent` workflow and works in any repository (with or without custom agents).

## Prerequisites & Dependencies

None. Pure planning workflow; read-only on the repository unless the user explicitly asks to save the plan to a file.

## Procedure

1. **Read the demand** — understand requirements, acceptance criteria, constraints, and non-goals.
2. **Inspect the codebase** — locate affected layers, existing patterns, build/test commands, and documentation conventions so every subtask references real files and boundaries.
3. **Decompose sequentially** — split by architectural boundary with prerequisites first (for example: domain/data model → backend API + tests → frontend UI + validation → documentation updates → final code review).
4. **Verify scope** — confirm subtasks do not overlap, every boundary states both *includes* and *excludes*, and no unrequested deployment or refactoring work sneaks in.
5. **End with mandatory Code Review** — always include `### Final Subtask: Code Review` as the final subtask, followed by `### Hard Rules` and `### Next Steps`.

## Rules

- Keep every subtask focused with explicit **Boundary** (includes/excludes), **Dependencies**, optional **Skills** (only if relevant skills exist in the repository), concrete **Action** (including build/test checks appropriate to that layer), and a **Done when**: the artifact that proves it (a file, a command and its expected result, a report path). "Implemented" is not evidence.
- Include every validation stage the task requests (QA, visual check, a test run) as its own subtask under the skill that owns it (e.g. `frontend-qa` for visual QA of a frontend delivery), after the implementation it validates.
- Frontend work: at most ~8 subtasks — context (Figma discovery, the analogous screen), implementation by group of files, verification, the requested QA, review. A documentation update is one subtask at the end, not one per step.
- Order subtasks strictly so prerequisites complete first.
- **Never** assign custom agents or plan subagent delegation.
- **Always** end the subtask list with `### Final Subtask: Code Review` instructing the executor to load the repository's code-review skill (if one exists) or perform a thorough standard review on the main thread, fix every issue found, and re-validate.
- Do not include unrelated refactors, testing infrastructure, or deployment steps unless explicitly requested.

## Output Format

```markdown
## Task Plan: <Task Title>

### Subtask 1: <Name>
- **Boundary**: Includes <...>. Excludes <...>.
- **Dependencies**: None
- **Skills**: `<applicable skill name, or None>`
- **Action**: <Concrete implementation and validation steps.>
- **Done when**: <The file, command result or report that proves this subtask>

### Subtask 2: <Name>
- **Boundary**: Includes <...>. Excludes <...>.
- **Dependencies**: Subtask 1
- **Skills**: `<applicable skill name, or None>`
- **Action**: <Concrete implementation and validation steps.>
- **Done when**: <The file, command result or report that proves this subtask>

### Final Subtask: Code Review
- **Boundary**: Review all code, test, and documentation changes introduced by prior subtasks and fix every issue found. No new unrequested features.
- **Dependencies**: All previous subtasks
- **Action**: Review all changes for correctness, requirement alignment, architecture/patterns, security, performance, test coverage, and documentation parity. If the repository defines a code-review skill, load and execute it directly on the main thread rather than substituting an ad-hoc review; otherwise perform a thorough standard review. Fix every issue found and re-validate.
- **Done when**: the review reports zero unresolved findings and the validations re-run green.

### Hard Rules
- Execute every subtask yourself sequentially on the main thread, respecting its scope, boundaries, and dependencies.
- Do NOT assign custom agents or delegate implementation, validation, review, or fixes to any subagent.
- Always complete `### Final Subtask: Code Review` and fix every issue identified before finishing.

### Next Steps
- Confirm all subtasks are complete and builds/tests pass.
- Confirm relevant documentation is in sync.
- Confirm Final Subtask: Code Review found zero unresolved issues.
```
