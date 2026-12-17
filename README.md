# AzBrCodeAgent Skills & Tools

A consolidated, customer-ready pack of **self-contained AI skills and helper tools** from AzureBrasil for teams using **AzBrCodeAgent** — usable locally in your AI coding assistant (GitHub Copilot, Claude Code, OpenCode, Codex) and autonomously through the **AzBrCodeAgent Worker**.

Every skill in [`skills/`](skills/) is standalone: you can copy a single folder or install a whole category into any repository without depending on the internal layout of any other project.

## Repository Structure

```text
.
├── skills.json                  # Machine-readable catalog & dependency metadata
├── skills/                      # Self-contained skills (copy any folder standalone)
│   ├── azbr-code-agent-flow/    # Operate AzBrCodeAgent tickets, Grills & PR reviews in Azure DevOps
│   ├── azbr-code-agent-debugger/# Operate & observe Worker/Dashboard hosts: install, status, logs, items (local / SSH)
│   ├── azure-explore/           # Read-only Azure inspection via Azure CLI (az) + Microsoft Learn
│   ├── agent-mode-migration/    # Switch a repository between MultiAgent and SingleAgent
│   ├── grilling/                # Design-tree requirements interview in rounds
│   ├── domain-modeling/         # Glossary (CONTEXT.md) + ADRs (docs/adr/)
│   ├── grill-with-docs/         # Combined interview + inline CONTEXT.md & ADR authoring
│   ├── task-planner-single-agent/ # Sequential task decomposition (SingleAgent mode)
│   ├── task-planner-multi-agent/  # Specialist-routed task decomposition (MultiAgent mode)
│   ├── create-devops-ticket/    # Self-contained backend/full-stack Azure DevOps ticket draft
│   ├── frontend-development/    # Implementation stage entry point: workflow, feature loop, verification, correction mode
│   ├── frontend-tooling/        # Front-end platform: deps, Vite/TS config, verify, harness prereqs, MCP per host
│   ├── figma-discovery/         # Extract Figma design specs into .figma-cache/
│   ├── figma-refactor/          # Read-only delta plan: existing Vue UI vs. Figma discovery
│   ├── primevue-component-build/# Build Vue 3 SFCs with PrimeVue 4, Tailwind v4 & Lucide
│   ├── echarts-chart-build/     # Tree-shaken, theme-aware ECharts components
│   ├── mobile-responsive/       # Tablet & phone responsive layouts
│   ├── legacy-ui-migration/     # Screen-by-screen migration off Bootstrap / Webpixels / PrimeIcons
│   ├── frontend-qa/             # QA stage: verdict, write scope & 3-round cap (runs frontend-visual-check)
│   ├── frontend-visual-check/   # Playwright visual QA & offline comparison report
│   └── create-frontend-devops-ticket/ # Frontend ticket (+ optional Azure DevOps publish) + implement/QA/fix loop
└── tools/
    ├── install.py               # Cross-platform CLI: list, check prerequisites, install, validate
    ├── mcp/                     # Ready-to-use MCP templates (local IDE + headless Worker)
    └── templates/               # Optional non-secret project config templates
```

## Quick Start

### 1. Check prerequisites on your machine

```bash
python3 tools/install.py check
```

This checks available CLIs (`az`, `az devops` extension, `ssh`, `jq`, `curl`, `node`, `npx`, `git`, `copilot`) and shows which skills are immediately ready vs. which need additional tools or MCP servers.

### 2. List available skills

```bash
python3 tools/install.py list
```

### 3. Install skills into a repository (or user profile)

Install **all skills** for GitHub Copilot (which AzBrCodeAgent Worker reads from `.github/skills/`):

```bash
python3 tools/install.py install --target /path/to/your-repo --host copilot
```

Install only **frontend** skills for **all hosts** (Copilot, Claude Code, OpenCode, Codex):

```bash
python3 tools/install.py install --target /path/to/your-repo --category frontend --host all
```

Install specific **operations** skills into your local Claude Code workspace:

```bash
python3 tools/install.py install \
  --target /path/to/your-workspace \
  --host claude \
  --skills azbr-code-agent-flow,azbr-code-agent-debugger,azure-explore
```

Preview changes without writing files by adding `--dry-run`.

| `--host` | Target folder inside `--target` | Works with |
|---|---|---|
| `copilot` | `.github/skills/<skill>/` | GitHub Copilot (VS Code & CLI), **AzBrCodeAgent Worker** |
| `claude` | `.claude/skills/<skill>/` | Claude Code, Claude Desktop |
| `opencode` | `.opencode/skills/<skill>/` | OpenCode |
| `codex` | `.agents/skills/<skill>/` | OpenAI Codex & Agent Skills standard |
| `all` | All four directories above | Multi-client teams |

