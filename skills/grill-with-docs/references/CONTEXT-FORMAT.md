# CONTEXT.md Format

## Structure

```markdown
# {Context Name}

{One or two sentences describing what this context is and why it exists.}

## Language

**Order**:
{One or two sentences defining the term.}
_Avoid_: Purchase, transaction

**Invoice**:
A request for payment sent to a customer after delivery.
_Avoid_: Bill, payment request

**Customer**:
A person or organization that places orders.
_Avoid_: Client, buyer, account
```

## Rules

- **Be opinionated:** pick one canonical term per concept and list synonyms to avoid under `_Avoid_`.
- **Keep definitions tight:** 1–2 sentences max; define what a concept *is*, not its implementation.
- **Domain terms only:** exclude generic programming concepts (timeouts, error types, utility helpers).
- **Group naturally:** use subheadings when natural clusters emerge; otherwise keep a flat list.

## Single vs. Multi-Context Repositories

- **Single context (most repos):** one `CONTEXT.md` (at repo root or the existing project context path).
- **Multiple contexts:** a `CONTEXT-MAP.md` at the repo root listing each context, its `CONTEXT.md` path, and relationships between contexts:

```markdown
# Context Map

## Contexts

- [Ordering](./src/ordering/CONTEXT.md): receives and tracks customer orders
- [Billing](./src/billing/CONTEXT.md): generates invoices and processes payments

## Relationships

- **Ordering → Fulfillment**: Ordering emits `OrderPlaced` events; Fulfillment consumes them to start picking
- **Ordering ↔ Billing**: Shared types for `CustomerId` and `Money`
```
