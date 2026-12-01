---
name: grill-with-docs
description: "Relentless design-tree interview to sharpen a plan, requirement, or architecture while simultaneously updating the project's ubiquitous glossary (CONTEXT.md) and recording Architecture Decision Records (docs/adr/) as decisions crystallize. User-invoked only — load only when explicitly requested by the user."
argument-hint: "Describe the plan, feature, or architecture to grill and document"
disable-model-invocation: true
---

# Grill With Docs

Combines a relentless **design-tree interview** with active **domain modeling**: stress-test every requirement and trade-off in structured rounds, while capturing resolved terminology inline in `CONTEXT.md` and recording hard-to-reverse architectural decisions in `docs/adr/`.

## Prerequisites & Dependencies

None. Self-contained interactive workflow that works in any repository (and matches the glossary/ADR conventions produced by AzBrCodeAgent Grill runs).

## Ground Rule: User-Invoked Only

Run this skill only when a human explicitly requests it (for example `/grill-with-docs`). Never load or trigger it automatically.

---

## Part 1 — Design-Tree Interview (Rounds)

Map the topic as a **design tree**: every decision branches into the decisions that hang off it.

Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled — the questions you can ask *now* without guessing at answers you haven't heard yet. Ask the whole frontier in one round: number each question and include your recommended answer. Then wait for the user's answers before computing the next frontier.

Format every round like this:

```markdown
❓ **Q1** - **<question title>**: <question body, may be multiple paragraphs, including concrete multiple-choice options when helpful>

➡️ <your recommended answer and short rationale>

---

❓ **Q2** - **<question title>**: <question body>

➡️ <your recommended answer and short rationale>
```

Interview rules:
- **Recompute the frontier each round:** settled answers unblock downstream questions. Never ask a question whose prerequisite is still open in the same round.
- **Finding facts is your job, never the user's.** Look up codebase facts, schemas, or files yourself before asking. Only downstream questions wait on open fact-finding; ask the rest of the frontier immediately.
- **Decisions belong to the user:** present each genuine trade-off with a recommendation and wait for their call.
- **Exit condition:** stop interviewing only when the frontier is empty — every branch visited, nothing silently assumed. Do not implement code until the user confirms shared understanding.

---

## Part 2 — Domain Modeling Inline (Glossary + ADRs)

As each round progresses, actively sharpen the domain model and update docs **the moment decisions crystallize**:

### File layout (create lazily)

- **Single-context repo (most projects):** `CONTEXT.md` at repo root and `docs/adr/NNNN-slug.md` (if the repo already uses another path such as `docs/Context/CONTEXT.md` or `docs/Adr/`, follow the existing path).
- **Multi-context repo (when `CONTEXT-MAP.md` exists at root):** `CONTEXT-MAP.md` points to per-context `CONTEXT.md` and `docs/adr/` directories; system-wide ADRs live in root `docs/adr/`.
- Create `CONTEXT.md` only when the first domain term is resolved, and `docs/adr/` only when the first ADR is approved.

### Active domain-modeling habits during every round

1. **Challenge against the glossary:** if the user uses a term that conflicts with `CONTEXT.md`, call it out immediately and resolve the canonical term.
2. **Sharpen fuzzy language:** when overloaded words appear (*account*, *status*, *item*, *user*), propose one precise canonical term and list rejected synonyms under `_Avoid_`.
3. **Stress-test with concrete scenarios:** invent edge-case scenarios to expose hidden boundaries and invariants.
4. **Cross-reference with code:** check whether the codebase agrees with stated domain rules; surface contradictions explicitly.
5. **Update `CONTEXT.md` inline:** write resolved terms immediately following [references/CONTEXT-FORMAT.md](references/CONTEXT-FORMAT.md). Keep `CONTEXT.md` strictly devoid of implementation details — it is a ubiquitous-language glossary only.
6. **Offer ADRs sparingly:** propose an ADR only when **all three** hold:
   - **Hard to reverse:** changing direction later carries real cost.
   - **Surprising without context:** a future reader will ask *"why did they do it this way?"*
   - **Result of a real trade-off:** genuine alternatives were weighed and rejected for concrete reasons.
   Write approved ADRs using [references/ADR-FORMAT.md](references/ADR-FORMAT.md).
