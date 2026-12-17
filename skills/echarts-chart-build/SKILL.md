---
name: echarts-chart-build
description: "Build, extend, or restyle chart components in Vue 3 using tree-shaken ECharts (echarts/core), CSS design tokens, ResizeObserver, and theme reactivity. Use whenever adding a chart to any page or dialog, creating a new reusable chart type (line, bar, pie, stacked, etc.), or restyling an existing chart."
argument-hint: "The target page/component, the data shape to visualize, and the chart type"
---

# ECharts Chart Build

Builds or extends reusable chart components using **ECharts** with tree-shaken imports and token-driven light/dark theming.

## Prerequisites & Dependencies

- **Required:** Node.js and `echarts` installed in the target frontend project.
- **Project context:** check the repository's frontend rules (if present) and inspect `src/shared/ui/components/charts/` (or `src/components/charts/`), theme composable (e.g. `useTheme`), ECharts composable (e.g. `useECharts`), and formatter utilities before writing code.

## Reuse Before Creating

1. Inspect the project's shared charts folder first. If an existing component matches the chart type **and** prop shape, reuse it.
2. Create a new component only when the chart type or data shape genuinely differs.
3. Name new components generically by chart type — `<Type>Chart.vue` (`LineChart.vue`, `PieChart.vue`, `StackedBarChart.vue`) — never by the page that first needed it.

## Import Policy: Tree-Shaken Only

Never use `import * as echarts from "echarts"` (full bundle). Always import only required modules from `echarts/core`:

```ts
import * as echarts from "echarts/core";
import { BarChart } from "echarts/charts";
import { GridComponent, TooltipComponent } from "echarts/components";
import { CanvasRenderer } from "echarts/renderers";

echarts.use([BarChart, GridComponent, TooltipComponent, CanvasRenderer]);
```

If the project already provides a shared ECharts composable (e.g. `useECharts.ts`) that registers `echarts/core` parts, register new chart types/components there instead of duplicating registrations.

## Lifecycle

- Initialize `echarts.init()` **once** on a template `ref` inside `onMounted`, then call `chart.setOption(buildOption())`.
- Watch both reactive data props (`{ deep: true }`) **and** the active theme/surface state, calling `chart.setOption(buildOption())` on change — never tear down and re-init on theme or data updates.
- Attach a `ResizeObserver` to the container element to call `chart.resize()`.
- Clean up `chart.dispose()` and `resizeObserver.disconnect()` in `onBeforeUnmount`.
- Keep the canvas container mounted at all times and render loading/empty states as overlays so the chart initializes once and never flickers.

## Visual Language & Tokens

- **Colors:** resolve CSS design tokens at option-build time (`getComputedStyle(document.documentElement).getPropertyValue(name).trim()`), never hardcoded hex values (use a hex only as a defensive fallback if a token is missing). Canvas cannot parse CSS `color-mix()` strings — read plain token steps or use the project's theme helper (e.g. `useTheme().surfaceColor(shade)`).
- **Font:** ECharts renders on `<canvas>` and does not inherit page CSS fonts — pass the resolved font family explicitly in chart text styles.
- **Figma:** when a Figma chart node is provided, align axis, grid, label, bar radius, and spacing values with `figma-discovery`.
- **Tooltips:** always enabled, using the project's number/currency/date formatters via `valueFormatter`.
- **Truthful data display:** show an explicit empty/no-data overlay rather than plotting misleading all-zero series.

## Props & Data Ownership

- Keep chart components **presentational**: accept plain data props (`labels`/`values`, `{ name, value }[]`, series arrays) plus optional formatter callbacks. Charts never fetch data.
- The parent view/composable owns fetching, filtering, and aggregation.

## Verification

1. Run the project's verification command (`npm run verify`, or type-check + lint + `npm run build`).
2. Check the rendered page in both light and dark themes (resize, tooltip interaction, empty/loading states, zero console errors) when a dev server or visual harness is available; otherwise state what could not be verified live.
3. Report the chart component path, consumer page, and data source.

## Rules

- Every chart lives in the shared charts folder — never write a one-off inline ECharts setup inside a page.
- Never introduce a second charting library without explicit user approval.
- Never hardcode theme-sensitive chart colors.

## Done when

- The project's verification script passes; the chart lives in the shared charts folder with tree-shaken imports.
- The chart re-renders on data and theme change, resizes with its container, disposes on unmount, and shows an explicit empty/loading overlay — checked in both themes (or listed as not verified).
