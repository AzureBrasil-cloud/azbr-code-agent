# Tickets, pull request reviews and grills

Three sources, from the host: the **item folder** (what the Worker produced), the **recorded runs** (database), and the **Worker log**. Tags and comments live in Azure DevOps; read or change them with `azbr-code-agent-flow`.

## 1. Item folder

```text
<Workspace__Dir>/working-tree/<Project>/<Team>/<ticketId>/   ticket
<Workspace__Dir>/code-review/<Project>/<Team>/<prId>/        PR review
<Workspace__Dir>/grill/<Project>/<Team>/<workItemId>/        design interview
```

Find it when you only have an ID: `ls -d <Workspace__Dir>/*/*/*/<id>`.

| Folder | Useful files |
|---|---|
| ticket | `ticket.txt` (snapshot), `complexity.txt`, `plan.md`/`plan.html`, `missing_requirements.html`, `implementation.html`, `pr-description.txt`, `*-gh-copilot*.log`, `src/` (clone, removed at `PrCreated`) |
| review | `diff.md`, `review*.html`, `comments*.json`, `CodeReview*-gh-copilot*.log`, `src/` (removed at `ReviewCompleted`) |
| grill | round and summary files, `derived-tickets/`, `Grill*-gh-copilot*.log`, `src/` (removed at `GrillTicketsCreated`) |

Read-only, bounded:

```bash
D=<item folder>
ls -la "$D"                                   # what exists and when it was written
head -20 "$D/ticket.txt"; cat "$D/complexity.txt"
tail -n 80 "$D"/*gh-copilot*.log | cut -c1-260   # why a step failed
git -C "$D/src" status --porcelain; git -C "$D/src" branch --show-current; git -C "$D/src" log -1 --oneline
ls "$D"/src/.git/*.lock 2>/dev/null           # stale lock: see troubleshooting.md
grep "<id>" "<Workspace__Dir>/logs/AzBrCodeAgent.Worker/"app-*.log | tail -40 | cut -c1-260
```

The ticket branch is `AzBrCodeAgent/<ticketId>`, the grill branch `AzBrCodeAgent/grill-<id>`. Never read `src/.git/config`.

## 2. Recorded runs (metadata)

Every Worker step is stored: which item, which step, status, model, times, error, AI credits and cost. The default store is SQLite at `<Workspace__Dir>/azbrcodeagent.db`. If `ConnectionStrings__DefaultConnection` is set, the data is in SQL Server: use the Dashboard instead (`http://localhost:<Dashboard__Port>` on the host; from another machine through an SSH tunnel).

Tables: `Bots`, `Tickets` (`TicketNumber`, `Project`, `Team`, `Repo`, `Branch`, `TargetBranch`), `PullRequests` (`PrNumber`, ...), `Grills` (`TicketNumber`, ...), `Processes`. A process row has `Step`, `Status`, `Model`, `Reasoning`, `StartTime`, `EndTime`, `ErrorMessage`, `AiCreditsUsed`, `TotalCostUsd`, and exactly one of `TicketId`, `PullRequestId`, `GrillId`. A row with `EndTime` empty and status `Running` is in flight, or was cut short by a stop.

Always `sqlite3 -readonly`, always `LIMIT`. If a column is missing in this version, run `.schema Processes` and adapt.

