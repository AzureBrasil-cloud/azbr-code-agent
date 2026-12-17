# Vue 3 + PrimeVue 4 + Tailwind v4 Frontend Conventions

Core conventions bundled so this skill works standalone in any Vue 3 + PrimeVue 4 + Tailwind v4 project. If the target repository provides its own `frontend.instructions.md` / `frontend-project.instructions.md` (or `.claude/rules/frontend*.md`), those project rules take precedence.

## Target Stack

| Concern | Standard | Notes |
|---|---|---|
| Framework | Vue 3 SFC (`<script setup lang="ts">`) | `vue-router` 4, Pinia setup stores (`defineStore('id', () => { ... })`), `vue-i18n` for visible copy |
| UI Kit | PrimeVue 4 + `@primeuix/themes` | Verify props, slots, events, and `pt` sections via PrimeVue MCP; import components individually |
| Icons | `@lucide/vue` | `<Plus />` via `#icon` / `#itemicon` / `InputIcon` slots; never legacy icon font classes (`pi-*`) |
| CSS | Tailwind CSS v4 + `tailwindcss-primeui` | CSS-first (`@import "tailwindcss"; @import "tailwindcss-primeui";`), no `tailwind.config.js` |
| Charts | ECharts (tree-shaken `echarts/core`) | Token-driven colors, `ResizeObserver`, reactive theme updates |
| HTTP | Typed service modules (`services/*Service.ts`) | Components never call HTTP directly; reuse interceptors/toasts; never `alert()` |

## Styling & Theming (Light + Dark Mandatory)

1. **Tokens, not raw hex:** use `tailwindcss-primeui` utilities (`surface-*`, `text-color`, `text-muted-color`, `border-surface-*`, `bg-primary`, `text-primary-contrast`) and CSS variables (`--p-*`).
2. **Adaptive surfaces:** avoid fixed gray utilities (`text-gray-*`, `bg-slate-*`, `--p-gray-*`) when the app supports runtime surface modes; use `surface-*` and semantic tokens instead.
3. **Explicit dark pairs:** `surface-*` values do **not** invert automatically across themes (`surface-0` stays white). Always pair non-semantic surface/border/text classes (`bg-surface-0 dark:bg-surface-900`, `text-surface-700 dark:text-surface-0`, `border-surface-200 dark:border-surface-700`). Semantic tokens (`text-color`, `text-muted-color`, `bg-primary`, PrimeVue Card/DataTable/Dialog/Tag) flip automatically.
4. **Tailwind v4 specificity trap:** `dark:` uses `:where(...)` (zero specificity). Use postfix `!` (`dark:text-surface-0!`) or an explicit dark-selector rule only when needed to override PrimeVue defaults or `@supports` color-mix fallbacks.
5. **Preset tokens are read-only:** never edit `primevue-preset.ts` or change `darkModeSelector` during UI tasks. Report missing token mappings as `lacunas`.
6. **Minimal custom CSS:** avoid `<style>` blocks when Tailwind + `pt` suffice; if unavoidable, keep it scoped, small, and dark-mode aware.
7. **Accessibility:** semantic HTML, keyboard navigation, visible focus states, associated `<label :for>`, `:aria-label` on icon-only buttons, contrast ≥ 4.5:1 (body) and ≥ 3:1 (large text/icons) in both themes.
8. **State overrides are complete or absent.** When you override a component's state tokens (checked, hover, active, focus), set the whole set for that state: background, color, content background and border. Copy the set from the analogous screen; a partial set leaves white on white in one theme.
9. **A screen never restyles a shared component's metrics** (row height, cell padding, paginator, control size) from outside. If the design differs from the shared component, report it in `lacunas`.
10. **Dialogs:** PrimeVue `Dialog` with a viewport `maxWidth` matching sibling dialogs. When a task touches two or more dialogs of one feature, extract a local dialog shell in that feature's folder instead of copying markup. Replacing `#header` drops the default title: give the dialog an accessible name (`aria-label` through `pt.root`).

## Refactor Invariants (existing screens)

- Start from the analogous finished screen; copy its structure and classes and change only what the design changes.
- Keep the root container classes, paging state (`page`/`rows`), emits, routes and service calls.
- Before finishing, read `git diff` against the base and justify every removed class, handler or i18n key in the delivery summary.

## Figma Layout → CSS

- One flex row (or column) per auto-layout container of the frame; never put controls from different rows in a single wrapping container.
- Child sizing: Fixed = explicit width, Fill = `flex-1` (or `w-full`), Hug = auto. Gap and padding come from the frame.
- Every text visible in the frame exists in the DOM (button labels included); an `aria-label` does not replace a visible label.
- Follow the frame exactly. Any deviation (spacing, color, component swap, copy) goes to `lacunas` for the requester's approval.

## Data Access & Localization

- **Server-side paging** for domain tables (`lazy` DataTable + paginator + stable `dataKey`). Never paginate domain lists client-side.
- **Null-safe API handling:** check optional API fields with `== null` / `!= null`.
- **No fabricated contracts:** missing endpoints/DTO fields go to `lacunas` for a separate backend task; never ship mock/fixture data in production code.
- **All locales updated together:** add every visible string and aria label to all configured locale files (e.g. `en-US`, `pt-BR`, `es-ES`), and remove the keys the change orphaned; never invent backend error codes.
- **Format with the active locale** (`locale.value` from `useI18n()`, e.g. `Intl.NumberFormat(locale.value, …)`), never a fixed locale string such as `'pt-BR'`; never apply a time-zone offset by hand — use the project's date helper.
- **Every API call has a visible error state**, or relies on the HTTP interceptor's toast without duplicating it.
