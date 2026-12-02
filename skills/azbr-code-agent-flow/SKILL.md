---
name: azbr-code-agent-flow
description: "Orchestrate the AzBrCodeAgent Worker workflow in Azure DevOps for one or many tickets at once (batch, in parallel): start and answer Grill design interviews, approve the Grill Summary and create Derived Tickets, send tickets to coding (Ready), read and approve or revise execution plans (UpdatePlan / ReadyToExecute), answer AwaitingMoreInfo (RetryVerifyRequirements), request or retry PR code reviews (label review), unstick Error or In-Progress items, and report ticket status. Use when operating AzBrCodeAgent tickets or PRs in Azure DevOps."
---

# AzBr Code Agent Flow

Acts on Azure DevOps work items and pull requests so the **AzBrCodeAgent Worker** moves them through its state machines.
The Worker only reacts to **work item tags**, **PR labels**, and **comments** — this skill writes those in the exact order the Worker expects.

## Prerequisites & Dependencies

One of the following Azure DevOps interfaces is required (configured and authenticated for your organization):

1. **Azure DevOps MCP server** *(recommended)* — e.g. `@azure-devops/mcp` (`npx` / Node.js 22+) authenticated to your organization (`https://dev.azure.com/<your-org>`). Identify the server by its work-item and PR tools, regardless of server name.
   - **Auth options:** `--authentication interactive` opens a browser login; if you already signed in via `az login`, `--authentication azcli` reuses your Azure CLI session.
2. **Azure CLI (`az`) with the `azure-devops` extension** *(fallback / CLI-only environments)*:
   - `az extension add --name azure-devops`
   - `az login` (or `AZURE_DEVOPS_EXT_PAT`)
   - `az devops configure --defaults organization=https://dev.azure.com/<org> project=<project>`

**MCP selection:** use the Azure DevOps server that answers in this session, from the repository or the global config; one that needs sign-in counts as unavailable when another answers (or `az` works).

If neither the Azure DevOps MCP tools nor an authenticated `az devops` CLI is available, stop and tell the user how to enable or authenticate one of them. Never guess ticket state or fabricate responses.

## First: identify the organization and project

Never assume an Azure DevOps organization, project, team, or repository from a previous conversation. Resolve the target scope first:

