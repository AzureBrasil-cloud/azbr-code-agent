---
name: frontend-visual-check
description: "Validate Vue renders against text requirements and optional Figma PNG/spec references using a Playwright visual harness ({app}/visual), comparing previous (base commit) × current × Figma. Produces classified findings, a PASS/FAIL/BLOCKED verdict, and an offline qa-results bundle (index.html, report.json, findings.md). Never modifies production application code."
argument-hint: "Requirements, delivery summary or changed files, optional Figma URL, optional existing qa-results run path for recheck"
---

# Frontend Visual Check

Owns **visual test scaffolding, capture, classification, and QA reporting** only. Everything outside `{app}/visual/**` and `qa-results/` stays strictly read-only — fixes belong to implementation (`primevue-component-build`).

## Prerequisites & Dependencies

- **Required:** Node.js + Playwright (`@playwright/test` + Chromium: `npx playwright install chromium`) and the visual harness scripts (`visual:compare`, `visual:recheck`, `visual:verdict`, `visual:finalize`) in the target frontend app (`{app}`).
- **Optional MCP servers** *(identify by tools, never by server name)*:
  - **Figma MCP** — when validating against a Figma URL and `.figma-cache/` lacks needed assets/specs.
  - **PrimeVue MCP** — for verifying PrimeVue component/token mappings.
  - **Playwright MCP** — optional live-app round-trip checks against `{dev-url}` when a real backend is required.
- **MCP selection:** for each MCP type, use the server that answers in this session, from the repository or the global config. One that needs sign-in counts as unavailable when another answers; in unattended runs (AzBrCodeAgent Worker: global, non-OAuth servers only) never request or wait for a login.

If the target repository does not yet have a Playwright visual harness installed under `{app}/visual/`, report the missing prerequisite (`BLOCKED`) and list the exact setup needed (or fall back to Playwright MCP live-app inspection only if the user explicitly asks for live checks).

Read [references/harness-contract.md](references/harness-contract.md) (and `{app}/visual/README.md` if present in the target repo) for the full command and verdict contract.

## Evidence & Scenarios

1. **Require explicit scope.** You need both requirements **and** a delivery summary (`arquivos`, `componentes`, `estados`, `larguras`, optional `figma`, `lacunas`) or a changed-file list. Missing scope → `BLOCKED`.
2. **With Figma:** inspect `.figma-cache/<fileKey>/<node>/` first (usually populated by `figma-discovery`); call Figma MCP only for missing data. Reuse existing `visual/references/<id>.png` + `<id>.figma.json` for the same node.
   - Save reference PNG (Figma `get_screenshot`, or `download_figma_images` / the cache `screenshot.png` with an API-key Figma server) at the scenario's DPR cropped to `captureSelector`, and `<id>.figma.json` matching the harness's `FigmaSpec` schema; set `figmaNode`.
   - Expected values come **only** from Figma, never from the current DOM. Never promote a render to a reference.
   - Verify PrimeVue mappings via PrimeVue MCP when available; report as blocked if unavailable and required.
   - Missing required Figma access → `BLOCKED`.
3. **Without Figma:** encode measurable text, counts, and states as `renderChecks`; document remaining visual/interaction criteria for screenshot review. Do not set `figmaNode`.
4. **Register scenarios** in `{app}/visual/scenarios/` rendering the real components. Mock **every** API call with fixture helpers (`jsonMock`, `pagedMock`, etc. — undeclared `/api` calls are aborted). Reach interactive states via `actions` (dialogs, validation, search, sort, hover) and tag non-default states (`empty`, `error`, `loading`, `dialog`). Never leak fixture data into production code.
5. **Widths & themes:** every light scenario must have a matching dark sibling (`theme: 'dark'`, `-dark` suffix). For tablet/phone widths, apply `mobile-responsive` and set `responsiveCheck: { minTouchTarget: 44 }`.
6. **Shell coverage:** isolated previews mount one component without the app shell; note that boundary or wrap the shell explicitly when the shell itself is under test.
7. **Dynamic heights:** use section references for content-dependent heights; never resize screenshots or fill expected specs from actual DOM measurements.

## Capture & Review

1. Run `npm run visual:compare -- <ids>` (set `VISUAL_BASELINE_REF=HEAD` for uncommitted working-tree changes) and record the base ref and commit. Always pass explicit scenario IDs — omitting IDs captures the whole app.
2. Inspect economically: check section diffs and crops (`visual:crop`, `visual:measure`) before opening full screenshots. Never write ad-hoc Playwright scripts when `visual:measure` suffices.
3. Review screenshots, the `previous | current | Figma` triptych, spec checks, `<id>.requirements.json`, and `<id>.responsive.json`.
4. Classify **every** failing/missing/dynamic item in `explanations` until `nao-classificado` is `0`. Valid categories: `defeito`, `decisao-design`, `backend`, `artefato-harness`, `intencional`, `conteudo-dinamico`. Explanations never alter expected values.
5. Run convention checks (`npm run check:conventions -- <changed files>` if configured) and inspect dark-mode contrast directly on captures.

### Recheck Mode (Correction Rounds)

Given an existing bundle path and a correction summary, run only this fast loop (skip re-reading docs, Figma calls, or rewriting scenarios unless a selector broke):

1. `npm run visual:recheck -- <bundle>` (or `<bundle> <ids>` if additional scenarios were affected).
2. Read the printed JSON and inspect **only** images listed in `abrir[]`.
3. Classify `persiste` and `novas` items in `verdictDraft`, then run `npm run visual:verdict -- <verdictDraft> <bundle>`.
4. Return `qaFindings.status`, the bundle path, and any remaining `defeito` IDs.

### Optional Live-App Checks

For end-to-end flows requiring a real backend (create/edit/delete persistence, server validation), inspect `{dev-url}` using Playwright MCP, copy cited evidence images into `<bundle>/evidence/`, record them as `manual:` findings, run mutating flows last, and note changed data.

## Minimal Differences vs. Defects

- **Minimal (`minimas[]`):** imperceptible anti-aliasing, sub-pixel rounding, or font-hinting deltas that do not affect the requested outcome. Record in `minimas[]` (informational); they never fail QA and are never sent back for code fixes.
- **Never minimal (`defeito`):** missing/extra elements, wrong copy or counts, broken states, overflow/clipping, unreadable dark contrast, console errors, blocked/failed API mocks, duplicate errors, or missing evidence.

## Verdict & Finalization

Write the verdict JSON (`criteria`, `diferencas`, `minimas`, `bloqueios`, `notes`) and run:

```bash
npm run visual:verdict -- <verdict.json> <bundle>
```

Always read `qaFindings.status` in `report.json` (not just the exit code): the CLI automatically downgrades an unevidenced `PASS` if evidence, a dark sibling, a declared Figma reference, or any classification is missing.

- **One bundle per ticket:** reuse the initial bundle via `QA_RUN_DIR=<bundle>` so correction rounds append `attempt-02`, `attempt-03`, etc.
- **Finalizing for delivery (once, after the final verdict):** `npm run visual:finalize -- <bundle>` prunes unlinked scratch files, preserves `findings.md`, `report.json`, `index.html`, `verdict.json`, `recheck-summary.json`, and linked images, and stages them (`git add -f`). Do not finalize until the final round completes.

Return: `status` (`PASS` / `FAIL` / `BLOCKED`), base ref/commit, bundle path, `findings.md` path, `index.html` path, and any remaining `defeito` items.
