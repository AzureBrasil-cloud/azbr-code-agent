# Figma → PrimeVue & Tailwind Token Mapping Reference

Default mapping conventions for Vue 3 + PrimeVue 4 + Tailwind CSS v4 (`tailwindcss-primeui`) projects using a monochrome/adaptive surface design system (such as Prometheus / PrimeOne). Always inspect the target project's theme preset (e.g. `src/plugins/primevue-preset.ts`) and let project-specific tokens take precedence.

## Color & Surface Token Mapping

| Figma variable / purpose | PrimeVue / Tailwind token | Notes |
|---|---|---|
| `surface/0…950` | `surface-0…950` / `var(--p-surface-N)` | `surface-*` does **not** auto-invert; provide explicit `dark:` pairs for surfaces, borders, and text |
| `primary/*` | `bg-primary`, `text-primary`, `text-primary-contrast`, `primary-50…950` | Semantic `bg-primary` / `text-primary-contrast` flip automatically across light/dark |
| `text/color`, `text/muted-color` | `text-color`, `text-muted-color` / `var(--p-text-color)` | Auto-flips across light/dark |
| `content/background` | `var(--p-content-background)` | Auto-flips across light/dark |
| `layout/container\|panel\|subtle\|divider` | `var(--p-layout-container\|panel\|subtle\|divider)` | Project custom semantic tokens (if defined in preset) |
| `soft/*` | `var(--p-soft-background)` … `var(--p-soft-pressed-background)` | Project custom semantic tokens (if defined in preset) |
| `highlight/*` | PrimeVue `highlight` tokens / `var(--p-highlight-pressed-background)` | Auto-flips across light/dark |
| Feedback & chart series (red, green, amber, blue) | Fixed Tailwind / PrimeVue feedback palette tokens | Verify contrast in both light and dark themes |
| Icons | `@lucide/vue` components | Pass via PrimeVue `#icon` / `#itemicon` / `InputIcon` slots (never legacy icon font strings) |

## Dark Theme & Token Discipline

- **No fixed gray hexes or fixed gray Tailwind utilities** (`text-gray-600`, `border-slate-200`, `--p-gray-*`) when the project supports runtime surface palettes — use `surface-*` and semantic tokens instead.
- **Read-only preset:** UI discovery and component tasks must **not** create or alter preset tokens in `primevue-preset.ts`. Flag any Figma value with no matching token under **new mappings** for design-system review.
- **Tailwind v4 `!important`:** postfix syntax only (`dark:text-surface-0!`), used sparingly when beating `:where(...)` specificity traps.

## Common Building-Block Mappings

Before creating new components, check the target repository's shared UI folder (`src/shared/ui/` or `src/components/`) for existing wrappers:

- Page header → `PageHeader.vue` (or project equivalent)
- Filter bar / search row → `FilterBar.vue`
- Server-paged list table → shared `DataTable.vue` wrapper (lazy paging)
- Metric / KPI tile → `MetricCard.vue`
- Dashboard section card → `DashboardPanel.vue`
- Empty state → `EmptyState.vue`
