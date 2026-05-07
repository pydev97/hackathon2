# Project Scaffolder

Generates a production-ready monorepo skeleton for Next.js + FastAPI + PostgreSQL projects.

## What You Get

- **Backend**: FastAPI + Python 3.12 + SQLAlchemy 2.0 (async) + Pydantic v2
- **Frontend**: Next.js 15 + TypeScript + Tailwind + shadcn-ready
- **Database**: PostgreSQL 16 + Redis 7 (via Docker Compose)
- **Auth**: Self-built JWT with refresh token rotation
- **Architecture**: Functional Core, Imperative Shell with clean layering
- **CI/CD**: GitHub Actions workflows
- **Conventions**: Full CLAUDE.md (1377 lines) for AI-assisted coding
- **Docs**: Architecture, auth flow, ADR template
- **Git**: Initialized with main + develop branches (GitFlow ready)

## Usage

```bash
chmod +x init-project.sh
./init-project.sh my-awesome-app
```

## Prerequisites

The script will warn if missing, but you'll need:
- `git` (required for init)
- `python3` (for JWT secret generation)
- `docker` (to run Postgres/Redis)
- `uv` (Python package manager) — install: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- `pnpm` (Node package manager) — install: `npm install -g pnpm`

## What Happens

1. Creates project directory with full structure
2. Copies all config files (pyproject.toml, package.json, tsconfig, etc.)
3. Generates skeleton code:
   - Auth flow (register/login/refresh/logout)
   - Database models + initial Alembic migration
   - DI dependencies
   - Exception handlers
   - FE auth store + API client
4. Creates `.env` files with auto-generated JWT secret
5. Initializes git with `main` + `develop` branches
6. Makes initial commit

## After Running

```bash
cd my-awesome-app

# Start infrastructure
docker compose up -d

# Backend (terminal 1)
cd apps/api
uv sync
uv run alembic upgrade head
uv run uvicorn src.main:app --reload

# Frontend (terminal 2)
cd apps/web
pnpm install
pnpm dev
```

Open http://localhost:3000

## Customization

Edit `templates/` files to change defaults. Re-run `generate_templates.py` after editing the inline content in that file.

## Files Generated

~70 files including:
- Config: `pyproject.toml`, `package.json`, `tsconfig.json`, `tailwind.config.ts`, `biome.json`, `docker-compose.yml`
- Backend: complete auth flow, DI, exception handling, structured logging
- Frontend: Next.js App Router, auth store (Zustand), API client, login page
- Docs: README, CLAUDE.md, architecture, auth flow, ADR-001
- CI: GitHub Actions for both apps
