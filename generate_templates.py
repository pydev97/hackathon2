"""
Generate all template files for the scaffolder.
Run once to populate the templates/ directory.
"""
import os
from pathlib import Path

TEMPLATES_DIR = Path(__file__).parent / "templates"

# =============================================================================
# Template content
# =============================================================================

TEMPLATES = {}

# -------- ROOT FILES --------

TEMPLATES["root/README.md"] = """# {{PROJECT_NAME}}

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
"""

TEMPLATES["root/.gitignore"] = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
.venv/
env/
.pytest_cache/
.mypy_cache/
.ruff_cache/
.coverage
htmlcov/
*.egg-info/
dist/
build/

# Node
node_modules/
.next/
.turbo/
out/
.pnpm-store/

# Env
.env
.env.local
.env.*.local
!.env.example

# IDE
.vscode/
.idea/
*.swp
*.swo
.DS_Store

# Logs
*.log
logs/

# Docker
.docker/

# OS
Thumbs.db
"""

TEMPLATES["root/.env.example"] = """# Database
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/{{PROJECT_NAME}}
REDIS_URL=redis://localhost:6379/0

# Auth
JWT_SECRET=change-me-to-random-string-min-32-bytes
ACCESS_TOKEN_TTL_MINUTES=15
REFRESH_TOKEN_TTL_DAYS=30
BCRYPT_ROUNDS=10

# CORS
CORS_ORIGINS=["http://localhost:3000"]

# App
DEBUG=true
LOG_LEVEL=DEBUG

# Optional
SENTRY_DSN=
"""

TEMPLATES["root/docker-compose.yml"] = """services:
  postgres:
    image: postgres:16-alpine
    container_name: {{PROJECT_NAME}}-postgres
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
      POSTGRES_DB: {{PROJECT_NAME}}
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 5s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    container_name: {{PROJECT_NAME}}-redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 5s
      retries: 5

volumes:
  postgres_data:
  redis_data:
"""

TEMPLATES["root/package.json"] = """{
  "name": "{{PROJECT_NAME}}",
  "version": "0.1.0",
  "private": true,
  "packageManager": "pnpm@9.0.0",
  "scripts": {
    "dev": "pnpm --filter web dev",
    "build": "pnpm --filter web build",
    "test": "pnpm --filter web test",
    "lint": "pnpm --filter web lint",
    "type-check": "pnpm --filter web type-check"
  },
  "devDependencies": {
    "@biomejs/biome": "^1.9.0"
  }
}
"""

TEMPLATES["root/pnpm-workspace.yaml"] = """packages:
  - "apps/*"
  - "packages/*"
"""

TEMPLATES["root/.pre-commit-config.yaml"] = """repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.8.0
    hooks:
      - id: ruff
        args: [--fix]
        files: ^apps/api/
      - id: ruff-format
        files: ^apps/api/

  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v5.0.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files
        args: [--maxkb=500]
      - id: check-merge-conflict
      - id: detect-private-key
"""

TEMPLATES["root/CHANGELOG.md"] = """# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial project scaffold
- JWT authentication (register, login, refresh, logout)
- User CRUD endpoints
"""

TEMPLATES["root/dev.sh"] = """#!/usr/bin/env bash
# Quick-start dev script: starts infra + backend + frontend
set -e

echo "Starting infrastructure..."
docker compose up -d
sleep 3

echo "Starting backend..."
cd apps/api
uv sync 2>/dev/null || true
uv run alembic upgrade head
uv run uvicorn src.main:app --reload --port 8000 &
BACKEND_PID=$!
cd ../..

echo "Starting frontend..."
cd apps/web
pnpm install
pnpm dev &
FRONTEND_PID=$!
cd ../..

echo ""
echo "✓ Backend:  http://localhost:8000"
echo "✓ API docs: http://localhost:8000/docs"
echo "✓ Frontend: http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop all"

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; docker compose stop" EXIT
wait
"""

# CLAUDE.md will be a placeholder pointing to the real one
TEMPLATES["root/CLAUDE.md"] = """# Project Conventions

> See the full CLAUDE.md template provided separately.
> This file should contain all project conventions for AI-assisted coding.
> Replace this placeholder with the comprehensive CLAUDE.md from your design phase.
"""

# -------- BACKEND FILES --------

TEMPLATES["api/pyproject.toml"] = """[project]
name = "{{PROJECT_NAME}}-api"
version = "0.1.0"
description = "Backend API for {{PROJECT_NAME}}"
requires-python = ">=3.12"
dependencies = [
    "fastapi[standard]>=0.115.0",
    "uvicorn[standard]>=0.32.0",
    "sqlalchemy[asyncio]>=2.0.36",
    "asyncpg>=0.30.0",
    "alembic>=1.14.0",
    "pydantic>=2.9.0",
    "pydantic-settings>=2.6.0",
    "python-jose[cryptography]>=3.3.0",
    "passlib[bcrypt]>=1.7.4",
    "python-multipart>=0.0.12",
    "structlog>=24.4.0",
    "redis>=5.2.0",
    "httpx>=0.28.0",
    "slowapi>=0.1.9",
]

[dependency-groups]
dev = [
    "pytest>=8.3.0",
    "pytest-asyncio>=0.24.0",
    "pytest-cov>=6.0.0",
    "httpx>=0.28.0",
    "ruff>=0.8.0",
    "mypy>=1.13.0",
    "testcontainers[postgres]>=4.8.0",
]

