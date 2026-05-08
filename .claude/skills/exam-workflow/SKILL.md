---
name: exam-workflow
description: Use this skill when the user is doing an AI-assisted coding exam/competition with FastAPI + Next.js + PostgreSQL stack and pastes an exam problem statement. Triggers on phrases like "đề thi", "exam problem", "build a system that", "thi 6 giờ", "AI coding competition", "phân tích đề", or when user pastes a multi-paragraph requirements specification asking to build a webapp. This skill orchestrates a 5-phase planning workflow (analyze requirements → BA deep dive → database design → frontend plan → detailed flow plan) BEFORE any code is written, ensuring 90 minutes of structured planning produces 4-document roadmap that prevents 2-3 hours of mid-exam refactoring. Make sure to use this skill whenever the user mentions an exam, competition, time-boxed coding challenge, or pastes requirements that look like a programming assignment, even if they don't explicitly ask for "planning".
---

# Exam Workflow Skill

A structured 5-phase planning workflow for AI-assisted coding competitions. Optimized for 6-hour fullstack exams using FastAPI + Next.js + PostgreSQL stack.

## When This Skill Triggers

This skill should be used when:

1. User pastes an exam/competition problem statement
2. User mentions time-boxed coding challenge ("6 giờ", "competition", "exam")
3. User asks to plan/analyze before coding ("phân tích đề", "design system for...")
4. User has a multi-paragraph webapp requirements spec

If the user just wants quick CRUD code without planning context, **skip this skill** — they want immediate execution.

## Core Philosophy

**90 minutes of structured planning saves 2-3 hours of debugging/refactoring.**

The workflow produces 4 documents that serve as the roadmap for implementation:
- `docs/business-rules.md` — User stories + acceptance criteria + business rules
- `docs/frontend-plan.md` — Pages + components + state + navigation
- `docs/flows/<endpoint>.md` — Detailed execution flows for complex endpoints
- DB migrations applied

## The 5-Phase Workflow

```
T+0-15    Phase 0: User reads problem 3 times (manual, no AI)
T+15-25   Phase 1: ANALYZE REQUIREMENTS → high-level analysis
T+25-40   Phase 2: BA DEEP DIVE → user stories + business rules → docs/business-rules.md
T+40-55   Phase 3: DESIGN DATABASE → schema + migration applied
T+55-70   Phase 4: FRONTEND PLAN → pages + components → docs/frontend-plan.md
T+70-85   Phase 5: DETAILED FLOW → 1-3 complex endpoints → docs/flows/*.md
T+85+     Implementation begins with full roadmap
```

## How to Execute

When triggered, follow these steps in order:

### Step 1: Verify Trigger Context

Confirm the user is in exam/competition mode. Ask:
- "Tôi nhận thấy đây là đề thi/yêu cầu lớn. Bạn có muốn mình chạy full 5-phase planning workflow không?"

If user confirms, proceed. If user wants quick code, skip this skill and code directly.

### Step 2: Check Skip Conditions

Read `references/skip-conditions.md` to determine if any phase can be skipped based on problem complexity.

Defaults:
- **Skip Phase 2 (BA)** if: simple CRUD, no business rules, basic auth only
- **Skip Phase 4 (FE Plan)** if: < 5 pages, very simple UI
- **Skip Phase 5 (Detailed Flow)** if: all endpoints are simple CRUD
- **Default**: run all 5 phases for typical webapp exam

### Step 3: Execute Each Phase

For each phase, read the prompt template from `references/`, customize with user's exam content, and execute:

| Phase | Prompt Template | Output File |
|-------|----------------|-------------|
| 1. Analyze | `references/phase1-analyze.md` | (analysis in chat) |
| 2. BA Deep Dive | `references/phase2-ba.md` | `docs/business-rules.md` |
| 3. Design DB | `references/phase3-database.md` | Migration + DDL |
| 4. Frontend Plan | `references/phase4-frontend.md` | `docs/frontend-plan.md` |
| 5. Detailed Flow | `references/phase5-flow.md` | `docs/flows/*.md` |

After each phase:
1. Show output to user
2. Ask: "Review this output. Adjust anything?"
3. Iterate based on feedback before moving to next phase

### Step 4: Save All Plans to Files

Critical: planning artifacts must be saved as files so they can be referenced during implementation.

```
docs/
├── business-rules.md      (Phase 2)
├── frontend-plan.md       (Phase 4)
└── flows/
    └── <endpoint>.md      (Phase 5, one per complex endpoint)
```

### Step 5: Implementation Phase Bridge

After all 5 phases done, transition to implementation. Always remind user:

> "Planning complete. When you implement, paste relevant sections from these docs into prompts so AI follows the plan. Use templates in `references/implementation-prompts.md`."

## Critical Rules

**DO**:
- Run phases sequentially — output of phase N feeds phase N+1
- Save all artifacts to `docs/` (file system, not just chat)
- Force AI to be thorough (especially edge cases in Phase 2)
- Adjust plans based on user feedback before moving on
- Default to running all phases for webapp exams

**DON'T**:
- Skip Phase 0 (reading problem 3 times) — this is human-only, AI cannot replace
- Add features not in the problem statement
- Over-plan simple endpoints in Phase 5
- Generate code during planning phases (resist temptation)
- Spend > 90 minutes total on planning

## Anti-Patterns

❌ **Plan-Plan-Plan-No-Code**: Planning takes whole 6 hours, no implementation done
❌ **Skip-All-Plan**: Code directly, miss requirements, refactor 3 times
❌ **Plan-Drift**: AI plans X, code does Y, no verification
❌ **Single-Mega-Prompt**: Tries to plan everything in one prompt → shallow output

## Time Allocation Guard

If at T+85 minutes still in planning phase, **STOP and code**. Better partial implementation than perfect plan with no execution.

## Reference Files

Read these files as needed:

- `references/phase1-analyze.md` — Prompt for Phase 1 (Analyze Requirements)
- `references/phase2-ba.md` — Prompt for Phase 2 (BA Deep Dive)
- `references/phase3-database.md` — Prompt for Phase 3 (Design Database)
- `references/phase4-frontend.md` — Prompt for Phase 4 (Frontend Plan)
- `references/phase5-flow.md` — Prompt for Phase 5 (Detailed Flow)
- `references/skip-conditions.md` — When to skip each phase
- `references/implementation-prompts.md` — Bridge prompts for code phase
- `references/example-run.md` — Example walkthrough with library system
- `templates/business-rules-template.md` — Output template for Phase 2
- `templates/frontend-plan-template.md` — Output template for Phase 4
- `templates/flow-template.md` — Output template for Phase 5

## Stack Assumptions

This skill assumes:
- Backend: FastAPI + SQLAlchemy 2.0 async + Alembic
- Frontend: Next.js 15 (App Router) + TypeScript + Tailwind
- Database: PostgreSQL 16
- Auth: Self-built JWT (access 15min + refresh 30day)
- Tenancy: Single-tenant
- JSON case: camelCase via Pydantic alias_generator

If user's stack differs, adapt prompts accordingly. The workflow itself is stack-agnostic.
