---
name: create-frontend-devops-ticket
description: "Create a self-contained frontend-only ticket draft (ticket-frontend-<slug>.md) that an autonomous code agent (AzBrCodeAgent Worker) or a frontend engineer can execute with zero chat context: requirements, a feature-loop table of real API boundaries, PrimeVue-verified components, optional Figma input, and a bounded frontend-development → frontend-qa → correction cycle closed by a code review. Saved in the tickets folder and versioned with the change. Optionally publishes it as an Azure DevOps work item on explicit confirmation. Use when planning a UI feature, UI fix, or Figma screen implementation/refactor. For backend or full-stack work, use create-devops-ticket."
argument-hint: "What the UI change is, optional Figma URL, and target Azure DevOps project (only if publishing)"
---

# Create Frontend Ticket

Writes a self-contained `ticket-frontend-<kebab-slug>.md` (location and versioning in *Ticket File*) so an autonomous code agent (**AzBrCodeAgent Worker**) or a developer can deliver the UI change with **zero conversation history**. The ticket drives two separate stages — `frontend-development` (implementation) and `frontend-qa` (visual QA) — through a bounded correction cycle, closed by a code review. Creating the draft never modifies application code, runs builds, commits, or publishes a work item unless explicitly confirmed.

*(For backend, infrastructure, or full-stack work, use `create-devops-ticket` instead.)*

## Prerequisites & Dependencies

- **For drafting `.md` locally** — all optional:
  - **Figma MCP** — only when a Figma URL is supplied (identify by tools, never by server name).
  - **PrimeVue MCP** (`@primevue/mcp`) — verifies component APIs during discovery.
  - **Visual QA harness** (`{app}/visual/` by default, or the folder the project facts name) and **legacy baseline** (`legacy-baseline.json`) in the target project — when absent, say so under **Observations** and adapt or omit those stages.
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

## Ticket File — Location & Versioning

- **Folder:** the tickets folder named in the project facts (`frontend-project.instructions.md`); otherwise `docs/tickets/` if it exists; otherwise the repository root. Never create a new docs tree just for one ticket without asking.
- **Name:** `ticket-frontend-<kebab-slug>.md`, the slug naming the screen or outcome. When an Azure DevOps work item exists, end the slug with its id (`ticket-frontend-licenses-page-1234.md`).
- **One file per change.** Correction rounds and later decisions update the same file (Observations, Acceptance Criteria); they never create a new ticket.
- **Versioned with the change.** The ticket is committed together with the change that implements it (or on its own when the user wants the plan reviewed first), so it stays in git as the record of what was asked, decided and left open. QA judgement lives in `qa-results/<run>/`; the ticket links to the run. Commit only on the user's request (or as part of the Worker's normal delivery).

## 1. Discover (read-only)

1. **Work item & premise check:** if the request names an Azure DevOps work item, read it (title, acceptance criteria, comments). Its acceptance criteria are copied **verbatim**; its technical claims ("the endpoint already returns X") are hypotheses — confirm each in the code, and record any that turned out false under **Observations**.
2. **Project rules & structure:** read the frontend rules if present (`frontend.instructions.md`, `frontend-project.instructions.md`, `.claude/rules/frontend*.md`, `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`), the app's `package.json`, existing views/components, composables, API services, DTO models, and locale files. If the project keeps a docs folder or vault, search it for the touched screens first.
3. **Pattern analogues:** find the closest existing feature module **and** the closest component for every non-trivial piece of UI, and note why each is the right model — reuse its contract (when it persists, what Cancel means), not only its markup.
4. **Figma (only with a URL):** run `figma-discovery` (fills `.figma-cache/`); for existing UI also run `figma-refactor`. Without a URL, rely on the text requirements and skip Figma tools entirely. Record under **Observations** which Figma server read the design (`oauth` / `api-key`): the API-key server has no Figma variables and its colors are mapped by value. No server answering is a blocked prerequisite, never a ticket written from memory of the design.
5. **PrimeVue verification:** verify the chosen components, props, slots, and `pt` sections with the session's PrimeVue MCP. Reuse existing project building blocks first, then PrimeVue primitives. If the MCP is unavailable, record verification as **blocked** under **Observations** — never claim it was verified.
6. **Legacy UI check:** if `legacy-baseline.json` exists, run `npm run legacy:report -- <screen files>` and record in-scope legacy usages (`legacy-ui-migration` Steps 1–2), including legacy icons to swap for Lucide. Scope migration strictly to this screen.
7. **Feature loop (real API boundaries):** write the golden-path table — one row per step with what the user sees, the data needed and the real endpoint + response DTO (open the backend DTO, not just the TS model). Any row with no endpoint or field becomes an explicit dependency for a **separate backend ticket** — never sneak backend changes into this one, never mock it in production code.