[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
select = [
    "E", "F", "I", "N", "UP", "B", "ASYNC", "S", "A", "RET", "SIM", "TCH", "ARG"
]
ignore = ["S101", "B008"]  # Allow asserts in tests, FastAPI Depends in defaults

[tool.ruff.lint.per-file-ignores]
"tests/**/*.py" = ["S", "ARG"]

[tool.mypy]
strict = true
plugins = ["pydantic.mypy"]
warn_unreachable = true
exclude = ["alembic/"]

[[tool.mypy.overrides]]
module = ["jose.*", "passlib.*"]
ignore_missing_imports = true

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
addopts = "-v --tb=short"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src"]
"""

TEMPLATES["api/.python-version"] = "3.12\n"

TEMPLATES["api/Dockerfile"] = """FROM python:3.12-slim AS builder

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app
COPY pyproject.toml ./
RUN uv sync --frozen --no-dev

FROM python:3.12-slim

WORKDIR /app

# Copy from builder
COPY --from=builder /app/.venv /app/.venv
ENV PATH="/app/.venv/bin:$PATH"

COPY src/ ./src/
COPY alembic.ini ./
COPY alembic/ ./alembic/

EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
"""

TEMPLATES["api/.dockerignore"] = """__pycache__/
*.py[cod]
.venv/
.pytest_cache/
.mypy_cache/
.ruff_cache/
tests/
*.md
.env*
"""

TEMPLATES["api/alembic.ini"] = """[alembic]
script_location = alembic
prepend_sys_path = .
sqlalchemy.url = driver://user:pass@localhost/dbname

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console

[logger_sqlalchemy]
level = WARN
handlers =
qualname = sqlalchemy.engine

[logger_alembic]
level = INFO
handlers =
qualname = alembic

[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic

[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
"""

TEMPLATES["api/alembic/env.py"] = '''import asyncio
from logging.config import fileConfig
from alembic import context
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from src.core.config import get_settings
from src.infrastructure.db import Base
# Import models để Alembic detect
from src.infrastructure.repositories.user_repository import UserModel  # noqa
from src.infrastructure.repositories.refresh_token_repository import RefreshTokenModel  # noqa

config = context.config
settings = get_settings()
config.set_main_option("sqlalchemy.url", settings.database_url)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
'''

TEMPLATES["api/alembic/script.py.mako"] = '''"""${message}

Revision ID: ${up_revision}
Revises: ${down_revision | comma,n}
Create Date: ${create_date}

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
${imports if imports else ""}

# revision identifiers, used by Alembic.
revision: str = ${repr(up_revision)}
down_revision: Union[str, None] = ${repr(down_revision)}
branch_labels: Union[str, Sequence[str], None] = ${repr(branch_labels)}
depends_on: Union[str, Sequence[str], None] = ${repr(depends_on)}


def upgrade() -> None:
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    ${downgrades if downgrades else "pass"}
'''

TEMPLATES["api/alembic/versions/001_initial.py"] = '''"""initial schema with users and refresh_tokens

Revision ID: 001
Revises:
Create Date: 2026-05-08 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Trigger function to auto-update updated_at
    op.execute("""
        CREATE OR REPLACE FUNCTION update_updated_at()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at = NOW();
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)

    # Users table
    op.create_table(
        "users",
        sa.Column("id", sa.UUID(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("email", sa.Text(), nullable=False),
        sa.Column("password_hash", sa.Text(), nullable=False),
        sa.Column("role", sa.Text(), nullable=False, server_default="user"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("email_verified_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("deleted_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.CheckConstraint("role IN ('user', 'admin')", name="chk_users_role"),
    )
    op.create_index("uq_users_email", "users", ["email"], unique=True, postgresql_where=sa.text("deleted_at IS NULL"))

    op.execute("""
        CREATE TRIGGER set_users_updated_at BEFORE UPDATE ON users
        FOR EACH ROW EXECUTE FUNCTION update_updated_at();
    """)

    # Refresh tokens table
    op.create_table(
        "refresh_tokens",
        sa.Column("id", sa.UUID(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("token_hash", sa.Text(), nullable=False, unique=True),
        sa.Column("expires_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column("user_agent", sa.Text(), nullable=True),
        sa.Column("ip_address", sa.Text(), nullable=True),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
    )
    op.create_index(
        "idx_refresh_tokens_user_id_active",
        "refresh_tokens",
        ["user_id"],
        postgresql_where=sa.text("revoked_at IS NULL"),
    )
    op.create_index(
        "idx_refresh_tokens_expires",
        "refresh_tokens",
        ["expires_at"],
        postgresql_where=sa.text("revoked_at IS NULL"),
    )


def downgrade() -> None:
    op.drop_table("refresh_tokens")
    op.execute("DROP TRIGGER IF EXISTS set_users_updated_at ON users")
    op.drop_table("users")
    op.execute("DROP FUNCTION IF EXISTS update_updated_at()")
'''

TEMPLATES["api/src/main.py"] = '''"""FastAPI application entrypoint."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.exception_handlers import register_exception_handlers
from src.api.middleware.request_id import RequestIDMiddleware
from src.api.routes import auth, health
from src.core.config import get_settings
from src.core.lifespan import lifespan
from src.core.logging import setup_logging

setup_logging()
settings = get_settings()

app = FastAPI(
    title="{{PROJECT_NAME}}",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)

# Middleware (order matters: outermost first)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RequestIDMiddleware)

# Exception handlers
register_exception_handlers(app)

# Routes
app.include_router(health.router, tags=["health"])
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
'''

TEMPLATES["api/src/core/config.py"] = '''"""Application configuration."""
from functools import lru_cache
from typing import Annotated

from fastapi import Depends
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")

    # Database
    database_url: str
    redis_url: str

    # Auth
    jwt_secret: str
    access_token_ttl_minutes: int = 15
    refresh_token_ttl_days: int = 30
    bcrypt_rounds: int = 12

    # CORS
    cors_origins: list[str] = ["http://localhost:3000"]

    # App
    debug: bool = False
    log_level: str = "INFO"

    # Optional
    sentry_dsn: str | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]


SettingsDep = Annotated[Settings, Depends(get_settings)]
'''

TEMPLATES["api/src/core/logging.py"] = '''"""Structured logging setup."""
import logging
import sys

import structlog

from src.core.config import get_settings


def setup_logging() -> None:
    settings = get_settings()
    level = getattr(logging, settings.log_level.upper(), logging.INFO)

    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=level,
    )

    processors = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
    ]

    if settings.debug:
        processors.append(structlog.dev.ConsoleRenderer())
    else:
        processors.append(structlog.processors.JSONRenderer())

    structlog.configure(
        processors=processors,  # type: ignore[arg-type]
        wrapper_class=structlog.make_filtering_bound_logger(level),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )
'''

TEMPLATES["api/src/core/lifespan.py"] = '''"""Application lifespan: startup/shutdown."""
from contextlib import asynccontextmanager
from typing import AsyncIterator

import redis.asyncio as redis
from fastapi import FastAPI

from src.core.config import get_settings
from src.infrastructure.db import dispose_engine


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()

    # Startup
    app.state.redis = await redis.from_url(settings.redis_url, decode_responses=True)

    yield

    # Shutdown
    await app.state.redis.aclose()
    await dispose_engine()
'''

TEMPLATES["api/src/domain/exceptions.py"] = '''"""Domain exception hierarchy."""


class DomainError(Exception):
    """Base exception for domain errors."""

    code: str = "DOMAIN_ERROR"

    def __init__(self, message: str = "", details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class NotFoundError(DomainError):
    code = "NOT_FOUND"


class ValidationError(DomainError):
    code = "VALIDATION_ERROR"


class ConflictError(DomainError):
    code = "CONFLICT"


class UnauthorizedError(DomainError):
    code = "UNAUTHORIZED"


class ForbiddenError(DomainError):
    code = "FORBIDDEN"


class BusinessRuleError(DomainError):
    code = "BUSINESS_RULE_VIOLATION"


# Auth-specific
class InvalidCredentialsError(UnauthorizedError):
    code = "INVALID_CREDENTIALS"


class TokenExpiredError(UnauthorizedError):
    code = "TOKEN_EXPIRED"


class InvalidTokenError(UnauthorizedError):
    code = "INVALID_TOKEN"


class UserAlreadyExistsError(ConflictError):
    code = "USER_ALREADY_EXISTS"


class UserNotFoundError(NotFoundError):
    code = "USER_NOT_FOUND"


class UserInactiveError(ForbiddenError):
    code = "USER_INACTIVE"
'''

TEMPLATES["api/src/domain/models.py"] = '''"""Domain models (Pydantic immutable DTOs with camelCase JSON)."""
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    """Base model: serialize camelCase, accept both cases on input."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        str_strip_whitespace=True,
        extra="forbid",
    )


# -------- User --------

UserRole = Literal["user", "admin"]


class User(CamelModel):
    id: UUID
    email: EmailStr
    role: UserRole
    is_active: bool
    email_verified_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class UserResponse(CamelModel):
    id: UUID
    email: EmailStr
    role: UserRole
    created_at: datetime


# -------- Auth --------

class RegisterRequest(CamelModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(CamelModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class TokenPair(CamelModel):
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in: int  # seconds


class RefreshRequest(CamelModel):
    refresh_token: str


class AuthResponse(CamelModel):
    user: UserResponse
    tokens: TokenPair
'''

TEMPLATES["api/src/domain/services/auth_service.py"] = '''"""Authentication service: business logic for register/login/refresh."""
from datetime import datetime, timedelta, UTC
from uuid import UUID, uuid4

from src.core.config import Settings
from src.domain.exceptions import (
    InvalidCredentialsError,
    InvalidTokenError,
    UserAlreadyExistsError,
    UserInactiveError,
)
from src.domain.models import (
    AuthResponse,
    LoginRequest,
    RegisterRequest,
    TokenPair,
    User,
    UserResponse,
)
from src.infrastructure.auth import jwt as jwt_utils
from src.infrastructure.auth import password as pwd
from src.infrastructure.repositories.refresh_token_repository import (
    RefreshTokenRepository,
)
from src.infrastructure.repositories.user_repository import UserRepository


class AuthService:
    def __init__(
        self,
        user_repo: UserRepository,
        token_repo: RefreshTokenRepository,
        settings: Settings,
    ):
        self.user_repo = user_repo
        self.token_repo = token_repo
        self.settings = settings

    async def register(self, request: RegisterRequest) -> AuthResponse:
        existing = await self.user_repo.get_by_email(request.email)
        if existing:
            raise UserAlreadyExistsError(f"Email {request.email} already registered")

        user_id = uuid4()
        password_hash = pwd.hash_password(
            request.password, rounds=self.settings.bcrypt_rounds
        )

        user = await self.user_repo.create(
            id=user_id,
            email=request.email,
            password_hash=password_hash,
            role="user",
        )

        tokens = await self._issue_tokens(user.id, user.role)
        return AuthResponse(user=UserResponse(**user.model_dump()), tokens=tokens)

    async def login(self, request: LoginRequest) -> AuthResponse:
        user = await self.user_repo.get_by_email(request.email)
        if not user:
            raise InvalidCredentialsError("Invalid email or password")

        full_user = await self.user_repo.get_with_password(user.id)
        if not full_user or not pwd.verify_password(
            request.password, full_user["password_hash"]
        ):
            raise InvalidCredentialsError("Invalid email or password")

        if not user.is_active:
            raise UserInactiveError("Account is inactive")

        tokens = await self._issue_tokens(user.id, user.role)
        return AuthResponse(user=UserResponse(**user.model_dump()), tokens=tokens)

    async def refresh(self, refresh_token: str) -> TokenPair:
        token_hash = jwt_utils.hash_token(refresh_token)
        record = await self.token_repo.get_by_hash(token_hash)

        if not record or record.revoked_at or record.expires_at < datetime.now(UTC):
            raise InvalidTokenError("Refresh token is invalid or expired")

        # Rotation: revoke old, issue new
        await self.token_repo.revoke(record.id)
        user = await self.user_repo.get(record.user_id)
        if not user or not user.is_active:
            raise UserInactiveError("User is inactive")

        return await self._issue_tokens(user.id, user.role)

    async def logout(self, refresh_token: str) -> None:
        token_hash = jwt_utils.hash_token(refresh_token)
        record = await self.token_repo.get_by_hash(token_hash)
        if record:
            await self.token_repo.revoke(record.id)

    async def _issue_tokens(self, user_id: UUID, role: str) -> TokenPair:
        access_token = jwt_utils.create_access_token(
            user_id=user_id,
            role=role,
            secret=self.settings.jwt_secret,
            ttl_minutes=self.settings.access_token_ttl_minutes,
        )
        refresh_token = jwt_utils.create_refresh_token()
        token_hash = jwt_utils.hash_token(refresh_token)

        await self.token_repo.create(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=datetime.now(UTC)
            + timedelta(days=self.settings.refresh_token_ttl_days),
        )

        return TokenPair(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=self.settings.access_token_ttl_minutes * 60,
        )
'''

TEMPLATES["api/src/infrastructure/db.py"] = '''"""Database engine, session factory, base model."""
from typing import AsyncIterator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from src.core.config import get_settings

_settings = get_settings()

engine = create_async_engine(
    _settings.database_url,
    pool_size=20,
    max_overflow=10,
    pool_timeout=30,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=_settings.debug,
)

SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def get_db() -> AsyncIterator[AsyncSession]:
    """FastAPI dependency: session per request with auto commit/rollback."""
    async with SessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def dispose_engine() -> None:
    await engine.dispose()
'''

TEMPLATES["api/src/infrastructure/auth/jwt.py"] = '''"""JWT and refresh token utilities."""
import hashlib
import secrets
from datetime import datetime, timedelta, UTC
from uuid import UUID, uuid4

from jose import JWTError, jwt

from src.domain.exceptions import InvalidTokenError, TokenExpiredError

ALGORITHM = "HS256"


def create_access_token(
    user_id: UUID,
    role: str,
    secret: str,
    ttl_minutes: int = 15,
) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": str(user_id),
        "role": role,
        "iat": now,
        "exp": now + timedelta(minutes=ttl_minutes),
        "jti": str(uuid4()),
        "type": "access",
    }
    return jwt.encode(payload, secret, algorithm=ALGORITHM)


def decode_access_token(token: str, secret: str) -> dict:
    try:
        payload = jwt.decode(token, secret, algorithms=[ALGORITHM])
        if payload.get("type") != "access":
            raise InvalidTokenError("Wrong token type")
        return payload
    except jwt.ExpiredSignatureError as e:
        raise TokenExpiredError("Access token expired") from e
    except JWTError as e:
        raise InvalidTokenError(f"Invalid token: {e}") from e


def create_refresh_token() -> str:
    """Opaque random token (not JWT)."""
    return secrets.token_urlsafe(48)


def hash_token(token: str) -> str:
    """SHA-256 hash for storing refresh token in DB."""
    return hashlib.sha256(token.encode()).hexdigest()
'''

TEMPLATES["api/src/infrastructure/auth/password.py"] = '''"""Password hashing utilities."""
from passlib.context import CryptContext


def _get_context(rounds: int = 12) -> CryptContext:
    return CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=rounds)


def hash_password(password: str, rounds: int = 12) -> str:
    return _get_context(rounds).hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return _get_context().verify(plain, hashed)
'''

TEMPLATES["api/src/infrastructure/repositories/user_repository.py"] = '''"""User repository."""
from datetime import datetime
from uuid import UUID

from sqlalchemy import Boolean, DateTime, String, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from src.domain.models import User
from src.infrastructure.db import Base


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String, nullable=False)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)
    role: Mapped[str] = mapped_column(String, nullable=False, default="user")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    email_verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )


def _to_domain(model: UserModel) -> User:
    return User(
        id=model.id,
        email=model.email,
        role=model.role,  # type: ignore[arg-type]
        is_active=model.is_active,
        email_verified_at=model.email_verified_at,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, id: UUID) -> User | None:
        result = await self.db.execute(
            select(UserModel).where(UserModel.id == id, UserModel.deleted_at.is_(None))
        )
        model = result.scalar_one_or_none()
        return _to_domain(model) if model else None

    async def get_by_email(self, email: str) -> User | None:
        result = await self.db.execute(
            select(UserModel).where(
                UserModel.email == email, UserModel.deleted_at.is_(None)
            )
        )
        model = result.scalar_one_or_none()
        return _to_domain(model) if model else None

    async def get_with_password(self, id: UUID) -> dict | None:
        """Internal: returns dict with password_hash for auth flow only."""
        result = await self.db.execute(
            select(UserModel).where(UserModel.id == id, UserModel.deleted_at.is_(None))
        )
        model = result.scalar_one_or_none()
        if not model:
            return None
        return {"password_hash": model.password_hash}

    async def create(
        self, id: UUID, email: str, password_hash: str, role: str = "user"
    ) -> User:
        now = datetime.utcnow()
        model = UserModel(
            id=id,
            email=email,
            password_hash=password_hash,
            role=role,
            is_active=True,
            created_at=now,
            updated_at=now,
        )
        self.db.add(model)
        await self.db.flush()
        return _to_domain(model)
'''

TEMPLATES["api/src/infrastructure/repositories/refresh_token_repository.py"] = '''"""Refresh token repository."""
from dataclasses import dataclass
from datetime import datetime, UTC
from uuid import UUID, uuid4

from sqlalchemy import DateTime, String, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.db import Base


class RefreshTokenModel(Base):
    __tablename__ = "refresh_tokens"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    user_id: Mapped[UUID] = mapped_column(nullable=False)
    token_hash: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    user_agent: Mapped[str | None] = mapped_column(String, nullable=True)
    ip_address: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


@dataclass(frozen=True)
class RefreshTokenRecord:
    id: UUID
    user_id: UUID
    token_hash: str
    expires_at: datetime
    revoked_at: datetime | None


class RefreshTokenRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self, user_id: UUID, token_hash: str, expires_at: datetime
    ) -> RefreshTokenRecord:
        model = RefreshTokenModel(
            id=uuid4(),
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
            created_at=datetime.now(UTC),
        )
        self.db.add(model)
        await self.db.flush()
        return RefreshTokenRecord(
            id=model.id,
            user_id=model.user_id,
            token_hash=model.token_hash,
            expires_at=model.expires_at,
            revoked_at=model.revoked_at,
        )

    async def get_by_hash(self, token_hash: str) -> RefreshTokenRecord | None:
        result = await self.db.execute(
            select(RefreshTokenModel).where(RefreshTokenModel.token_hash == token_hash)
        )
        model = result.scalar_one_or_none()
        if not model:
            return None
        return RefreshTokenRecord(
            id=model.id,
            user_id=model.user_id,
            token_hash=model.token_hash,
            expires_at=model.expires_at,
            revoked_at=model.revoked_at,
        )

    async def revoke(self, token_id: UUID) -> None:
        await self.db.execute(
            update(RefreshTokenModel)
            .where(RefreshTokenModel.id == token_id)
            .values(revoked_at=datetime.now(UTC))
        )

    async def revoke_all_for_user(self, user_id: UUID) -> None:
        await self.db.execute(
            update(RefreshTokenModel)
            .where(
                RefreshTokenModel.user_id == user_id,
                RefreshTokenModel.revoked_at.is_(None),
            )
            .values(revoked_at=datetime.now(UTC))
        )
'''

TEMPLATES["api/src/api/deps/db.py"] = '''"""Database dependencies."""
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.db import get_db

DbSession = Annotated[AsyncSession, Depends(get_db)]
'''

TEMPLATES["api/src/api/deps/auth.py"] = '''"""Authentication dependencies."""
from typing import Annotated
from uuid import UUID

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer

from src.api.deps.db import DbSession
from src.api.deps.repos import UserRepoDep
from src.core.config import SettingsDep
from src.domain.exceptions import (
    ForbiddenError,
    UnauthorizedError,
    UserInactiveError,
)
from src.domain.models import User
from src.infrastructure.auth.jwt import decode_access_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


async def get_current_user(
    token: Annotated[str | None, Depends(oauth2_scheme)],
    user_repo: UserRepoDep,
    settings: SettingsDep,
) -> User:
    if not token:
        raise UnauthorizedError("Missing access token")

    payload = decode_access_token(token, settings.jwt_secret)
    user = await user_repo.get(UUID(payload["sub"]))
    if not user:
        raise UnauthorizedError("User not found")
    if not user.is_active:
        raise UserInactiveError("User account is inactive")

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


async def require_admin(user: CurrentUser) -> User:
    if user.role != "admin":
        raise ForbiddenError("Admin access required")
    return user


AdminUser = Annotated[User, Depends(require_admin)]
'''

TEMPLATES["api/src/api/deps/repos.py"] = '''"""Repository dependencies."""
from typing import Annotated

from fastapi import Depends

from src.api.deps.db import DbSession
from src.infrastructure.repositories.refresh_token_repository import (
    RefreshTokenRepository,
)
from src.infrastructure.repositories.user_repository import UserRepository


def get_user_repo(db: DbSession) -> UserRepository:
    return UserRepository(db)


def get_refresh_token_repo(db: DbSession) -> RefreshTokenRepository:
    return RefreshTokenRepository(db)


UserRepoDep = Annotated[UserRepository, Depends(get_user_repo)]
RefreshTokenRepoDep = Annotated[RefreshTokenRepository, Depends(get_refresh_token_repo)]
'''

TEMPLATES["api/src/api/deps/services.py"] = '''"""Service dependencies."""
from typing import Annotated

from fastapi import Depends

from src.api.deps.repos import RefreshTokenRepoDep, UserRepoDep
from src.core.config import SettingsDep
from src.domain.services.auth_service import AuthService


def get_auth_service(
    user_repo: UserRepoDep,
    token_repo: RefreshTokenRepoDep,
    settings: SettingsDep,
) -> AuthService:
    return AuthService(user_repo, token_repo, settings)


AuthSvc = Annotated[AuthService, Depends(get_auth_service)]
'''

TEMPLATES["api/src/api/routes/auth.py"] = '''"""Authentication routes."""
import structlog
from fastapi import APIRouter, status

from src.api.deps.auth import CurrentUser
from src.api.deps.services import AuthSvc
from src.domain.models import (
    AuthResponse,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenPair,
    UserResponse,
)

router = APIRouter()
logger = structlog.get_logger()


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(request: RegisterRequest, service: AuthSvc) -> AuthResponse:
    response = await service.register(request)
    logger.info("auth_register_success", user_id=str(response.user.id))
    return response


@router.post("/login", response_model=AuthResponse)
async def login(request: LoginRequest, service: AuthSvc) -> AuthResponse:
    response = await service.login(request)
    logger.info("auth_login_success", user_id=str(response.user.id))
    return response


@router.post("/refresh", response_model=TokenPair)
async def refresh(request: RefreshRequest, service: AuthSvc) -> TokenPair:
    tokens = await service.refresh(request.refresh_token)
    logger.info("auth_token_refreshed")
    return tokens


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(request: RefreshRequest, service: AuthSvc) -> None:
    await service.logout(request.refresh_token)
    logger.info("auth_logout")


@router.get("/me", response_model=UserResponse)
async def me(user: CurrentUser) -> UserResponse:
    return UserResponse(
        id=user.id, email=user.email, role=user.role, created_at=user.created_at
    )
'''

TEMPLATES["api/src/api/routes/health.py"] = '''"""Health check endpoints."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready")
async def ready() -> dict[str, str]:
    # TODO: check DB and Redis connectivity
    return {"status": "ready"}
'''

TEMPLATES["api/src/api/exception_handlers.py"] = '''"""Map domain exceptions to HTTP responses."""
import structlog
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.domain.exceptions import (
    BusinessRuleError,
    ConflictError,
    DomainError,
    ForbiddenError,
    NotFoundError,
    UnauthorizedError,
    ValidationError,
)

logger = structlog.get_logger()


def _make_response(status_code: int, code: str, message: str, details: dict, request_id: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "details": details,
                "requestId": request_id,
            }
        },
    )


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(NotFoundError)
    async def not_found_handler(request: Request, exc: NotFoundError) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "")
        logger.warning("domain_error", code=exc.code, message=exc.message)
        return _make_response(404, exc.code, exc.message, exc.details, request_id)

    @app.exception_handler(ValidationError)
    async def validation_handler(request: Request, exc: ValidationError) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "")
        return _make_response(422, exc.code, exc.message, exc.details, request_id)

    @app.exception_handler(ConflictError)
    async def conflict_handler(request: Request, exc: ConflictError) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "")
        return _make_response(409, exc.code, exc.message, exc.details, request_id)

    @app.exception_handler(UnauthorizedError)
    async def unauthorized_handler(request: Request, exc: UnauthorizedError) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "")
        return _make_response(401, exc.code, exc.message, exc.details, request_id)

    @app.exception_handler(ForbiddenError)
    async def forbidden_handler(request: Request, exc: ForbiddenError) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "")
        return _make_response(403, exc.code, exc.message, exc.details, request_id)

    @app.exception_handler(BusinessRuleError)
    async def business_handler(request: Request, exc: BusinessRuleError) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "")
        return _make_response(400, exc.code, exc.message, exc.details, request_id)

    @app.exception_handler(DomainError)
    async def domain_handler(request: Request, exc: DomainError) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "")
        logger.error("unhandled_domain_error", code=exc.code, message=exc.message)
        return _make_response(500, exc.code, exc.message, exc.details, request_id)
'''

TEMPLATES["api/src/api/middleware/request_id.py"] = '''"""Request ID middleware: ensures every request has a correlation ID."""
from uuid import uuid4

import structlog
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response


class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        request_id = request.headers.get("X-Request-ID") or str(uuid4())
        request.state.request_id = request_id

        structlog.contextvars.bind_contextvars(request_id=request_id)
        try:
            response = await call_next(request)
            response.headers["X-Request-ID"] = request_id
            return response
        finally:
            structlog.contextvars.clear_contextvars()
'''

TEMPLATES["api/tests/conftest.py"] = '''"""Pytest fixtures."""
import pytest
from httpx import ASGITransport, AsyncClient

from src.main import app


@pytest.fixture
async def client() -> AsyncClient:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
'''

TEMPLATES["api/tests/integration/test_auth.py"] = '''"""Integration tests for auth endpoints (skeleton — extend as needed)."""
import pytest
from httpx import AsyncClient


@pytest.mark.skip(reason="Requires test database setup")
async def test_register_when_valid_then_returns_201(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/auth/register",
        json={"email": "test@example.com", "password": "supersecret123"},
    )
    assert response.status_code == 201
    data = response.json()
    assert "user" in data
    assert "tokens" in data
    assert data["user"]["email"] == "test@example.com"
    assert data["tokens"]["accessToken"]
    assert data["tokens"]["refreshToken"]


@pytest.mark.skip(reason="Requires test database setup")
async def test_login_when_invalid_password_then_returns_401(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "test@example.com", "password": "wrong"},
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"
'''

# -------- FRONTEND FILES --------

TEMPLATES["web/package.json"] = """{
  "name": "web",
  "version": "0.1.0",
  "private": true,
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "lint": "biome check .",
    "lint:fix": "biome check --apply .",
    "type-check": "tsc --noEmit",
    "test": "vitest",
    "generate:types": "openapi-typescript http://localhost:8000/openapi.json -o ./src/types/api.ts"
  },
  "dependencies": {
    "next": "15.0.3",
    "react": "19.0.0",
    "react-dom": "19.0.0",
    "zod": "^3.23.8",
    "zustand": "^5.0.1",
    "@tanstack/react-query": "^5.59.0",
    "ts-pattern": "^5.5.0",
    "openapi-fetch": "^0.13.0"
  },
  "devDependencies": {
    "@types/node": "^22.9.0",
    "@types/react": "^19.0.0",
    "@types/react-dom": "^19.0.0",
    "typescript": "^5.6.3",
    "tailwindcss": "^3.4.14",
    "postcss": "^8.4.47",
    "autoprefixer": "^10.4.20",
    "vitest": "^2.1.4",
    "openapi-typescript": "^7.4.2",
    "@biomejs/biome": "^1.9.4"
  }
}
"""

TEMPLATES["web/tsconfig.json"] = """{
  "compilerOptions": {
    "target": "ES2022",
    "lib": ["dom", "dom.iterable", "esnext"],
    "allowJs": false,
    "skipLibCheck": true,
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noImplicitOverride": true,
    "noFallthroughCasesInSwitch": true,
    "exactOptionalPropertyTypes": false,
    "forceConsistentCasingInFileNames": true,
    "noEmit": true,
    "esModuleInterop": true,
    "module": "esnext",
    "moduleResolution": "bundler",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "jsx": "preserve",
    "incremental": true,
    "plugins": [{ "name": "next" }],
    "paths": {
      "@/*": ["./src/*"]
    }
  },
  "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx", ".next/types/**/*.ts"],
  "exclude": ["node_modules"]
}
"""

TEMPLATES["web/next.config.mjs"] = """/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  experimental: {
    typedRoutes: true,
  },
};

export default nextConfig;
"""

TEMPLATES["web/tailwind.config.ts"] = """import type { Config } from 'tailwindcss';

const config: Config = {
  content: [
    './src/app/**/*.{ts,tsx}',
    './src/components/**/*.{ts,tsx}',
  ],
  theme: {
    extend: {},
  },
  plugins: [],
};

export default config;
"""

TEMPLATES["web/postcss.config.mjs"] = """export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
};
"""

TEMPLATES["web/biome.json"] = """{
  "$schema": "https://biomejs.dev/schemas/1.9.4/schema.json",
  "organizeImports": { "enabled": true },
  "linter": {
    "enabled": true,
    "rules": {
      "recommended": true,
      "suspicious": {
        "noExplicitAny": "error"
      }
    }
  },
  "formatter": {
    "enabled": true,
    "indentStyle": "space",
    "indentWidth": 2,
    "lineWidth": 100
  }
}
"""

TEMPLATES["web/.env.example"] = """NEXT_PUBLIC_API_URL=http://localhost:8000
"""

TEMPLATES["web/Dockerfile"] = """FROM node:20-alpine AS deps
WORKDIR /app
COPY package.json pnpm-lock.yaml* ./
RUN corepack enable && pnpm install --frozen-lockfile

