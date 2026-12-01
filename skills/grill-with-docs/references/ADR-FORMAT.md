# ADR Format

ADRs live in `docs/adr/` (or the repository's existing ADR directory) and use sequential numbering: `0001-slug.md`, `0002-slug.md`, etc.

Create the directory lazily: only when the first ADR is needed.

## Template

```markdown
# {Short title of the decision}

{1–3 sentences: what is the context, what did we decide, and why.}
```

An ADR can be a single concise paragraph. Its value is recording *that* a decision was made and *why*, not filling boilerplate sections.

## Optional Sections

Include these only when they add genuine value:
- **Status** frontmatter (`proposed | accepted | deprecated | superseded by ADR-NNNN`)
- **Considered Options** (when rejected alternatives are worth remembering)
- **Consequences** (when non-obvious downstream effects must be called out)

## Numbering

Scan the ADR directory for the highest existing number and increment by one.

## Qualification Criteria

All three must be true:
1. **Hard to reverse** — meaningful cost to change later.
2. **Surprising without context** — a future reader will wonder why this choice was made.
3. **Real trade-off** — genuine alternatives were weighed and rejected for concrete reasons.

Examples that qualify: architectural shape, cross-context integration patterns, technology choices with lock-in, explicit boundary/scope exclusions, deliberate deviations from obvious defaults, compliance/external constraints, and non-obvious rejected alternatives.