If something cannot be determined (no design, ambiguous behavior), put it under **Observations** with a safe default rather than inventing detail.

## 2. Draft the Ticket (`ticket-frontend-<kebab-slug>.md`)

Drop any section or line that does not apply to the target repository instead of inventing conventions.

```markdown
# [FEAT|FIX] <concise, user-facing title> (frontend)

## Description
<1–3 sentences: the user-facing outcome and why it matters. State explicitly: frontend-only scope; implementation stage `frontend-development`, validation stage `frontend-qa`.>

## References
- **Project rules**: `<path>` — <conventions that apply>
- **Documentation / vault**: `<path>` — <existing notes on the touched screens, or None>
- **Work item**: `<link>` — <only when one exists>
- **Codebase (module to mirror)**: `<path>` — <why it is the closest feature module>
- **Codebase (component to mirror)**: `<path>` — <per non-trivial piece of UI: the existing component whose contract is reused>
- **Codebase (files to change/create)**: `<path>` — <expected scope>
- **Figma**: `<URL + node>` and cache `.figma-cache/<folder>` — <only when supplied>

## Requirements
- **Visible elements:** <every element, in order, per screen/section>
- **Copy & locales:** <exact strings or locale keys, and every locale file to update>
- **Interactions:** <clicks, forms, validation messages, navigation, keyboard>
- **Data (feature loop):** golden-path table — Step | User sees / does | Data needed | Endpoint + response DTO (✅ exists / ❌ dependency); paging/sorting/filtering; permission-dependent UI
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
Stage `frontend-development`:
1. Context: read the references above; baseline the verification command (and the regression suite, if any) before editing.
2. <Optional> `figma-discovery` / `figma-refactor` — only with a Figma URL.
3. `primevue-component-build` (plus `echarts-chart-build`, `mobile-responsive`, `legacy-ui-migration` when relevant).
4. Verification per `frontend-development`: `npm run verify` (or type-check + changed-file lint without `--fix` + build), regression cases, golden-path walk in the running app (or "NOT VERIFIED: <reason>").
5. Structured delivery summary: `arquivos`, `componentes`, `estados`, `larguras`, `figma`, `figma-cache`, `lacunas` (+ `legado` when applicable).

## Development & QA Cycle
<Paste the cycle from section 3 of this skill verbatim.>

## Verify
- `npm run verify`; never prescribe repo-wide autofixing lint.
- Relevant unit/component tests added or updated.
- Backend build only if a DTO contract changed.
- Visual QA evidence in `qa-results/<run>/` (when the harness exists).
- Final code review of the diff and the ticket.

## Out of Scope
- Backend, API contracts, domain/persistence, authorization policies, error codes.
- Build/MCP tooling and unrelated screens or refactors.

## Observations
<Prerequisites, design/product decisions pending (with fallback defaults), backend dependencies, unavailable MCPs/checks, defects left if the cycle stopped early.>

## Acceptance Criteria
- [ ] <Verifiable criterion per requirement above>
- [ ] PrimeVue APIs verified via MCP (or recorded as blocked in Observations).
- [ ] Figma parity confirmed: every cited frame has a QA scenario, its layout table is followed and its visible texts are rendered *(only with a Figma URL)*.
- [ ] Visual QA `findings.md` reports no remaining `defeito` *(only if the harness exists)*.
- [ ] Legacy UI: convention check passes on migrated screen-only files, `legacy-baseline.json` lowered via `npm run legacy:baseline`, `legado.restante` documented *(only when applicable)*.
- [ ] Every row of the feature-loop table is served by a real endpoint, or listed as a backend dependency in Observations.
- [ ] Final code review completed with no open finding.
- [ ] Documentation/vault updated for changed components, approved Figma → token mappings, and shared helpers *(only if the repository maintains docs)*.
```

