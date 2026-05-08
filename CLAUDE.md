# my-awesome-app - Project Conventions

> Rules ngắn gọn, hành động cụ thể. Đọc top-down theo độ ưu tiên.
> Khi conflict giữa file này và code thực tế: code mới nhất là source of truth, update file này ngay.
> Chi tiết từng domain xem `.claude/rules/`.

---

## Stack & Architecture

- **Frontend**: Next.js 15 (App Router) + TypeScript strict + Tailwind + shadcn/ui
- **Backend**: FastAPI + Python 3.12 + SQLAlchemy 2.0 (async) + Pydantic v2
- **Database**: PostgreSQL 16 + Redis 7
- **Background jobs**: arq
- **Auth**: Self-built JWT (access + refresh token)
- **Tenancy**: Single-tenant (no `tenant_id`/`organization_id`)
- **JSON case**: camelCase (Pydantic alias_generator)
- **Branch model**: GitFlow (`main` + `develop` + feature branches)
- **Architecture**: Functional Core, Imperative Shell
- **Repo**: Monorepo (`apps/web` + `apps/api`)
- **Deploy**: Vercel (FE) + Fly.io/Railway (BE) + Neon/Supabase (DB)

---

## CRITICAL RULES (MUST follow)

1. **Architecture layers**: Route -> Service -> Repository -> Infrastructure. KHONG skip layer.
2. **DI syntax**: Luon dung `Annotated[T, Depends(...)]`, KHONG dung `T = Depends(...)`.
3. **Transaction boundary**: O dependency `get_db()`, KHONG o route hoac repository.
4. **Money**: `NUMERIC(10,2)` o DB + `Decimal` o Python + `string` o JSON. KHONG dung `FLOAT`.
5. **Time**: `TIMESTAMPTZ` o DB + UTC o backend + ISO 8601 string o API. KHONG dung `TIMESTAMP`.
6. **ID**: UUID v7 cho moi entity. KHONG dung auto-increment integer.
7. **Type safety**: TypeScript `strict: true`. Python `mypy --strict`. KHONG dung `any`/`Any` khong co comment giai thich.
8. **Soft delete**: `deleted_at TIMESTAMPTZ`. Hard delete chi khi GDPR yeu cau.
9. **Error**: Domain raise domain exception, KHONG raise `HTTPException` trong domain/service.
10. **Secret**: KHONG bao gio commit. Dung env variable + Pydantic Settings.
11. **JSON**: API response/request luon `camelCase`. Internal Python code dung `snake_case`.

---

## Naming Conventions

### Python
- File: `snake_case.py`
- Class: `PascalCase`
- Function/variable: `snake_case`
- Constant: `UPPER_SNAKE_CASE`
- Private: `_leading_underscore`
- Pydantic DTO: `<Action><Entity>Request/Response`
- Enum value: `UPPER_SNAKE_CASE`

### TypeScript
- File component: `PascalCase.tsx` (`OrderForm.tsx`)
- File util/hook: `camelCase.ts` (`useOrders.ts`)
- Component: `PascalCase`
- Function/variable: `camelCase`
- Constant: `UPPER_SNAKE_CASE`
- Type/interface: `PascalCase`
- Hook: prefix `use*`
- Boolean: prefix `is*`, `has*`, `can*`, `should*`

### Database
- Table: `snake_case`, plural (`orders`, `order_items`, `refresh_tokens`)
- Column: `snake_case` (`created_at`, `password_hash`)
- FK: `<table>_id` (`user_id`, `order_id`)
- Index: `idx_<table>_<columns>`
- Constraint: `<type>_<table>_<columns>` (`uq_users_email`, `chk_orders_status`)

### API
- URL path: `kebab-case`, plural (`/order-items`, `/refresh-tokens`)
- Query param: `camelCase` (`createdAfter`, `sortBy`)
- JSON field: `camelCase` (`createdAt`, `userId`) — auto qua Pydantic alias
- Header: standard names hoac `X-<Pascal-Case>` (`X-Request-ID`)

### Git
- Branch: `kebab-case` (`feat/add-order-cancel`)
- Commit: Conventional Commits

---

## Reference Implementations

- **Auth route**: `apps/api/src/api/routes/auth.py`
- **Auth service**: `apps/api/src/domain/services/auth_service.py`
- **JWT utils**: `apps/api/src/infrastructure/auth/jwt.py`
- **Password utils**: `apps/api/src/infrastructure/auth/password.py`
- **User repo**: `apps/api/src/infrastructure/repositories/user_repository.py`
- **DI deps**: `apps/api/src/api/deps/`
- **Domain exceptions**: `apps/api/src/domain/exceptions.py`
- **Exception handler**: `apps/api/src/api/exception_handlers.py`
- **Test fixture**: `apps/api/tests/conftest.py`
- **Test auth flow**: `apps/api/tests/integration/test_auth.py`
- **FE auth store**: `apps/web/src/lib/auth/store.ts`
- **FE API client**: `apps/web/src/lib/api/client.ts`
- **FE login page**: `apps/web/src/app/login/page.tsx`
- **FE protected route**: `apps/web/src/app/(authenticated)/layout.tsx`
- **FE error boundary**: `apps/web/src/app/error.tsx`

---

## Tooling

### Backend
```bash
# Package manager: uv
uv sync
uv run uvicorn src.main:app --reload
uv run pytest
uv run ruff check . --fix
uv run mypy .
uv run alembic upgrade head
uv run alembic revision --autogenerate -m "description"
```

### Frontend
```bash
# Package manager: pnpm
pnpm install
pnpm dev
pnpm test
pnpm test:e2e
pnpm lint
pnpm type-check
pnpm generate:types
pnpm build
```

### Monorepo (root)
```bash
docker compose up -d             # Postgres + Redis
docker compose down
pnpm dev:all                     # Chay ca FE + BE
```

### Pre-commit
```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.8.0
    hooks: [{id: ruff}, {id: ruff-format}]
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.13.0
    hooks: [{id: mypy}]
  - repo: local
    hooks:
      - id: biome
        name: biome
        entry: pnpm biome check --apply
        language: system
        files: \.(ts|tsx|js|jsx)$
```

---

## When In Doubt

1. Check **Reference Implementations** files
2. Follow existing pattern trong codebase
3. Hoi qua PR comment truoc khi tao pattern moi
4. Update file nay neu phat hien rule moi hoac rule outdated
5. Tao ADR neu la quyet dinh kien truc

---

## Maintenance

- Owner: [PhucLQ]
- Review cadence: moi quy hoac sau major refactor
- Update protocol: PR co tag `docs/conventions`, >=1 reviewer

*Last updated: 2026-05-08*
