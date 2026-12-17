---
name: primevue-component-build
description: "Build or update Vue 3 SFC components using PrimeVue 4, design tokens, Tailwind CSS v4 utilities, and @lucide/vue icons (light and dark themes). Use when implementing a new component, dialog, table, or page (often after figma-discovery / figma-refactor), or restyling an existing component to match the design system. Runs inside the frontend-development workflow."
argument-hint: "The component/page to create or update, plus any figma-discovery report or figma-refactor plan"
---

# PrimeVue + Tailwind Component Build

Implements or updates Vue 3 + TypeScript SFCs using PrimeVue 4, Tailwind CSS v4 tokens, and `@lucide/vue` icons. This is the build **procedure**; it runs inside the `frontend-development` workflow, which owns the baseline, the feature loop, verification and the report. Used standalone, apply that workflow's *Feature loop* and *Verification* sections anyway.

## Prerequisites & Dependencies

- **Required:** Node.js (to run the project's type-check, convention check, and Vite build) and a **PrimeVue MCP server** (`@primevue/mcp`) available in the session to verify component props, slots, events, and `pt` (PassThrough) section names. Identify the server **by its tools, never by server name**.
- **MCP selection:** use the PrimeVue server that answers in this session, from the repository or the global config. One that fails to start or needs sign-in counts as unavailable when another answers; in unattended runs (AzBrCodeAgent Worker: global servers only) never request or wait for a login.
- If no PrimeVue MCP is available in the session, explicitly report PrimeVue API verification as **blocked** — never guess `pt` section names or claim they were verified.
- **Optional companion skills:** `figma-discovery`, `figma-refactor`, `echarts-chart-build`, `mobile-responsive`, `legacy-ui-migration`.

## Project Conventions

1. Read [references/frontend-conventions.md](references/frontend-conventions.md) for the core Vue 3 + PrimeVue 4 + Tailwind v4 stack, styling, light/dark theming, data-access, and localization rules.
2. Check whether the target repository defines project-specific rules (e.g. `frontend-project.instructions.md`, `frontend.instructions.md`, `.claude/rules/frontend*.md`, or `AGENTS.md`) and inspect the app's `package.json` to discover the exact app directory (`{app}`), scripts (`verify`, `type-check`, `build`, `lint`), locales, and shared UI building blocks. Project-specific rules always win over defaults.

## Procedure

1. **Find the closest analogue.** Open the nearest existing component (sibling page, dialog, table, or form) and its shared helpers (composables, class strings, `pt` helpers, formatters, services). Reuse its **contract** (when it persists, what Cancel means, who calls the API), not only its markup. Reuse or extend them — never copy-paste repeated class blobs, `pt` objects, or fetch/loading/error blocks.
2. **Feature loop before markup.** One endpoint per displayed piece of state (the table in `frontend-development`); open the backend response DTO before keying on a field. A row with no endpoint stops the build and goes to `lacunas`.
3. **Place files accurately** according to the repository's folder layout (e.g. routed views in `src/views/`, reusable UI in `src/shared/ui/components/` or `src/components/`, API services in `src/shared/services/`, models in `src/shared/models/`). A new page includes its route, navigation entry (if applicable), and i18n keys in **every** configured locale.
4. **Verify component APIs via PrimeVue MCP.** Query the session's PrimeVue MCP for props, slots, events, and `pt` section names before writing PrimeVue markup. Import PrimeVue components individually (`import Button from 'primevue/button'`).
5. **Implement cleanly:**
   - Use `<script setup lang="ts">` with typed `defineProps`, `defineEmits`, `defineModel`.
   - Use design tokens for colors (`surface-*`, `text-color`, `text-muted-color`, `bg-primary`, `text-primary-contrast`) with explicit `dark:` pairs wherever tokens do not auto-invert; use `pt` for PrimeVue internals; use Tailwind v4 utilities (with postfix `!` only when needed to resolve specificity).
   - Use `@lucide/vue` icons via `#icon` / `#itemicon` / `InputIcon` slots (never legacy icon font strings).
   - Use server-side pagination for domain tables; keep DTOs in sync with backend contracts (never invent fields or ship fixture data in production).
   - With a Figma report: one flex row/column per auto-layout container of its layout table (Fixed / Fill / Hug sizing, gap and padding from the frame), and every visible text of the frame in the DOM. Overridden state tokens are complete; a screen never restyles a shared component's metrics; on an existing screen keep the refactor invariants (see *Refactor Invariants* and *Figma Layout → CSS* in the conventions reference).
   - Delegate charts to `echarts-chart-build`, below-desktop layouts to `mobile-responsive`, and legacy library replacements (`replace` rows) to `legacy-ui-migration`.
   - When writing large files, keep individual edits concise or split complex UI into subcomponents/composables.
6. **Validate in the frontend app directory** (the full list is *Verification* in `frontend-development`):
   - Run the project's verification script (`npm run verify` if present, otherwise type-check + lint check without `--fix` + `npm run build`). Fix every error reported.
   - If the project has a visual regression suite, run the cases recorded before the change (whole suite when a shared component, the preset or a global style changed).
   - If legacy files were migrated and `legacy-baseline.json` exists, run strict convention checks on screen-only files and `npm run legacy:baseline`.
   - If shared backend/API contracts changed, run the backend build too (if applicable).
7. **Check both themes (light and dark)** in the running app when available; otherwise explicitly list visual verification as not verified (QA belongs to the `frontend-qa` stage).
8. **Report** the components changed, the Figma node, new token mappings or shared helpers, and the deviations from Figma that need the requester's approval. End with the **delivery summary** defined in `frontend-development` (*Output*): built from `git diff --stat`, each claim citing `file:line`; its keys (`arquivos`, `componentes`, `estados`, `larguras`, `figma`, `figma-cache`, `lacunas`, `legado`) are literal because the `frontend-qa` stage and the QA harness consume them.

## Rules

- Do **not** modify `vite.config.ts`, `package.json` dependencies, `tsconfig*.json`, app bootstrap (`main.ts`), or MCP configs during a component task: that is `frontend-tooling` scope. Preset tokens are read-only; a preset or global `pt` change is its own declared change with the whole regression suite run.
- Never invent prop/emit names, API endpoints, backend error codes, or file paths — read the source.
- Never edit the visual QA harness folder or `qa-results/` — they belong to the `frontend-qa` stage. A change that breaks a QA scenario selector goes to `lacunas`.
- Never skip Step 6 validation.

## Done when

- The verification script passes, every displayed state has an endpoint or a `lacunas` row, and both themes are checked (or listed as not verified).
- The report lists the changed components, the Figma node, new token mappings and the deviations awaiting approval, and ends with the delivery summary.
