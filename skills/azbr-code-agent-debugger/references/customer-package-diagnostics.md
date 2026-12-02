# AzBrCodeAgent Customer Package — Diagnostics Reference

Self-contained reference for diagnosing customer installations of **AzBrCodeAgent Worker** and **Dashboard**.

---

## 1. Customer Package Layout

### Platform folder (where the package was unzipped)

```text
<platform-folder>/
├── .env                          ← Instance configuration (SECRETS: read allowlisted keys only!)
├── .env.example
├── activate.sh / activate.ps1
├── start.sh / start.ps1          ← Supports --worker-only / --dashboard-only (-WorkerOnly / -DashboardOnly)
├── stop.sh / stop.ps1
├── restart.sh / restart.ps1
├── status.sh / status.ps1        ← Read-only: Worker status, License state, Dashboard status
├── .pids/
│   ├── worker.pid
│   └── dashboard.pid
├── logs/
│   ├── worker-console.log        ← Startup output & early crashes (Windows also worker-console.err.log)
│   └── dashboard-console.log     ← Dashboard startup output (Windows also dashboard-console.err.log)
├── app/
│   ├── Worker/AzBrCodeAgent.Worker(.exe)
│   └── Dashboard/AzBrCodeAgent.Dashboard(.exe)
└── teams/                        ← Optional Teams app manifest & icons
```

### Workspace folder (`Workspace__Dir` from `.env`)

```text
<Workspace__Dir>/
├── azbrcodeagent.db              ← Default SQLite DB (when ConnectionStrings__DefaultConnection is empty)
├── logs/
│   ├── AzBrCodeAgent.Worker/app-YYYYMMDD.log     ← Daily Serilog (7-day retention)
│   └── AzBrCodeAgent.Dashboard/app-YYYYMMDD.log  ← Daily Serilog (7-day retention)
├── license/
│   ├── state.json                ← Read ONLY: state, installationId, leaseExpiresAtUtc, updatedAtUtc, lastError
│   ├── installation.json         ← NEVER READ
│   └── refresh-token             ← NEVER READ
├── working-tree/<Project>/<Team>/<ticketId>/
│   ├── ticket.txt, complexity.txt, plan.md, plan.html, implementation.html, *-gh-copilot.log
│   └── src/                      ← Target git clone on branch AzBrCodeAgent/<ticketId> (deleted at PrCreated)
├── code-review/<Project>/<Team>/<prId>/
│   ├── diff.md, review*.html, comments*.json, CodeReview*-gh-copilot*.log
│   └── src/                      ← Deleted at ReviewCompleted
└── grill/<Project>/<Team>/<grillId>/
    ├── grill-round/summary, derived-tickets/, Grill*-gh-copilot.log
    └── src/                      ← Branch AzBrCodeAgent/grill-<id> (deleted at GrillTicketsCreated)
```

Note: Spaces in Azure DevOps project and team names are normalized to `-` in workspace folder paths.
Warning: `Workspace__Dir` **must** be an absolute path — Worker runs from `app/Worker` and Dashboard from `app/Dashboard`, so a relative path resolves to two different directories!

---

## 2. Licensing States & Error Codes

### States (`license/state.json` → `state`)

| State | Behavior | Operator action |
|---|---|---|
| `Unactivated` | Worker refuses to start | Run `./activate.sh` (or `.\activate.ps1`) with an Activation Token |
| `WaitingForLease` | Retrying every 30 s. If `LeaseAlreadyActive`, retries up to 6 min then stops (expected on Windows after `stop` or after a crash). If License Server unreachable, retries indefinitely. | Wait up to 6 min; verify no duplicate copy of the workspace is running; check network to `codeagent.azurebrasil.cloud:443`. |
| `Authorized` | Healthy, polling Azure DevOps every ~60 s | None |
| `Degraded` | Cannot reach License Server; finishes current work, stops picking new work after a few minutes, recovers automatically when reachable | Check DNS, proxy (`HTTPS_PROXY`), and firewall to `https://codeagent.azurebrasil.cloud` (port 443). |
| `Denied` | Worker stops (revoked, expired, or customer disabled) | Contact AzureBrasil. After extension/re-enable: `start`. After revocation: License Replacement. |
| `Locked` | Worker stops; credentials cannot be renewed | Request License Replacement from AzureBrasil (stop Worker → `rm -rf <Workspace__Dir>/license` → `activate` with new token → `start`). |

### Critical pre-restart log warnings (DO NOT RESTART first!)

