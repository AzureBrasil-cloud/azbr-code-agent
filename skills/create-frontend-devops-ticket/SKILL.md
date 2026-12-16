---
name: create-frontend-devops-ticket
description: "Create a self-contained frontend-only ticket draft (ticket-frontend-<slug>.md) that an autonomous code agent (AzBrCodeAgent Worker) or a frontend engineer can execute with zero chat context: requirements, real API boundaries, PrimeVue-verified components, optional Figma input, and a bounded implement → visual QA → correction cycle. Optionally publishes it as an Azure DevOps work item on explicit confirmation. Use when planning a UI feature, UI fix, or Figma screen implementation/refactor. For backend or full-stack work, use create-devops-ticket."
argument-hint: "What the UI change is, optional Figma URL, and target Azure DevOps project (only if publishing)"
---

# Create Frontend Ticket

Writes a self-contained `ticket-frontend-<kebab-slug>.md` in the repository root so an autonomous code agent (**AzBrCodeAgent Worker**) or a developer can deliver the UI change with **zero conversation history**. Creating the draft never modifies application code, runs builds, commits, or publishes a work item unless explicitly confirmed.

*(For backend, infrastructure, or full-stack work, use `create-devops-ticket` instead.)*

## Prerequisites & Dependencies

- **For drafting `.md` locally** — all optional:
  - **Figma MCP** — only when a Figma URL is supplied (identify by tools, never by server name).
  - **PrimeVue MCP** (`@primevue/mcp`) — verifies component APIs during discovery.
  - **Visual QA harness** (`{app}/visual/`) and **legacy baseline** (`legacy-baseline.json`) in the target project — when absent, say so under **Observations** and adapt or omit those stages.
- **For publishing to Azure DevOps** — only on explicit request:
  - **Azure DevOps MCP** (`@azure-devops/mcp`) **or** Azure CLI (`az` + `azure-devops` extension), authenticated to the customer's organization.
  - Never guess or hardcode the organization, project, or Area Path — read them from user input, project docs, or `azbr-projects.json`, or ask.
- **MCP selection:** for each MCP type, use the server that answers in this session, from the repository or the global config; one that needs sign-in counts as unavailable when another answers.

## Prime Directive — The Ticket Is the Source of Truth

Assume the implementer has **only the repository and this ticket**. Everything learned during drafting must be written into the file:

- Concrete requirements an engineer can verify: states, copy, locales, widths, themes, permissions.
- Exact repository paths: the closest existing screen/component to mirror, and the files to touch or create.
- Real API endpoints and DTOs the UI consumes. Missing backend capability is a dependency, never hidden scope.
- Decisions already made, open questions (each with a fallback default), and what is explicitly out of scope.

Describe *what*, *why*, *where*, and the invariants that must hold. Do not paste full component implementations — the agent reads the codebase. Never hardcode a model name in the ticket.

## 1. Discover (read-only)

1. **Project rules & structure:** read the frontend rules if present (`frontend.instructions.md`, `frontend-project.instructions.md`, `.claude/rules/frontend*.md`, `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`), the app's `package.json`, existing views/components, composables, API services, DTO models, and locale files. If the project keeps a docs folder or vault, search it for the touched screens first.
2. **Pattern analogue:** find the closest existing screen/component and note why it is the right model (layout, data loading, state handling, tests).
3. **Figma (only with a URL):** run `figma-discovery` (fills `.figma-cache/`); for existing UI also run `figma-refactor`. Without a URL, rely on the text requirements and skip Figma tools entirely.
4. **PrimeVue verification:** verify the chosen components, props, slots, and `pt` sections with the session's PrimeVue MCP. Reuse existing project building blocks first, then PrimeVue primitives. If the MCP is unavailable, record verification as **blocked** under **Observations** — never claim it was verified.
5. **Legacy UI check:** if `legacy-baseline.json` exists, run `npm run legacy:report -- <screen files>` and record in-scope legacy usages (`legacy-ui-migration` Steps 1–2). Scope migration strictly to this screen.
6. **Real API boundaries:** identify the real endpoints, DTOs, and affected files. Any missing endpoint or field becomes an explicit dependency for a **separate backend ticket** — never sneak backend changes into this one.

If something cannot be determined (no design, ambiguous behavior), put it under **Observations** with a safe default rather than inventing detail.

## 2. Draft the Ticket (`ticket-frontend-<kebab-slug>.md`)

Drop any section or line that does not apply to the target repository instead of inventing conventions.

