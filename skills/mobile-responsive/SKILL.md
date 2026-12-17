---
name: mobile-responsive
description: "Implement or review tablet and phone responsive layouts in a Vue 3 + PrimeVue 4 + Tailwind CSS v4 SPA. Covers mobile-first breakpoints, shell-cut alignment, phone table strategies, dialog viewport caps, 44x44px touch targets, and light/dark parity across widths. Use when responsive behavior is requested, a tablet/phone Figma frame is supplied, or QA validates widths below desktop."
argument-hint: "The screen or component and the target viewport widths"
---

# Mobile and Responsive

Implements or reviews tablet and phone layouts strictly within the requested screen or component. Do not rewrite unrelated screens or the app shell unless explicitly asked.

## Prerequisites & Dependencies

- **Required:** None (pure Vue 3 + PrimeVue + Tailwind CSS v4 layout skill).
- **Optional:** Playwright visual harness (`frontend-visual-check`) to verify multi-viewport captures and `minTouchTarget: 44`.

## Discover Project Responsive Facts First

Inspect the repository's frontend rules (if present, e.g. `frontend.instructions.md` / `frontend-project.instructions.md`) and verify directly in the layout code before making changes:

| Fact to verify in the repo | Why it matters |
|---|---|
| **Shell cut** (width where navigation switches between mobile drawer and desktop sidebar — commonly `1024px` / `1025px`) | Shell-dependent rules must match that exact cut (`max-[1024.98px]` / `min-[1025px]`), not an unrelated Tailwind breakpoint |
| **Shared mobile composable** (e.g. `useIsMobile()`) | Prefer CSS for layout changes and the composable only for structural swaps (it initializes on mount) |
| **Navigation chrome** (desktop sidebar vs. fixed mobile header + drawer, content offset) | Preserve the existing division; never duplicate mobile header chrome inside pages |
| **Existing responsive screens & visual scenarios** | Follow established table/dialog/toolbar patterns in the repo |
| **Dialog viewport width convention** | Match sibling dialogs (`max-w-[92vw]` / `95vw` and `max-h-[90vh]` with internal scroll) |

## Responsive Rules

- **Mobile-first Tailwind v4 breakpoints:** default scale (`sm` 640, `md` 768, `lg` 1024, `xl` 1280, `2xl` 1536). Base classes target phones, then scale up with `md:` / `lg:`. Avoid arbitrary breakpoint cuts except the project's verified shell cut.
- **Shell is out of scope** unless explicitly requested. If a task changes shell navigation, flag it explicitly as a shell change affecting every view.
- **Grids & toolbars:** use wrapping flex layouts or responsive grids (`grid-cols-1 md:grid-cols-2 xl:grid-cols-N`) so controls never clip or overflow horizontally.
- **Tables on phones:** pick one explicit strategy per table and preserve server-side pagination in all of them:
  1. Internal horizontal scroll wrapper (`overflow-x-auto`)
  2. Priority columns hidden below `md`
  3. Stacked card/list layout on narrow screens
- **Dialogs:** cap width (`max-w-[92vw]` or sibling convention) and height (`max-h-[90vh]` with scrollable body) so dialogs never overflow small screens.
- **No rigid widths:** avoid fixed pixel widths without `max-w-full` / `max-w-*`.
- **Touch targets & legibility:** interactive controls ≥ `44×44px` on phones; readable text ≥ `12px`. If a Figma design specifies smaller targets, preserve intent and flag the accessibility discrepancy.
- **Light & dark themes** must remain legible at every viewport width.
- **Target widths to cover** (as applicable): `360px`, `390px`, `768px`, `1024px`/`1025px` (shell-cut boundary), and `1440px`.

## Output

Report the affected widths, any structural swaps, the chosen phone table strategy, and the covered states. Capture and touch-target measurement belong to the `frontend-qa` stage, through `frontend-visual-check` (`responsiveCheck: { minTouchTarget: 44 }` on the scenarios).

## Done when

- Each affected width has its layout decision (structural swap, table strategy) in the report, checked in both themes, with touch targets ≥ 44px on phones.
