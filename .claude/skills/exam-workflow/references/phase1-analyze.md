# Phase 1: ANALYZE REQUIREMENTS

**Duration**: 10 minutes (T+15 to T+25)
**Input**: Raw exam problem statement
**Output**: High-level analysis (in chat, not saved to file)

## Purpose

Get high-level understanding of the problem. Surface ambiguities. Identify entities, flows, priorities. This is the foundation for all subsequent phases.

## Prompt Template

Use this prompt with the user's exam problem:

```
Analyze this exam problem and output structured analysis. DO NOT write any code.

EXAM PROBLEM:
[paste problem here]

Output the following sections:

## 1. EXPLICIT REQUIREMENTS
- Functional (what the app does)
- Non-functional (performance, scale, security if mentioned)
- Constraints (tech stack, submission format)

## 2. IMPLICIT REQUIREMENTS
Things needed but not stated:
- Auth (if user mentioned but no auth flow specified)
- Pagination (any list endpoint)
- Soft delete (default for production-like)
- Validation rules
- Error handling

## 3. AMBIGUITIES
Format as table. Things unclear from problem statement:
| Topic | What's unclear | Recommended assumption | Risk if wrong |

## 4. ENTITIES
List entities with reasoning:
- Why is this an entity (not a column)?
- Key attributes
- Relationships (1-1 / 1-N / N-N)

## 5. KEY USER FLOWS
3-5 main user journeys, step by step.

## 6. PRIORITY MATRIX
- MUST HAVE: zero point if missing
- SHOULD HAVE: significant points
- NICE TO HAVE: polish

## 7. RISK ASSESSMENT
- Most complex part
- Most error-prone area
- Time-eating areas
- Estimated time per phase

## 8. RECOMMENDATIONS
- Which vertical slice to build FIRST (simplest, foundational)
- Tech additions needed (queue? cron? cache? file storage?)
- What to SKIP if time short

Be brutally honest. Don't add features not requested. Don't over-engineer.
Focus on shipping in 6 hours.
```

## Review Checklist

After AI outputs, verify:

- [ ] All explicit requirements captured
- [ ] Implicit requirements look reasonable (not over-engineered)
- [ ] Ambiguities have sensible default assumptions
- [ ] Entity list complete (not missing major entities)
- [ ] Priority matrix matches user's gut feeling
- [ ] Recommendations are actionable

## When to Adjust

If user says:
- "You missed X" → re-prompt: "You missed [X]. Re-analyze including this."
- "Y is over-engineered" → re-prompt: "Remove Y, problem doesn't require it."
- "I want different priority" → re-prompt: "Move [X] from must-have to nice-to-have."

## Transition to Phase 2

After analysis approved, ask:
> "Analysis approved. Continue to Phase 2 (BA Deep Dive) for user stories + business rules?"

If complex business logic in problem → run Phase 2.
If simple CRUD only → consider skipping Phase 2 (see `skip-conditions.md`).
