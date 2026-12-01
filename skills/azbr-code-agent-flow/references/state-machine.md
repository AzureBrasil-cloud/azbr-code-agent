# AzBrCodeAgent State Machines

Reference for the **AzBrCodeAgent Worker** state machines in Azure DevOps.

## General Rules

- State is represented by **one pipeline status tag** inside `System.Tags` (tags are case-insensitive).
- Each stage is polled by its Worker job roughly **every 60 seconds**, processing **one item per step per tick** for work items under the configured team Area Path (any sprint, not Closed/Removed).
- Any step failure sets `Error` and posts a comment explaining why. `Error` is **not** terminal: fix the cause and re-apply the trigger tag to retry.
- **All 22 pipeline status tags:**
  - **Coding (11):** `Ready`, `VerifyRequirements`, `AwaitingMoreInfo`, `Error`, `ReadyToPlan`, `RetryVerifyRequirements`, `PlanReviewRequested`, `UpdatePlan`, `ReadyToExecute`, `ExecutionCompleted`, `PrCreated`
  - **Grill (11):** `Grill`, `GrillInProgress`, `GrillQuestionsPosted`, `GrillAnswered`, `GrillSummaryPosted`, `CreateTicket`, `CreateMultipleTickets`, `CreateFrontendTicket`, `CreateMultipleFrontendTickets`, `GrillTicketsCreated`, `GrillCreatingTickets`
- **Non-pipeline tags (never strip):** `FromGrill`, complexity tags (`low`, `medium`, `high`), and any team/custom tags.

---

## 1. Design Interview (Grill)

Used when a requirement needs clarification before creating coding tickets.

| Tag | Set by | Meaning |
|---|---|---|
| `Grill` | Human | Start round 1 |
| `GrillInProgress` | Worker | Round currently running (claim) |
| `GrillQuestionsPosted` | Worker | Questions posted in comments; waiting for human answer |
| `GrillAnswered` | Human | Latest non-bot comment is the answer → run next round |
| `GrillSummaryPosted` | Worker | No more questions; Grill Summary posted |
| `CreateTicket` | Human | Create 1 Derived Ticket (standard/backend) |
| `CreateMultipleTickets` | Human | Create multiple Derived Tickets (standard/backend) |
| `CreateFrontendTicket` | Human | Create 1 Derived Ticket (frontend workflow) |
| `CreateMultipleFrontendTickets` | Human | Create multiple Derived Tickets (frontend workflow) |
| `GrillCreatingTickets` | Worker | Derived Ticket & docs PR creation running (claim) |
| `GrillTicketsCreated` | Worker | Terminal: tickets and docs PR created |

### Flow & mechanics

```text
Grill / GrillAnswered → GrillInProgress → GrillQuestionsPosted (repeat) or GrillSummaryPosted
GrillSummaryPosted → GrillAnswered (optional extra round) OR exactly one Create* tag → GrillCreatingTickets → GrillTicketsCreated
```

- **Starting a Grill:** create or reuse a work item under the configured team Area Path with a clear problem/feature description. Text attachments (`.md`, `.txt`, `.vtt`, `.json`, `.http`, `.yaml`, `.yml`) are read; other attachment types are ignored. Add tag `Grill`. Never tag a Grill ticket `Ready`.
- **Bot comment markers:** Worker comments carry an `azbr-grill:{kind}` marker (hidden HTML comment `<!-- -->` plus visible `<sub>`). Kinds: `round:n`, `summary`, `started`, `instructions`, `no-answer`, `error`, `tickets-created`, `continuation`. Human comments have no marker.
- **Round number:** `1 + count(round + summary comments)`.
- **How answers are read:** the Worker reads the **latest comment without a marker**, and only if it is newer than the latest `round` or `summary` comment. Always post **one** answer comment covering all questions, then swap `GrillQuestionsPosted` (or `GrillSummaryPosted`) → `GrillAnswered`. If no newer human comment exists, the Worker posts `no-answer` and returns the tag to `GrillQuestionsPosted`.
- **ADRs:** Architecture Decision Records are generated only when the human answer explicitly says `"yes"` to them.
- **Validation guards:** applying a `Create*` tag before a Summary is posted causes the Worker to comment and revert to `GrillQuestionsPosted`. Applying more than one `Create*` tag moves the item to `Error`.
- **Outputs:**
  - Derived Tickets (User Stories) tagged `FromGrill`, linked (`Related`) to the Grill work item, chained with `Predecessor` links when multiple (`[1/N] ...`, `[2/N] ...`). To code a Derived Ticket, a human adds `Ready` (execute in dependency order as earlier PRs merge).
  - A documentation PR targeting `Pr__Target__Branch` (branch `AzBrCodeAgent/grill-<id>`) containing `docs/grill/<id>/grill.md`, `CONTEXT.md` updates, and approved ADRs.
