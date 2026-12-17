---
name: frontend-visual-check
description: "The visual QA procedure, loaded by the frontend-qa stage: validates Vue renders against text requirements and optional Figma PNG/spec references using a Playwright visual QA harness ({app}/visual by default, or the folder the project facts name), comparing previous (base commit) × current × Figma. Produces classified findings, a PASS/FAIL/BLOCKED verdict, and an offline qa-results bundle (index.html, report.json, findings.md); also the recheck mode of a correction round. Never modifies production application code. Not a visual regression suite."
argument-hint: "Requirements, delivery summary or changed files, optional Figma URL, optional existing qa-results run path for recheck"
---

# Frontend Visual Check

Owns **visual test scaffolding, capture, classification, and QA reporting** only. Everything outside the QA harness folder (`{qa-harness}`, see *Harness location*) and `qa-results/` stays strictly read-only — fixes belong to the implementation stage (`frontend-development` in correction mode). The stage rules (inputs, write scope, report, round cap) live in `frontend-qa`, which loads this procedure.

## Prerequisites & Dependencies

- **Required:** Node.js + Playwright (`@playwright/test` + Chromium: `npx playwright install chromium`) and the visual QA harness scripts (`visual:compare`, `visual:recheck`, `visual:verdict`, `visual:finalize` with the default prefix — see *Harness location*) in the target frontend app (`{app}`).
- **Optional MCP servers** *(identify by tools, never by server name)*:
  - **Figma MCP** — when validating against a Figma URL and `.figma-cache/` lacks needed assets/specs.
  - **PrimeVue MCP** — for verifying PrimeVue component/token mappings.
  - **Playwright MCP** — optional live-app round-trip checks against `{dev-url}` when a real backend is required.
- **MCP selection:** for each MCP type, use the server that answers in this session, from the repository or the global config. One that needs sign-in counts as unavailable when another answers; in unattended runs (AzBrCodeAgent Worker: global, non-OAuth servers only) never request or wait for a login.

If the target repository does not yet have the Playwright visual QA harness installed under `{qa-harness}`, report the missing prerequisite (`BLOCKED`) and list the exact setup needed (or fall back to Playwright MCP live-app inspection only if the user explicitly asks for live checks).

Read [references/harness-contract.md](references/harness-contract.md) (and `{qa-harness}/README.md` if present in the target repo — it wins over any detail here) for the full command and verdict contract.

## Harness Location

The QA harness and a **visual regression suite** (snapshot tests that guard the look of existing components) are different tools. Many apps have both; do not mix them.

| | Visual regression suite (if any) | Visual QA harness (this skill) |
|---|---|---|
| Purpose | Prove the look did not change | Judge a delivery against requirements and Figma |
| Owner | Implementation stage (`frontend-development`) | QA stage (`frontend-qa`) |
| Folder / scripts | Project-specific (e.g. `{app}/visual/` with `visual`, `visual:update`) | `{qa-harness}` with the `{qa}:*` scripts |

- **Default:** `{qa-harness}` = `{app}/visual/` and `{qa}` = `visual` (`npm run visual:compare`, …), as in [references/harness-contract.md](references/harness-contract.md).
- **When the app already has a regression suite in `{app}/visual/`**, the QA harness lives in its own folder with its own Playwright config and script prefix — conventionally `{app}/visual-qa/` with `qa:*` (`npm run qa:compare`, …). The project facts file (`frontend-project.instructions.md`) records both; read it, or infer them from `package.json` scripts and the folder's README. Substitute the prefix and folder in every command below.
- Never run the regression suite's update/record script from this skill (it rewrites the implementation baselines), and never add QA scenarios to the regression suite's catalogue.

## Evidence & Scenarios