| Worker log line | Action |
|---|---|
| `Refresh Token not sent again for installationId ...` | **Do not restart** — restarting can Lock the Installation. Contact AzureBrasil first. |
| `Could not store the new Refresh Token in ...` | Fix folder permissions or free disk space on `<Workspace__Dir>/license/` **before** restarting. |

### Error Code GUIDs (`lastError.code`)

| Code | Name | Effect | Action |
|---|---|---|---|
| `acb32a1d-74c2-4084-9e03-6dfc61111817` | `ActivationTokenInvalid` | `activate` fails | Re-check pasted token or request a new Activation Token from AzureBrasil |
| `dbb33fd2-fd0f-4297-9f2d-fb00673e3842` | `InstallationIdConflict` | `activate` fails | Retry `activate`; contact AzureBrasil if repeated |
| `6615ec1b-dc81-46a8-a2b3-1c36134841e9` | `LicenseRevoked` | `Denied` (stops) | License Replacement with AzureBrasil |
| `20dc8418-c7d1-4eb7-bc0e-9200432d6d56` | `LicenseExpired` | `Denied` (stops) | Renew with AzureBrasil, then `start` |
| `632d5ff4-c9d1-43ae-8554-b26f71221132` | `CustomerDisabled` | `Denied` (stops) | Contact AzureBrasil; after re-enabling, `start` |
| `2dca699d-6a76-4d68-ad8d-a41193c06590` | `RefreshTokenInvalid` | `Locked` (stops) | License Replacement |
| `04cbc1f3-9b23-4d83-a70c-a8aa7f783614` | `RefreshTokenExpired` | `Locked` (30d offline) | License Replacement |
| `95958048-5913-4e9c-a300-48e5338c08f1` | `RefreshTokenReuseDetected` | `Locked` (duplicate copy ran) | Stop all copies of the workspace, then License Replacement |
| `e7ecd5c6-e1de-4619-9581-79f12da94f30` | `InstallationLocked` | `Locked` (stops) | License Replacement |
| `fc2389d6-0327-4e22-90f3-0e428052aae5` | `LeaseAlreadyActive` | `WaitingForLease` (≤6 min) | Wait 6 min; confirm only one instance uses this workspace |
| `79cbd0b8-dd3e-4a80-b956-d0f4d7990c8e` | `RateLimited` | Auto-retries | Wait a minute for `activate`; otherwise automatic |
| `96128cb9-e2d0-4819-8fab-1b9773d59aaf` | `Unexpected` | `Degraded` (auto-retries) | Contact AzureBrasil if lasting > 1 hour |
| `25719ddf-9106-4463-ba91-03a1b5eae88b` | `AccessTokenInvalid` | Renews & retries | If stopped, `start`; contact AzureBrasil if recurring |
| `6b142ee1-cb1d-4f74-9e86-dd3846de89de` | `LeaseSessionSuperseded` | Re-acquires lease | If repeating, check for another running copy of the same workspace |

---

## 3. Common Failure Signatures

