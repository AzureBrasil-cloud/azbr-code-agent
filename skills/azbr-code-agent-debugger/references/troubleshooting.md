# Troubleshooting

Start from `./status.sh`, then the console log (start failures) and the latest Worker log (everything else).

| First line + license | Go to |
|---|---|
| `running` + `Authorized`, tickets do not move | "Runs but does no work" below |
| `running` + `WaitingForLease` / `Degraded` | [licensing.md](licensing.md) and the License Server check in [host.md](host.md) |
| `not running` / `stale PID file` + `Authorized` or `WaitingForLease` | "Failure signatures", then last `ERR`/`FTL` lines, then `start` |
| `not running` + `Denied` / `Locked` | [licensing.md](licensing.md) by `lastError.code` |
| `Unactivated` or no `state.json` | [install.md](install.md) step 5 |

## Failure signatures

| Evidence | Cause | Fix (operator, confirm before running) |
|---|---|---|
| `stale PID file`, last reboot after the last log line | Host rebooted without a boot service, or process killed | `./start.sh`; set up start at boot |
| `start`: Worker missing / not executable | Incomplete unzip, lost `+x` | `chmod +x *.sh app/Worker/AzBrCodeAgent.Worker app/Dashboard/AzBrCodeAgent.Dashboard` |
| macOS kills it at once, "developer cannot be verified" | Gatekeeper quarantine | `xattr -dr com.apple.quarantine <platform>` |
| Windows: "running scripts is disabled" | Execution policy | `Get-ChildItem -Recurse \| Unblock-File` |
| `Configuration key 'Azure:DevOps:Org' is not set.` (any key; `:` = `__`) | Required `.env` setting empty | Fill it in, `restart` |
| `Not activated: run activate first` | Never activated, or `Workspace__Dir` points elsewhere | Check `Workspace__Dir`, or `activate` |
| `Workspace__Dir '<path>' is not writable by the OS user` | Permissions | Give that user write access |
| `fatal: Object reference not set...` then `could not read Username for 'https://dev.azure.com/...'` | Git Credential Manager **3.x** installed | Install GCM **2.8.0**; verify `git credential-manager --version`. Existing ticket folders need no change |
| `could not lock config file .git/config` or `index.lock` in an item's `src/.git/` | Stale git lock | Confirm no git/Worker process uses that folder, then the operator removes the `.lock` file |
| Same step and same `[ERR]` every minute | Unexpected error only logged; tag stays so it retries | Remove the trigger tag in Azure DevOps, fix the cause, re-apply it |
| `not trusted` / `Unknown tool name in the tool allowlist` in `*-gh-copilot*.log` | Copilot CLI folder trust or tool/MCP allowlist | Check Copilot CLI config and MCP allowlists for the Worker's OS user |
| `MCP server connection failed` / `Browser-based OAuth required` (401) in Copilot log | OAuth MCP used headlessly, or repo `.mcp.json` shadowing a global one | Harmless if another server of that type answers. Otherwise configure an API-key server globally in `~/.copilot/mcp-config.json` and remove the shadowing entry |
| Dashboard "The database is not ready: start the Worker first.", or Logs disabled while the Worker runs | DB not created yet, SQL error, or relative `Workspace__Dir` | `start` the Worker once; make `Workspace__Dir` absolute; `restart` |
| Dashboard exits within 5 s, console log names `Dashboard__Port` | Port in use | Unique `Dashboard__Port` per installation; `restart` |
| `start` warns `Dashboard__Enabled=true but Dashboard__Port is empty` (or reverse) | Only one of the two set | Set both or neither; `restart` |
| Teams: `No Teams found via Microsoft Graph`, `Channel '<name>' not found`, `Multiple channels named`, `401`/`403` | Graph permissions/consent, app not installed in the channel, non-unique name, expired bot secret | Check Graph permissions, app installed in the team, unique channel name, `Bot__App*` values and secret expiry. `Teams notifications disabled` is normal without Teams |
| Disk nearly full | Finished item folders accumulate | `du -sh <Workspace__Dir>/*/*`; delete only finished items (`PrCreated`, `ReviewCompleted`, `GrillTicketsCreated`), never one in progress |

## Runs but does no work

Look for `[ERR]` lines first, then check in order:

1. **Visible:** the item is under the Area Path of a team in `Azure__DevOps__Projects`, has a supported type, is not Closed/Removed, and has the tag `Ready` (or the next expected tag).
2. **Azure DevOps access:** App Registration values correct, secret not expired, app added to the organization and project.
3. **Git:** GCM `2.8.0` is git's credential helper for the Worker's OS user; the repository has a `main` branch.
4. **Copilot CLI:** `copilot --version` works as that user; `Copilot__GitHubToken` valid with Copilot access.
5. **Toolchains:** the build tools the repository needs are installed (the item's `*-gh-copilot*.log` shows what failed).
6. **Copilot policy:** the GitHub account's plan allows the CLI and the configured models.

An expired App Registration secret or GitHub token shows up as failures in every step.

## Escalation to AzureBrasil

Needed for `Denied`, `Locked`, `Degraded` that lasts with the License Server reachable, a token refused although copied correctly, an unknown error code, or a recurring crash. Ask the operator to send:

1. Full `./status.sh` output.
2. Worker version (`AzBrCodeAgent.Worker <version> starting` line) and platform folder (`linux-x64`, `osx-arm64`, ...).
3. Last 200 lines of `logs/worker-console.log` and of the day's Worker log.
4. For one item: its ID and its `*-gh-copilot*.log` files.

Logs contain ticket titles, repository names and paths: check them first. **Never send** the Activation Token, `.env`, or anything from `license/`.