1. **Require explicit scope.** You need both requirements **and** a delivery summary (`arquivos`, `componentes`, `estados`, `larguras`, optional `figma`, `figma-cache`, `lacunas`) or a changed-file list. Missing scope → `BLOCKED`.
   - **Frame coverage:** every Figma frame the task cites becomes at least one scenario id (plus its `-dark` sibling) — a dialog's later steps are frames too. List them in the verdict's `frames` map (`{ "<node>": ["<id>", …] }`); a cited frame with no scenario is `BLOCKED`.
   - If the session cannot see images, say so in `notes` and judge only spec rows and `renderChecks`; never claim visual parity.
2. **With Figma:** inspect `.figma-cache/<fileKey>/<node>/` first (usually populated by `figma-discovery`); call Figma MCP only for missing data. Reuse existing `{qa-harness}/references/<id>.png` + `<id>.figma.json` for the same node.
   - **Which Figma server:** the one that answers, identified by its tools (the rule and the tool table are in `figma-discovery`). Unattended, never request or wait for a login.
   - **API-key cache:** a cache folder written by the API-key server has no `variables.json` (`meta.json` → `"server": "api-key"`). Expected colors then come from the project's token table by value, and a color the discovery left as an open question is classified `decisao-design`, not `defeito`, until the requester answers it.
   - Save the reference PNG at the scenario's DPR, cropped to `captureSelector`: Figma `get_screenshot`, or with the API-key server `download_figma_images` with `pngScale` = the scenario's `deviceScaleFactor` (it defaults to 2) — never rescale afterwards. Save `<id>.figma.json` matching the harness's `FigmaSpec` schema; set `figmaNode`.
   - Reference PNGs are the harness's expected values and are reused across rounds (the headless Worker may not reach Figma at all): keep them versioned with the scenarios, and declare them as accepted binaries if the project's verification blocks binary files.
   - Expected values come **only** from Figma, never from the current DOM. Never promote a render to a reference.
   - **Reference lock:** after the first capture, a scenario's reference PNG and the expected values of its `.figma.json` are read-only; only its `explanations` block may change. A reference that was still missing may be added later and is locked from then on. (Harnesses with guards refuse the next capture and downgrade the verdict to `BLOCKED` when a locked reference changes.)
   - Verify PrimeVue mappings via PrimeVue MCP when available; report as blocked if unavailable and required.
   - Missing required Figma access → `BLOCKED`: the cache lacks what the scenario needs and no Figma server answers. Name the server tried and the failing call in `bloqueios`.
3. **Without Figma:** encode measurable text, counts, and states as `renderChecks`; document remaining visual/interaction criteria for screenshot review. Do not set `figmaNode`.
4. **Register scenarios** in `{qa-harness}/scenarios/` rendering the real components. Mock **every** API call with fixture helpers (`jsonMock`, `pagedMock`, etc. — undeclared `/api` calls are aborted). Fixture shapes come from the backend response DTOs, not from the TypeScript type alone. Reach interactive states via `actions` (dialogs, validation, search, sort, hover) and tag non-default states (`empty`, `error`, `loading`, `dialog`). Never leak fixture data into production code.
5. **Widths & themes:** every light scenario must have a matching dark sibling (`theme: 'dark'`, `-dark` suffix). For tablet/phone widths, apply `mobile-responsive` and set `responsiveCheck: { minTouchTarget: 44 }`.
6. **Shell coverage:** isolated previews mount one component without the app shell; note that boundary or wrap the shell explicitly when the shell itself is under test.
7. **Dynamic heights:** use section references for content-dependent heights; never resize screenshots or fill expected specs from actual DOM measurements.

## Capture & Review

