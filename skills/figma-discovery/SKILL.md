---
name: figma-discovery
description: "Discover and extract implementable design specs from Figma for a Vue 3 + PrimeVue + Tailwind frontend before writing code. Parses Figma URLs, queries whichever Figma MCP is available in the session, caches results in .figma-cache/, and maps raw values to existing PrimeVue/Tailwind design tokens. Use whenever a Figma URL or node reference is provided for new UI or a redesign."
argument-hint: "A Figma URL or node reference, and what component/page it targets"
---

# Figma Discovery

Extracts an implementable design spec from Figma **before** any component code is written or edited. Never guess colors, spacing, or structure from a screenshot alone: pull real node data through the Figma MCP, then translate it into the project's PrimeVue + Tailwind design tokens.

Output is a **discovery report**, not code. Hand it to `figma-refactor` (for existing UI) or `primevue-component-build` (for new UI).

## Prerequisites & Dependencies

- **Required:** A **Figma MCP server** available in the session. Identify it **by its tools, never by server name** (local developer sessions commonly use the remote OAuth Figma MCP; headless bots such as AzBrCodeAgent Worker use an API-key server like `figma-developer-mcp` with `FIGMA_API_KEY`).

| Capability | Remote Figma MCP (OAuth) | API-Key Figma MCP (`figma-developer-mcp`) |
|---|---|---|
| Confirm the frame | `get_metadata`, `get_screenshot` | `get_figma_data` with a shallow `depth` |
| Full node spec | `get_design_context` | `get_figma_data` (whole node) |
| Named variables | `get_variable_defs` | Not available |
| Image / asset export | `get_screenshot` | `download_figma_images` |

- **MCP selection:** use the Figma server that answers in this session, from the repository or the global config. One that needs sign-in counts as unavailable when another answers; in unattended runs (AzBrCodeAgent Worker: global, non-OAuth servers only) never request or wait for a login.
- If the server requires `create_session` first, call it. `download_figma_images`: `localPath` = the node's cache folder (relative to the repository root), file name `screenshot.png`, `pngScale` = the DPR QA will capture at (default 2). The server resolves `localPath` against its own image directory; if it refuses the path, say so instead of writing the PNG elsewhere.
- With the API-key server, `variables.json` cannot be produced and colors arrive as raw values: map them to tokens by value (Step 5) and list any unresolved color under **open questions**.
- No Figma server answers: stop and report it as `BLOCKED`, naming the call that failed — never proceed from a screenshot or memory, and never invent values. Installing or configuring a server is `frontend-tooling` scope.
- If the session cannot see images, say so in the report and work from the node spec only; never claim visual parity from `screenshot.png`.

## Project Context Discovery

1. Read [references/token-mapping.md](references/token-mapping.md) for the default Figma → PrimeVue/Tailwind token mapping rules.
2. Check if the repository defines project-specific frontend rules (e.g. `frontend-project.instructions.md`, `frontend.instructions.md`, `.claude/rules/frontend*.md`, or `AGENTS.md`) and locate the theme preset (e.g. `src/plugins/primevue-preset.ts`) and shared UI component folders. Project-specific token tables and paths always take precedence.
3. If the project keeps a docs folder or vault, check for prior Figma mappings for the target page/component (unless note paths were already supplied).

## Discovery Cache (Fetch Once Per Node)

Every node is pulled through Figma MCP **once** and reused across agents and correction rounds in `.figma-cache/<fileKey>/<nodeId-with-dashes>/` (should be git-ignored):

| File | Content |
|---|---|
| `discovery.md` | The discovery report from Step 8 |
| `design-context.md` | Raw node spec (`get_design_context` or `get_figma_data`) |
| `variables.json` | `get_variable_defs` output (omitted with API-key server) |
| `screenshot.png` | `get_screenshot` or image exported via `download_figma_images` |
| `meta.json` | `{ "url", "nodeId", "name", "fetchedAt", "server" }` — `server`: `oauth` or `api-key`, so a later reader (QA, a correction round) knows whether `variables.json` can exist |

