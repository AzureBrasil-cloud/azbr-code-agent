---
name: create-frontend-devops-ticket
description: "Create a self-contained frontend-only Azure DevOps ticket draft (ticket-frontend-<slug>.md) orchestrating implementation, visual QA, optional Figma input, and a bounded correction cycle, ready to publish as a work item for AzBrCodeAgent or a frontend team. Never guesses Azure DevOps org/project or publishes without explicit confirmation."
argument-hint: "What the frontend change is, optional Figma URL, and target Azure DevOps project (if publishing)"
---

# Create Frontend Azure DevOps Ticket

Writes a self-contained `ticket-frontend-<kebab-slug>.md` in the repository root designed for **Azure DevOps** work items (compatible with both manual team workflows and **AzBrCodeAgent Worker**). Creating the draft does not execute code or publish anything to Azure DevOps unless explicitly confirmed.

## Prerequisites & Dependencies

- **Optional for drafting:**
  - **Figma MCP** (when a Figma URL is supplied — identify by tools, never by server name).
  - **PrimeVue MCP** (`@primevue/mcp`) for verifying component APIs.
- **Optional for publishing to Azure DevOps:**
  - **Azure DevOps MCP** (`@azure-devops/mcp`) **or** Azure CLI (`az` + `azure-devops` extension), configured for the customer's organization.
  - Never hardcode or guess the Azure DevOps organization, project, or team Area Path — read them from project instructions, `azbr-projects.json`, or ask the user.
- **MCP selection:** for each MCP type (Figma, PrimeVue, Azure DevOps), use the server that answers in this session, from the repository or the global config; one that needs sign-in counts as unavailable when another answers.

## 1. Discover

1. Inspect the repository's frontend rules (if present), `package.json`, existing views/components, API services, models, and locale files. If the project keeps a docs folder or vault, search it for the touched screens first.
2. **With a Figma URL:** run `figma-discovery` (fills `.figma-cache/`); for existing UI, also run `figma-refactor`. Without a URL, rely on text requirements and skip Figma tools.
3. **PrimeVue MCP:** verify selected PrimeVue components, props, slots, and `pt` sections. Prefer existing project building blocks first, then PrimeVue primitives. Theme preset tokens are read-only. If PrimeVue MCP is unavailable, record it as a prerequisite gap under **Observations** — never claim it was verified.
4. **Legacy UI (if applicable):** if `legacy-baseline.json` exists, run `npm run legacy:report -- <screen files>` and document in-scope usages.
5. **Data boundaries:** identify real API services and files to touch. Missing backend capabilities are explicit dependencies for a separate backend work item, never hidden API/schema edits.

## 2. Ticket Draft Contents (`ticket-frontend-<kebab-slug>.md`)

Write enough self-contained detail to execute with zero chat context:

- **Title & Description:** user-facing outcome, explicit frontend-only scope.
- **References:** relevant docs/vault notes, exact codebase pattern files and files to touch, Figma URL/node and `.figma-cache/` path (when supplied).
- **Requirements:** visible UI elements, copy & locales, interactions, real data sources, loading/empty/error states, permissions, responsive widths, light & dark themes, accessibility. Every requirement must be verifiable.
- **Tech Details:** project conventions, mandatory PrimeVue MCP verification, read-only theme tokens, `@lucide/vue` icons, server-side pagination, no fixture data in production.
- **Implementation:** context → optional `figma-discovery` / `figma-refactor` → `primevue-component-build` (and `echarts-chart-build` / `mobile-responsive` / `legacy-ui-migration` if relevant) → `npm run verify` + changed-file lint without `--fix` → structured delivery summary (`arquivos`, `componentes`, `estados`, `larguras`, optional `figma`, `lacunas`).
- **Development & QA Cycle:** the bounded cycle below.
- **Verify:** `npm run verify` (or type-check + changed-file lint without `--fix` + build), relevant tests, and visual QA evidence (when harness is present). Never prescribe repo-wide autofixing lint.
- **Out of Scope:** backend, API contracts, domain/infrastructure, migrations, authorization policies, error codes, unrelated UI changes.
- **Observations:** prerequisites, backend/design decisions, unavailable MCPs/checks, unresolved defects.
- **Acceptance Criteria:** checkboxes for requested behavior, PrimeVue verification, optional Figma parity, QA findings/report, optional legacy UI criterion, and optional docs/vault update.

## 3. Bounded Implement → QA → Correction Cycle

1. **Implement** from requirements and optional Figma URL/cache; produce the structured delivery summary.
2. **QA** (`frontend-visual-check`, if harness is installed) against requirements + delivery summary; capture light/dark and requested widths into `qa-results/<run>/findings.md` and `index.html`.
3. **Correct:** pass only non-minimal `defeito` items back to implementation (never `minimas[]`), then re-verify on the same `QA_RUN_DIR` bundle (`npm run visual:recheck -- <run>`).
4. **At most 3 correction rounds.** Stop earlier when zero defects remain, when blocked, or when defects stop decreasing. Record remaining issues in PR/ticket Observations without claiming `PASS`.
5. On authorized delivery, finalize the report (`npm run visual:finalize -- <run>`) once after the last verdict, commit code + staged report, and link `index.html` and `findings.md` in the PR.

Preserve stage boundaries whether executing with specialist subagents (`frontend-agent`, `qa-agent`) or sequentially in a single-agent session.

## 4. Publishing to Azure DevOps (Only on Explicit Request)

Saving `ticket-frontend-<kebab-slug>.md` does **not** create an Azure DevOps work item. If the user explicitly asks to publish it:

1. Show the exact **organization**, **project**, **Area Path**, **work item type** (e.g. User Story), **title**, **tags**, and **body**, and ask for confirmation.
2. Create the work item using Azure DevOps MCP (`wit_work_item_write` `create`) or `az boards work-item create`.
3. Add **no pipeline trigger tag** (never `Ready`) unless the user explicitly asks — triggering the AzBrCodeAgent pipeline is handled via `azbr-code-agent-flow`.
4. Return the clickable link `https://dev.azure.com/<org>/<project>/_workitems/edit/<id>`.