FROM node:20-alpine AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN corepack enable && pnpm build

FROM node:20-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production
COPY --from=builder /app/public ./public
COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static

EXPOSE 3000
CMD ["node", "server.js"]
"""

TEMPLATES["web/src/app/layout.tsx"] = """import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: '{{PROJECT_NAME}}',
  description: 'Generated by scaffolder',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-white text-gray-900 antialiased">
        {children}
      </body>
    </html>
  );
}
"""

TEMPLATES["web/src/app/page.tsx"] = """export default function HomePage() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-8">
      <h1 className="text-4xl font-bold">Welcome to {{PROJECT_NAME}}</h1>
      <p className="mt-4 text-gray-600">
        Backend API:{' '}
        <a href="http://localhost:8000/docs" className="text-blue-600 underline">
          http://localhost:8000/docs
        </a>
      </p>
      <a href="/login" className="mt-8 rounded bg-blue-600 px-4 py-2 text-white">
        Go to Login
      </a>
    </main>
  );
}
"""

TEMPLATES["web/src/app/globals.css"] = """@tailwind base;
@tailwind components;
@tailwind utilities;
"""

TEMPLATES["web/src/app/error.tsx"] = """'use client';

export default function Error({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center gap-4">
      <h2 className="text-2xl font-bold">Something went wrong</h2>
      <p className="text-gray-600">{error.message}</p>
      <button
        type="button"
        onClick={reset}
        className="rounded bg-blue-600 px-4 py-2 text-white"
      >
        Try again
      </button>
    </div>
  );
}
"""

TEMPLATES["web/src/app/loading.tsx"] = """export default function Loading() {
  return (
    <div className="flex min-h-screen items-center justify-center" role="status" aria-busy="true">
      <span className="text-gray-500">Loading...</span>
    </div>
  );
}
"""

TEMPLATES["web/src/app/login/page.tsx"] = """'use client';

