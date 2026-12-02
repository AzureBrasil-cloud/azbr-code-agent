---
name: primevue-component-build
description: "Build or update Vue 3 SFC components using PrimeVue 4, design tokens, Tailwind CSS v4 utilities, and @lucide/vue icons (light and dark themes). Use when implementing a new component, dialog, table, or page (often after figma-discovery / figma-refactor), or restyling an existing component to match the design system."
argument-hint: "The component/page to create or update, plus any figma-discovery report or figma-refactor plan"
---

# PrimeVue + Tailwind Component Build

Implements or updates Vue 3 + TypeScript SFCs using PrimeVue 4, Tailwind CSS v4 tokens, and `@lucide/vue` icons.

## Prerequisites & Dependencies

- **Required:** Node.js (to run the project's type-check, convention check, and Vite build) and a **PrimeVue MCP server** (`@primevue/mcp`) available in the session to verify component props, slots, events, and `pt` (PassThrough) section names. Identify the server **by its tools, never by server name**.
- **MCP selection:** use the PrimeVue server that answers in this session, from the repository or the global config. One that fails to start or needs sign-in counts as unavailable when another answers; in unattended runs (AzBrCodeAgent Worker: global servers only) never request or wait for a login.
- If no PrimeVue MCP is available in the session, explicitly report PrimeVue API verification as **blocked** — never guess `pt` section names or claim they were verified.
- **Optional companion skills:** `figma-discovery`, `figma-refactor`, `echarts-chart-build`, `mobile-responsive`, `legacy-ui-migration`.

## Project Conventions

1. Read [references/frontend-conventions.md](references/frontend-conventions.md) for the core Vue 3 + PrimeVue 4 + Tailwind v4 stack, styling, light/dark theming, data-access, and localization rules.
2. Check whether the target repository defines project-specific rules (e.g. `frontend-project.instructions.md`, `frontend.instructions.md`, `.claude/rules/frontend*.md`, or `AGENTS.md`) and inspect the app's `package.json` to discover the exact app directory (`{app}`), scripts (`verify`, `type-check`, `build`, `lint`), locales, and shared UI building blocks. Project-specific rules always win over defaults.

## Procedure

1. **Find the closest analogue.** Open the nearest existing component (sibling page, dialog, table, or form) and its shared helpers (composables, class strings, `pt` helpers, formatters, services). Reuse or extend them — never copy-paste repeated class blobs, `pt` objects, or fetch/loading/error blocks.
2. **Place files accurately** according to the repository's folder layout (e.g. routed views in `src/views/`, reusable UI in `src/shared/ui/components/` or `src/components/`, API services in `src/shared/services/`, models in `src/shared/models/`). A new page includes its route, navigation entry (if applicable), and i18n keys in **every** configured locale.
3. **Verify component APIs via PrimeVue MCP.** Query the session's PrimeVue MCP for props, slots, events, and `pt` section names before writing PrimeVue markup. Import PrimeVue components individually (`import Button from 'primevue/button'`).
4. **Implement cleanly:**
   - Use `<script setup lang="ts">` with typed `defineProps`, `defineEmits`, `defineModel`.
   - Use design tokens for colors (`surface-*`, `text-color`, `text-muted-color`, `bg-primary`, `text-primary-contrast`) with explicit `dark:` pairs wherever tokens do not auto-invert; use `pt` for PrimeVue internals; use Tailwind v4 utilities (with postfix `!` only when needed to resolve specificity).
   - Use `@lucide/vue` icons via `#icon` / `#itemicon` / `InputIcon` slots (never legacy icon font strings).
   - Use server-side pagination for domain tables; keep DTOs in sync with backend contracts (never invent fields or ship fixture data in production).
   - Delegate charts to `echarts-chart-build`, below-desktop layouts to `mobile-responsive`, and legacy library replacements (`replace` rows) to `legacy-ui-migration`.
   - When writing large files, keep individual edits concise or split complex UI into subcomponents/composables.
5. **Validate in the frontend app directory:**
   - Run the project's verification script (`npm run verify` if present, otherwise type-check + lint check without `--fix` + `npm run build`). Fix every error reported.
   - If legacy files were migrated and `legacy-baseline.json` exists, run strict convention checks on screen-only files and `npm run legacy:baseline`.
   - If shared backend/API contracts changed, run the backend build too (if applicable).
6. **Check both themes (light and dark)** in the running app when available; otherwise explicitly list visual verification as not verified (or hand off to `frontend-visual-check`).
7. **Report delivery summary:** files created/modified (`arquivos`), components touched (`componentes`), states covered (`estados`), responsive widths (`larguras`), Figma node & `.figma-cache` path (`figma`, `figma-cache`), integration gaps/deviations needing user approval (`lacunas`), legacy progress (`legado`, if any), and verification command results.

## Rules

- Do **not** modify `vite.config.ts`, `package.json` dependencies, `tsconfig*.json`, `primevue-preset.ts` tokens, app bootstrap (`main.ts`), or MCP configs during a component task unless explicitly requested.
- Never invent prop/emit names, API endpoints, backend error codes, or file paths — read the source.
- Never skip Step 5 validation.
