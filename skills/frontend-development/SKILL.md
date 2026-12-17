---
name: frontend-development
description: "Entry point of the implementation stage for Vue 3 + TypeScript frontend work (PrimeVue 4 + Tailwind v4): implementing, fixing or refactoring screens, components, stores, routes, i18n and API calls. Owns the workflow (baseline, two analogs, feature loop with endpoint per displayed state, verification, golden-path walk, report and delivery summary), the correction mode after QA, and which figma-*, primevue-component-build, mobile-responsive, echarts-chart-build or legacy-ui-migration skill to load for each part. Use for any frontend change. Not for judging a delivery (frontend-qa) or reviewing a changeset."
argument-hint: "The frontend change, with its ticket or acceptance criteria, optional Figma URL, optional QA findings to correct"
---

# Frontend Development

The **implementation stage** of frontend work. Done means: the checks in *Verification* pass, the project's verification
command is green, the golden path was walked (or explicitly marked not verified), and the report plus the **delivery
summary** are written.

Runs on the main thread (SingleAgent) or as the body of a frontend specialist agent (MultiAgent). Either way it never
runs visual QA — that is the `frontend-qa` stage, which starts only after this one is closed.

## Prerequisites & Dependencies

- **Required:** Node.js and the target app's scripts (type-check, lint, build or `verify`).
- **Companion skills** (load per part, see *Which skill*): `primevue-component-build` (requires the PrimeVue MCP),
  `figma-discovery` / `figma-refactor` (require a Figma MCP or a filled `.figma-cache/`), `mobile-responsive`,
  `echarts-chart-build`, `legacy-ui-migration`.
- **Optional:** a visual regression suite in the target app (e.g. Playwright snapshot tests); the project-facts file
  (`frontend-project.instructions.md`) naming the app folder (`{app}`), verification command, locales, dev URL and
  regression suite.

## Project Context Discovery

Read the repository's frontend rules if present (`frontend-project.instructions.md`, `frontend.instructions.md`,
`.claude/rules/frontend*.md`, `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`) and the app's
`package.json`. Project rules always win over this skill. Identify:

- `{app}`, the verification command, the lint command (and whether it auto-fixes), locales, the dev URL;
- the shared UI building blocks (catalogue, `shared/ui`, `components/`) and the feature-module layout;
- whether a **visual regression suite** exists, and its record/compare scripts. It is not the QA harness of
  `frontend-visual-check`; this stage may record and run the regression suite but never touches the QA harness;
- the project's change policies (triage, premise check, handoff format), if any.

The shared stack conventions (tokens, dark pairs, complete state overrides, shared-component metrics, dialogs, refactor
invariants, Figma layout → CSS, localization) are in `primevue-component-build`'s `references/frontend-conventions.md`;
project rules override them.

If the repository contains more than one frontend app, state which one the change targets before implementing.

## Workflow

A trivial change (label, CSS tweak, single-line fix) goes straight to steps 7 to 9.

1. **Baseline.** Note the pre-existing state before editing: run the verification command (or the project's baseline
   command) so failures you did not cause are known up front.