import { useState } from 'react';

export default function LoginPage() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    // TODO: implement login flow with API client
    console.log('Login:', { email });
  };

  return (
    <main className="flex min-h-screen items-center justify-center p-8">
      <form
        onSubmit={handleSubmit}
        className="w-full max-w-sm space-y-4 rounded border p-6 shadow"
      >
        <h1 className="text-2xl font-bold">Login</h1>
        <div>
          <label htmlFor="email" className="block text-sm font-medium">
            Email
          </label>
          <input
            id="email"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            className="mt-1 block w-full rounded border border-gray-300 px-3 py-2"
          />
        </div>
        <div>
          <label htmlFor="password" className="block text-sm font-medium">
            Password
          </label>
          <input
            id="password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            className="mt-1 block w-full rounded border border-gray-300 px-3 py-2"
          />
        </div>
        {error && <p className="text-sm text-red-600" role="alert">{error}</p>}
        <button
          type="submit"
          className="w-full rounded bg-blue-600 px-4 py-2 text-white hover:bg-blue-700"
        >
          Sign in
        </button>
      </form>
    </main>
  );
}
"""

TEMPLATES["web/src/lib/auth/store.ts"] = """import { create } from 'zustand';

export interface User {
  id: string;
  email: string;
  role: 'user' | 'admin';
  createdAt: string;
}

