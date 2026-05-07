#!/usr/bin/env bash
# =============================================================================
# Project Scaffolder
# =============================================================================
# Usage: ./init-project.sh <project-name>
# Example: ./init-project.sh my-awesome-app
#
# Creates a monorepo with:
#   - apps/api  (FastAPI + Python 3.12 + SQLAlchemy 2.0 async)
#   - apps/web  (Next.js 15 + TypeScript + Tailwind)
#   - PostgreSQL 16 + Redis 7 via Docker Compose
#   - Pre-commit hooks, linters, type checkers
#   - Auth flow skeleton (JWT)
# =============================================================================

set -euo pipefail

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log_info()    { echo -e "${BLUE}[INFO]${NC} $*"; }
log_success() { echo -e "${GREEN}[ OK ]${NC} $*"; }
log_warn()    { echo -e "${YELLOW}[WARN]${NC} $*"; }
log_error()   { echo -e "${RED}[FAIL]${NC} $*"; }

# =============================================================================
# Validation
# =============================================================================

if [ $# -lt 1 ]; then
    log_error "Usage: $0 <project-name>"
    exit 1
fi

PROJECT_NAME="$1"

if [[ ! "$PROJECT_NAME" =~ ^[a-z][a-z0-9-]*$ ]]; then
    log_error "Project name must be lowercase letters, numbers, hyphens only"
    log_error "Got: '$PROJECT_NAME'"
    exit 1
fi

if [ -d "$PROJECT_NAME" ]; then
    log_error "Directory '$PROJECT_NAME' already exists"
    exit 1
fi

# Check required tools
check_tool() {
    if ! command -v "$1" &> /dev/null; then
        log_warn "$1 not found — you'll need to install it later"
        return 1
    fi
    return 0
}

# Resolve SCRIPT_DIR BEFORE cd (must be done while we're still in original directory)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEMPLATES_DIR="$SCRIPT_DIR/templates"

# Verify templates exist BEFORE creating project (fail fast)
if [ ! -d "$TEMPLATES_DIR" ]; then
    log_error "Templates directory not found: $TEMPLATES_DIR"
    log_error "Make sure 'templates/' folder is alongside this script"
    exit 1
fi

log_info "Checking prerequisites..."
check_tool git || true
check_tool docker || true
check_tool node || true
check_tool python3 || true
echo ""

# =============================================================================
# Setup
# =============================================================================

log_info "Creating project: $PROJECT_NAME"
mkdir -p "$PROJECT_NAME"
cd "$PROJECT_NAME"

PROJECT_ROOT=$(pwd)

# =============================================================================
# Create directory structure
# =============================================================================

log_info "Creating directory structure..."

# Root
mkdir -p .github/workflows
mkdir -p scripts
mkdir -p docs/adr
mkdir -p infra

# Backend
mkdir -p apps/api/src/api/{deps,routes,middleware}
mkdir -p apps/api/src/domain/services
mkdir -p apps/api/src/infrastructure/{repositories,auth,external}
mkdir -p apps/api/src/core
mkdir -p apps/api/tests/{unit,integration,e2e}
mkdir -p apps/api/alembic/versions

# Frontend
mkdir -p apps/web/src/app
mkdir -p apps/web/src/components/{ui,features}
mkdir -p apps/web/src/lib/{api,auth,hooks,utils}
mkdir -p apps/web/src/domain
mkdir -p apps/web/src/types
mkdir -p apps/web/public

# Create __init__.py files
find apps/api/src -type d -exec touch {}/__init__.py \;
find apps/api/tests -type d -exec touch {}/__init__.py \;

log_success "Directory structure created"

# =============================================================================
# Copy and process templates
# =============================================================================

# Function to copy template with variable substitution
copy_template() {
    local src="$1"
    local dst="$2"
    
    if [ ! -f "$TEMPLATES_DIR/$src" ]; then
        log_warn "Template not found: $src"
        return 1
    fi
    
    mkdir -p "$(dirname "$dst")"
    sed "s|{{PROJECT_NAME}}|$PROJECT_NAME|g" "$TEMPLATES_DIR/$src" > "$dst"
}

log_info "Copying root config files..."
copy_template "root/README.md" "README.md"
copy_template "root/CLAUDE.md" "CLAUDE.md"
copy_template "root/.gitignore" ".gitignore"
copy_template "root/.env.example" ".env.example"
copy_template "root/docker-compose.yml" "docker-compose.yml"
copy_template "root/package.json" "package.json"
copy_template "root/pnpm-workspace.yaml" "pnpm-workspace.yaml"
copy_template "root/.pre-commit-config.yaml" ".pre-commit-config.yaml"
copy_template "root/CHANGELOG.md" "CHANGELOG.md"
copy_template "root/dev.sh" "scripts/dev.sh"
chmod +x scripts/dev.sh

log_info "Copying backend files..."
copy_template "api/pyproject.toml" "apps/api/pyproject.toml"
copy_template "api/.python-version" "apps/api/.python-version"
copy_template "api/Dockerfile" "apps/api/Dockerfile"
copy_template "api/.dockerignore" "apps/api/.dockerignore"
copy_template "api/alembic.ini" "apps/api/alembic.ini"
copy_template "api/alembic/env.py" "apps/api/alembic/env.py"
copy_template "api/alembic/script.py.mako" "apps/api/alembic/script.py.mako"

# Source files
copy_template "api/src/main.py" "apps/api/src/main.py"

# Core
copy_template "api/src/core/config.py" "apps/api/src/core/config.py"
copy_template "api/src/core/logging.py" "apps/api/src/core/logging.py"
copy_template "api/src/core/lifespan.py" "apps/api/src/core/lifespan.py"

# Domain
copy_template "api/src/domain/exceptions.py" "apps/api/src/domain/exceptions.py"
copy_template "api/src/domain/models.py" "apps/api/src/domain/models.py"
copy_template "api/src/domain/services/auth_service.py" "apps/api/src/domain/services/auth_service.py"

# Infrastructure
copy_template "api/src/infrastructure/db.py" "apps/api/src/infrastructure/db.py"
copy_template "api/src/infrastructure/auth/jwt.py" "apps/api/src/infrastructure/auth/jwt.py"
copy_template "api/src/infrastructure/auth/password.py" "apps/api/src/infrastructure/auth/password.py"
copy_template "api/src/infrastructure/repositories/user_repository.py" "apps/api/src/infrastructure/repositories/user_repository.py"
copy_template "api/src/infrastructure/repositories/refresh_token_repository.py" "apps/api/src/infrastructure/repositories/refresh_token_repository.py"

# API layer
copy_template "api/src/api/deps/db.py" "apps/api/src/api/deps/db.py"
copy_template "api/src/api/deps/auth.py" "apps/api/src/api/deps/auth.py"
copy_template "api/src/api/deps/repos.py" "apps/api/src/api/deps/repos.py"
copy_template "api/src/api/deps/services.py" "apps/api/src/api/deps/services.py"
copy_template "api/src/api/routes/auth.py" "apps/api/src/api/routes/auth.py"
copy_template "api/src/api/routes/health.py" "apps/api/src/api/routes/health.py"
copy_template "api/src/api/exception_handlers.py" "apps/api/src/api/exception_handlers.py"
copy_template "api/src/api/middleware/request_id.py" "apps/api/src/api/middleware/request_id.py"

# Tests
copy_template "api/tests/conftest.py" "apps/api/tests/conftest.py"
copy_template "api/tests/integration/test_auth.py" "apps/api/tests/integration/test_auth.py"

# Initial migration
copy_template "api/alembic/versions/001_initial.py" "apps/api/alembic/versions/001_initial.py"

log_info "Copying frontend files..."
copy_template "web/package.json" "apps/web/package.json"
copy_template "web/tsconfig.json" "apps/web/tsconfig.json"
copy_template "web/next.config.mjs" "apps/web/next.config.mjs"
copy_template "web/tailwind.config.ts" "apps/web/tailwind.config.ts"
copy_template "web/postcss.config.mjs" "apps/web/postcss.config.mjs"
copy_template "web/biome.json" "apps/web/biome.json"
copy_template "web/.env.example" "apps/web/.env.example"
copy_template "web/Dockerfile" "apps/web/Dockerfile"

# Source files
copy_template "web/src/app/layout.tsx" "apps/web/src/app/layout.tsx"
copy_template "web/src/app/page.tsx" "apps/web/src/app/page.tsx"
copy_template "web/src/app/globals.css" "apps/web/src/app/globals.css"
copy_template "web/src/app/error.tsx" "apps/web/src/app/error.tsx"
copy_template "web/src/app/loading.tsx" "apps/web/src/app/loading.tsx"
copy_template "web/src/app/login/page.tsx" "apps/web/src/app/login/page.tsx"
copy_template "web/src/lib/auth/store.ts" "apps/web/src/lib/auth/store.ts"
copy_template "web/src/lib/api/client.ts" "apps/web/src/lib/api/client.ts"
copy_template "web/src/types/api.ts" "apps/web/src/types/api.ts"

log_info "Copying CI/CD files..."
copy_template "github/ci-api.yml" ".github/workflows/ci-api.yml"
copy_template "github/ci-web.yml" ".github/workflows/ci-web.yml"

log_info "Copying docs..."
copy_template "docs/architecture.md" "docs/architecture.md"
copy_template "docs/auth-flow.md" "docs/auth-flow.md"
copy_template "docs/adr/001-self-built-jwt.md" "docs/adr/001-self-built-jwt.md"

log_success "All files copied"

# =============================================================================
# Initialize git
# =============================================================================

log_info "Initializing git repository..."
git init -q

# Set local git config if global is missing
if ! git config user.email > /dev/null 2>&1; then
    git config user.email "scaffold@local"
    git config user.name "Scaffolder"
fi

git checkout -q -b main 2>/dev/null || git checkout -q main
git add .
git commit -q -m "chore: initial commit from scaffolder"
git checkout -q -b develop
log_success "Git initialized (main + develop branches)"

# =============================================================================
# Create .env files
# =============================================================================

log_info "Creating .env files..."
cp .env.example .env
cp apps/web/.env.example apps/web/.env.local

# Generate JWT secret
JWT_SECRET=$(python3 -c "import secrets; print(secrets.token_urlsafe(48))" 2>/dev/null || openssl rand -base64 48 | tr -d '\n')
sed -i.bak "s|JWT_SECRET=.*|JWT_SECRET=$JWT_SECRET|" .env && rm .env.bak
log_success "Generated JWT secret"

# =============================================================================
# Done
# =============================================================================

echo ""
log_success "Project '$PROJECT_NAME' created successfully!"
echo ""
echo -e "${BLUE}Next steps:${NC}"
echo ""
echo "  1. Navigate to project:"
echo "     cd $PROJECT_NAME"
echo ""
echo "  2. Start infrastructure (Postgres + Redis):"
echo "     docker compose up -d"
echo ""
echo "  3. Setup backend:"
echo "     cd apps/api"
echo "     uv sync                          # Install Python deps"
echo "     uv run alembic upgrade head      # Run migrations"
echo "     uv run uvicorn src.main:app --reload"
echo ""
echo "  4. Setup frontend (in another terminal):"
echo "     cd apps/web"
echo "     pnpm install"
echo "     pnpm dev"
echo ""
echo "  5. Open in browser:"
echo "     - Frontend: http://localhost:3000"
echo "     - Backend:  http://localhost:8000"
echo "     - API docs: http://localhost:8000/docs"
echo ""
echo -e "${YELLOW}Or use the quick-start script:${NC}"
echo "     ./scripts/dev.sh"
echo ""
echo -e "${BLUE}Required tools to install if missing:${NC}"
echo "  - uv      (Python pkg mgr): curl -LsSf https://astral.sh/uv/install.sh | sh"
echo "  - pnpm    (Node pkg mgr):   npm install -g pnpm"
echo "  - docker  (containers):     https://docs.docker.com/get-docker/"
echo ""
log_success "Happy coding! 🚀"