---
paths:
  - "apps/api/**/repositories/**"
  - "apps/api/**/migrations/**"
  - "apps/api/**/db.py"
  - "apps/api/**/models.py"
---

# Database & Transactions (PostgreSQL 16)

## Mọi Table Phải Có
```sql
CREATE TABLE example (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v7(),
    -- business columns
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at TIMESTAMPTZ
);

CREATE TRIGGER set_updated_at BEFORE UPDATE ON example
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

-- Index FK luôn (Postgres không tự index)
CREATE INDEX idx_example_user_id ON example(user_id);
```

## Type Mapping
| Domain | PostgreSQL | Python | TypeScript | JSON |
|---|---|---|---|---|
| ID | `UUID` | `UUID` | `string` | string |
| Money | `NUMERIC(10, 2)` | `Decimal` | `string` | string |
| Timestamp | `TIMESTAMPTZ` | `datetime` (UTC) | `string` (ISO 8601) | string |
| Enum | `TEXT` + `CHECK` | `Literal[...]` | union string | string |
| Soft delete | `deleted_at TIMESTAMPTZ` | `datetime \| None` | `string \| null` | string/null |
| JSON | `JSONB` | `dict` | structured type | object |
| Boolean | `BOOLEAN NOT NULL DEFAULT FALSE` | `bool` | `boolean` | boolean |

## Naming (DB column → JSON)
- DB: `snake_case` (`created_at`)
- Python: `snake_case` (`created_at`)
- JSON: `camelCase` (`createdAt`) — tự động qua Pydantic alias

## Transaction Rules
- Commit/rollback ở `get_db()` dependency, KHÔNG ở route/repository
- Repository dùng `db.flush()`, KHÔNG `db.commit()`
- Service dùng `async with db.begin_nested()` cho savepoint
- Pessimistic lock: `select(...).with_for_update()`
- Optimistic lock: `__mapper_args__ = {"version_id_col": version}`
- Read-heavy route: dùng `DbSessionReadOnly` (set TX read only)

## Migration (Alembic)
- Mọi migration có `downgrade()` working
- Backward compatible: deploy DB trước, code sau
- KHÔNG edit migration đã merge vào `develop`/`main`
- Tên: `add_orders_status_index`, không `update_db`
- Review autogenerate, không tin 100%

## Indexing
- Index theo query pattern thực tế
- Composite index: cột selectivity cao trước
- Partial index cho hot query: `WHERE status = 'pending'`
- Drop index không dùng (mỗi index làm chậm write)

## Forbidden
- ❌ Raw SQL với f-string (SQL injection)
- ❌ N+1 query (dùng `selectinload`, `joinedload`)
- ❌ Query trong loop
- ❌ `SELECT *` ở production (specify columns)
- ❌ Transaction dài (>1s) — chia nhỏ
- ❌ Foreign key không index
