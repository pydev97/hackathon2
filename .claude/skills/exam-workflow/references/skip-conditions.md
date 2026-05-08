# Skip Conditions

When to skip phases for time efficiency.

## Phase 0: Reading Problem (NEVER SKIP)

This is human-only. AI cannot do this for the user. 15 minutes minimum.

## Phase 1: Analyze Requirements (NEVER SKIP)

Always run. Even simplest exam needs requirement analysis. 10 minutes.

## Phase 2: BA Deep Dive (CONDITIONAL)

### Skip if:
- Pure CRUD with no business rules
- No state machines, calculations, complex authorization
- < 3 entities
- "Simple notes app" or "basic todo list" type problems

### Always run if:
- Has financial calculations (orders, fines, payments)
- Has state machines (pending → confirmed → shipped)
- Has multi-role authorization (member vs admin vs owner)
- Has concurrency-sensitive operations (stock, booking)
- Has time-based rules (expiry, deadlines, due dates)
- Has quotas/limits (max N per user)

### Default: Run for typical exam

Most exams have at least 1 of the "always run" criteria.

## Phase 3: Design Database (NEVER SKIP)

Schema mistakes are hardest to fix. Always 15 minutes for design.

Even simple problems benefit from explicit schema review.

## Phase 4: Frontend Plan (CONDITIONAL)

### Skip if:
- API-only problem (no FE)
- < 5 pages total
- All pages are very simple (1 list + 1 form)
- Reusing 95% existing FE patterns (auth flow only)

### Always run if:
- ≥ 5 pages
- Has dashboard with stats
- Has admin section + member section
- Has multiple forms with complex validation
- Has complex navigation (nested, conditional)

### Default: Run for full webapp

If problem says "build a web application", probably needs this.

## Phase 5: Detailed Flow (PARTIAL — selective)

Don't run for ALL endpoints. Only complex ones.

### Plan endpoint if it has:
- Business calculations (totals, fees, discounts)
- State transitions
- Concurrency concerns (FOR UPDATE locks needed)
- Multi-step atomic operations
- Side effects (jobs, emails, notifications)
- Complex authorization

### Skip endpoint if it's:
- Simple CRUD (GET /me, GET /list, basic POST/PATCH/DELETE)
- Pattern-standard (matches existing user/auth pattern)
- Read-only (GET /things)

### Typical count: 1-3 endpoints planned per exam

## Time Budget Check

If you're at:
- T+30 still in Phase 1 → simplify Phase 1 output, move on
- T+50 still in Phase 2 → cut to Phase 3 immediately
- T+70 still in Phase 3 → schema is too complex, simplify scope
- T+85 still in Phase 4 → skip Phase 5, start coding
- T+100 still in any phase → STOP, code with what you have

**Rule**: Cap planning at 90 minutes total. Better to start coding with imperfect plan than to never start.

## Decision Algorithm

```
Read problem statement.

if simple_CRUD_no_business_logic:
    Run: 1, 3, partial 4 (just list pages)
    Skip: 2, 5
    Time: ~30 min

elif typical_webapp_with_business_rules:
    Run: 1, 2, 3, 4, partial 5 (1-2 endpoints)
    Time: ~85 min

elif complex_domain_many_features:
    Run: 1, 2, 3, 4, full 5 (3-5 endpoints)
    But CONSIDER: cut scope first
    Time: 90 min hard limit

elif api_only_no_frontend:
    Run: 1, 2, 3, 5
    Skip: 4
    Time: ~70 min
```

## Real Examples

### Example 1: "Todo app with auth"
- Skip Phase 2 (no business rules)
- Skip Phase 5 (simple CRUD)
- Run Phase 1, 3, 4
- Total planning: ~40 min

### Example 2: "Library management" (the example we ran)
- Run all 5 phases
- Phase 5: only POST /borrows (the complex one)
- Total: ~85 min

### Example 3: "Banking transfer system"
- Run all 5 phases
- Phase 5: planning POST /transfer (concurrency-critical), POST /reverse-transfer
- Total: ~90 min

### Example 4: "REST API for inventory" (no FE)
- Run Phase 1, 2, 3, 5
- Skip Phase 4
- Total: ~70 min