You can also simply copy any `skills/<name>/` folder by hand — no build step is required.

## Skill Catalog & Requirements

### Operations & Diagnostics

| Skill | Use for | Environment | Required / Optional Dependencies |
|---|---|---|---|
| [`azbr-code-agent-flow`](skills/azbr-code-agent-flow/SKILL.md) | Start/answer Grills, approve plans, trigger coding (`Ready`), request PR reviews, unstick `Error` items (single or batch) | Local interactive | **Required**: Azure DevOps MCP (`@azure-devops/mcp` + Node.js/`npx`) **or** Azure CLI (`az` + `azure-devops` extension) |
| [`azbr-code-agent-debugger`](skills/azbr-code-agent-debugger/SKILL.md) | Install/upgrade help and diagnosis of Worker/Dashboard hosts: status, license states & error codes, logs, ticket/PR review/grill folders, recorded runs and errors, Copilot CLI sessions | Local interactive | **Required**: Local shell or `ssh`. **Optional**: `jq`, `curl`, `sqlite3` |
| [`agent-mode-migration`](skills/agent-mode-migration/SKILL.md) | Switch a repository between MultiAgent (custom agents) and SingleAgent (skills on the main thread), in either direction, across all four hosts | Local or Worker | None |
| [`azure-explore`](skills/azure-explore/SKILL.md) | Read-only inspection of live Azure resources correlated with official Microsoft documentation | Local or Worker | **Required**: Azure CLI (`az`, signed in with read-only RBAC). **Optional**: Microsoft Learn MCP |

### Design & Planning

| Skill | Use for | Environment | Required / Optional Dependencies |
|---|---|---|---|
| [`grilling`](skills/grilling/SKILL.md) | Stress-test requirements and design decisions in structured rounds before coding | Local interactive | None |
| [`domain-modeling`](skills/domain-modeling/SKILL.md) | Maintain ubiquitous domain glossary (`CONTEXT.md`) and ADRs (`docs/adr/`) | Local or Worker | None |
| [`grill-with-docs`](skills/grill-with-docs/SKILL.md) | Combined design-tree interview + inline `CONTEXT.md` & `docs/adr/` creation (user-invoked) | Local interactive | None |
| [`task-planner-single-agent`](skills/task-planner-single-agent/SKILL.md) | Break complex tasks into sequential subtasks for one agent on the main thread (`SingleAgent`) | Local or Worker | None |
| [`task-planner-multi-agent`](skills/task-planner-multi-agent/SKILL.md) | Break complex tasks and route subtasks to discovered specialist agents (`MultiAgent`) | Local or Worker | None |
| [`create-devops-ticket`](skills/create-devops-ticket/SKILL.md) | Draft a self-contained backend/full-stack ticket (`ticket-<slug>.md`) for AzBrCodeAgent or engineers | Local interactive | **Optional**: Azure DevOps MCP / `az devops` (for publishing) |

### Frontend Development (Vue 3 + PrimeVue 4 + Tailwind v4 + Lucide + ECharts)

Frontend work runs as two separate stages: **implementation** (`frontend-development`, which loads the build skills) and **QA** (`frontend-qa`, which runs `frontend-visual-check`), with at most three correction rounds and a final code review. The implementation stage never runs QA; the QA stage never fixes code; neither invokes the other — the orchestrator (ticket, plan or person) passes the artifacts. Tooling changes (dependencies, config, MCP) belong to `frontend-tooling`. Every frontend skill ends with a **Done when** block naming the evidence that closes it.

