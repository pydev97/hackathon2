# Phase 2: BUSINESS ANALYST DEEP DIVE

**Duration**: 15 minutes (T+25 to T+40)
**Input**: Phase 1 output
**Output**: `docs/business-rules.md`

## Purpose

Convert high-level requirements into detailed user stories with acceptance criteria, business rules, edge cases. This document becomes the source of truth for "what should the system do" — referenced when implementing and verifying.

## Skip Condition

Skip this phase if:
- Pure CRUD with no business rules
- No state machines, calculations, or complex authorization
- Less than 3 entities

Otherwise: run.

## Prompt Template

```
Based on Phase 1 analysis, do a Business Analyst deep dive.

You are a senior BA. Your job: surface ALL business rules, acceptance criteria,
edge cases that could trip up implementation. Be exhaustive.

## OUTPUT 1: USER STORIES with ACCEPTANCE CRITERIA

For each feature, write:

### Story X.Y: [Title]

**As a** [role]
**I want** [action]
**So that** [benefit]

**Acceptance Criteria** (Gherkin):

```gherkin
Scenario: [Happy path]
  Given [precondition]
  When [action]
  Then [outcome]
  And [side effect]

Scenario: [Edge case 1]
  Given [edge precondition]
  When [action]
  Then [error/different outcome]

Scenario: [Edge case 2]
  ...
```

Cover for EACH story: 1 happy path + 2-4 edge cases + concurrency if applicable.

## OUTPUT 2: BUSINESS RULES CATALOG

### Authorization Matrix
| Role | Action | Resource | Constraint |
|------|--------|----------|------------|

### Validation Rules
| Field | Constraint | Error Message |
|-------|-----------|---------------|

### State Transitions
For entities with status:
```
Allowed:
  pending → paid (via payment)
  paid → shipped (admin action)

Forbidden:
  cancelled → any
```

### Business Calculations
Formulas with edge cases:
```
total = sum(items) + tax - discount
edge: empty items list → total = 0 (or error?)
```

### Time-Based Rules
Anything date/time-dependent:
- Token expiry: 30 days
- Cancellation window: 24h after creation

### Quotas & Limits
- Max items per order: X
- Max page size: Y

## OUTPUT 3: EDGE CASES PER FEATURE

For each feature, list edge cases NOT in happy path:

**Empty/Boundary**: empty list, max size, zero, negative
**Concurrency**: simultaneous actions, race conditions
**Authorization edge cases**: role changes, expired tokens, ownership transfer
**Data state edge cases**: deleted dependencies, stale data, status changes
**Network/Reliability**: partial failures, timeouts, retries

## OUTPUT 4: AMBIGUITIES UNRESOLVED

After deep dive, flag what's STILL unclear:
| Topic | Unclear | Default assumption | Risk |

## OUTPUT 5: TESTABLE CHECKLIST

Convert to testable items (these become test cases later):

```
Authentication:
[ ] User can register with valid input
[ ] Register fails with duplicate email (409)
[ ] ...

Feature X:
[ ] User can do X
[ ] X blocked when condition Y
[ ] ...
```

Aim for 30-50 testable items for medium-complexity exam.

## RULES

DO:
- Be thorough — find rules implied but not stated
- Question every "obvious" assumption
- Specify exact error messages where possible
- Cover authorization for EVERY action on EVERY resource
- Cover state transitions exhaustively
- Surface all ambiguities even small ones

DON'T:
- Add features not implied by requirements
- Skip "obvious" edge cases (most missed)
- Use vague rules like "must be valid" — specify what's valid
```

## Save Output

Save the full output to `docs/business-rules.md` for reference during implementation.

## Review Checklist

- [ ] Authorization matrix covers every role × every resource × every action
- [ ] State transitions explicit for every status field
- [ ] Calculations have formulas (not just descriptions)
- [ ] Edge cases categorized (not random list)
- [ ] Testable checklist actionable
- [ ] Ambiguities have default assumptions

## When to Adjust

- "Missing authorization for X" → re-prompt: "Add authorization rules for [X resource]"
- "State machine wrong" → re-prompt: "Revise state transitions: [correction]"
- "Edge cases shallow" → re-prompt: "Add more concurrency edge cases for [feature]"

## Transition to Phase 3

After BA doc saved:
> "Business rules documented. Continue to Phase 3 (Database Design)?"
