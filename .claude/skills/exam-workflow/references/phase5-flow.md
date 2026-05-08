# Phase 5: DETAILED FLOW PLAN

**Duration**: 15 minutes (T+70 to T+85)
**Input**: Schema + business rules
**Output**: `docs/flows/<endpoint>.md` (one per complex endpoint)

## Purpose

Force AI to drill into endpoint execution details: validation, locking, calculations, persistence, side effects. Avoid shallow plans like "create endpoint X".

## Skip Condition

Skip endpoints that are:
- Simple CRUD (GET /me, GET /list, basic POST)
- Pattern-standard (no business logic)

ONLY plan endpoints that have:
- Business calculations (totals, fees, discounts)
- State transitions (pending → paid → shipped)
- Concurrency concerns (stock, balance, booking)
- Multi-step atomic operations (transfer money)
- Complex side effects (multiple jobs, notifications)
- Complex authorization (multi-level, ownership chains)

For typical webapp exam: 1-3 endpoints qualify.

## Identify Complex Endpoints

Before running, list endpoints from API contract (Phase 4 OUTPUT 4) that fit criteria above.

Example for library exam:
- ✅ POST /borrows (concurrency, multiple checks, atomic)
- ✅ POST /borrows/{id}/return (calculation, side effects)
- ❌ GET /books (simple list)
- ❌ POST /books (simple create)

## Prompt Template (Per Endpoint)

```
For endpoint [METHOD /api/v1/path/{id}], design the detailed execution flow.

## Context
- [Business context: what this endpoint does]
- [Authorization rules]
- [Side effects required]
- [Concurrency concerns]

## Output Format

Numbered steps:

1. [Layer] Action description
   ↳ Failure: [scenario] → [error code/HTTP status]

Layers: route / service / repository / external

## Categories to Cover (ALL where applicable)

1. **Auth & Authorization**
   - Token validation
   - User loading
   - Role check
   - Resource ownership

2. **Input Validation**
   - Pydantic schema (auto)
   - Business rules (no duplicates, ranges)
   - Cross-field validation

3. **Pre-conditions**
   - Required entities exist
   - Entities in correct state
   - Quotas not exceeded

4. **Locking Strategy**
   - SELECT FOR UPDATE for inventory/balance
   - Optimistic version check
   - Or no lock (read-only)

5. **Business Calculations**
   - Pure functions
   - Show formulas
   - Edge cases

6. **Database Operations**
   - INSERT/UPDATE/DELETE high level
   - Transaction boundaries
   - Constraint violations to catch

7. **Side Effects (Post-Commit)**
   - Background jobs (with idempotency keys)
   - Cache invalidation
   - Audit logs
   - Webhooks

8. **Response**
   - Status code
   - Headers
   - Body shape

9. **Logging**
   - INFO events
   - WARNING/ERROR scenarios

10. **Edge Cases**
    - Concurrency (race conditions)
    - Network (timeouts, retries)
    - Business (invalid state, stale data)

## End with Failure Modes Summary Table

| Step | Scenario | Error Code | HTTP |
|------|----------|------------|------|

## End with Concurrency Analysis

- Race conditions identified
- Resolution strategy
- Edge cases beyond happy path

## End with Tests Implied

List test functions implied by this flow.

## Rules

DO:
- Be detailed — better too much
- Show error code/exception per failure
- Specify lock strategy explicitly
- Identify ALL side effects
- List edge cases

DON'T:
- Write code (plan only)
- Generic "validate input" — be specific
- Skip authorization
- Forget post-commit side effects
- Assume happy path
```

## Save Output

Each endpoint gets own file: `docs/flows/<endpoint-name>.md`

Naming: replace `/` with `-` and remove special chars.
- `POST /api/v1/borrows` → `docs/flows/borrow-create.md`
- `POST /api/v1/borrows/{id}/return` → `docs/flows/borrow-return.md`

## Review Checklist

- [ ] All 10 categories covered (where applicable)
- [ ] Each step has explicit failure mode
- [ ] Locking strategy explicit (SELECT FOR UPDATE? optimistic?)
- [ ] Side effects listed (or "none" explicitly)
- [ ] Concurrency analysis included
- [ ] Failure modes table complete
- [ ] Tests implied list

## When to Adjust

- "Missing edge case X" → "Add edge case: [scenario]"
- "Locking wrong" → "Change lock strategy to [pessimistic/optimistic/none] because [reason]"
- "Side effect missing" → "Add side effect: [action]"

## Transition to Implementation

After detailed flows saved:

> "Planning complete. You have:
> - docs/business-rules.md
> - docs/frontend-plan.md
> - docs/flows/*.md
> - DB migrated and ready
> 
> When implementing each feature, paste relevant sections into prompts. 
> See `references/implementation-prompts.md` for templates."