interface AuthState {
  accessToken: string | null;
  user: User | null;
  setAuth: (token: string, user: User) => void;
  clearAuth: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  accessToken: null,
  user: null,
  setAuth: (accessToken, user) => set({ accessToken, user }),
  clearAuth: () => set({ accessToken: null, user: null }),
}));
"""

TEMPLATES["web/src/lib/api/client.ts"] = """import { useAuthStore } from '@/lib/auth/store';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

interface RequestOptions extends RequestInit {
  skipAuth?: boolean;
}

export async function apiFetch<T = unknown>(
  path: string,
  options: RequestOptions = {},
): Promise<T> {
  const { skipAuth, headers, ...rest } = options;
  const token = skipAuth ? null : useAuthStore.getState().accessToken;

  const response = await fetch(`${API_URL}${path}`, {
    ...rest,
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...headers,
    },
  });

  if (!response.ok) {
    const errorBody = await response.json().catch(() => ({}));
    throw new Error(errorBody?.error?.message || `Request failed: ${response.status}`);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json();
}
"""

TEMPLATES["web/src/types/api.ts"] = """// This file will be auto-generated by `pnpm generate:types`
// Run that command after backend is running to populate this file.

export type Placeholder = unknown;
"""

# -------- GITHUB ACTIONS --------

TEMPLATES["github/ci-api.yml"] = """name: CI - API

