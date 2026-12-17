# Frontend Review Checks

Checklist for reviewing a Vue 3 + TypeScript + PrimeVue 4 + Tailwind v4 changeset, with the severity to use. Used by
the implementation stage as a self-check before handoff, and by the final code review of the implement → QA →
correction cycle when the repository has no code-review skill or agent of its own (if it has one, that one wins and
this list complements it). Project rules override any row.

## Component coherence

A correct folder layout is **not** evidence of coherence: it says nothing about the interaction that was built.

- For every non-trivial piece of UI, look the problem up in the project's shared components or catalogue. A new
  component where one exists is **Medium**; if it also diverges in the **contract**, it is **High**.
- Compare *when it persists*, not how it looks. A selector that calls the API on every click beside a sibling that
  defers to the parent's Save means "Cancel" does different things on two screens.
- Read the sibling that is **not** in the changeset. Reading file by file is how this one slips through.

## Refactor and design fidelity

| Check | Severity |
|---|---|
| Structure, classes or token overrides diverge from the analogous finished screen without an explanation | Medium |
| Refactor invariant broken: root container classes, paging (`page`/`rows`), emits, routes or service calls changed without the ticket asking | High |
| Class, handler or i18n key removed without a justification in the delivery summary | Medium |
| Text visible in a cited Figma frame missing from the DOM; an `aria-label` standing in for a visible label | Medium |
| Auto-layout row of the frame merged into one wrapping container, or Fixed/Fill/Hug sizing not followed | Low |
| Partial state-token override (checked, hover, active, focus without the full set: background, color, content background, border) | Medium |
| A screen restyling a shared component's metrics (row height, cell padding, paginator, control size) from outside | Medium |
| Deviation from Figma not listed in `lacunas` | Medium |
| Delivery summary whose files or claims do not match `git diff --stat`, or claims without `file:line` | Low |
| Displayed state with no real endpoint and no `lacunas` dependency; no golden-path walk and no `NOT VERIFIED` line | High |

## Architecture

| Check | Severity |
|---|---|
| Options API, or a component without `<script setup lang="ts">` | High |
| Direct `axios`, `fetch` or `XMLHttpRequest` instead of the project's service/API layer (bypasses interceptors, auth, CSRF) | High |
| Hardcoded user-facing string; key missing in one of the configured locales; raw backend error code shown untranslated | Medium |
| i18n key orphaned by the change and not removed; formatting with a fixed locale string (`'pt-BR'`) instead of the active locale | Low |
| New API call with no visible error state (and no reliance on the interceptor toast), or a duplicated error toast | Medium |
| Dialog with a custom `#header`, or a group of controls, without an accessible name | Medium |
| Route that needs a role or permission without the project's route guard | High |
| Feature outside the project's feature-module layout | Medium |
| State shared between components outside the store, or a store for state that never leaves one component | Medium |
| Business logic in a component that belongs in a service or composable | Medium |
| Names outside `PascalCase` components, `use*` composables, the project's i18n key style | Low |
| Displayed field that no backend response DTO returns (Gate 2 gap filled with a mock or a guess) | High |

## UI stack

| Check | Severity |
|---|---|
| Legacy UI class, attribute or import (Bootstrap, Webpixels, PrimeIcons…) **introduced by the diff** | Medium |
| Table, alert, modal or control built by hand where a shared component or the PrimeVue default of the family exists | Medium |
| `!important` in `<style>`; a Tailwind `!` that is not beating a PrimeVue rule | Medium |
| A screen rule restyling a PrimeVue class (`.p-button`, `.p-datatable…`): the place is the preset, props or `pt` | Medium |
| Dark mode through a selector other than the project's (e.g. `prefers-color-scheme` when the app uses a class/attribute) | Medium |
| Converted screen whose spacing, weight, color or breakpoint changed without the ticket asking | Medium |
| Visible shared component changed without a regression-suite case, or without the statement that the baseline was recorded **before** (only when the project has a suite) | Medium |
| The same utility-class bundle in two or more places of the diff | Low |
| Literal color where a design token exists | Low |
| Icon outside the project's icon component or library; native `title` used as a tooltip | Low |

## Security

| Check | Severity |
|---|---|
| `v-html` with user or external content that is not sanitized | Critical |
| API key, connection string or credential in `.ts` / `.vue` | Critical |
| `v-html` with trusted internal content and no sanitizer | Medium |
| Auth token in `localStorage` without a documented reason; PII, tokens or session data in `console.log` | High |

## Vue, TypeScript and performance

| Check | Severity |
|---|---|
| `v-for` without `:key`; a prop mutated directly | High |
| Network call in `onBeforeUpdate` / `onUpdated` | High |
| Optional prop omitted by the caller whose default (`false` for `Boolean`) silently hides behaviour | Medium |
| Composable with listeners or timers and no cleanup in `onUnmounted` | Medium |
| Untyped props or emits | Medium |
| The same data requested by several components without a store or shared composable | Medium |
| Heavy computed, `{ deep: true }` without need, large component that could load lazily | Low |
| `any` without a documented reason; `ref` that should be `computed`; leftover debug `console.log` | Low |
| Component over 300 lines without extraction; props drilled through 3+ levels | Low |

Report any other Vue or TypeScript defect you recognise.
