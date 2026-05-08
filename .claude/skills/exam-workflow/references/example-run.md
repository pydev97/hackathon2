# Example Run: Library Management System

Concrete walkthrough showing the workflow on a realistic exam problem.

## Mock Problem

```
Build a Library Management System.

1. Librarians (admin) and members (regular users).
2. Members browse books, search by title/author, see availability.
3. Members borrow up to 5 books at once. Each borrow: 14 days.
4. Overdue: fine 5,000 VND per day.
5. Members see borrowing history and current fines.
6. Members must pay outstanding fines before borrowing new books.
7. Librarians: add/edit/remove books, view all borrowings, mark returned.
8. Dashboard: total books, currently borrowed, total fines.
```

## T+0 to T+15: User Reads Problem (manual)

User reads 3 times, takes notes. AI does not participate.

## T+15 to T+25: Phase 1 — Analyze

**Skill executes**: Load `phase1-analyze.md`, customize with problem, send to AI.

**Output highlights**:
- 4 entities: User, Book, Borrow, Fine
- Ambiguity: book copies (1 row vs 1 row per copy?) → recommend single row with `total_copies + available_copies`
- Ambiguity: fine timing (cron vs compute on read?) → recommend compute on read
- Risk: race condition on last copy borrow
- Recommend: SKIP queue/cron (simplify stack)

**User reviews**, confirms. Proceed.

## T+25 to T+40: Phase 2 — BA Deep Dive

**Skill executes**: Load `phase2-ba.md`, send to AI.

**Output highlights**:
- 12 user stories with Gherkin acceptance criteria
- Authorization matrix: 8 rows
- State machine: Borrow (active → returned), Fine (unpaid → paid)
- Business rule: librarian = superset of member (can also borrow)
- Edge case: 2 members + last copy = race
- Edge case: double-click submit = potential duplicate

**Save**: `docs/business-rules.md`

**User reviews**, requests adjustment: "Add 'block deletion of book with active borrows' rule".

**Skill re-prompts**, AI updates, save again.

## T+40 to T+55: Phase 3 — Database

**Skill executes**: Load `phase3-database.md`, send to AI.

**Output**: Full DBML + DDL for 4 tables.

Key decisions:
- `available_copies` denormalized in books (avoid COUNT)
- Fine separate table (payment tracking)
- `user_id` denormalized in fines (efficient lookup)
- Borrows: ON DELETE RESTRICT (preserve history)

**Skill creates Alembic migration**:
```bash
cd apps/api
uv run alembic revision -m "initial library schema"
# AI populates migration content
```

**User reviews migration file** before applying.

```bash
uv run alembic upgrade head
```

Verify:
```bash
docker exec -it my-app-postgres psql -U postgres -d my-app -c "\dt"
# Should see: users, books, borrows, fines
```

## T+55 to T+70: Phase 4 — Frontend Plan

**Skill executes**: Load `phase4-frontend.md`, send to AI.

**Output highlights**:
- 12 pages (3 public + 5 member + 4 admin)
- 8 reusable components needed (DataTable, Pagination, EmptyState, etc.)
- State strategy: keep simple (no React Query)
- API contract: 17 calls mapped
- 3 navigation flows
- UI states defined for every page

**Save**: `docs/frontend-plan.md`

User reviews, confirms.

## T+70 to T+85: Phase 5 — Detailed Flow

**Skill identifies complex endpoints**:
- POST /api/v1/borrows (concurrency!)
- POST /api/v1/borrows/{id}/return (calculation)

Skip simple endpoints (book CRUD, login, etc.)

**Skill executes** Phase 5 prompt for `POST /borrows`:

**Output highlights**:
- 10 numbered steps
- Pessimistic lock at step 6 (SELECT FOR UPDATE on books)
- Pre-checks: outstanding fines, borrow limit
- Atomic update: insert borrow + decrement copies
- Failure modes table: 8 distinct failure paths
- Concurrency analysis: race resolution
- Tests implied: 9 test functions