2. **Premise check.** Acceptance criteria are copied verbatim; technical claims in the ticket ("the endpoint already
   returns X", "the component supports Y") are hypotheses — confirm each in the code before relying on it, and record
   any that turned out false.
3. **Load the skills** for the part you are changing — *Which skill* below. With a Figma URL, `figma-discovery` then
   `figma-refactor` (mandatory when the UI already exists). If the session cannot see images, say so and work from the
   node spec only; never claim visual parity.
4. **Coherence check** — *Two analogs* below. Full for a new feature module, store, shared component or route family;
   light (the module's structure is preserved) for a local change.
5. **Feature loop** — the table in *Feature loop* below. A row with no endpoint stops the work.
6. **Regression baseline** (only if the project has a visual regression suite): record the snapshot of every component
   whose look will change **before** touching it, adding a case for it first when it has none.
7. **Implement**, then **wire it in**: a new page = route + navigation entry + strings in every locale file; a DTO
   change = frontend types (the backend side is a dependency).
8. **Verify** — see *Verification*. Fix and re-run until green.
9. **Report** — see *Output*.

## Which skill

| Work | Load |
|---|---|
| Figma URL or node | `figma-discovery` first; then `figma-refactor` when the UI already exists |
| Building or restyling a component, dialog, table or page | `primevue-component-build` |
| Tablet or phone widths | `mobile-responsive` |
| Charts | `echarts-chart-build` (or the chart library the closest analog already uses) |
| A screen that still carries legacy UI libraries (Bootstrap, Webpixels, PrimeIcons…) | `legacy-ui-migration` |
| Judging the delivery | `frontend-qa`, as its own stage after this one |
| Dependencies, Vite/TS config, verify scripts, harness prerequisites, MCP config | `frontend-tooling` — not this stage; report the need in `lacunas` |

## Two analogs, both required

1. **The module.** Match the closest existing feature folder (its `api/` or services, `models/`, `components/`,
   `constants/`, store) and follow its layout.
2. **The component.** For every non-trivial piece of UI, look the problem up in the project's shared components (or
   catalogue, when the project keeps one) and name the component you mirror. Build a new one only when none exists,
   and say why.

Reuse a component's **contract**, not only its markup: *when* it persists, what Cancel means, who owns the API call. A
selection list that calls the API on every click, beside a sibling selector that defers to the parent's Save, solves the
same problem with the opposite meaning of Cancel.

## Feature loop

Write the golden path before a component, one row per step:

| Step | User sees / does | Data needed | Endpoint |
|---|---|---|---|
| 1 | Lists items | name, description | `GET /api/items` ✅ |
| 2 | Sees **what is currently attached** | attached ids | ❌ none exists ← blocking gap |

Resolve a gap before coding: add the endpoint as its own backend task, or bring it to the user as a scope decision. In
a frontend-only ticket it is a `lacunas` item and a dependency — never mock it into existence. Three traps:

- **Never initialise displayed state to "unknown" / "none" and fill it only from this session's clicks.** Reopen the
  page and everything resets.
- **Never show both "attach" and "detach"** because you do not know the current state. Not knowing is the bug.
- **Never trust the TypeScript type about what the endpoint returns.** Open the backend response DTO/record before
  filtering, grouping or keying on a field: a field the TS model declares but the response never sends type-checks and
  renders an empty list. An endpoint that filters server-side usually exists — look for it first.

## Patterns

- `<script setup lang="ts">`, strict TypeScript, no `any`, typed props and emits.
- Pinia (or the project's store) for shared state; local `ref`/`computed` for component state.
- API calls only through the project's service/API layer; never `axios` or `fetch` directly in a component.
- Backend error codes through the project's translation/toast mechanism, never shown raw. Never an empty `catch {}`.
- Every user-facing string is an i18n key, present in every configured locale in the same change.
- Role- or permission-gated routes use the project's existing route guard mechanism.
- **Say what each omitted optional prop becomes.** Open the child's `defineProps`: an omitted `Boolean` prop is
  `false`, not `undefined`, so a `canDelete?: boolean` you do not pass hides the button and nothing logs.
- **No network call in `onBeforeUpdate` / `onUpdated`**: they fire on every re-render.
- **Fetch shared reference data once.** Look for a store or an existing caller before another
  "fetch everything" request; do not re-fetch to page or filter a list you already hold.
- No `v-html` with unsanitized content; no tokens or PII in `localStorage` or logs.

## Verification

From `{app}`, paste the results into the report:

```bash
npx eslint --max-warnings=0 <changed .vue/.ts files>   # changed files only; never a lint script that runs --fix
npm run verify                                         # or the project's type-check + build
npm run check:conventions -- <changed files>           # if the project has a convention / legacy checker
<regression suite> -- <cases of step 6>                # if the project has one; whole suite when a shared component, the preset or a global style changed
```

- A regression diff you did not intend is a failure. One you intended goes to Open items, with the case name, for the
  user to accept. Never re-record a baseline to absorb a failing check.
- **Walk the golden path in a browser** for any visible change (dev server plus backend), reopening the page to confirm
  the state persisted. Build and type-check are blind to the frontend↔API seam. If you cannot, write *"Manual smoke
  test was NOT run: &lt;reason&gt;."* and mark the criteria that depend on it `NOT VERIFIED`.
- **Refactor invariants:** read `git diff` against the base and justify every removed class, handler or i18n key.
- Do not invent a test framework the project does not have; use the ones it has.
- Before handing off, self-check the diff against [references/frontend-review-checks.md](references/frontend-review-checks.md).

## Output

Report files created/modified (grouped by feature module), Figma node(s), new token mappings, shared helpers reused or
extracted, the verification results, the golden-path walk (or the `NOT VERIFIED` line), and open items. End with the
**delivery summary** for the `frontend-qa` stage, built from `git diff --stat`; every claim ("service extended",
"dialog has N steps") cites `file:line`. The keys are literal; QA and the harness consume them:

- `arquivos` — changed application files (every file in `git diff --stat`).
- `componentes` — affected components and routes (pages, dialogs).
- `estados` — interactions and loading, empty, error, dialog and other requested states.
- `larguras` — requested desktop/tablet/phone widths.
- `figma` — URL and node, when supplied; otherwise absent.
- `figma-cache` — the `.figma-cache/<fileKey>/<node>/` folders used, so QA reuses them.
- `lacunas` — feature-loop (backend) gaps, missing tokens, deviations from Figma awaiting approval, unconfirmed icon
  pairs, false ticket premises, defaults taken in an unattended run, missing tooling (`frontend-tooling`), QA scenario
  selectors the change may have broken.
- `legado` — only when the screen had legacy usages: `removido`, `restante` (with reason), `progresso` per library.

## Correction mode (after `frontend-qa`)

Fix only the `defeito` items of `findings.md`, re-run *Verification* and return an updated delivery summary. No new
Figma calls, no `minimas[]` polish, no scope growth.

## Ask the user when unclear

Empty, loading and error behaviour; which module owns the change; which role sees it; whether to reuse a shared
component or introduce one; eager, lazy or paginated loading. In an unattended run (AzBrCodeAgent Worker), take the
safest default and list it under `lacunas` instead of waiting.

## Do not

- Install a package or change the lockfile, Vite/TS config or MCP config: that is `frontend-tooling` scope — a
  `lacunas` item here.
- Run the visual QA harness or edit its folder or `qa-results/`: they belong to `frontend-qa`.
- Mix layers in one step: backend files belong to a backend subtask.

## After the change

Update the project's frontend docs when the change adds a feature module, shared composable, store or shared
component, or alters a documented convention (only if the project maintains such docs).

## Done when

- The verification command passes and its last lines are in the report; baseline failures (if any) are named.
- Every displayed piece of state has an endpoint row in the feature loop, or a `lacunas` dependency.
- The golden path was walked in both themes, or the report says `NOT VERIFIED` with the reason.
- The delivery summary lists every file in `git diff --stat` and cites `file:line` for each claim.
- Removed classes, handlers and i18n keys are justified; deviations from Figma are in `lacunas`.
