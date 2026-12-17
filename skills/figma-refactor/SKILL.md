---
name: figma-refactor
description: "Read-only comparison of existing Vue components against a figma-discovery report (or .figma-cache folder). Produces a scoped, bottom-up change plan with actions, integration gaps, and legacy-UI inventory; primevue-component-build executes the edits. Use when a Figma URL targets existing UI to restyle, redesign, or align to the design system."
argument-hint: "The figma-discovery report (or .figma-cache folder) and the existing component/page it targets"
---

# Figma Refactor

Owns **read-only design delta analysis**. Consumes a `figma-discovery` report (or `.figma-cache/<fileKey>/<node>/`) and the target frontend source files. Never re-fetches Figma, never edits code, and never starts a second implementation workflow. Tasks without a Figma reference go straight to `primevue-component-build`.

## Prerequisites & Dependencies

- **Input:** A completed `figma-discovery` report or `.figma-cache/` directory, plus read access to the target Vue component(s) and their consumers.
- **Optional:** Node.js (`npm run legacy:report -- <files>`) when the repository maintains a `legacy-baseline.json` file for legacy UI migration tracking.

## Procedure

1. **Discover project conventions & read current UI.**
   - Check if the repository defines project frontend rules (e.g. `frontend.instructions.md`, `frontend-project.instructions.md`, `.claude/rules/frontend*.md`, or `AGENTS.md`).
   - Read the target components and all their consumers. Catalog behavior the Figma frame does not show: reusable child components, props/emits/slots, composables, routes, permissions, and loading/empty/error states.
   - **Legacy UI check:** if the frontend app has `legacy-baseline.json` (or legacy libraries like Bootstrap, Webpixels, PrimeIcons), run `npm run legacy:report -- <target files>` (or inspect the files directly). Classify each touched file as *screen-only*, *shared*, or *global entry point*, and record legacy JS behaviors (`data-bs-toggle`, modal instances, validation classes, meaningful icons) that must be preserved when migrating.
2. **Compare** the full scoped tree of the discovery report against the current implementation: structure, reused building blocks, component variants, layout/responsiveness, design tokens, `pt` helpers, Lucide icons, and assets. Cross **every row of the report's layout table** with the container that implements it (direction, gap, padding, child sizing), and every **visible text** with the DOM element or locale key that renders it — a missing text is a delta. Start from the analogous finished screen and keep the refactor invariants (root container classes, paging, emits, routes, service calls). Separate observed facts (rendered/Figma data) from source-code assumptions. Ask for a refreshed `figma-discovery` only if the cache is incomplete or stale.
3. **Trace every change** to affected files and consumers. Classify each meaningful element as:
   - `unchanged`
   - `reuse` (existing shared component/composable)
   - `update` (modify existing component/styling)
   - `create` (new component)
   - `replace` (legacy library usage → PrimeVue + Tailwind + Lucide)
   - `remove` (from this view only)
   Removing a node from a Figma frame **never** authorizes deleting a shared component or breaking unrelated consumers. A change to a shared component is its own row, listing its consumers (blast radius) and, if the project has a visual regression suite, the case that guards it.
4. **Record integration gaps (`lacunas`).** Missing backend fields, endpoints, or interactions become explicit gaps. Figma sample text is never an API contract; a displayed value with no endpoint is a blocking gap of the feature loop (`frontend-development`), not a TODO. Preserve real API data, server-side pagination, and loading/empty/error handling.
5. **Icons to Lucide, screen by screen.** If the files in scope still use a legacy icon set (bootstrap-icons, PrimeIcons, an icon font) while the design system uses Lucide, every icon in scope becomes a `replace` row: the Lucide name taken from the Figma, or — when the Figma does not show it — from the project's mapping (or `legacy-ui-migration`'s mapping table), flagging that pair in `lacunas` as unconfirmed.
   - Include the icons the scope reaches indirectly: props and constants (icon class strings, row-action arrays), HTML strings, CSS targeting icon classes, and test/regression selectors on them.
   - List the new entries for the project's icon registry or wrapper component, if it has one (e.g. a typed `icons.ts` behind an `AppIcon` component).
   - State the expected drop in legacy icon usages per file (from the project's legacy report, if any); the change re-records that baseline downward in the same PR. Icons outside the scope stay untouched.
6. **Flag deviations.** Whenever matching Figma verbatim would break an existing contract, a shared component, the spacing/size scale or a single-control-size rule, list it as an open question for the user rather than making a silent compromise.

## Output Format

Return only actionable deltas, dependencies, and open gaps:

| Node / element | Current implementation | Design change | Action | Affected files |
|---|---|---|---|---|

Followed by:
1. **Bottom-up implementation order** (leaf/child components before parents)
2. **Contracts & behaviors to preserve** (root container classes, paging, props/emits and what each omitted prop becomes, routes, API calls, legacy JS behavior)
3. **Shared components touched** (consumers and regression cases), icon swaps and registry entries
4. **Integration gaps (`lacunas`) & open questions**
5. **Legacy hits staying untouched** (shared files outside this frame's scope, with rationale), if applicable

Hand the completed plan to `primevue-component-build` (inside the `frontend-development` workflow). If the user requested comparison/planning only, stop here.

## Done when

- Every layout-table row and every visible text of the discovery report has a line in the delta table (`unchanged` included).
- The contracts to preserve are listed; every shared component touched lists its consumers; every legacy icon in scope has a `replace` row.