**Save**: `docs/flows/borrow-create.md`

Quick second run for `POST /borrows/{id}/return`:
- Calculation: fine = days_overdue × 5000
- Side effect: create Fine record if overdue
- Save: `docs/flows/borrow-return.md`

## T+85: Planning Complete

User has:
- ✅ Schema migrated
- ✅ docs/business-rules.md
- ✅ docs/frontend-plan.md  
- ✅ docs/flows/borrow-create.md
- ✅ docs/flows/borrow-return.md

Time spent: 85 min
Time remaining: 4h 35min

## T+85 to T+115: Implement Auth Adaptations (30 min)

User: existing scaffolder has User auth. Need to add `role` field.

Use **Implementation Prompt — Add Field**:
```
Add 'role' field to User model and 'full_name' field.

Reference: docs/business-rules.md Authorization Matrix
- role: VARCHAR(20), CHECK IN ('member', 'librarian'), default 'member'
- full_name: VARCHAR(100), required

Update:
- SQLAlchemy User model
- Pydantic UserResponse, RegisterRequest
- Generate migration
- Update auth_service to set role='member' on register
- Add require_librarian dependency in api/deps/auth.py

After: alembic upgrade head
```

## T+115 to T+200: Book CRUD (1.5h)

```
Implement Book CRUD.

Reference: docs/business-rules.md "Book" section
Schema: see books table in alembic
Pattern: follow auth.py / user_repository.py / auth_service.py

Authorization (from docs):
- POST/PATCH/DELETE: librarian only
- GET: any authenticated user
- Member view: filter deleted_at IS NULL

[continue with 7-file pattern]
```

## T+200 to T+260: Borrow Flow (1h)

This is the complex one. Use detailed flow:

```
Implement POST /api/v1/borrows following docs/flows/borrow-create.md

[paste full detailed flow]

Constraints:
- Use SELECT FOR UPDATE where flow specifies (step 6)
- Pre-check fines (step 4) and limit (step 5) before lock
- Atomic transaction (step 8)
- Logger.info for "borrow_created"

After implementation, verify each step:
| Step | Location | Status |
|------|----------|--------|
```

## T+260 to T+290: Return + Fine (30 min)

Similar flow for return endpoint. Implement Fine model + repository.

## T+290 to T+330: Frontend Implementation (40 min)

Use frontend-plan.md for guidance:
- Implement /books, /books/[id], /my-borrows pages
- Use existing FormInput, AuthGuard
- Add new components: DataTable, Pagination, EmptyState

## T+330 to T+345: Polish + Submit (15 min)

- README from template
- Final commit
- Verify Docker compose works
- Submit

## Total: 5h 45min spent, 15min buffer

## Key Insights From This Run

1. **Planning paid off**: Borrow flow had 8 distinct failure modes — all caught in plan, none missed in code

2. **Documents serve dual purpose**: BA doc became README appendix → submission self-contained

3. **AI followed plan faithfully** because we always pasted relevant sections

4. **Cut scope decisions made early**: Skip queue/cron decision in Phase 1 saved 30 min later

5. **Detailed flow only for 2 endpoints** — simple CRUD didn't need it, saved time

## What Could Go Wrong

If user skipped Phase 2 (BA Deep Dive):
- Would miss "block book deletion with active borrows"
- Would miss "compute live fine for active overdue"
- Would refactor mid-implementation when realizing issues

If user skipped Phase 5 (Detailed Flow):
- Borrow endpoint would have race condition (no SELECT FOR UPDATE)
- Return endpoint might miss creating Fine record
- Discover bugs during testing → fix in panic mode

If user skipped Phase 4 (Frontend Plan):
- Build pages inconsistently
- Reinvent components per page
- Miss empty/error states (most missed)
- Refactor 1-2 pages when noticing duplication

The 85-minute investment prevented all of these.