on:
  push:
    branches: [main, develop]
    paths: ['apps/api/**', '.github/workflows/ci-api.yml']
  pull_request:
    paths: ['apps/api/**', '.github/workflows/ci-api.yml']

jobs:
  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:16-alpine
        env:
          POSTGRES_USER: postgres
          POSTGRES_PASSWORD: postgres
          POSTGRES_DB: test
        ports: ['5432:5432']
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
      redis:
        image: redis:7-alpine
        ports: ['6379:6379']

    defaults:
      run:
        working-directory: apps/api

    steps:
      - uses: actions/checkout@v4

      - name: Install uv
        uses: astral-sh/setup-uv@v3

      - name: Set up Python
        run: uv python install 3.12

      - name: Install dependencies
        run: uv sync

      - name: Lint
        run: uv run ruff check .

      - name: Format check
        run: uv run ruff format --check .

      - name: Type check
        run: uv run mypy src/

      - name: Test
        env:
          DATABASE_URL: postgresql+asyncpg://postgres:postgres@localhost:5432/test
          REDIS_URL: redis://localhost:6379/0
          JWT_SECRET: test-secret-do-not-use-in-prod
        run: uv run pytest
"""

TEMPLATES["github/ci-web.yml"] = """name: CI - Web

on:
  push:
    branches: [main, develop]
    paths: ['apps/web/**', '.github/workflows/ci-web.yml']
  pull_request:
    paths: ['apps/web/**', '.github/workflows/ci-web.yml']

