---
name: domain-modeling
description: "Build and sharpen a project's domain model: challenge fuzzy terminology, invent edge-case scenarios, maintain the ubiquitous glossary (CONTEXT.md), and record Architecture Decision Records (docs/adr/). Use when discussing domain vocabulary, writing or editing CONTEXT.md, or recording ADRs."
---

# Domain Modeling

Actively build and sharpen a project's domain model as you design: challenge fuzzy terms, invent edge-case scenarios, and write the glossary and architectural decisions down the moment they crystallize.

*(Merely reading `CONTEXT.md` for vocabulary is not this skill — this skill is for actively evolving the domain model.)*

## Prerequisites & Dependencies

None. Pure repository-file workflow compatible with any codebase and with the glossary/ADR conventions produced by AzBrCodeAgent Grill runs.

## File Structure

### Single-context repository (most projects)

```text
/
├── CONTEXT.md
├── docs/
│   └── adr/
│       ├── 0001-event-sourced-orders.md
│       └── 0002-postgres-for-write-model.md
└── src/
```

### Multi-context repository (when `CONTEXT-MAP.md` exists at root)

```text
/
├── CONTEXT-MAP.md
├── docs/
│   └── adr/              ← system-wide decisions
└── src/
    ├── ordering/
    │   ├── CONTEXT.md
    │   └── docs/adr/     ← context-specific decisions
    └── billing/
        ├── CONTEXT.md
        └── docs/adr/
```

Create files lazily: only create `CONTEXT.md` when the first domain term is resolved, and `docs/adr/` when the first ADR is genuinely needed. (If the repository already places `CONTEXT.md` or ADRs under another folder such as `docs/Context/CONTEXT.md` or `docs/Adr/`, follow the existing project layout.)

## During the Session

### Challenge against the glossary
When the user uses a term that conflicts with `CONTEXT.md`, call it out immediately: *"Your glossary defines 'cancellation' as X, but here you seem to mean Y. Which is it?"*

### Sharpen fuzzy language
When the user uses vague or overloaded words, propose a precise canonical term: *"You're saying 'account' — do you mean Customer or User? Those are different concepts."*

### Discuss concrete scenarios
Stress-test domain relationships with specific edge-case scenarios to expose hidden boundaries and invariants.

### Cross-reference with code
Check whether the codebase agrees with stated domain rules. If code and speech contradict each other, surface the contradiction explicitly.

### Update `CONTEXT.md` inline
Capture resolved terms immediately using [references/CONTEXT-FORMAT.md](references/CONTEXT-FORMAT.md). Keep `CONTEXT.md` strictly devoid of implementation details — it is a ubiquitous-language glossary and nothing else.

### Offer ADRs sparingly
Only propose an ADR when **all three** hold:
1. **Hard to reverse:** changing your mind later carries real cost.
2. **Surprising without context:** a future reader will ask *"why did they do it this way?"*
3. **Result of a real trade-off:** genuine alternatives existed and one was chosen for specific reasons.

If any of the three is missing, skip the ADR. When writing one, follow [references/ADR-FORMAT.md](references/ADR-FORMAT.md).
