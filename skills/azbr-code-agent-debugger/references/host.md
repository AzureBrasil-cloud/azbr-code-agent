# Host: layout, scripts, logs

## Platform folder (where the zip was unpacked)

```text
<platform>/
├── .env  .env.example            settings (secrets: allowlisted keys only)
├── activate|start|stop|restart|status  (.sh / .ps1)
├── .pids/worker.pid  dashboard.pid
├── logs/worker-console.log  dashboard-console.log   startup output, early crashes (Windows also *.err.log)
└── app/Worker/  app/Dashboard/
```

## Workspace folder (`Workspace__Dir`, absolute path)

```text
<Workspace__Dir>/
├── license/                       state.json is readable; the rest is NEVER read
├── logs/AzBrCodeAgent.Worker/app-YYYYMMDD.log      daily, kept 7 days
├── logs/AzBrCodeAgent.Dashboard/app-YYYYMMDD.log
├── working-tree/<Project>/<Team>/<ticketId>/       one folder per ticket
├── code-review/<Project>/<Team>/<prId>/
├── grill/<Project>/<Team>/<workItemId>/
└── azbrcodeagent.db               SQLite records (when no SQL Server is configured)
```

Spaces in project and team names become `-`. A relative `Workspace__Dir` breaks the Dashboard (Worker and Dashboard run from different folders): it must be absolute.

## Scripts (run from the Platform folder, as the Worker's OS user)

| | Linux / macOS | Windows |
|---|---|---|
| status (read-only) | `./status.sh` | `.\status.ps1` |
| start / stop / restart | `./start.sh` ... | `.\start.ps1` ... |
| one component | `--worker-only`, `--dashboard-only` | `-WorkerOnly`, `-DashboardOnly` |

`status` first line: `running (PID n)`, `not running`, or `stale PID file` (ended without cleanup: crash, reboot, license stop). The license state is the **last one reported**, so a stopped Worker can still say `Authorized`: always read both. Last line is the Dashboard. Exit code `0` only when the Worker runs.

`stop` on Windows ends the Worker at once; the next `start` waits up to ~6 min in `WaitingForLease` (expected). `restart` is needed after every `.env` change. A step in progress when the Worker stops restarts from the beginning.

## Log commands (bounded)

```bash
W="<Workspace__Dir>/logs/AzBrCodeAgent.Worker"; L=$(ls -t "$W"/app-*.log | head -1)
stat -c '%y' "$L" 2>/dev/null || stat -f '%Sm' "$L"                 # last write
grep -cE '\[WRN\]' "$L"; grep -cE '\[ERR\]' "$L"; grep -cE '\[FTL\]' "$L"
awk '/^[0-9]{4}-[0-9]{2}-[0-9]{2} /{p=($0 ~ /\[(ERR|FTL)\]/)} p' "$L" | tail -80 | cut -c1-260   # recent errors + stack traces
grep -E 'Job (running|completed)' "$L" | tail -20                    # heartbeat
grep "<id>" "$L" | tail -40 | cut -c1-260                            # one item
head -3 "$L" | cut -c1-200                                           # version: "AzBrCodeAgent.Worker <version> starting"
```

```powershell
$L = Get-ChildItem "<Workspace__Dir>\logs\AzBrCodeAgent.Worker\app-*.log" | Sort LastWriteTime | Select -Last 1
Select-String -Path $L -Pattern '\[(ERR|FTL)\]' | Select -Last 40
Get-Content $L -Tail 100
```

Line format: `<time> [<level>] [<component>] <message>`; levels `INF`, `WRN` (carries on), `ERR` (operation failed), `FTL` (Worker stops).

## Other checks

| Check | Command |
|---|---|
| License Server reachable | `curl -sS -o /dev/null -w "%{http_code}\n" https://codeagent.azurebrasil.cloud` (any code, e.g. `401` = reachable; `000` = blocked). Windows: `Test-NetConnection codeagent.azurebrasil.cloud -Port 443` |
| Git Credential Manager | `git credential-manager --version` must start with `2.8.0`. Run `cd ~ && git config --show-origin --get-all credential.helper` outside any repo |
| Copilot CLI | `copilot --version` as the Worker's OS user |
| Dashboard port | `lsof -nP -iTCP:<Dashboard__Port> -sTCP:LISTEN` (or `ss -tlnp`) |
| Boot service | `systemctl status azbrcodeagent*` / `launchctl list \| grep -i azbr` |
| Disk by item | `du -sh <Workspace__Dir>/*/*` |