```bash
DB="<Workspace__Dir>/azbrcodeagent.db"
# History of one ticket
sqlite3 -readonly -header -column "$DB" "SELECT p.Step, p.Status, p.Model, p.StartTime, p.EndTime, substr(p.ErrorMessage,1,160) AS Error
  FROM Processes p JOIN Tickets t ON t.Id=p.TicketId WHERE t.TicketNumber='<id>' ORDER BY p.StartTime;"
# Steps currently running or cut short
sqlite3 -readonly -header -column "$DB" "SELECT p.Step, p.Status, p.StartTime FROM Processes p WHERE p.EndTime IS NULL ORDER BY p.StartTime DESC LIMIT 20;"
# Latest failures across everything
sqlite3 -readonly -header -column "$DB" "SELECT Step, StartTime, substr(ErrorMessage,1,200) AS Error FROM Processes WHERE ErrorMessage IS NOT NULL ORDER BY StartTime DESC LIMIT 15;"
# Recent tickets
sqlite3 -readonly -header -column "$DB" "SELECT TicketNumber, Project, Team, Repo, Branch, UpdatedAt FROM Tickets ORDER BY UpdatedAt DESC LIMIT 15;"
# Cost of the last 7 days by step
sqlite3 -readonly -header -column "$DB" "SELECT Step, count(*) AS runs, round(sum(TotalCostUsd),2) AS usd FROM Processes WHERE StartTime >= datetime('now','-7 day') GROUP BY Step;"
```

Error messages can contain paths and repository names: redact before quoting.

## 3. Reading the state

Ticket tags: `Ready` → `VerifyRequirements` → (`AwaitingMoreInfo` ↔ `RetryVerifyRequirements`) → `ReadyToPlan` → `PlanReviewRequested` (↔ `UpdatePlan`) → `ReadyToExecute` → `ExecutionCompleted` → `PrCreated`. Failures set `Error`. Review: label `review` → `ReviewCompleted` (or `Error`). Grill: `Grill` → `GrillInProgress` → `GrillQuestionsPosted` ↔ `GrillAnswered` → `GrillSummaryPosted` → `Create*` → `GrillCreatingTickets` → `GrillTicketsCreated`.

| Observation | Meaning |
|---|---|
| Same `[ERR]` every minute and a "started" comment repeating | Unexpected error that is only logged: the tag stays, so the step retries each minute. Operator removes the tag (via `azbr-code-agent-flow`), fixes the cause, re-applies it |
| `Error` tag | A step failed and is never retried alone. Find the cause in the `ERR` lines and the `*-gh-copilot*.log`, fix it, then put back the tag the item had before `Error` |
| Tag unchanged, no log lines for the item, Worker `Authorized` | Item not visible to the Worker: Area Path not in `Azure__DevOps__Projects`, unsupported type, Closed/Removed, or `Ready` missing |
| Folder exists, no recent log, Worker `not running` | Worker stopped mid-step; the step restarts from the beginning at the next `start` |
| Grill stuck on `GrillInProgress` / `GrillCreatingTickets` after a stop | Operator puts back the tag that started the step (named in the latest "started" comment) |

Before declaring a run dead, confirm the Worker is stopped or the log has been silent for a long time: a step has no time limit and implementation can take very long. Never advise interrupting a step that is still logging.

## 4. Copilot CLI session audit (slow or truncated runs, missing MCP tools)

Sessions live under the Worker OS user's `~/.copilot/`. Never `cat` `events.jsonl`.

```bash
ls -td ~/.copilot/session-state/*/ | head -5
head -20 ~/.copilot/session-state/<id>/workspace.yaml          # cwd should match <item>/src
E=~/.copilot/session-state/<id>/events.jsonl
jq -r '.type' "$E" | sort | uniq -c | sort -rn
jq -s '[.[] | select(.type=="session.usage_record") | .data.usage] | {calls:length,
  maxInput:(map(.inputTokens//0)|max), maxPromptTokens:(map(.maxPromptTokens//0)|max),
  toolTokenCount:(map(.toolTokenCount//0)|max), availableToolCount:(map(.availableToolCount//0)|max),
  finishReasons:(group_by(.finishReason)|map({(.[0].finishReason//"null"):length})|add)}' "$E"
jq -r 'select(.type=="tool.execution_start")|.data.toolName' "$E" | sort | uniq -c | sort -rn | head -20
grep '\[ERROR\]' ~/.copilot/logs/process-*-<pid>.log | cut -c1-200 | sort | uniq -c | sort -rn | head -20
```

Context pressure: `finishReason: "length"`, `maxInput` near `maxPromptTokens`, HTTP 400 context-length errors; a high `availableToolCount`/`toolTokenCount` means too many MCP tools at startup.
