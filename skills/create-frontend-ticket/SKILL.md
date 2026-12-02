---
name: create-frontend-ticket
description: "Create a self-contained frontend-only ticket (ticket-frontend-<slug>.md in the repository root) orchestrating implementation, Playwright visual QA, optional Figma discovery, and a bounded correction cycle (max 3 rounds). Creating the ticket does not execute or commit anything. Use when planning a UI feature, fix, or Figma screen refactor end-to-end."
argument-hint: "What the UI change is, plus an optional Figma URL"
---

# Create Frontend Ticket

Writes a self-contained `ticket-frontend-<kebab-slug>.md` in the repository root that any orchestrator (a developer, a local AI session, or an autonomous code agent) can execute with zero chat history. Creating the ticket never modifies app code, runs builds, or commits.

## Prerequisites & Dependencies

- **Optional:**
  - **Figma MCP** (when a Figma URL is provided — identify by tools, never by server name).
  - **PrimeVue MCP** (`@primevue/mcp`) to verify selected component APIs during discovery.
  - **MCP selection:** for each MCP type, use the server that answers in this session, from the repository or the global config; one that needs sign-in counts as unavailable when another answers.
  - **Visual QA harness** (`{app}/visual/`) and **legacy baseline** (`legacy-baseline.json`) if present in the target project — adapt or note missing stages explicitly under **Observations**.

## 1. Discover

1. Read the project's frontend rules if present (e.g. `frontend.instructions.md`, `frontend-project.instructions.md`, `.claude/rules/frontend*.md`, or `AGENTS.md`), inspect the frontend app's `package.json`, existing views/components, composables, DTO models, and locale files. If the project keeps a docs folder or vault, search it for the touched screens first.
2. **With a Figma URL:** run `figma-discovery` (populates `.figma-cache/`). For existing UI, also run `figma-refactor`. Without a Figma URL, rely on text requirements and skip Figma tools.
3. **Verify PrimeVue APIs** via the session's PrimeVue MCP (if unavailable, record verification as blocked under **Observations**). Reuse existing project building blocks first, then PrimeVue primitives.
4. **Legacy UI check:** if the app has `legacy-baseline.json`, run `npm run legacy:report -- <screen files>` and record in-scope legacy usages (`legacy-ui-migration` Steps 1–2). Scope migration strictly to this screen.
5. **Real API boundaries:** identify real endpoints, DTOs, and affected files. Any missing backend endpoint or field is an explicit dependency for a **separate backend ticket** — never sneak backend changes into a frontend ticket.

## 2. Ticket Structure (`ticket-frontend-<kebab-slug>.md`)

Include every section below with concrete repository paths:

- **Title & Description:** user-facing outcome, explicit frontend-only scope.
- **References:** docs/vault notes (if any), exact source files and closest pattern analogues, Figma URL/node and `.figma-cache/` folder (if applicable).
- **Requirements:** visible elements, UI copy & locales, interactions, real data sources, loading/empty/error states, responsive widths (`mobile-responsive` below desktop), light & dark themes, accessibility. Every criterion must be objectively verifiable.
- **Legacy UI** *(only when legacy usages exist in scope)*: per-library inventory, screen-only files migrated to zero, shared files left untouched with rationale, and legacy JS behaviors to preserve.
- **Tech Details:** project conventions, PrimeVue MCP verification, `@lucide/vue` icons only, design tokens (no raw hex), read-only theme preset, server-side paging, zero fixture data in production.
- **Implementation:** context → optional `figma-discovery` / `figma-refactor` → `primevue-component-build` (and `echarts-chart-build` / `mobile-responsive` / `legacy-ui-migration` as needed) → verification build (`npm run verify`) → structured delivery summary (`arquivos`, `componentes`, `estados`, `larguras`, `figma`, `figma-cache`, `lacunas`, optional `legado`).
- **Development & QA Cycle:** include the bounded cycle below.
- **Verify:** `npm run verify` (or type-check + changed-file lint without `--fix` + build), backend build if a DTO contract changed, and visual QA evidence (if harness exists).
- **Out of Scope:** backend, API contracts, domain/persistence, build/MCP tooling, unrelated screens.
- **Observations:** prerequisites, pending design/product decisions, unavailable checks/MCPs, unresolved defects if the cycle stops early.
- **Acceptance Criteria:** checkboxes for requested behavior, PrimeVue verification, Figma parity (if applicable), QA `findings.md` (if visual harness exists), legacy UI criterion (when applicable), and docs/vault update (when the project maintains one).

## 3. Bounded Implement → QA → Correction Cycle

Include this exact orchestration contract in the ticket:

0. Search project docs once up front and pass relevant paths downstream. With a Figma URL, populate `.figma-cache/` once and pass that cache path to all subsequent stages.
1. **Implement** (`primevue-component-build`): deliver code + verification build + structured delivery summary (`arquivos`, `componentes`, `estados`, `larguras`, `figma`, `figma-cache`, `lacunas`).
2. **Visual QA** (`frontend-visual-check`, if harness is installed): exhaustive first pass across all requested states, widths, and light/dark themes → produces `qa-results/<run>/findings.md` and `index.html`.
3. **Correct:** feed **only** non-minimal `defeito` items back to implementation (never `minimas[]`), then run QA in **recheck mode** (`npm run visual:recheck -- <run>`) on the **same** bundle.
4. **Hard cap: at most 3 correction rounds.** Stop early when zero defects remain, when blocked, or when a round fails to reduce defects. Record any remaining issues under **Observations** without claiming `PASS`.
5. Update project docs once after the final round (if the project maintains docs/vault).
6. Finalize visual evidence (`npm run visual:finalize -- <run>`) only as part of an authorized commit/delivery.

Never hardcode a model name inside the ticket. If the host supports specialist subagents (`frontend-agent`, `qa-agent`), pass artifacts between them without nesting; if running single-agent, execute each stage sequentially on the main thread preserving strict scope boundaries.

## 4. Conditional Closing Criteria

Include at the end of **Acceptance Criteria** when applicable:

- **Legacy UI** *(only if screen had legacy hits)*: strict convention check passes on migrated screen-only files, `legacy-baseline.json` lowered via `npm run legacy:baseline`, and `legado.restante` documented with rationale.
- **Docs / Vault** *(only if the repository maintains a docs vault)*: update documentation to reflect changed components, Figma mappings, and shared helpers.

Before returning the saved path, verify scope boundaries, real file paths, Figma/PrimeVue handling, and the bounded cycle.
