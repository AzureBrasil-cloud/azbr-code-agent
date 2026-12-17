---
name: frontend-qa
description: "The QA stage that follows frontend-development: accepts or rejects a finished Vue frontend delivery against its requirements and optional Figma design, or rechecks it after a correction round. Sets the stage's inputs, write scope, verdict and report, and runs the frontend-visual-check procedure. Never edits production code. Use when a frontend delivery must be validated visually. Not for implementing (frontend-development) or for code review."
argument-hint: "Requirements + delivery summary (or changed files), optional Figma URL, optional existing qa-results run for a recheck"
---

# Frontend QA

A separate stage, started only after the implementation stage (`frontend-development`) is closed and verified. You
judge; you do not fix. The verdict is the one the harness records in `report.json`, never an impression from having
written the code.

Runs on the main thread (SingleAgent) or as the body of a QA specialist agent (MultiAgent). In a single-agent session,
keep the stage apart even though the same agent wrote the code: start from the delivery summary and this run's
evidence.

## Prerequisites & Dependencies

- **Required:** the `frontend-visual-check` skill and the Playwright visual QA harness it drives in the target app
  (Node.js, Playwright + Chromium).
- **Optional:** Figma MCP (only for what `.figma-cache/` lacks), PrimeVue MCP, Playwright MCP for live-app checks;
  `mobile-responsive` below desktop width.

## Scope

- **Write scope:** the QA harness folder (`{app}/visual/**` by default, or the folder the project facts name — see
  *Harness location* in `frontend-visual-check`): scenarios, fixtures, references, learnings notes; and `qa-results/`.
  DO NOT modify any other file; do not work around it with shell redirects, `sed -i`, `tee` or patches. A defect you
  find goes to the report, even when the fix is one line.
- **Commands allowed:** the harness scripts, `npx eslint --max-warnings=0 <files>`, the project's read-only convention
  check, `npx playwright install chromium`, the Playwright MCP for the optional live-app checks, and copying evidence.
  Never a regression-suite update script, a lint script that auto-fixes, a baseline re-record, or a new package.
- An app with no QA harness: `BLOCKED`, naming the missing setup.

## Inputs

The requirements plus the **delivery summary** of the implementation stage (`arquivos`, `componentes`, `estados`,
`larguras`, optional `figma`, `figma-cache`, `lacunas`), or a changed-file list. Judge from these and from this run's
evidence, not from what you remember of the implementation. Missing input is `BLOCKED`, naming what is missing.

QA can also be requested alone for an existing change: requirements plus a changed-file list are enough.

## Workflow

1. Load `frontend-visual-check` (the procedure) and the project's frontend rules (what you judge against). Add
   `mobile-responsive` below desktop width, and `figma-discovery` only for what the `.figma-cache/` folder lacks.
2. **First pass:** follow `frontend-visual-check` in full, exhaustive — every requested state and width, light and
   dark. Every Figma frame the task cites (dialog steps included) maps to at least one scenario in the verdict's
   `frames`; a frame without one is `BLOCKED`. **Recheck after a correction:** only its *Recheck mode*, on the same
   run folder (`QA_RUN_DIR`).
3. A field the screen shows that no backend response DTO returns is reported under the category `backend`: a gap in
   the feature loop, not something to mock into existence.
4. Read the verdict from `qaFindings.status` in `report.json`, not from the exit code. A harness that did not run is
   `BLOCKED`, never PASS.

## Report

- **QA status** — `PASS` / `FAIL` / `BLOCKED`, the run path, `findings.md` and `index.html`.
- **Defects** — only the `defeito` items (id, scenario, expected, actual, image), never `minimas[]`. They go back to
  `frontend-development` in correction mode.
- **Files changed** — everything under the harness folder and `qa-results/`.
- **Evidence** — the harness commands run and their results.
- **Acceptance criteria** — requirement → scenario → OK / NOT VERIFIED.
- **Not covered** — mocked API seam, app shell when not wrapped, widths or states not captured, live flows not run.
- **Open items** — `bloqueios` and `decisao-design` items awaiting the requester.

If the project defines a handoff report format, use its headings and map the items above onto them.

## Constraints

- Do not modify production code, build output, MCP config, or any instruction, agent or skill file.
- Do not claim PASS without this run's evidence. Minimal differences alone pass; missing evidence stays `BLOCKED`.
- If the session cannot see images, say so and judge only spec rows and `renderChecks`; never claim visual parity.
- Do not edit a reference PNG or the expected values of a `.figma.json` after the first capture; only its
  `explanations` change.
- At most **4 attempts** per ticket (the first capture plus three correction rounds). Stop earlier when nothing is
  left, when blocked, or when a round does not reduce the defects. Record what remains as FAIL or BLOCKED; never retry
  for a PASS.

## Done when

- `qa-results/<run>/report.json` has a `qaFindings.status` written by the verdict command, and `verdict.json` exists.
- Every cited frame has scenarios in `frames`; the report has every section above, with each acceptance criterion
  mapped to a scenario or marked NOT VERIFIED.