- The layout is the same with either server; every later stage reads the folder without caring which server filled it.
- A missing `.figma-cache/` is normal (git-ignored, fresh clones): create it.
- Check the cache before calling Figma MCP. If `discovery.md` exists and the user has not indicated the design changed, reuse it and pull only missing child nodes.
- After Step 8, write the cache folder and pass its path downstream instead of pasting raw MCP output.
- Refresh (delete and re-fetch) only when the user says the Figma design changed or the cached node differs from the requested node.

## Procedure

1. **Parse the reference.** `figma.com/design/:fileKey/:fileName?node-id=:nodeId` → extract `fileKey` and convert `-` to `:` in `nodeId` (`12-345` → `12:345`). Branch URLs use the branch key. If given a bare node ID without a file URL, ask for the URL; never reuse a `fileKey` from an unrelated task.
2. **Confirm the target** with a lightweight frame check (`get_metadata`/`get_screenshot` or shallow `get_figma_data`) before pulling full context. Avoid `get_metadata` on giant full-page trees.
3. **Pull the real spec** with `get_design_context` or `get_figma_data`. Treat any generated code as a **reference**, never final production code.
4. **Resolve values.** Prefer `get_variable_defs` to resolve named Figma variables (hex values inside generated `var(--token,#hex)` fallbacks do not always reflect the active mode). Without `get_variable_defs`, map raw values and flag unresolved ones.
5. **Map to tokens** using the project's preset and [references/token-mapping.md](references/token-mapping.md), **by role** (a surface used as background vs. as text), never by number alone. If a value has no matching token, propose a mapping and flag it as **new mapping** (never invent or silently edit preset tokens). With the API-key server (no Figma variables), a raw color matches a token only when its hex **and** the role it plays on the frame both match the project's documented mapping; a color that matches no documented hex, or matches several roles, is an **open question** (a `lacunas` item of the delivery summary), never a guessed token. A mapping read this way is never recorded as *confirmed* — only `get_variable_defs` can confirm one.
6. **Check for existing components.** Search the project's shared UI components for an existing match (page header, filter bar, data table, metric card, dialog). Prefer reusing/extending over creating duplicates.
7. **Assets and data.** Map icons to equivalent `@lucide/vue` icons (`https://lucide.dev/icons`) and list the ones not yet registered, if the project keeps an icon registry. Export real raster/brand images to the project's assets/images folder. Separate static chrome from data-bound areas (rows, loading, empty, error, pagination): data comes from API services/composables, never Figma sample text. Name the endpoint you expect for each data-bound part — the feature loop of `frontend-development` needs it.
8. **Produce the hand-off report** (and save to `.figma-cache/<fileKey>/<nodeId>/discovery.md`):
   - Node ID, name, URL, cache folder path, and which server read it (`oauth` / `api-key`) — with `api-key`, say that colors were mapped by value without Figma variables
   - Mapped color tokens, spacing/sizing (Tailwind scale vs. arbitrary values), typography
   - **Layout table** — one row per auto-layout container: node, direction, gap, padding, and each child's sizing (Fixed width, Fill, Hug), so every container becomes one flex row or column
   - **Visible texts** — every text node of the frame (labels, buttons, placeholders, empty states), in order; each becomes an i18n key, never a hard-coded string
   - Icons (`@lucide/vue`, registered or to register) and exported image assets
   - Existing components to reuse/extend, PrimeVue components, and `pt` sections
   - Data-bound elements, expected endpoints, and required states (default, loading, empty, error)
   - Light/dark: whether the frame has a dark variant (QA needs one per state)
   - **New mappings** and **open questions** (anything ambiguous goes to the user, never silently decided)

## Rules

- Never fabricate Figma content; report failed MCP calls transparently.
- Never hardcode raw hex colors when a design token matches.
- Arbitrary Tailwind values (`w-[340px]`, `gap-[14px]`) are acceptable when Figma is off Tailwind's default scale.
- Never copy Figma-generated code verbatim.
- Re-derive `fileKey` and `nodeId` from the current request every time.
- Follow the design exactly. A deviation is an open question for the user, never a silent decision.

## Done when

- `.figma-cache/<fileKey>/<node>/discovery.md` exists with the layout table, the visible texts, the token map, the expected endpoints and the open questions; `meta.json` names the `server`.
- Every color in the report is a token or listed as a new mapping / open question.