| Skill | Use for | Environment | Required / Optional Dependencies |
|---|---|---|---|
| [`frontend-development`](skills/frontend-development/SKILL.md) | Entry point of the implementation stage: baseline, two analogs, feature loop (endpoint per displayed state), verification with golden-path walk, delivery summary, correction mode after QA; bundles a frontend review checklist | Local or Worker | **Required**: Node.js. Loads the build skills below per part |
| [`frontend-tooling`](skills/frontend-tooling/SKILL.md) | Front-end platform: dependencies and upgrades, Vite/TypeScript config, verify script and convention checker, QA harness prerequisites, host integration, MCP declarations per AI host, legacy library retirement | Local or Worker | **Required**: Node.js/npm. **Optional**: Playwright + Chromium |
| [`figma-discovery`](skills/figma-discovery/SKILL.md) | Extract Figma node specs & screenshots into `.figma-cache/` and map to design tokens | Local or Worker | **Required**: Figma MCP (OAuth remote for local, `figma-developer-mcp` + `FIGMA_API_KEY` for headless Worker) |
| [`figma-refactor`](skills/figma-refactor/SKILL.md) | Read-only comparison and delta plan between existing UI and a Figma discovery report | Local or Worker | **Optional**: `.figma-cache/`, Node.js (`npm run legacy:report`) |
| [`primevue-component-build`](skills/primevue-component-build/SKILL.md) | Build/restyle Vue 3 SFCs with PrimeVue 4, design tokens, Tailwind v4, and Lucide | Local or Worker | **Required**: Node.js, PrimeVue MCP (`@primevue/mcp`) |
| [`echarts-chart-build`](skills/echarts-chart-build/SKILL.md) | Build tree-shaken, theme-aware ECharts components | Local or Worker | **Required**: Node.js, `echarts` in target app |
| [`mobile-responsive`](skills/mobile-responsive/SKILL.md) | Tablet and phone responsive layouts and touch-target verification | Local or Worker | None (optional Playwright visual harness) |
| [`legacy-ui-migration`](skills/legacy-ui-migration/SKILL.md) | Screen-by-screen removal of Bootstrap, Webpixels, and PrimeIcons | Local or Worker | **Optional**: Node.js (`legacy-baseline.json` / `check-conventions`) |
| [`frontend-qa`](skills/frontend-qa/SKILL.md) | QA stage after implementation: inputs, write scope, PASS/FAIL/BLOCKED verdict, report, 3-round correction cap; never edits production code | Local or Worker | **Required**: `frontend-visual-check` + its harness. **Optional**: Figma, PrimeVue, Playwright MCPs |
| [`frontend-visual-check`](skills/frontend-visual-check/SKILL.md) | Playwright visual comparison (`previous × current × Figma`) and offline report | Local or Worker | **Required**: Node.js, Playwright + Chromium, visual harness scripts. **Optional**: Figma, PrimeVue, Playwright MCPs |
| [`create-frontend-devops-ticket`](skills/create-frontend-devops-ticket/SKILL.md) | Draft a versioned frontend-only ticket (`ticket-frontend-<slug>.md`, tickets folder) with a feature-loop table and a bounded `frontend-development` → `frontend-qa` → fix cycle closed by a code review; optionally publish to Azure DevOps | Local interactive | **Optional**: Figma MCP, PrimeVue MCP, Azure DevOps MCP / `az devops` |

## Switching Execution Mode (MultiAgent ↔ SingleAgent)

Install [`agent-mode-migration`](skills/agent-mode-migration/SKILL.md) in the repository (`--skills agent-mode-migration --host all`), then run one prompt, locally or as an AzBrCodeAgent ticket:

```text
Use the agent-mode-migration skill to migrate this repository to SingleAgent.
```

```text
Use the agent-mode-migration skill to migrate this repository to MultiAgent.
```

The skill inventories every host, shows the agent ↔ skill mapping for approval (in a Worker ticket it goes to the delivery summary), migrates agents, skills, root instructions, the task planner and every routing reference, and verifies the result. Afterwards, set the same mode on the Worker (`Copilot__AgentExecutionFlow=SingleAgent` or `MultiAgent` in its `.env`) and restart it: the repository and the Worker must run the same mode.

## MCP Configuration

See [`tools/mcp/README.md`](tools/mcp/README.md) for copy-paste MCP templates covering:

- **Local developer machines** (VS Code, Claude Code, Copilot CLI, OpenCode, Codex)
- **Headless AzBrCodeAgent Worker hosts** (API-key Figma server + global PrimeVue server, preventing workspace shadowing)
- **Capability-based discovery** — skills identify MCP servers by exposed tools, never by hard-coded server names

## Optional Configuration Templates

- [`tools/templates/azbr-projects.example.json`](tools/templates/azbr-projects.example.json): optional non-secret registry mapping your project names to Azure DevOps org/project/team/repo and Worker host details for `azbr-code-agent-flow` and `azbr-code-agent-debugger`.
- [`tools/templates/frontend-project.instructions.md`](tools/templates/frontend-project.instructions.md): optional project-facts sheet for frontend repositories (app folder, dev URL, locales, Figma file keys). All frontend skills work standalone without it and automatically honor it if present.

## Security & Safety Guarantees

- **No secrets in skills or templates.** Operational skills never print `.env` values, tokens, PATs, or license private files (`license/installation.json`, `license/refresh-token`).
- **Observe first, confirm before changing.** `azure-explore` is read-only. `azbr-code-agent-debugger` reads freely, but runs any change on a host (start/stop/restart, install steps) only after you confirm the exact command; it never touches `license/`, never reads secrets, and never accepts tokens in chat.
- **Explicit confirmation before external writes.** `azbr-code-agent-flow` summarizes every Azure DevOps comment, tag swap, and PR label change before applying it.

## Validating This Repository

```bash
python3 tools/install.py validate
```

Verifies every skill's `SKILL.md` frontmatter, checks that all local markdown links resolve inside their own skill directory, and ensures no private/internal identifiers leak into customer-facing files.