| Symptom / Log Evidence | Root Cause | Recommended Fix (Operator) |
|---|---|---|
| `status`: `stale PID file` + `last reboot` after last log entry | Host rebooted without boot service (or process killed) | Run `./start.sh` (or configure systemd / LaunchDaemon / Task Scheduler) |
| `start` fails: Worker missing or not executable | Incomplete unzip or missing `+x` bit | `chmod +x *.sh app/Worker/AzBrCodeAgent.Worker app/Dashboard/AzBrCodeAgent.Dashboard` |
| macOS kills Worker immediately / "developer cannot be verified" | macOS Gatekeeper quarantine attribute | `xattr -dr com.apple.quarantine <platform-folder>` |
| Console log: `Configuration key 'Azure:DevOps:Org' is not set.` | Missing required `.env` key (`:` maps to `__`) | Populate required key in `.env` and run `start` |
| Console log: `Not activated: run activate first` | Workspace never activated or wrong `Workspace__Dir` | Verify `Workspace__Dir` or run `activate` |
| `fatal: Object reference not set to an instance of an object` + `could not read Username for 'https://dev.azure.com/...'` | **Git Credential Manager 3.x** installed instead of **2.8.0** | Uninstall GCM 3.x and install GCM **2.8.0** (`v2.8.0` release); verify `git credential-manager --version` starts with `2.8.0` |
| `could not lock config file .git/config` or `index.lock` | Stale git lock in `<item>/src/.git/` | Verify no git/Worker process is using that folder, then remove the stale `.lock` file |
| Ticket step repeats every minute with same `[ERR]` | Transient/config error before `Error` transition | Remove trigger tag in Azure DevOps, fix underlying error in log, re-apply trigger tag |
| `not trusted` or `Unknown tool name in the tool allowlist` in `*-gh-copilot.log` | Copilot CLI folder trust or tool/MCP allowlist mismatch | Verify Copilot CLI config & MCP allowlists for the Worker OS user |
| `MCP server connection failed` or `Browser-based OAuth required` (HTTP 401) in Copilot log | Workspace `.mcp.json` shadowing global MCP or OAuth server used headlessly | Harmless when another server of the same type answers (e.g. repo `figma-mcp` "needs sign-in" while global `figma` works): skills pick the one that answers. Act only when no server of that type answers: configure an API-key server globally in `~/.copilot/mcp-config.json`, and remove install-dependent servers that shadow it from `.mcp.json` |
| Dashboard: `"The database is not ready: start the Worker first."` or Logs disabled while Worker runs | DB not initialized yet, SQL connection error, or relative `Workspace__Dir` | Start Worker once; ensure `Workspace__Dir` is an **absolute** path and restart |
| Dashboard exits within 5 s naming `Dashboard__Port` | Port already in use by another Dashboard/process | Assign a unique `Dashboard__Port` per installation and `restart` |
| Teams: `No Teams found via Microsoft Graph` / `Channel '<name>' not found` / `401` / `403` | Missing Graph permissions/admin consent, app not installed in channel, expired secret, or non-unique channel name | Verify Teams App Registration permissions, channel installation, unique channel name, and secret expiry |
| Disk near full (`df -h`) | Finished item folders accumulate (`working-tree/`, `code-review/`, `grill/`, console logs) | Inspect sizes with `du -sh <Workspace__Dir>/*/*`; delete only terminal items (`PrCreated`, `ReviewCompleted`, `GrillTicketsCreated`) — never delete in-progress items |

---

## 4. Auditing a Copilot CLI Session (Read-Only `jq` Recipes)

When a ticket is slow, hitting context limits, or missing MCP tools, inspect the Worker OS user's `~/.copilot/` directory:

```bash
# 1. Find the latest sessions and confirm cwd matches the ticket's .../src
ls -td ~/.copilot/session-state/*/ | head -5
head -20 ~/.copilot/session-state/<session-id>/workspace.yaml

# 2. Event type breakdown (never cat events.jsonl!)
E=~/.copilot/session-state/<session-id>/events.jsonl
jq -r '.type' "$E" | sort | uniq -c | sort -rn

# 3. Context & token usage summary
jq -s '[.[] | select(.type=="session.usage_record") | .data.usage] | {
  calls: length,
  maxInput: (map(.inputTokens // 0) | max),
  maxOutput: (map(.outputTokens // 0) | max),
  maxPromptTokens: (map(.maxPromptTokens // 0) | max),
  toolTokenCount: (map(.toolTokenCount // 0) | max),
  availableToolCount: (map(.availableToolCount // 0) | max),
  finishReasons: (group_by(.finishReason) | map({(.[0].finishReason // "null"): length}) | add)
}' "$E"

# 4. Subagent tool allowlists & actual MCP tool invocations
jq -c 'select(.type=="subagent.selected") | {agent:.data.agentName, tools:.data.tools}' "$E"
jq -r 'select(.type=="tool.execution_start") | .data.toolName' "$E" | sort | uniq -c | sort -rn

# 5. Live process log errors (redacted/bounded)
grep '\[ERROR\]' ~/.copilot/logs/process-*-<pid>.log | sed -E 's/^[0-9T:.Z-]+ //' | cut -c1-200 | sort | uniq -c | sort -rn | head -30
```

Signs of context pressure: `finishReason: "length"`, compaction/truncation events, HTTP 400 context-length errors, or `maxInput` approaching `maxPromptTokens`. High `toolTokenCount` / `availableToolCount` indicates excess MCP tools loaded at startup.

---

## 5. Escalation Package for AzureBrasil Support

If the issue requires AzureBrasil support (`Denied`, `Locked`, persistent `Degraded` while reachable, unknown error code, or recurring crash), advise the operator to send:
1. Full output of `./status.sh` (or `.\status.ps1`)
2. Worker version (`AzBrCodeAgent.Worker <version> starting` log line) and platform (`linux-x64`, `win-x64`, `osx-arm64`, etc.)
3. Last 200 lines of `logs/worker-console.log` and `<Workspace__Dir>/logs/AzBrCodeAgent.Worker/app-YYYYMMDD.log` (sanitized)
4. For a specific item: ID and `*-gh-copilot.log` files (sanitized)

**Never include** the Activation Token, `.env`, or any file from `<Workspace__Dir>/license/`.