1. Run `npm run visual:compare -- <ids>` and record the base ref and commit. Always pass explicit scenario IDs — omitting IDs captures the whole app. The first capture creates the bundle; **every later capture of the ticket sets `QA_RUN_DIR=<bundle>`** so attempts append to it. With Figma, Figma is the expected value and the base commit is context; the base comparison decides only without Figma or when a shared component changed (set `VISUAL_BASELINE_REF=HEAD` for uncommitted working-tree changes).
2. Inspect economically: check section diffs and crops (`visual:crop`, `visual:measure`) before opening full screenshots. Never write ad-hoc Playwright scripts when `visual:measure` suffices.
3. Review screenshots, the `previous | current | Figma` triptych, spec checks, `<id>.requirements.json`, and `<id>.responsive.json`.
4. Classify **every** failing/missing/dynamic item in `explanations` until `nao-classificado` is `0`. Valid categories: `defeito`, `decisao-design`, `backend`, `artefato-harness`, `intencional`, `conteudo-dinamico`. `conteudo-dinamico` must name the fixture field that varies; without one it is a `defeito`. Explanations never alter expected values. A mismatch percentage alone is not a verdict.
5. Run convention checks (`npm run check:conventions -- <changed files>` if configured) and inspect dark-mode contrast directly on captures.

### Recheck Mode (Correction Rounds)

Given an existing bundle path and a correction summary, run only this fast loop (skip re-reading docs, Figma calls, or rewriting scenarios unless a selector broke):

1. `npm run visual:recheck -- <bundle>` (or `<bundle> <ids>` if additional scenarios were affected).
2. Read the printed JSON and inspect **only** images listed in `abrir[]`.
3. Classify `persiste` and `novas` items in `verdictDraft`, then run `npm run visual:verdict -- <verdictDraft> <bundle>`.
4. Return `qaFindings.status`, the bundle path, and any remaining `defeito` IDs.

**Attempt cap:** a ticket has at most **4 attempts** — the first capture plus 3 correction rounds. Do not start a fifth (harnesses with guards refuse it via `maxAttempts`); record what remains as `FAIL` or `BLOCKED` and never retry for a `PASS`.

### Optional Live-App Checks

For end-to-end flows requiring a real backend (create/edit/delete persistence, server validation), inspect `{dev-url}` using Playwright MCP, copy cited evidence images into `<bundle>/evidence/`, record them as `manual:` findings, run mutating flows last, and note changed data.

## Minimal Differences vs. Defects

- **Minimal (`minimas[]`):** imperceptible anti-aliasing, sub-pixel rounding, or font-hinting deltas that do not affect the requested outcome. Record in `minimas[]` (informational); they never fail QA and are never sent back for code fixes.
- **Never minimal (`defeito`):** missing/extra elements, wrong copy or counts, broken states, overflow/clipping, unreadable dark contrast, console errors, blocked/failed API mocks, duplicate errors, or missing evidence.

## Verdict & Finalization

Write the verdict JSON (`criteria`, `frames`, `diferencas`, `minimas`, `bloqueios`, `notes`) and run:

```bash
npm run visual:verdict -- <verdict.json> <bundle>
```

Always read `qaFindings.status` in `report.json` (not just the exit code): the CLI automatically downgrades an unevidenced `PASS` if evidence, a dark sibling, a declared Figma reference, or any classification is missing.

- **One bundle per ticket:** reuse the initial bundle via `QA_RUN_DIR=<bundle>` so correction rounds append `attempt-02`, `attempt-03`, etc.
- **Finalizing for delivery (once, after the final verdict):** `npm run visual:finalize -- <bundle>` prunes unlinked scratch files, preserves `findings.md`, `report.json`, `index.html`, `verdict.json`, `recheck-summary.json`, and linked images, and stages them (`git add -f`). Do not finalize until the final round completes.

Return: `status` (`PASS` / `FAIL` / `BLOCKED`), base ref/commit, bundle path, `findings.md` path, `index.html` path, and any remaining `defeito` items. New measurement traps go to the harness's learnings notes (e.g. `{qa-harness}/LEARNINGS.md`), if it keeps them.

## Done when

- `report.json` has a `qaFindings.status` written by the verdict command, and `nao-classificado` is zero.
- Every cited Figma frame maps to scenarios in `frames`, each with a dark sibling.
- The return names the status, the bundle path, `findings.md`, `index.html` and the open `defeito` ids.