## 3. Bounded Implement → QA → Correction Cycle

Include this orchestration contract in the ticket, adapting only stages whose tooling is missing:

0. Search project docs once up front and pass the relevant paths downstream. With a Figma URL, populate `.figma-cache/` once and pass that cache path to every later stage.
1. **Implement** (`frontend-development`, which loads `primevue-component-build` and the other build skills): deliver code, a passing verification, and the structured delivery summary.
2. **Visual QA** (`frontend-qa`, running `frontend-visual-check`, if the harness is installed) with the requirements and the delivery summary — without a summary QA does not start: exhaustive first pass over every requested state, width, and light/dark theme, with every cited Figma frame (dialog steps included) mapped to a scenario → `qa-results/<run>/findings.md`, `verdict.json` and `index.html`. QA can also be requested alone for an existing change with requirements and a changed-file list.
3. **Correct:** feed back **only** non-minimal `defeito` items (never `minimas[]`) to `frontend-development` in correction mode, then `frontend-qa` in **recheck mode** (`npm run visual:recheck -- <run>`, or the project's QA prefix) on the **same** bundle.
4. **Hard cap: at most 3 correction rounds** (4 QA attempts in total). Stop early when zero defects remain (minimal-only findings included), when blocked, or when a round fails to reduce defects. Record remaining issues under **Observations** — never claim `PASS`.
5. `lacunas` items (deviations from Figma, new token mappings, unconfirmed icon pairs) go to the requester for approval; approved mappings are recorded in the project's token table in the same change. Update project docs once after the final round (if the project maintains docs).
6. **Final code review** of the diff and the ticket: the repository's code-review skill or agent if it has one; otherwise a review on the main thread against `frontend-development`'s `references/frontend-review-checks.md`. Fixes go back to `frontend-development`; review again until no finding remains.
7. On authorized delivery only: finalize the report once (`npm run visual:finalize -- <run>`), commit code + the ticket file (Observations updated) + staged report, and link `index.html` and `findings.md` in the PR. Screenshots outside the finalized bundle stay local.

Preserve stage boundaries whether running with specialist subagents (`frontend-agent` ↔ `frontend-development`, `qa-agent` ↔ `frontend-qa`) or sequentially in a single-agent session: the implementation stage never runs QA, the QA stage never fixes code, the review never edits. Neither stage skill invokes the other: the orchestrator (this ticket's executor) loads each stage in turn and passes the artifacts between them. The ticket, delivery summary and `findings.md` carry the state between stages, so a round can start in a fresh session. Never hardcode a model name in the ticket.

## 4. Validate Before Saving

- Every referenced path exists in the repository, or is explicitly marked as a new file to create.
- Every requirement and acceptance criterion is objectively verifiable.
- Scope is frontend-only; the feature-loop table is present and every backend gap is listed as a dependency.
- Work-item acceptance criteria (if any) are copied verbatim.
- Figma and PrimeVue handling is truthful (used, or recorded as unavailable).
- The bounded cycle is present with the 3-round cap, frame coverage and the final code review.
- The file is saved in the tickets folder (*Ticket File*), with the work item id in the slug when one exists.
- No secrets, tokens, or `.env` values appear in the file.

Report the saved path to the user. If the change is too large to review as one unit, split it into sequential tickets where ticket *i* depends only on tickets *1..i-1*.

## 5. Publishing to Azure DevOps (Only on Explicit Request)

Saving `ticket-frontend-<kebab-slug>.md` does **not** create a work item. If the user explicitly asks to publish it:

1. Show the exact **organization**, **project**, **Area Path**, **work item type** (e.g. User Story), **title**, **tags**, and **body**, and wait for confirmation.
2. Create the work item via Azure DevOps MCP (`wit_work_item_write` `create`) or `az boards work-item create`.
3. Add **no pipeline trigger tag** (never `Ready`) unless explicitly requested — sending a ticket to coding is handled via `azbr-code-agent-flow`.
4. Return the clickable link `https://dev.azure.com/<org>/<project>/_workitems/edit/<id>`.
