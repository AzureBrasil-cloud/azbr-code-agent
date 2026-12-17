---
name: frontend-tooling
description: "Owns the front-end platform of a Vue 3 + PrimeVue 4 + Tailwind v4 app: dependencies and upgrades, Vite and TypeScript config, the verify script and convention checker, the visual QA harness prerequisites, how the backend host serves the bundle, MCP server declarations per AI host, and retiring a legacy UI library. Use for installs, upgrades and configuration — not component work (frontend-development) or QA scenarios (frontend-qa)."
argument-hint: "The tooling, dependency, host-integration or MCP change"
---

# Frontend Tooling

Owns the **front-end platform**: the app's dependency set, build and type-check configuration, verification scripts,
the QA harness prerequisites, the host integration and the MCP servers. It does **not** restyle components
(`frontend-development`) and does not write QA scenarios (`frontend-qa`). The other frontend stages report missing
tooling as a `lacunas` item for this skill instead of installing or reconfiguring anything themselves.

## Prerequisites & Dependencies

- **Required:** Node.js + npm in the target app (`{app}`); git.
- **Optional:** Playwright + Chromium (QA harness), the backend build tool when the host serves the bundle.

## Project Context Discovery

Read the project's frontend rules (`frontend-project.instructions.md`, `frontend.instructions.md`, `AGENTS.md`), the
app's `package.json`, lockfile, `vite.config.*`, `tsconfig*.json`, the CSS entry file and the MCP config files of every
AI host the repository uses. Project rules win over this skill.

## Target stack (propose anything else to the user)

```bash
cd {app}
# runtime
npm i vue vue-router pinia vue-i18n primevue @primeuix/themes @lucide/vue
npm i echarts                      # only if the app has charts
# build
npm i -D vite @vitejs/plugin-vue typescript vue-tsc @types/node
npm i -D tailwindcss @tailwindcss/vite tailwindcss-primeui
# visual QA harness (used by frontend-qa)
npm i -D @playwright/test pixelmatch pngjs @types/pngjs
npx playwright install chromium
```

- Icons: `@lucide/vue` only (`lucide-vue-next` is deprecated). No new icon font.
- Tailwind v4 is CSS-first: the CSS entry starts with `@import "tailwindcss"; @import "tailwindcss-primeui";`, there is
  no `tailwind.config.js`, and the QA harness folder is excluded from the shipped CSS (`@source not "<harness folder>";`).
- PrimeVue is registered once in the app bootstrap with the project preset (`definePreset`); its `darkModeSelector`
  matches the app's dark-mode class/attribute.
- `package.json` scripts: `dev`, `build`, `verify` (type-check + convention check + build, when the project has a
  checker), and the QA harness set (`visual:*` or `qa:*`). **Never wire the QA harness scripts into `build` or
  `verify`.**

## Dependency and config changes

- Keep existing version ranges unless the user asks. After any change run `npm install`, the verification script and,
  for harness dependencies, the harness type-check. Say whether the lockfile changed and keep it in sync with
  `package.json`.
- Never add a state manager, second router, component library, CSS framework or icon set on your own initiative:
  propose it.
- Keep the bundle output contract the backend host relies on (output folder, base path, fallback route) stable; read
  how the host serves the SPA before touching `vite.config.*`.

## MCP servers (one declaration per AI host)

| File | Host | Root key |
|---|---|---|
| `.mcp.json` | Claude Code | `mcpServers` |
| `.vscode/mcp.json` | VS Code / Copilot | `servers` |
| `opencode.json` | OpenCode | `mcp` |
| `.codex/config.toml` | Codex | `mcp_servers` |

- Any server added to one host's file is mirrored in the others the repository uses.
- **PrimeVue MCP:** register it globally on each machine (and on the AzBrCodeAgent Worker) rather than in a
  workspace file whose entry could shadow the global one.
- **Figma MCP:** the remote OAuth server for interactive use; the API-key server (`figma-developer-mcp` with
  `FIGMA_API_KEY`) only globally on headless hosts — never a key or secret in the repository.
- **Playwright MCP:** optional, for live-app checks; keep its profile/output folders git-ignored.

## Retiring a legacy UI library

Only when the legacy report marks the library at zero usages. Follow `legacy-ui-migration` step 6: remove the entry
points and packages, run the verification script, ask for a QA pass on migrated screens (and for the `frontend-qa`
stage to drop the library from the harness setup), and lower or remove the legacy baseline. While legacy CSS is still
loaded, prefer importing it into a low cascade layer (`@layer legacy` declared before Tailwind's layers) so utilities
and PrimeVue win without `!important`.

## Constraints

- Do not restyle components or change `pt` / utility styling (`frontend-development`).
- Do not edit QA scenarios or `qa-results/` (`frontend-qa`).
- Do not commit `node_modules/`, build output the host generates, or secrets.

## Output

Packages installed or changed (with versions), files created or modified, the verification result, whether the
lockfile changed, and the state of every MCP config file touched.

## Done when

- The verification script passes and the lockfile matches `package.json`.
- Every MCP config file the repository uses is in the state the report names, with no secret committed.
