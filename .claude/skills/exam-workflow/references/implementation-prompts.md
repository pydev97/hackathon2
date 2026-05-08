# Implementation Prompts

Prompts for the CODE phase (after planning is done). These bridge plan documents to actual code.

## Core Pattern: Reference Plans When Coding

Always paste relevant plan sections into implementation prompts. AI without context = generic code. AI with plan context = aligned code.

## Bootstrap Prompt (start of code phase)

After planning done, first prompt to Claude Code:

```
Planning complete. Ready to implement.

Reference documents available:
- docs/business-rules.md (user stories + business rules)
- docs/frontend-plan.md (page structure)
- docs/flows/*.md (detailed endpoint flows)
- Schema migrated and verified

Read CLAUDE.md for project conventions. Follow them strictly.

Start with vertical slice 1: [name of simplest entity, e.g., "Book CRUD"].

Order:
1. Domain models + repository
2. Service with business logic from docs/business-rules.md
3. DI dependencies
4. Routes
5. Test happy path with curl

After this slice works, we'll apply pattern to other entities.
```

## Per-Feature Prompts

### Implement CRUD Entity (Simple)

```
Implement [Entity] CRUD.

Reference:
- Schema: see books table in alembic migration
- Authorization: see docs/business-rules.md "Authorization Matrix" — [Entity] section
- Pattern: follow auth.py / user_repository.py / auth_service.py

Generate:
1. infrastructure/repositories/[entity]_repository.py
2. domain/models.py (append: [Entity], [Entity]Response, Create[Entity]Request, Update[Entity]Request)
3. domain/exceptions.py (append: [Entity]NotFoundError)
4. domain/services/[entity]_service.py
5. api/deps/repos.py + services.py (append)
6. api/routes/[entity].py
7. main.py (register router)

Skip tests for now.
```

### Implement Complex Endpoint (with detailed flow)

```
Implement [METHOD /path] following docs/flows/[endpoint].md

[paste detailed flow document here]

Constraints:
- Follow CLAUDE.md conventions
- Domain exceptions only (no HTTPException in service layer)
- Use SELECT FOR UPDATE where flow specifies pessimistic lock
- Pure functions for calculations
- Background jobs for side effects (use queue.enqueue, don't await)
- Comprehensive logging at key points

After implementation, verify each step in the flow is implemented:

| Plan Step | Implementation Location | Status |
|-----------|------------------------|--------|

Highlight any steps skipped with reasoning.
```

### Implement Frontend Page

```
Implement page /[route] following docs/frontend-plan.md.

Page spec from plan:
[paste relevant section from frontend-plan.md]

Generate:
- apps/web/src/app/[route]/page.tsx (Server or Client per spec)
- Reuse existing components: FormInput, AuthGuard, etc.
- New components if needed: [list from plan]

Implement ALL UI states from plan:
[paste UI states section]

After implementation, verify:
- [ ] All UI states present (loading, empty, error, has-data)
- [ ] All API calls match plan
- [ ] All actions/buttons present
- [ ] Form validation matches plan
```

### Implement Form Page

```
Implement form page for [feature] from docs/frontend-plan.md.

Form spec:
[paste form spec table from plan]

Use:
- React Hook Form for state
- Zod for validation (define schema in lib/validation/)
- FormInput component (existing)
- ApiClientError handling for API errors

Behavior:
- Disable submit while loading
- Show inline errors per field (aria-invalid)
- General error at top with role="alert"
- On success: [redirect/toast/refresh per plan]
- Map API errors to fields where possible (409 → email, 422 → field)
```

## Verify Prompts

### After Each Slice

```
Verify slice [N] against business rules.

Read:
- docs/business-rules.md "Acceptance Criteria" section for [feature]
- docs/business-rules.md "Authorization Matrix" for [feature]

Test each scenario:
- [ ] Happy path: curl success
- [ ] Edge case 1: appropriate error
- [ ] Edge case 2: appropriate error
- [ ] Authorization: forbidden access blocked

Report results. Fix any failures before next slice.
```

### Mid-Exam Health Check

```
Status check at T+[N] hours.

Done so far:
- [list]

Remaining from plan:
- [list]

Suggest:
1. What to cut to fit remaining time
2. Order of remaining tasks
3. Risk areas

Be brutally honest about exam priorities.
```

## Debug Prompts (when stuck)

### Behavior Diff

```
Endpoint [path] behaving wrong.

Expected: [from docs/business-rules.md acceptance criteria]
Actual: [what's happening]

Request: [curl command]
Response: [actual response]
Logs: [paste]
Code: [paste relevant]

Diagnose root cause. Fix proposal. Verify against plan.
```

### Verification Drift

```
Code seems to drift from plan.

Plan: [paste relevant section from docs/]
Code: [paste current implementation]

What's different? Should code change to match plan, or plan to match code?
Recommend approach.
```

## Submission Prompts

### Generate README

```
Generate comprehensive README.md.

Sections:
1. Project name + description
2. Stack (FastAPI + Next.js + PostgreSQL)
3. Setup instructions (numbered, copy-pasteable)
4. How to run (dev mode commands)
5. Demo accounts (email + password for tester)
6. Features (with checkmarks for completed):
   - [list from docs/business-rules.md testable checklist]
7. Known limitations / out of scope
8. Architecture decisions (3-5 key choices, reference docs/)

Embed planning artifacts as appendix:
- Acceptance criteria summary (from docs/business-rules.md)
- Schema diagram (from docs/database.md or migration)

This makes the submission self-contained for reviewers.
```

### Final Cleanup

```
Final cleanup pass:
1. Remove console.log / print debug statements
2. Remove TODO comments
3. Verify .env.example complete
4. Verify .gitignore excludes .env, node_modules, .venv, .next
5. Run alembic upgrade head one final time
6. Commit with message: "chore: final submission"
7. Verify git log clean (one commit per feature)

Don't add new features. Just polish existing.
```

## Anti-Patterns

❌ **Skip plan reference**: "Implement orders" without pasting plan → AI generic code

❌ **Plan-Code drift**: Code doesn't match plan, no verification → bugs in submission

❌ **Single mega prompt**: "Implement everything" → AI overwhelmed, output incomplete

❌ **No verification**: Code generated, never checked against plan → miss requirements

✅ **Always**: Paste relevant plan section + verify against it after coding