- **Output language:** Worker Grill comments and artifacts are always written in English.

---

## 2. Coding Pipeline (One Ticket → One PR)

| Tag | Set by | Next state / behavior |
|---|---|---|
| `Ready` | Human | Worker prepares workspace → `VerifyRequirements` |
| `VerifyRequirements` | Worker | Checks requirements & assigns complexity (`low`/`medium`/`high` if absent) → `ReadyToPlan` or `AwaitingMoreInfo` |
| `AwaitingMoreInfo` | Worker | Human gate: comment or add missing details, then set `RetryVerifyRequirements` |
| `RetryVerifyRequirements` | Human | Worker re-checks requirements → `ReadyToPlan` or `AwaitingMoreInfo` |
| `ReadyToPlan` | Worker | Worker generates execution plan comment → `PlanReviewRequested` |
| `PlanReviewRequested` | Worker | Human gate: review plan; approve (`ReadyToExecute`) or request changes (`UpdatePlan`) |
| `UpdatePlan` | Human | Worker regenerates plan using the **latest comment** → `PlanReviewRequested` |
| `ReadyToExecute` | Human | Worker implements changes on branch `AzBrCodeAgent/<id>` → `ExecutionCompleted` |
| `ExecutionCompleted` | Worker | Worker opens PR against `Pr__Target__Branch` → `PrCreated` |
| `PrCreated` | Worker | Terminal: PR link posted in comments (human reviews and merges) |

### Key details

- **Locating the current plan:** after `ReadyToPlan`, the Worker posts `"Generating the execution plan."`, then the HTML plan comment, then `"Task plan generated successfully."`. After `UpdatePlan`, it posts `"Regenerating the execution plan."`, then the revised plan, then the follow-up. The **latest** plan comment is always active.
- **Revising the plan:** post the change request as a single comment (it **must** be the very last comment on the work item), then swap `PlanReviewRequested` → `UpdatePlan`.
- **Approving the plan:** swap `PlanReviewRequested` → `ReadyToExecute`.
- **Providing missing info:** post the missing details as a comment (or update Description), then swap `AwaitingMoreInfo` → `RetryVerifyRequirements`.
- **Complexity routing (`low` / `medium` / `high`):** controls the model tier configured in `Copilot__Models__*`. Keep at most one complexity tag. A user may set it before `Ready` (or change it before planning/execution) to force a specific model tier.

---

## 3. Pull Request Code Review (PR Labels)

Independent of work item tags; works on any active PR in a configured repository (including Grill docs PRs).

| PR Label | Set by | Behavior |
|---|---|---|
| `review` | Human | Worker posts `"Code Review Started"`, runs review, posts summary + inline comments, swaps `review` → `ReviewCompleted` (or `Error` on failure) |
| `ReviewCompleted` | Worker | Terminal (add `review` again to request a re-review) |
| `Error` | Worker | Review failed; replace `Error` with `review` to retry |

Always read the PR's current labels first and send the full intended label list when updating so unrelated labels are preserved.

---

## 4. Stuck & Error Recovery Runbook

### Work item in `Error`
1. Read the latest error comment on the work item (Grill errors explicitly state which tag to re-apply).
2. Fix the root cause if it is ticket-side (e.g., missing requirements, conflicting `Create*` tags).
3. Replace `Error` with the trigger tag that initiated the failed step (`Ready`, `RetryVerifyRequirements`, `UpdatePlan`, `ReadyToExecute`, `Grill`, `GrillAnswered`, or the single `Create*` tag).
4. If the failure looks infrastructure-related (Worker stopped, license issue, git/GCM error, Copilot CLI failure), switch to the `azbr-code-agent-debugger` skill.

### Work item repeating the same step every minute
- An unexpected transient/infra error occurred before the Worker could transition the tag to `Error` (the tag remains unchanged, so the 60-second loop retries it).
- Remove the trigger tag temporarily to stop the loop, diagnose via `azbr-code-agent-debugger` (check `[ERR]` lines in the Worker log), fix the root cause, then re-apply the tag.

### Work item stuck on `GrillInProgress` or `GrillCreatingTickets`
- There is no automatic timeout or recovery for interrupted Grill claims (e.g., if the Worker crashed or the host rebooted mid-run).
- **First verify the run is actually dead** (check Worker logs / process status with `azbr-code-agent-debugger`). Never interrupt an actively running round.
- Once confirmed dead, replace `GrillInProgress` or `GrillCreatingTickets` with the trigger tag named in the latest `azbr-grill:started` comment (`Grill`, `GrillAnswered`, or the original `Create*` tag). Retrying is safe.
