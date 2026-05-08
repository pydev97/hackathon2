# Phase 4: FRONTEND ARCHITECTURE PLAN

**Duration**: 15 minutes (T+55 to T+70)
**Input**: Requirements + business rules + schema
**Output**: `docs/frontend-plan.md`

## Purpose

Design FE structure: pages, components, state, navigation, API contracts. Becomes guide for FE implementation, ensures consistency across pages.

## Skip Condition

Skip if:
- Less than 5 pages
- Very simple UI (1-2 forms, 1 list)
- API-only (no FE in problem)

## Prompt Template

```
Design the Frontend architecture for this exam.

## STACK
- Next.js 15 App Router
- TypeScript strict
- Tailwind CSS + optional shadcn/ui
- Zustand for global state (auth)
- React Hook Form + Zod for forms
- Existing patterns: see apps/web/src/app/(authenticated)/dashboard

## OUTPUT 1: PAGE INVENTORY

Organized by route group:

### Public Routes
- /
- /login
- /register

### Authenticated Routes  
- /(authenticated)/dashboard
- /(authenticated)/[entity]
- /(authenticated)/[entity]/[id]
- /(authenticated)/[entity]/new

### Admin Routes (if applicable)
- /(authenticated)/admin/...

For each page:
- Path
- Component type (Server / Client)
- Auth requirement
- Purpose (1 sentence)
- Data fetched
- Forms/Inputs
- Actions (buttons, links)
- Navigation from/to

## OUTPUT 2: COMPONENT INVENTORY

### A. Existing Reusable
- FormInput, AuthGuard, Navbar (already in project)

### B. New Reusable Needed
For each:
- Name (PascalCase)
- Location (components/ui/ or components/[feature]/)
- Props interface (TypeScript)
- Used in (which pages)
- Purpose (1 sentence)

### C. Page-Specific
Don't extract until used 3+ times.

## OUTPUT 3: STATE MANAGEMENT STRATEGY

### Global (Zustand)
- Auth state (existing)
- Anything else?

### Server State
- Use fetch + useState/useEffect (don't add React Query for 6h exam)
- Refetch on mutations

### Form State (React Hook Form + Zod)
- Local per form
- Validation schemas in lib/validation/

### URL State (useSearchParams)
- Filters, sorts, pagination cursors

## OUTPUT 4: API CONTRACT

| Page | When | API Call | Body | Response |
|------|------|----------|------|----------|

## OUTPUT 5: NAVIGATION FLOWS

For 3-5 main user journeys:

```
Flow: [Name]
Step 1: User on [page] 
Step 2: Click [action] → [page]
Step 3: API call: [endpoint]
Step 4: Result → [page]
```

## OUTPUT 6: UI STATES PER PAGE

For EACH page, ALL states:
1. Loading (initial fetch)
2. Empty (no data)
3. Filtered-empty (search no match)
4. Has-data (normal)
5. Error (network/server error)
6. Loading-more (pagination)
7. Specific states (depending on page logic)

Don't skip empty/error states — most missed.

## OUTPUT 7: FORM SPECIFICATION

For each form:

| Field | Type | Required | Validation | Error Message |
|-------|------|----------|------------|---------------|

Submit behavior:
- Disable while submitting
- Inline errors per field
- Toast/error display
- On success: redirect/refresh

Edge cases:
- API 409 → field-level error
- API 422 → map to fields
- Network error → retry button

## OUTPUT 8: COMPONENT HIERARCHY

For most complex page, draw tree:
```
<Page>
├── <Header>
├── <FilterBar>
│   └── <SearchInput />
├── <DataTable>
│   └── <Row /> per item
└── <Pagination />
```

## RULES

DO:
- Map every requirement to specific page(s)
- Define EVERY UI state (loading, empty, error)
- Reuse existing patterns
- Be specific about Server vs Client Components

DON'T:
- Over-design with 50 components
- Premature abstraction (no Generic<T> until needed)
- Add pages not in requirements
- Skip empty/error states
```

## Save Output

Save to `docs/frontend-plan.md`.

## Review Checklist

- [ ] Every requirement maps to at least one page
- [ ] Existing components (FormInput, AuthGuard) referenced not redesigned
- [ ] State strategy clear for each scope (global/server/form/URL)
- [ ] API contract complete (no missing endpoints)
- [ ] Empty + error states defined for every page
- [ ] Forms have validation specs
- [ ] Component hierarchy reasonable (not over-engineered)

## When to Adjust

- "Page X missing" → "Add page for [feature]"
- "Too many components" → "Inline these for simplicity: [list]"
- "Missing UI state" → "Add [state] to [page]"

## Transition to Phase 5

After FE plan saved:
> "Frontend planned. Continue to Phase 5 (Detailed Flow) for complex endpoints?"