1. **Check user input** for the project/instance name and (if needed) organization URL.
2. **Optional local registry:** if `azbr-projects.json` exists in the current workspace (see the repo's `tools/templates/azbr-projects.example.json`), read the matching entry for `organization`, `project`, `team`, and `repository`.
3. **Optional Worker `.env`:** if the user points to a local Worker folder, read **only** `Azure__DevOps__Org` and `Azure__DevOps__Projects` (`project*team*repo`, separated by `|`). **Never read or print any other `.env` values or secrets.**
4. If the project or organization is still ambiguous (or a ticket ID could exist in multiple projects), **ask the user** before reading or writing anything.

Use that resolved `<org>`, `<project>`, `<team>`, and `<repo>` scope in every query, write, and link (`https://dev.azure.com/<org>/<project>/_workitems/edit/<id>`).

## Required reference

Read [references/state-machine.md](references/state-machine.md) before acting. It holds the complete AzBrCodeAgent state machine: all 22 pipeline status tags, Grill interview flow, coding pipeline, PR code review labels, and Error/stuck runbooks.

## Batch mode (multiple tickets or PRs)

When the user asks for multiple actions together (e.g. answering several Grills, sending multiple tickets to `Ready`, requesting review on several PRs):

1. **Read all targets in parallel** and present a status table showing each item's ID, title, current pipeline tag, and whether it is in the required stage. Flag items not in the expected stage.
2. Show **one consolidated write plan** (per item: comment text to post, old tag → new tag, or PR label change) and get a single confirmation. Items not in the right stage are skipped, never forced.
3. **Execute per item in safe order** (comment first, then tag), re-reading each work item right before updating it. Independent items may be updated in parallel.
4. **Re-read every target** after writing and report a summary table (ID, title, new tag/label, result). A failure on one item must never abort the rest.

## Core operations

### Via Azure DevOps MCP (preferred)

| Operation | MCP tool |
|---|---|
| Read ticket (tags, state, area path, description) | `wit_work_item` `get` (`expand: "All"` or required fields) |
| Read comments (grill rounds, plans, bot messages) | `wit_work_item` `list_comments` (paginate via `continuationToken`) |
| Query tickets by tag | `wit_query` `wiql` (e.g. `[System.Tags] CONTAINS 'PlanReviewRequested'` scoped to team Area Path) |
| Add comment | `wit_work_item_comment_write` `add` (Markdown default; HTML supported) |
| Update tags / fields / create ticket | `wit_work_item_write` `update` / `create` |
| Read PR (with labels) | `repo_pull_request` `get` (`includeLabels: true`) |
| Update PR labels | `repo_pull_request_write` `update` (`labels`) |

### Via Azure CLI (`az devops`, when MCP is unavailable)

| Operation | Command |
|---|---|
| Read ticket | `az boards work-item show --id <id> --org <org> --expand all -o json` |
| Read comments | `az devops invoke --area wit --resource comments --route-parameters project=<project> workItemId=<id> --org <org> --api-version 7.1-preview -o json` |
| Query by tag | `az boards query --wiql "SELECT [System.Id],[System.Title],[System.Tags] FROM WorkItems WHERE [System.Tags] CONTAINS '<Tag>'" --org <org> --project <project> -o json` |
| Add comment | `az boards work-item update --id <id> --discussion "<comment>" --org <org>` |
| Update tags | `az boards work-item update --id <id> --fields "System.Tags=<full semicolon list>" --org <org>` |
| Read PR / labels | `az repos pr show --id <prId> --org <org> -o json` |
| Add / remove PR label | `az devops invoke` on `git/pullRequestLabels` or `az repos pr` subcommands |

### Updating `System.Tags` safely (always follow this order)

`System.Tags` is a single `; `-separated string. To transition a work item:

1. **Re-read the work item immediately before writing** (the Worker polls every ~60 s and may have updated it).
2. Strip every **pipeline status tag** (all 22 listed in [references/state-machine.md](references/state-machine.md)); preserve all non-pipeline tags (`FromGrill`, complexity `low`/`medium`/`high`, and any custom team tags).
3. If the ticket has more than one pipeline status tag, or does not currently have the expected source tag for the transition, **stop and show the user**.
4. Append the single target pipeline tag and write the complete `System.Tags` string.
5. **Re-read the work item** to confirm the new tag landed.

### Comment-then-tag ordering

Whenever a transition consumes a human comment (Grill answer, plan revision, missing info), **post the comment first, then swap the tag**:

- `GrillAnswered` reads the latest non-bot comment newer than the latest `round`/`summary`.
- `UpdatePlan` reads the **latest comment of any kind** — nothing may be posted between the change request comment and setting `UpdatePlan`.
- `RetryVerifyRequirements` reads the updated description/comments.

## Write discipline & safety

- **Confirm before writing:** every comment, tag, and PR label is visible to the whole team. Show the exact comment text, `old tag → new tag`, or PR label change and get confirmation before executing, unless the user explicitly instructed that exact write in their message.
- **Keep the user's wording:** users may answer Grill questions in their preferred language (e.g. English or Portuguese); the Worker always replies in English. Keep the user's phrasing and offer to translate only if asked.
- **Complete Grill answers:** answer every question in the round, numbered to match the round (`Q1:`, `Q2:`, ...), and state `"yes"` explicitly for any ADR the user approves.
- **Never set Worker-owned tags** (`GrillInProgress`, `GrillQuestionsPosted`, `GrillSummaryPosted`, `GrillCreatingTickets`, `GrillTicketsCreated`, `VerifyRequirements`, `AwaitingMoreInfo`, `ReadyToPlan`, `PlanReviewRequested`, `ExecutionCompleted`, `PrCreated`, `ReviewCompleted`), except when clearing a stuck In-Progress tag via the runbook in [references/state-machine.md](references/state-machine.md).
- **Never edit or delete bot comments**, and **never touch git branches, PR code, or merges** from this skill.
- After any write, remind the user that the Worker polls roughly every 60 seconds (one item per step per tick) and offer to check back.

## Reporting

Match the user's language. Always include: ticket ID + title, current status tag, what the Worker will do next (or what it is waiting on), and the clickable Azure DevOps link `https://dev.azure.com/<org>/<project>/_workitems/edit/<id>`. Convert HTML comments (plans, grill rounds) into clean Markdown before asking for decisions.

### Grill round / Grill Summary layout (mandatory when user input is needed)

Whenever a Grill round (`azbr-grill:round:N`) or Grill Summary (`azbr-grill:summary`) is waiting on human decisions, **start the response directly with this banner** so pending questions are never buried under status text:

```markdown
## 🔔 GRILL QUESTIONS: YOUR TURN TO ANSWER
**Ticket <id> · <title>** · <project> · Round <N> · tag `GrillQuestionsPosted` · <link>
> <N> questions waiting for your decision. Nothing has been answered yet.
---
### ❓ Q1. <short title>
<the question in one concise sentence>
- **(a)** <option>
- **(b)** <option>
✅ **Bot recommendation:** (a) — <short reason>
💡 **Suggested consideration:** <only when adding genuine technical context; clearly mark anything unverified>
---
### ✍️ How to answer
Post one comment covering all questions, then swap `GrillQuestionsPosted` → `GrillAnswered`:
```text
Q1: ...
Q2: ...
```
👉 **Waiting on you:** tell me your answers (or reply "accept recommendations").
```

- For a **Grill Summary** (`GrillSummaryPosted`), use the banner `## 🔔 GRILL SUMMARY: APPROVE TO CREATE TICKETS` and list the `Create*` tag choices (`CreateTicket`, `CreateMultipleTickets`, `CreateFrontendTicket`, `CreateMultipleFrontendTickets`) or offer another round via `GrillAnswered`.
- Adapt the banner text naturally to the user's language (English or Portuguese) while preserving the visual structure.
- Use this layout **only** once questions or a summary have actually been posted; while a round is still running (`GrillInProgress`), report status normally.
