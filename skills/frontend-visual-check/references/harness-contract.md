# Visual QA Harness Contract

Reference for the Playwright visual QA harness (`{qa-harness}`, default `{app}/visual/`). Run all commands from the frontend app directory (`{app}`). The commands below use the default `visual:` prefix; when the app keeps a visual regression suite in `{app}/visual/` and the QA harness in its own folder (conventionally `{app}/visual-qa/` with `qa:*`), substitute that prefix — e.g. `npm run qa:compare`.

## Commands

| Command | Purpose |
|---|---|
| `npm run visual:compare -- <ids>` | Capture named scenarios and compare against base commit (`auto` = merge-base with default branch) |
| `VISUAL_BASELINE_REF=HEAD npm run visual:compare -- <ids>` | Compare uncommitted working-tree changes against `HEAD` |
| `npm run visual:recheck -- <bundle> [<ids>]` | Fast correction-round capture appended as `attempt-NN` on an existing bundle |
| `npm run visual:verdict -- <verdict.json> <bundle>` | Record QA verdict; regenerate `findings.md`, `report.json`, and offline `index.html` |
| `npm run visual:finalize -- <bundle>` | Prune scratch artifacts and stage final report + linked evidence (run once at delivery) |
| `npm run visual:ids -- <screen>` | Print comma-separated scenario IDs for a screen |
| `npm run visual:measure -- <ids> --sel "<css>" [--props a,b]` | Measure bounding boxes, computed styles, focus, and SVG glyph bounds |
| `npm run visual:crop -- <a.png> <b.png> x y w h [--scale 8]` | Zoomed side-by-side crop comparison of two screenshots |
| `npm run visual:attempt-diff -- <bundle> <id>` | Diff two attempts of the same scenario inside a bundle |
| `npm run visual:list` | List registered Playwright scenarios |
| `npm run visual:type-check` / `npm run visual:test` | Type-check and test the harness itself |
| `npm run check:conventions -- <files>` | Run frontend convention checks |

## Bundle Layout (`qa-results/<utc-timestamp>-<slug>/`)

- `index.html` — self-contained offline visual comparison report
- `report.json` — machine-readable results (`qaFindings.status` is authoritative: `PASS` / `FAIL` / `BLOCKED`)
- `findings.md` — generated human-readable QA findings (edit only via `visual:verdict`)
- `actual/attempt-NN/`, `comparison/attempt-NN/`, `baseline/`, `reference/`, `data/`

## Verdict JSON Shape

| Field | Content |
|---|---|
| `result` | Requested verdict (`PASS` / `FAIL` / `BLOCKED`; downgraded automatically if evidence is incomplete) |
| `base` | Base git ref and commit SHA |
| `criteria` | Per-requirement pass/fail mapping |
| `frames` | `{ "<figma node>": ["<scenario id>", …] }` — every cited Figma frame (dialog steps included) mapped to its scenarios; a frame without scenarios is `BLOCKED` |
| `diferencas[]` | Stable `id`, `scenario`, `element`/`selector`, `expected`, `actual`, `category`, `image` |
| `minimas[]` | Informational minor differences (anti-aliasing/sub-pixel) with rationale |
| `bloqueios` | Untested requirements, missing prerequisites, failed commands |
| `notes` | Additional context (e.g. live-app mutations, shell limits) |

## Recheck JSON Output

`visual:recheck` emits:
- `defeitos[]`: prior defects marked `resolvido` or `persiste`
- `novas[]`: newly introduced regressions
- `abrir[]`: minimal list of images worth inspecting
- `verdictDraft`: pre-populated draft JSON ready for classifying `persiste` / `novas` and passing to `visual:verdict`

## Determinism Defaults

Chromium, pinned `fixedNow` clock (`{qa-harness}/project.json`), UTC timezone, reduced motion, DPR 2 (or `DESKTOP_1X` for Figma-backed captures), external network requests and service workers blocked, all `/api/*` calls answered strictly by declared scenario mocks.

## QA Cycle Guards

The procedure in `frontend-visual-check` applies these rules in every harness; a harness with guards also enforces them mechanically:

- **Attempt cap:** at most 4 attempts per bundle (first capture + 3 correction rounds), configurable as `maxAttempts` in the harness project config.
- **Reference lock:** a reference PNG and the expected values of its `.figma.json` are read-only after their first capture; only `explanations` change.
- **Frame coverage:** every scenario with a `figmaNode` appears in the verdict's `frames`, and every frame in `frames` has a captured scenario.

If the installed harness does not know the `frames` field or the guards, keep the rules procedurally and say so in `notes`.
