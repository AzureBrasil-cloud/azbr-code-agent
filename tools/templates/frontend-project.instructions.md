---
applyTo: "app/**"
---

# Frontend Project Facts (Optional Template)

<!-- Optional project configuration file. Copy to `.github/instructions/frontend-project.instructions.md`
     (or `.claude/rules/frontend-project.md`) and fill in your project's specifics.
     All frontend skills work standalone without this file and automatically honor it when present. -->

## Project Facts

| Fact | Value |
|---|---|
| App folder (`{app}`) | `app/` *(update `applyTo` above if different)* |
| Live app URL (`{dev-url}`) | `http://localhost:5173` |
| How the app starts locally | `npm run dev` in `{app}` |
| Build verification command | `npm run verify` *(or `npm run type-check && npm run build`)* |
| Backend build after DTO changes | `none` *(or e.g. `dotnet build`)* |
| Locales (`{locales}`) | `en-US`, `pt-BR`, `es-ES` (default `en-US`) |
| Business timezone for dates | `UTC` |
| Figma file(s) | `<file name / URL>` |
| Ticket system | `<Azure DevOps org + project, or local ticket-frontend-*.md>` |
| Tickets folder (versioned `ticket-frontend-*.md`) | `docs/tickets/` *(or repository root)* |
| Visual regression suite (owned by `frontend-development`) | `none` *(or e.g. `{app}/visual/` — `npm run visual` / `npm run visual:update`)* |
| Visual QA harness folder (`{qa-harness}`, owned by `frontend-qa`) | `{app}/visual/` *(use `{app}/visual-qa/` when the regression suite already lives in `visual/`)* |
| Visual QA script prefix (`{qa}`) | `visual` *(→ `npm run visual:compare`; use `qa` → `npm run qa:compare` with `visual-qa/`)* |
| Convention / legacy check | `none` *(or e.g. `npm run check:conventions`)* |
| Docs / knowledge folder | `none` *(or path)* |

## Shared Project Building Blocks

List any project-specific wrappers, composables, or formatters that should be reused before creating new ones:

| Piece | Purpose |
|---|---|
| *(example)* `src/shared/ui/components/collection/PageHeader.vue` | Page title, description, primary action |

## Legacy UI Libraries (Optional)

Set to `none` if your project does not ship legacy UI libraries; otherwise list libraries being retired screen-by-screen (e.g., Bootstrap, Webpixels, PrimeIcons) and whether `legacy-baseline.json` is enabled.

## Project-Specific Rules

Add any project-specific constraints not covered by the default frontend skills (or `none`).
