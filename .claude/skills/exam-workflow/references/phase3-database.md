# Phase 3: DESIGN DATABASE

**Duration**: 15 minutes (T+40 to T+55)
**Input**: Phase 1 entities + Phase 2 business rules
**Output**: ER diagram + DDL + Alembic migration applied

## Purpose

Design schema following project conventions. Generate migration ready to apply.

## Always Run This Phase

Even simple problems need DB design. Schema mistakes are hardest to fix later.

## Prompt Template

```
Based on entities + business rules, design the database schema.

## PROJECT CONVENTIONS (MUST FOLLOW)

Tech: PostgreSQL 16 + SQLAlchemy 2.0 async + Alembic

Standards:
- IDs: UUID (gen_random_uuid())
- Timestamps: TIMESTAMPTZ (never TIMESTAMP)
- Money: NUMERIC(10, 2) (never FLOAT)
- Enums: VARCHAR with CHECK (never DB ENUM type)
- All entities have: id, created_at, updated_at, deleted_at (soft delete)
- All FKs: must have index (Postgres doesn't auto-index)
- All FKs: must specify ON DELETE (CASCADE/SET NULL/RESTRICT)
- UNIQUE on email/slug/username

Naming:
- Tables: snake_case plural (orders, order_items)
- Columns: snake_case (created_at)
- FKs: <table>_id (user_id)
- Indexes: idx_<table>_<columns>
- Constraints: chk_<table>_<column>, uq_<table>_<columns>

## OUTPUT 1: ER DIAGRAM (DBML format)

```dbml
Table users {
  id uuid [pk]
  email varchar(255) [unique, not null]
  ...
}

Ref: orders.user_id > users.id [delete: cascade]
```

## OUTPUT 2: SQL DDL (Full)

For each table:
- All columns with types and constraints
- All indexes (including partial indexes for hot queries)
- CHECK constraints for enums
- FK with ON DELETE behavior
- Trigger for auto-updating updated_at

Example:
```sql
CREATE TABLE example (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at TIMESTAMPTZ,
    CONSTRAINT chk_example_status CHECK (status IN ('pending', 'active', 'closed'))
);

CREATE INDEX idx_example_user_status ON example(user_id, status) 
    WHERE deleted_at IS NULL;
```

## OUTPUT 3: JUSTIFY DECISIONS

For each non-obvious choice:
- Why this table (vs column)?
- Why this cardinality (1-N vs N-N)?
- Why this index (which query)?
- Why this constraint?
- Why nullable / non-nullable?

## OUTPUT 4: INDEXES — QUERY-DRIVEN

List queries this schema supports:
- Query: "List user's active orders" → uses idx_orders_user_status
- Query: ...

## OUTPUT 5: ANTI-PATTERNS AVOIDED

Confirm:
- [ ] No FLOAT for money
- [ ] No TIMESTAMP without TZ
- [ ] No string enum without CHECK
- [ ] No FK without index
- [ ] No N-N stored as array
- [ ] No business logic in column names

## OUTPUT 6: POTENTIAL ISSUES

Flag:
- Edge cases not covered
- Performance concerns
- Things to verify

## RULES

DO:
- Question every cardinality
- Add indexes for explicit query patterns
- Use VARCHAR with reasonable max (not unlimited TEXT)
- Default values where sensible

DON'T:
- Add fields not implied by requirements
- Over-normalize (split tables for theory)
- Premature denormalization
- Add audit log table unless requested
```

## After AI Output

1. Show schema to user, get approval
2. Convert to Alembic migration:
   ```bash
   cd apps/api
   uv run alembic revision -m "initial schema"
   # AI fills migration content based on DDL
   ```
3. Review migration file before applying
4. Apply: `uv run alembic upgrade head`
5. Verify: `docker exec -it <postgres-container> psql -U postgres -d <db> -c "\dt"`

## Quick Validation Checklist

```
ENTITY:
□ Every entity has id (UUID)?
□ Every entity has created_at, updated_at?
□ Soft delete needed? deleted_at?

FIELDS:
□ Email/username/slug have UNIQUE?
□ Money uses NUMERIC?
□ Time uses TIMESTAMPTZ?
□ Enums have CHECK constraint?
□ NOT NULL for fields actually required?

RELATIONSHIPS:
□ Every FK has its own index?
□ Every FK has explicit ON DELETE rule?
□ N-N has junction table (not array)?

INDEXES:
□ Indexes match actual query patterns?
□ Composite index column order correct?
□ Partial indexes for hot queries?

EDGE CASES:
□ Cascade delete safe?
□ N+1 query avoided?
□ Schema supports pagination/filter/sort?

CONSTRAINTS:
□ CHECK for enums?
□ UNIQUE in right places?
□ Orphan records prevented?
```

## When to Adjust

- "Missing index for X" → "Add index for query pattern: [describe]"
- "Cardinality wrong" → "Change [relation] from [X] to [Y] because [reason]"
- "Soft delete not needed" → "Remove deleted_at from [tables] — these are immutable history"

## When to STOP

If schema has > 10 tables, ambiguous cardinalities, or complex domain → 
**STOP and reconsider scope**. Schema too complex for 6h exam.

## Transition to Phase 4

After migration applied:
> "Schema applied. Continue to Phase 4 (Frontend Plan)?"