jobs:
  test:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: apps/web

    steps:
      - uses: actions/checkout@v4

      - uses: pnpm/action-setup@v4
        with:
          version: 9

      - uses: actions/setup-node@v4
        with:
          node-version: 20
          cache: 'pnpm'
          cache-dependency-path: apps/web/pnpm-lock.yaml

      - name: Install
        run: pnpm install --frozen-lockfile

      - name: Lint
        run: pnpm lint

      - name: Type check
        run: pnpm type-check

      - name: Build
        run: pnpm build
"""

# -------- DOCS --------

TEMPLATES["docs/architecture.md"] = """# Architecture

## Overview

Monorepo with thin route handlers, business logic in services, data access in repositories, and side effects isolated at the edge.

```
HTTP → Route → Service → Repository → Database
                    ↓
                Domain (pure)
```

## Layers

- **API (Route)**: HTTP concerns, parsing, response shaping. Calls service.
- **Service**: Orchestrates business logic across repositories.
- **Repository**: Data access, returns domain models.
- **Domain**: Pure business logic, immutable models, no IO.
- **Infrastructure**: Database, external APIs, JWT, password hashing.

## Conventions

See [CLAUDE.md](../CLAUDE.md) for the full set of project conventions.
"""

TEMPLATES["docs/auth-flow.md"] = """# Authentication Flow

