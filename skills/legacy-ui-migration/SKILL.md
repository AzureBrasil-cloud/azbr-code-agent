---
name: legacy-ui-migration
description: "Gradual, screen-by-screen removal of legacy UI libraries (Bootstrap, Webpixels, PrimeIcons, ApexCharts) when refactoring a screen to a Figma design. Inventories legacy usages in scope, maps them to PrimeVue 4 + Tailwind v4 tokens + @lucide/vue, preserves unmigrated screens, lowers legacy baselines, and guides retiring a library once usages reach zero."
argument-hint: "The screen being refactored (files or route) and its figma-refactor plan"
---

# Legacy UI Migration

Removes legacy UI libraries **one screen at a time**, scoped strictly to screens refactored against a design/Figma reference. Never perform an unrequested repo-wide sweep — unmigrated screens keep their legacy markup intact until their own task.

## Prerequisites & Dependencies

- **Bundled reference:** Read [references/mapping.md](references/mapping.md) for Bootstrap, Webpixels, and PrimeIcons → PrimeVue 4 / Tailwind v4 / `@lucide/vue` mappings.
- **Optional project tooling:** Node.js + convention checker (`legacy-baseline.json`, `npm run legacy:report`, `npm run legacy:baseline`, `npm run check:conventions`). If the target project does not use a baseline script, perform the same inventory and verification manually via search/grep and build checks.

## Position in the Frontend Flow

```text
figma-discovery → figma-refactor (+ Steps 1–2 inventory) → primevue-component-build (+ Steps 3–4 replace)
               → verify + strict check + lower baseline (Step 5) → delivery summary
```

This skill never fetches Figma directly and never alters build tooling inside a screen task.

## 1. Inventory the Screen Scope

The **screen scope** is the set of files touched for the current screen: the page view, its dialogs, and child components used exclusively by it.

If the project provides a legacy report script, run it on those files (`npm run legacy:report -- <screen files>`); otherwise search those files for legacy classes/icons/imports. Classify every file:

| File category | Action |
|---|---|
| Used **only** by this screen | Migrate completely (target: zero legacy hits). |
| **Shared** component covered by this Figma frame | Migrate only if safe for every consumer (inspect all consumers first). Otherwise create the new migrated component beside it for this screen and keep the legacy one for unmigrated screens. |
| **Shared** component **outside** the Figma frame | Do not touch. Record it under `legado.restante` with rationale. |
| **Global entry point** (`main.ts`, global CSS, host HTML `<link>`/`<script>`) | Never modify inside a screen task — retiring libraries belongs to Step 6. |

## 2. Add Legacy Deltas to the Plan

Record each legacy usage with action `replace`. **Figma decides the final UI, not the mapping table** — the mapping table only identifies which PrimeVue/Tailwind/Lucide primitive produces what the design shows.

Always inventory **hidden legacy behaviors** that disappear when legacy classes/scripts are removed:
- **Legacy JS attributes/calls** (e.g. `data-bs-toggle`, `data-bs-target`, `data-bs-dismiss`, `new bootstrap.Modal(...)`, collapse, dropdown, tooltip) → Vue reactive state + PrimeVue (`Dialog`, `Popover`, `Menu`, `Tooltip`, `Accordion`).
- **Legacy validation classes** (`is-invalid`, `invalid-feedback`, `was-validated`) → PrimeVue `invalid` prop + `Message` / project form error pattern.
- **Legacy grid/visibility classes** (`col-md-6`, `d-lg-none`) → Tailwind breakpoints + `mobile-responsive` rules.
- **Meaningful icons** (status, sort, toggles) → equivalent `@lucide/vue` icon preserving accessible `aria-label`.

Note: `data-bs-theme="dark"` is commonly kept as the app's dark-mode attribute selector — confirm in the project's theme setup before touching it.

## 3. Replace Inside Scope

- Replace legacy classes with PrimeVue components, `pt`, Tailwind utilities, and design tokens. Never recreate Bootstrap classes via `@apply` or keep legacy classes "just in case".
- Replace icon font classes (e.g. `pi pi-*`) with `@lucide/vue` components via `#icon` / `#itemicon` / `InputIcon` slots (never string `icon` props). PrimeVue 4 renders its own internal SVG icons and does not require PrimeIcons.
- Replace light-only legacy color utilities (`text-muted`, `bg-surface-secondary`, `text-heading`) with design tokens verified in both light and dark themes.
- Delete screen-only legacy CSS once unused.

## 4. Coexist Safely With Remaining Global Legacy CSS

While legacy stylesheets remain loaded for unmigrated screens:
- **Base resets** (`body`, headings, `label`, `button`, `table`) may affect PrimeVue/Tailwind spacing — verify against the rendered result and Figma, not assumptions.
- **Class name collisions** (`collapse`, `container`, `invisible`, `visible`, `table`, `row`) — use PrimeVue/Tailwind equivalents and verify computed styles.
- **Cascade layer conflicts:** unlayered legacy CSS overrides Tailwind v4 `@layer` utilities. The proper fix is wrapping the global legacy import in a low `@layer legacy` (a tooling task), not scattering `!important` across components.

## 5. Validate & Lower the Baseline

In the frontend app directory:

```bash
npm run verify                                              # whole app (or type-check + build)
npm run check:conventions -- --strict <screen-only files>   # migrated screen files must hit 0 (if script exists)
npm run legacy:baseline                                     # ratchet baseline down (if script exists)
npm run legacy:report                                       # overall progress per library (if script exists)
```

Never raise a baseline count or add a file to the baseline to bypass a failure. Report in the delivery summary:
- `legado.removido`: usages removed per library in this screen
- `legado.restante`: remaining legacy usages in touched files with rationale
- `legado.progresso`: remaining totals per library and any library now **READY TO REMOVE**

## Done when

- Screen-only files in scope have zero legacy hits (strict convention check, when configured) and the legacy baseline went down, never up.
- The delivery summary lists `legado.removido`, `legado.restante` (each with a reason) and `legado.progresso`.

## 6. Retire a Legacy Library (Separate Tooling Task Only — `frontend-tooling`)

Only when a library reaches **0 usages** across the entire codebase:
1. Remove global imports, `<link>`/`<script>` tags, cascade-layer wrappers, and npm packages (`bootstrap`, `@popperjs/core`, `@webpixels/css`, `primeicons`, etc.).
2. Run `npm run verify` and visually re-check already-migrated screens (removing base resets can shift typography/spacing).
3. Remove the library from the visual QA harness setup (e.g. `{qa-harness}/app-setup.ts`) and the regression suite setup, if used.
4. Update or remove `legacy-baseline.json` once all legacy debt reaches zero.
5. Update project frontend instructions/docs to record the library as retired.
