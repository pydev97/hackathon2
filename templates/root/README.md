# {{PROJECT_NAME}}

Monorepo with Next.js frontend and FastAPI backend.

## Stack

- **Frontend**: Next.js 15 + TypeScript + Tailwind + shadcn/ui
- **Backend**: FastAPI + Python 3.12 + SQLAlchemy 2.0 (async) + Pydantic v2
- **Database**: PostgreSQL 16 + Redis 7
- **Auth**: Self-built JWT (access + refresh token rotation)

## Quick Start

```bash
# 1. Start infrastructure
docker compose up -d

# 2. Backend (terminal 1)
cd apps/api
uv sync
uv run alembic upgrade head
uv run uvicorn src.main:app --reload

# 3. Frontend (terminal 2)
cd apps/web
pnpm install
pnpm dev
```

Open http://localhost:3000

## Project Structure

```
{{PROJECT_NAME}}/
├── apps/
│   ├── api/        # FastAPI backend
│   └── web/        # Next.js frontend
├── docs/           # Architecture docs, ADRs
├── infra/          # Infrastructure configs
├── scripts/        # Dev scripts
├── CLAUDE.md       # Project conventions (read this!)
└── docker-compose.yml
```

## Commands

```bash
# Backend
cd apps/api
uv run pytest                       # Test
uv run ruff check . --fix           # Lint
uv run mypy .                       # Type check
uv run alembic revision --autogenerate -m "description"

# Frontend
cd apps/web
pnpm test
pnpm lint
pnpm type-check
pnpm generate:types                 # Generate API types from OpenAPI
```

## Documentation

- [Project Conventions](./CLAUDE.md)
- [Architecture](./docs/architecture.md)
- [Auth Flow](./docs/auth-flow.md)
- [ADRs](./docs/adr/)