## Token Strategy

- **Access token**: JWT (HS256), TTL 15 minutes, in-memory on client
- **Refresh token**: opaque random string, TTL 30 days, stored hashed in DB
- **Refresh rotation**: each refresh issues new tokens, old refresh is revoked

## Flow

```
┌──────┐    ┌────────┐    ┌────────┐
│Client│    │Backend │    │Database│
└──┬───┘    └───┬────┘    └───┬────┘
   │ POST /login│             │
   │ {email,pw} │             │
   ├───────────>│             │
   │            │ verify pwd  │
   │            ├────────────>│
   │            │             │
   │            │ store hashed│
   │            │ refresh token│
   │            ├────────────>│
   │ {access,   │             │
   │  refresh}  │             │
   │<───────────┤             │
   │            │             │
   │ API call   │             │
   │ + access   │             │
   ├───────────>│             │
   │            │             │
   │ access expired             │
   │ POST /refresh             │
   │ {refresh}  │             │
   ├───────────>│             │
   │            │ revoke old  │
   │            ├────────────>│
   │            │ issue new   │
   │            ├────────────>│
   │ {access,   │             │
   │  new refresh}            │
   │<───────────┤             │
```

## Security

- Access token in memory only (no localStorage to prevent XSS)
- Refresh token stored hashed (SHA-256) in DB
- Token theft detection: if a revoked refresh token is used, revoke ALL tokens for that user
- Rate limiting on auth endpoints
"""

TEMPLATES["docs/adr/001-self-built-jwt.md"] = """# ADR-001: Self-built JWT Authentication

## Status

Accepted (2026-05-08)

## Context

Demo app needs authentication. Options considered:

- Clerk (managed, fast)
- Auth0 (enterprise)
- Supabase Auth
- Self-built JWT

## Decision

Use self-built JWT authentication with access token + refresh token rotation.

## Consequences

### Positive

- Full control over auth flow
- No vendor lock-in
- No external cost
- Educational value
- Custom claim support

### Negative

- Must handle edge cases ourselves (token theft, password reset, email verification)
- More code to maintain
- Security responsibility entirely on us

### Neutral

- Works for demo and small production
- Can migrate to managed service later if needed

## Alternatives Considered

- **Clerk**: Easier but vendor lock-in, costs after 10k MAU
- **Auth0**: Enterprise-grade but expensive, overkill for demo
- **Supabase Auth**: Tied to Supabase ecosystem (we use Postgres directly)
"""


# =============================================================================
# Generate all files
# =============================================================================

def main():
    print(f"Generating templates in: {TEMPLATES_DIR}")
    TEMPLATES_DIR.mkdir(exist_ok=True)
    
    for path, content in TEMPLATES.items():
        full_path = TEMPLATES_DIR / path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(content)
        print(f"  ✓ {path}")
    
    print(f"\nGenerated {len(TEMPLATES)} template files.")


if __name__ == "__main__":
    main()
