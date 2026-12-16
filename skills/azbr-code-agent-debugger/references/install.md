# Install, upgrade, move

The package README (Operator Guide, inside the zip) is the full procedure. This is the short path; confirm each changing command with the operator.

## Before installing (read-only)

On the target host, as the Worker's OS user:

| Need | Check |
|---|---|
| OS / architecture | `uname -sm` (`x86_64`/`aarch64`/`arm64`) or `$env:PROCESSOR_ARCHITECTURE` |
| Platform folder | Linux `linux-x64`/`linux-arm64`, macOS `osx-arm64` (Apple silicon) / `osx-x64`, Windows `win-x64`/`win-arm64` |
| git + **GCM 2.8.0** | `git --version`; `git credential-manager --version` must start with `2.8.0` (not `3.x`) |
| Copilot CLI | `copilot --version` |
| Outbound HTTPS | `codeagent.azurebrasil.cloud`, `dev.azure.com`, GitHub Copilot (see [host.md](host.md)) |
| Free disk | `df -h <install dir>`; tickets accumulate and nothing is deleted automatically |
| Build tools | whatever the target repositories need (SDKs, Node, ...) |

Things only the operator can provide (never ask for them in chat): the package download link (private, per version), an Activation Token, an Entra App Registration, a GitHub token with Copilot access.

## Install

1. **Download and check** (link between double quotes; it contains `&`): `curl -fSL -o "<version>.zip" "<package-url>"` then `unzip -tq <version>.zip`. A few hundred bytes means an error page; `403`/`AuthenticationFailed` means the link expired.
2. **Unzip** (`unzip <version>.zip`; Windows `Unblock-File` then `Expand-Archive`) and copy the folder for the host's platform to its final place, for example `/opt/azbrcodeagent` or `C:\AzBrCodeAgent`. That is the Platform folder.
3. **Prepare:** Linux/macOS `chmod +x *.sh app/Worker/AzBrCodeAgent.Worker app/Dashboard/AzBrCodeAgent.Dashboard`; macOS also `xattr -dr com.apple.quarantine .`; Windows `Get-ChildItem -Recurse | Unblock-File`.
4. **Configure:** `cp .env.example .env`. The operator fills the secret values directly in the file. Verify without printing values: list the keys and check that the required ones are non-empty (`grep -E '^(Workspace__Dir|Azure__DevOps__Org|Azure__DevOps__Projects|Foundry__AgentId)=.+' .env | sed -E 's/=.*/=<set>/'`). `Workspace__Dir` must be an absolute path the OS user can write.
5. **Activate (once):** the operator runs `./activate.sh` and pastes the Activation Token at the prompt. Never run it for them with the token in the command line or the chat.
6. **Start and verify:** `./start.sh && ./status.sh` should show `running`, `License state: Authorized`, `Last error: none`. Check the Worker log's first lines for the version and `Licensing state changed ... -> Authorized`.
7. **Dashboard (optional):** `Dashboard__Enabled=true` and a free `Dashboard__Port` (a different port per installation on one host). Localhost only, no authentication: from another machine use `ssh -L <port>:localhost:<port> <user>@<host>`.
8. **Start at boot (optional):** service entries use `start.sh --worker-only` and, separately, `--dashboard-only` (Windows `-WorkerOnly` / `-DashboardOnly`). See the package README section "Start at boot".

Several installations on one host: one Platform folder each, with its own `.env`, `Workspace__Dir`, `Foundry__AgentId`, license and `Dashboard__Port`.

## Upgrade

Read the new package's `CHANGELOG.md` and `UPGRADING.md` first: settings can be renamed or become required.

1. Download and unzip the new version outside the current Platform folder.
2. `./stop.sh`. Back up `<Workspace__Dir>/azbrcodeagent.db` (or the SQL Server database): a rollback does not undo schema updates.
3. In the Platform folder replace `app/` as a whole with the new `app/`; copy over the new scripts, `README.md`, `CHANGELOG.md`, `UPGRADING.md`, `.env.example`, `teams/manifest.example.json`. **Keep `.env`** and the rest of `teams/`.
4. Compare `.env` with the new `.env.example` (key names only) and add new or now-required settings. Follow any manual steps in `UPGRADING.md`.
5. Keep the workspace. Do not run `activate`; do not touch `license/`. Repeat step 3 of the install (`chmod`/`xattr`/`Unblock-File`).
6. `./start.sh && ./status.sh`; the Worker log's first line shows the new version. A grill left on `GrillInProgress` or `GrillCreatingTickets` needs its starting tag back (see [items.md](items.md)).

Rollback: the same steps with the previous zip.

## Move to another host

`stop`, copy the **whole** workspace folder, set up the Platform folder and `.env` on the new host pointing to the copy, `start` without activating, then remove the old workspace. Never run two copies of one workspace, and never restore an old `license/` from a backup: the License Server detects it and Locks the installation (`RefreshTokenReuseDetected`).