```markdown
# [FEAT|FIX] <concise, user-facing title> (frontend)

## Description
<1–3 sentences: the user-facing outcome and why it matters. State explicitly: frontend-only scope.>

## References
- **Project rules**: `<path>` — <conventions that apply>
- **Documentation / vault**: `<path>` — <existing notes on the touched screens, or None>
- **Codebase (pattern to follow)**: `<path>` — <why it is the closest analogue>
- **Codebase (files to change/create)**: `<path>` — <expected scope>
- **Figma**: `<URL + node>` and cache `.figma-cache/<folder>` — <only when supplied>

## Requirements
- **Visible elements:** <every element, in order, per screen/section>
- **Copy & locales:** <exact strings or locale keys, and every locale file to update>
- **Interactions:** <clicks, forms, validation messages, navigation, keyboard>
- **Data:** <real endpoint + DTO per data block; paging/sorting/filtering; permission-dependent UI>
- **States:** loading, empty, error, and success for every data block
- **Responsive:** <widths to verify; layout below desktop uses `mobile-responsive`>
- **Themes:** light and dark
- **Accessibility:** <labels, focus order, contrast, keyboard operation>
Every requirement must be objectively verifiable.

## Legacy UI  <!-- only when legacy usages exist in scope -->
<Per-library inventory, screen-only files to migrate to zero, shared files to leave untouched (with rationale), legacy JS behaviors to preserve.>

## Tech Details
- <Project conventions: component structure, composables, API service layer, state management>
- <PrimeVue components chosen and the props/slots/`pt` sections verified via PrimeVue MCP (or "verification blocked: <why>")>
- <`@lucide/vue` icons only; design tokens only (no raw hex); theme preset is read-only>
- <Server-side paging for lists; zero fixture/mock data in production code>

## Implementation
1. Context: read the references above.
2. <Optional> `figma-discovery` / `figma-refactor` — only with a Figma URL.
3. `primevue-component-build` (plus `echarts-chart-build`, `mobile-responsive`, `legacy-ui-migration` when relevant).
4. Verification build: `npm run verify` (or type-check + changed-file lint without `--fix` + build).
5. Structured delivery summary: `arquivos`, `componentes`, `estados`, `larguras`, `figma`, `figma-cache`, `lacunas` (+ `legado` when applicable).

## Development & QA Cycle
<Paste the cycle from section 3 of this skill verbatim.>

## Verify
- `npm run verify`; never prescribe repo-wide autofixing lint.
- Relevant unit/component tests added or updated.
- Backend build only if a DTO contract changed.
- Visual QA evidence in `qa-results/<run>/` (when the harness exists).

## Out of Scope
- Backend, API contracts, domain/persistence, authorization policies, error codes.
- Build/MCP tooling and unrelated screens or refactors.

## Observations
<Prerequisites, design/product decisions pending (with fallback defaults), backend dependencies, unavailable MCPs/checks, defects left if the cycle stopped early.>

## Acceptance Criteria
- [ ] <Verifiable criterion per requirement above>
- [ ] PrimeVue APIs verified via MCP (or recorded as blocked in Observations).
- [ ] Figma parity confirmed *(only with a Figma URL)*.
- [ ] Visual QA `findings.md` reports no remaining `defeito` *(only if the harness exists)*.
- [ ] Legacy UI: convention check passes on migrated screen-only files, `legacy-baseline.json` lowered via `npm run legacy:baseline`, `legado.restante` documented *(only when applicable)*.
- [ ] Documentation/vault updated for changed components, Figma mappings, and shared helpers *(only if the repository maintains docs)*.
```

## 3. Bounded Implement → QA → Correction Cycle

Include this orchestration contract in the ticket, adapting only stages whose tooling is missing:

0. Search project docs once up front and pass the relevant paths downstream. With a Figma URL, populate `.figma-cache/` once and pass that cache path to every later stage.
1. **Implement** (`primevue-component-build`): deliver code, a passing verification build, and the structured delivery summary.
2. **Visual QA** (`frontend-visual-check`, if the harness is installed): exhaustive first pass over every requested state, width, and light/dark theme → `qa-results/<run>/findings.md` and `index.html`.
3. **Correct:** feed back **only** non-minimal `defeito` items (never `minimas[]`), then re-verify in **recheck mode** (`npm run visual:recheck -- <run>`) on the **same** bundle.
4. **Hard cap: at most 3 correction rounds.** Stop early when zero defects remain, when blocked, or when a round fails to reduce defects. Record remaining issues under **Observations** — never claim `PASS`.
5. Update project docs once after the final round (if the project maintains docs).
6. On authorized delivery only: finalize the report once (`npm run visual:finalize -- <run>`), commit code + staged report, and link `index.html` and `findings.md` in the PR.

Preserve stage boundaries whether running with specialist subagents (`frontend-agent`, `qa-agent`) or sequentially in a single-agent session.

## 4. Validate Before Saving

- Every referenced path exists in the repository, or is explicitly marked as a new file to create.
- Every requirement and acceptance criterion is objectively verifiable.
- Scope is frontend-only; every backend gap is listed as a dependency.
- Figma and PrimeVue handling is truthful (used, or recorded as unavailable).
- The bounded cycle is present with the 3-round cap.
- No secrets, tokens, or `.env` values appear in the file.

Report the saved path to the user. If the change is too large to review as one unit, split it into sequential tickets where ticket *i* depends only on tickets *1..i-1*.

## 5. Publishing to Azure DevOps (Only on Explicit Request)

Saving `ticket-frontend-<kebab-slug>.md` does **not** create a work item. If the user explicitly asks to publish it:

1. Show the exact **organization**, **project**, **Area Path**, **work item type** (e.g. User Story), **title**, **tags**, and **body**, and wait for confirmation.
2. Create the work item via Azure DevOps MCP (`wit_work_item_write` `create`) or `az boards work-item create`.
3. Add **no pipeline trigger tag** (never `Ready`) unless explicitly requested — sending a ticket to coding is handled via `azbr-code-agent-flow`.
4. Return the clickable link `https://dev.azure.com/<org>/<project>/_workitems/edit/<id>`.
