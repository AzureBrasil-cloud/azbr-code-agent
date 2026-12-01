---
name: grilling
description: "Grill the user relentlessly about a plan, decision, or idea in structured rounds until reaching a shared understanding. Use when stress-testing requirements, clarifying ambiguous architecture or product specs before coding, or running a local interactive design interview."
---

# Grilling

Interview the user relentlessly until you reach a shared understanding. Map the problem as a **design tree**: every decision branches into the decisions that hang off it.

## Prerequisites & Dependencies

None. Works in any interactive session (and pairs naturally with `domain-modeling` when capturing a glossary or ADRs, or as a local precursor to an AzBrCodeAgent Grill ticket).

## Procedure

Work the design tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled — the questions you can ask *now* without guessing at answers you haven't heard yet. Ask the whole frontier in one round: number each question and give your recommended answer. Then wait for the user's answers before the next round.

Format every round like this:

```markdown
❓ **Q1** - **<question title>**: <question body, may be multiple paragraphs, including concrete multiple-choice options when helpful>

➡️ <your recommended answer and short rationale>

---

❓ **Q2** - **<question title>**: <question body>

➡️ <your recommended answer and short rationale>
```

### Rules

- **Recompute the frontier each round:** settled decisions push the frontier outward and unblock downstream questions. A question whose answer depends on another question still open in this round belongs to a *later* round, never this one.
- **Finding facts is your job, never the user's.** When a frontier question depends on a fact in the codebase, filesystem, or environment, look it up yourself (or dispatch a read-only lookup if your host supports it) rather than asking the user. Do not block unrelated frontier questions while gathering facts; only downstream questions wait.
- **Decisions belong to the user:** present each genuine decision clearly with a recommendation and wait for confirmation.
- **Exit condition:** the session ends only when the frontier is empty — every branch of the design tree visited, nothing left silently assumed. Do not implement or act on the plan until the user confirms you have reached a shared understanding.
