---
name: create-devops-ticket
description: "Create a self-contained backend or full-stack Azure DevOps ticket draft (ticket-<slug>.md) that an autonomous code agent (AzBrCodeAgent Worker) or engineer can execute with zero chat context, and optionally publish it as an Azure DevOps work item on explicit confirmation. Use when writing a backend, infrastructure, or full-stack feature/fix ticket. For frontend-only UI or Figma work, use create-frontend-devops-ticket."
argument-hint: "What feature or fix to ticket, affected layers, and optional target Azure DevOps project"
---

# Create Azure DevOps Ticket (Backend / Full-Stack)

Writes a self-contained `ticket-<kebab-slug>.md` in the repository root designed so an autonomous code agent (**AzBrCodeAgent Worker**) or developer can implement it with **zero conversation history**. Creating the `.md` draft never modifies application code or publishes a work item unless explicitly confirmed.

*(If the task is strictly UI/frontend or Figma-driven, use `create-frontend-devops-ticket` instead.)*

## Prerequisites & Dependencies

- **For drafting `.md` locally:** None (reads the target repository directly).
- **Optional for publishing to Azure DevOps:**
  - **Azure DevOps MCP** (`@azure-devops/mcp`) **or** Azure CLI (`az` + `azure-devops` extension), authenticated to your organization.
  - Never guess or hardcode the Azure DevOps organization, project, or team Area Path — resolve them from user input, project docs, `azbr-projects.json`, or ask the user.
  - **MCP selection:** use the Azure DevOps server that answers in this session, from the repository or the global config; one that needs sign-in counts as unavailable when another answers (or use `az`).

## Prime Directive — The Ticket Is the Source of Truth

Assume the implementer has **only the repository and this ticket**. Everything discovered or decided during drafting must be captured explicitly inside the file:
- Exact domain terminology from `CONTEXT.md` (or `CONTEXT-MAP.md`), avoiding any terms listed under `_Avoid_`.
- Governing ADRs (`docs/adr/` or the project's ADR folder) summarized inline — not just linked.
- Concrete codebase references: closest existing pattern files to mirror and exact files/layers to touch.
- Explicit functional requirements, validation rules, error handling, authorization rules, edge cases, and non-goals.

Describe *what*, *why*, *where*, and the invariants that must hold; avoid pasting full method implementations (the agent reads the codebase).

## 1. Discover Project Context

Before writing, inspect the target repository (read-only):
1. **Domain glossary & ADRs:** read `CONTEXT.md` / `CONTEXT-MAP.md` (or `docs/Context/CONTEXT.md`) and relevant ADRs (`docs/adr/` or `docs/Adr/`).
2. **Repository rules & docs:** read project agent instructions (`.github/copilot-instructions.md`, `CLAUDE.md`, `AGENTS.md`), documentation/vault notes for the affected area, and any existing `ticket-*.md` examples to match tone and depth.
3. **Codebase analogues:** inspect the affected layers (domain, application, API/web, infrastructure, tests) to verify real naming, error-code conventions, database migration patterns, localization files, and test structure.

Drop any template subsection that does not exist in the target repository rather than inventing conventions.

## 2. Draft the Ticket (`ticket-<kebab-slug>.md`)

```markdown
# [FEAT] <concise title>

## Description
<1–3 sentences explaining what this ticket delivers and why it matters.>
<Key business context, domain rules, and ADR constraints summarized inline.>

## References
- **Context / Glossary**: `<path>` — <canonical terms and rules applied>
- **ADRs**: `<path>` — <constraints mandated here, or None>
- **Documentation**: `<path>` — <existing docs covering this area, or None>
- **Codebase (pattern to follow)**: `<path>` — <why this is the closest analogue>
- **Codebase (files/areas to change)**: `<path>` — <expected scope of changes>

## Requirements
### Functional
- <Happy path behaviors, inputs, and expected outputs>
- <Validation rules and exact error behavior/codes>
- <Authorization / permissions per operation, if applicable>
- <Edge cases: empty states, duplicates, concurrency, soft-delete vs. hard-delete>
### Non-Functional
- <Pagination, N+1 query prevention, timeouts/resilience, logging, localization, if applicable>

## Tech Details
- <Actionable architectural constraints, layer boundaries, DI conventions, test expectations>
- <Database migrations, seed data, or schema rules, if applicable>
- <API routes, request/response contracts, status codes, and localization keys, if applicable>

## Out of Scope
- <Explicitly excluded work so the agent does not widen scope>

## Observations
<Optional: deferred decisions, open questions with fallback defaults, or upstream dependencies>

## Acceptance Criteria
- [ ] <Verifiable criterion 1>
- [ ] <Verifiable criterion 2>
- [ ] Automated tests added/updated and passing for all changed behavior.
- [ ] **Documentation**: Update project documentation (README, docs, or vault, if maintained in the repository) to stay in sync with the implemented code, architecture, configuration, and business rules.
```

## 3. Validate Before Saving

- Every referenced file path actually exists in the repository (or is explicitly marked as a new file to create).
- Domain terms match `CONTEXT.md` and avoid `_Avoid_` synonyms.
- Scope is vertical and reviewable; if splitting into multiple sequential tickets, ensure ticket *i* depends only on *1..i-1*.
- Never read or print secret values from `.env` files.

## 4. Publishing to Azure DevOps (Only on Explicit Request)

Saving `ticket-<kebab-slug>.md` does **not** publish anything. If the user explicitly asks to create the work item in Azure DevOps:

1. Show the exact **organization**, **project**, **Area Path**, **work item type** (e.g. User Story), **title**, **tags**, and **body**, and wait for confirmation.
2. Create the work item via Azure DevOps MCP (`wit_work_item_write` `create`) or `az boards work-item create`.
3. Add **no pipeline status tag** (never `Ready`) unless explicitly requested — sending a ticket to coding is handled via `azbr-code-agent-flow`.
4. Return the clickable link `https://dev.azure.com/<org>/<project>/_workitems/edit/<id>`.
