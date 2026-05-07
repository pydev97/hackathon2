# {{PROJECT_NAME}} - Project Conventions

> Rules ngắn gọn, hành động cụ thể. Đọc top-down theo độ ưu tiên.
> Khi conflict giữa file này và code thực tế: code mới nhất là source of truth, update file này ngay.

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

1. **Architecture layers**: Route → Service → Repository → Infrastructure. KHÔNG skip layer.
2. **DI syntax**: Luôn dùng `Annotated[T, Depends(...)]`, KHÔNG dùng `T = Depends(...)`.
3. **Transaction boundary**: Ở dependency `get_db()`, KHÔNG ở route hoặc repository.
4. **Money**: `NUMERIC(10,2)` ở DB + `Decimal` ở Python + `string` ở JSON. KHÔNG dùng `FLOAT`.
5. **Time**: `TIMESTAMPTZ` ở DB + UTC ở backend + ISO 8601 string ở API. KHÔNG dùng `TIMESTAMP`.
6. **ID**: UUID v7 cho mọi entity. KHÔNG dùng auto-increment integer.
7. **Type safety**: TypeScript `strict: true`. Python `mypy --strict`. KHÔNG dùng `any`/`Any` không có comment giải thích.
8. **Soft delete**: `deleted_at TIMESTAMPTZ`. Hard delete chỉ khi GDPR yêu cầu.
9. **Error**: Domain raise domain exception, KHÔNG raise `HTTPException` trong domain/service.
10. **Secret**: KHÔNG bao giờ commit. Dùng env variable + Pydantic Settings.
11. **JSON**: API response/request luôn `camelCase`. Internal Python code dùng `snake_case`.

---

## 1. Backend Architecture

### File Structure
```
apps/api/src/
├── api/
│   ├── deps/              # Toàn bộ DI definitions
│   │   ├── db.py          # DbSession, DbSessionReadOnly
│   │   ├── auth.py        # CurrentUser, AdminUser
│   │   ├── repos.py       # OrderRepo, UserRepo
│   │   ├── services.py    # OrderSvc, UserSvc
│   │   └── infra.py       # HttpClient, RedisCache
│   ├── routes/            # Thin route handlers
│   ├── middleware/        # Cross-cutting (logging, auth, rate limit)
│   └── exception_handlers.py  # Map domain → HTTP
├── domain/                # Pure business logic, no IO
│   ├── models.py          # Pydantic immutable DTOs
│   ├── exceptions.py      # Domain exception hierarchy
│   └── services/
├── infrastructure/        # Side effects
│   ├── db.py              # Engine, SessionLocal
│   ├── repositories/
│   ├── auth/              # JWT, password hashing
│   └── external/
└── core/                  # Config, security, lifespan, logging
```

### Layer Responsibilities

| Layer | Allowed | Forbidden |
|---|---|---|
| Route | HTTP concerns, call service, map response | Business logic, direct DB query |
| Service | Business logic, orchestrate repos | HTTP concerns, raw SQL |
| Repository | Data access, ORM query | Business logic, transaction control |
| Infrastructure | External IO, side effects | Domain logic |
| Domain | Pure functions, immutable data | IO, side effects, framework imports |

---

## 2. Dependency Injection

### Pattern
```python
# src/api/deps/db.py
DbSession = Annotated[AsyncSession, Depends(get_db)]

# src/api/deps/services.py
def get_order_service(repo: OrderRepo, user: CurrentUser) -> OrderService:
    return OrderService(repo, user)

OrderSvc = Annotated[OrderService, Depends(get_order_service)]

# src/api/routes/orders.py
@router.post("/orders", response_model=OrderResponse, status_code=201)
async def create_order(request: CreateOrderRequest, service: OrderSvc):
    order = await service.create(request)
    return OrderResponse.from_domain(order)
```

### Rules
- Type alias trong `src/api/deps/`, import từ đó
- Naming: `DbSession`, `CurrentUser`, `<Entity>Repo`, `<Entity>Svc`
- Singleton (Redis, HTTP client) qua `lifespan`, inject qua `Request`
- `@lru_cache` cho config/settings
- Test override qua `app.dependency_overrides`

### Forbidden
- ❌ `db: AsyncSession = Depends(get_db)` (cú pháp cũ)
- ❌ Inject >3 repository hoặc >2 service vào 1 route → gom vào service
- ❌ Side effect/commit trong dependency function
- ❌ Circular dependency
- ❌ Module-level global state thay vì DI

---

## 3. Error Handling

### Domain Exception Hierarchy
```python
# src/domain/exceptions.py
class DomainError(Exception):
    code: str = "DOMAIN_ERROR"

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

# Specific
class OrderNotFoundError(NotFoundError):
    code = "ORDER_NOT_FOUND"
```

### HTTP Mapping (ở exception handler middleware)
| Domain Exception | HTTP Status |
|---|---|
| `NotFoundError` | 404 |
| `ValidationError` | 422 |
| `ConflictError` | 409 |
| `UnauthorizedError` | 401 |
| `ForbiddenError` | 403 |
| `BusinessRuleError` | 400 |
| `Exception` (uncaught) | 500 |

### Response Format (chuẩn cho mọi error, camelCase)
```json
{
  "error": {
    "code": "ORDER_NOT_FOUND",
    "message": "Order with id xxx not found",
    "details": { "orderId": "xxx" },
    "requestId": "uuid"
  }
}
```

### Frontend Error Handling
```typescript
type ApiResult<T> =
  | { ok: true; data: T }
  | { ok: false; error: { code: string; message: string; details?: unknown } };
```

### Rules
- Domain/service raise domain exception, KHÔNG raise `HTTPException`
- Map domain → HTTP ở 1 chỗ duy nhất (exception handler middleware)
- 4xx: log WARNING, không stack trace
- 5xx: log ERROR với stack trace, alert Sentry
- Error message cho user: friendly, không leak internal detail
- Mọi error response đều có `requestId` để trace

### Forbidden
- ❌ `raise HTTPException` trong domain/service
- ❌ Catch `Exception` chung chung
- ❌ Swallow exception (log + ignore)
- ❌ Leak SQL error, stack trace ra response

---

## 4. API Design

### URL Convention
- Plural noun: `/orders`, `/users`
- Nested resource: `/users/{id}/orders`
- Action verb cho non-CRUD: `/orders/{id}/cancel`, `/users/{id}/activate`
- Versioning: `/api/v1/...` từ đầu, dù chưa cần v2
- Lowercase + hyphen: `/order-items`, không `/orderItems`

### HTTP Methods
| Method | Use case | Idempotent |
|---|---|---|
| GET | Read | ✅ |
| POST | Create, action | ❌ |
| PUT | Full update | ✅ |
| PATCH | Partial update | ❌ (nên design idempotent) |
| DELETE | Delete | ✅ |

### Status Code
- 200: GET/PUT/PATCH success
- 201: POST tạo resource (return resource ở body)
- 204: DELETE success (no body)
- 400: client error chung
- 401: chưa auth (hoặc token invalid/expired)
- 403: auth nhưng không có quyền
- 404: resource không tồn tại
- 409: conflict (duplicate, state conflict)
- 422: validation error (Pydantic auto)
- 429: rate limit
- 500: server error
- 503: service unavailable

### Pagination (cursor-based, KHÔNG offset)
```
GET /orders?cursor=xxx&limit=50

Response (camelCase):
{
  "items": [...],
  "nextCursor": "yyy",
  "hasMore": true
}
```

### Filtering & Sorting
```
GET /orders?status=pending&createdAfter=2024-01-01&sort=-createdAt,name
```
- `-` prefix = desc
- Whitelist field được sort/filter ở backend
- Multi-value: `?status=pending,paid`
- Query param: `camelCase` (consistent với JSON body)

### Idempotency
- POST/PATCH có side effect lớn (payment, send email): support `Idempotency-Key` header
- Lưu key + result vào Redis 24h, return cached result nếu duplicate

### Forbidden
- ❌ Verb trong URL: `/getOrders`, `/createUser` (dùng HTTP method)
- ❌ Offset pagination cho list lớn
- ❌ Nested quá sâu (`/users/{id}/orders/{oid}/items/{iid}`) → flatten
- ❌ Return 200 cho lỗi (dùng đúng status code)
- ❌ Trả về `null` thay vì 404
- ❌ snake_case trong JSON/query param

---

## 5. Database & Transactions

### Mọi Table Phải Có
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

### Type Mapping
| Domain | PostgreSQL | Python | TypeScript | JSON |
|---|---|---|---|---|
| ID | `UUID` | `UUID` | `string` | string |
| Money | `NUMERIC(10, 2)` | `Decimal` | `string` | string |
| Timestamp | `TIMESTAMPTZ` | `datetime` (UTC) | `string` (ISO 8601) | string |
| Enum | `TEXT` + `CHECK` | `Literal[...]` | union string | string |
| Soft delete | `deleted_at TIMESTAMPTZ` | `datetime \| None` | `string \| null` | string/null |
| JSON | `JSONB` | `dict` | structured type | object |
| Boolean | `BOOLEAN NOT NULL DEFAULT FALSE` | `bool` | `boolean` | boolean |

### Naming (DB column → JSON)
- DB: `snake_case` (`created_at`)
- Python: `snake_case` (`created_at`)
- JSON: `camelCase` (`createdAt`) — tự động qua Pydantic alias

### Transaction Rules
- Commit/rollback ở `get_db()` dependency, KHÔNG ở route/repository
- Repository dùng `db.flush()`, KHÔNG `db.commit()`
- Service dùng `async with db.begin_nested()` cho savepoint
- Pessimistic lock: `select(...).with_for_update()`
- Optimistic lock: `__mapper_args__ = {"version_id_col": version}`
- Read-heavy route: dùng `DbSessionReadOnly` (set TX read only)

### Migration (Alembic)
- Mọi migration có `downgrade()` working
- Backward compatible: deploy DB trước, code sau
- KHÔNG edit migration đã merge vào `develop`/`main`
- Tên: `add_orders_status_index`, không `update_db`
- Review autogenerate, không tin 100%

### Indexing
- Index theo query pattern thực tế
- Composite index: cột selectivity cao trước
- Partial index cho hot query: `WHERE status = 'pending'`
- Drop index không dùng (mỗi index làm chậm write)

### Forbidden
- ❌ Raw SQL với f-string (SQL injection)
- ❌ N+1 query (dùng `selectinload`, `joinedload`)
- ❌ Query trong loop
- ❌ `SELECT *` ở production (specify columns)
- ❌ Transaction dài (>1s) — chia nhỏ
- ❌ Foreign key không index

---

## 6. Frontend Components & State

### File Structure
```
apps/web/src/
├── app/                  # App Router (Server Components default)
├── components/
│   ├── ui/               # Primitive (Button, Input)
│   └── features/         # Feature-specific
├── lib/
│   ├── api/              # API client (generated từ OpenAPI)
│   ├── auth/             # Auth client (token storage, refresh)
│   ├── hooks/            # Custom hooks
│   └── utils/            # Pure utility
├── domain/               # Business logic (pure)
└── types/api.ts          # Generated types (camelCase)
```

### Component Rules
- Functional component only
- Server Component default, `"use client"` chỉ khi cần (interactivity, hooks, browser API)
- Custom hook prefix `use*`, return object hoặc tuple consistent
- Pure function cho logic, tách khỏi component
- Props interface đặt cùng file component
- 1 component = 1 file (trừ small private subcomponent)

```tsx
// Server Component (default)
export default async function OrdersPage() {
  const orders = await apiClient.GET('/orders');
  return <OrderList orders={orders.data ?? []} />;
}

// Client Component (chỉ khi cần)
'use client';
interface OrderFormProps {
  onSubmit: (data: OrderInput) => Promise<void>;
}
export function OrderForm({ onSubmit }: OrderFormProps) {
  const [items, setItems] = useState<OrderItem[]>([]);
}
```

### Loading & Error States
- Mọi data fetch phải handle 4 state: idle, loading, success, error
- Server Component: dùng `loading.tsx` + `error.tsx` + Suspense boundary
- Client Component: TanStack Query + discriminated union state

### State Management
| Type | Tool |
|---|---|
| Local UI state | `useState`, `useReducer` |
| Server state | TanStack Query |
| Global UI state | Zustand |
| Form state | React Hook Form + Zod |
| URL state | `useSearchParams`, `nuqs` |
| Auth state | Custom store + httpOnly cookie cho refresh token |

### Forbidden
- ❌ Class components
- ❌ `"use client"` khi không cần (kill perf)
- ❌ React Context cho frequently-changing state
- ❌ Logic phức tạp trong JSX (extract sang hook)
- ❌ Direct `fetch()` (dùng generated API client)
- ❌ Mutate state/props trực tiếp
- ❌ `dangerouslySetInnerHTML` không sanitize
- ❌ Inline `style` (dùng Tailwind)
- ❌ Lưu access token vào `localStorage` (XSS risk)

---

## 7. Type Safety

### TypeScript Config
```json
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noImplicitOverride": true,
    "noFallthroughCasesInSwitch": true,
    "exactOptionalPropertyTypes": true
  }
}
```

### Patterns
```typescript
// Discriminated union cho state machine
type FetchState<T> =
  | { status: 'idle' }
  | { status: 'loading' }
  | { status: 'success'; data: T }
  | { status: 'error'; error: Error };

// Branded type cho ID
type UserId = string & { __brand: 'UserId' };
type OrderId = string & { __brand: 'OrderId' };

// Exhaustive matching với ts-pattern
import { match } from 'ts-pattern';
const message = match(state)
  .with({ status: 'idle' }, () => 'Ready')
  .with({ status: 'loading' }, () => 'Loading...')
  .with({ status: 'success' }, ({ data }) => `Got ${data.length}`)
  .with({ status: 'error' }, ({ error }) => `Error: ${error.message}`)
  .exhaustive();
```

### Python (mypy strict)
```toml
[tool.mypy]
strict = true
plugins = ["pydantic.mypy"]
warn_unreachable = true
```

### Rules
- API type: generate từ OpenAPI (`pnpm generate:types`), KHÔNG viết tay
- Validate ở boundary với `zod` (FE) / Pydantic (BE)
- Discriminated union > optional field
- Branded type cho ID quan trọng

### Forbidden
- ❌ `any` không có comment giải thích
- ❌ `as Type` cast bừa (validate với zod thay vì cast)
- ❌ `// @ts-ignore` (dùng `// @ts-expect-error` với reason)
- ❌ `# type: ignore` không có specific error code

---

## 8. Authentication & Authorization (Self-built JWT)

### Token Strategy
- **Access token**: JWT, TTL 15 phút, payload chứa `sub` (user_id), `role`, `exp`, `iat`, `jti`
- **Refresh token**: opaque random string (32+ bytes), TTL 30 ngày, lưu hash vào DB
- **Refresh rotation**: Mỗi lần refresh sinh token mới + invalidate token cũ → phát hiện token theft
- **Algorithm**: RS256 (asymmetric) hoặc HS256 (symmetric, OK cho demo). Demo nên dùng HS256 cho đơn giản.

### Database Schema
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v7(),
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user' CHECK (role IN ('user', 'admin')),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    email_verified_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at TIMESTAMPTZ
);

CREATE TABLE refresh_tokens (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v7(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash TEXT NOT NULL UNIQUE,  -- SHA-256 hash
    expires_at TIMESTAMPTZ NOT NULL,
    revoked_at TIMESTAMPTZ,
    user_agent TEXT,
    ip_address INET,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_refresh_tokens_user_id ON refresh_tokens(user_id) 
    WHERE revoked_at IS NULL;
CREATE INDEX idx_refresh_tokens_expires ON refresh_tokens(expires_at) 
    WHERE revoked_at IS NULL;
```

### Auth Endpoints
```
POST /api/v1/auth/register     # Tạo user, return tokens
POST /api/v1/auth/login        # Email + password, return tokens
POST /api/v1/auth/refresh      # Refresh token → new access + refresh
POST /api/v1/auth/logout       # Revoke refresh token
GET  /api/v1/auth/me           # Current user info
POST /api/v1/auth/change-password
```

### Password Hashing
- Tool: `passlib[bcrypt]`
- Cost: ≥12 (production), 10 (dev — nhanh hơn)
- KHÔNG bao giờ lưu plain password, KHÔNG log password

```python
# src/infrastructure/auth/password.py
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)
```

### JWT Implementation
```python
# src/infrastructure/auth/jwt.py
from datetime import datetime, timedelta, UTC
from uuid import uuid4
import jwt

ACCESS_TOKEN_TTL = timedelta(minutes=15)
REFRESH_TOKEN_TTL = timedelta(days=30)
ALGORITHM = "HS256"

def create_access_token(user_id: UUID, role: str, secret: str) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": str(user_id),
        "role": role,
        "iat": now,
        "exp": now + ACCESS_TOKEN_TTL,
        "jti": str(uuid4()),
        "type": "access",
    }
    return jwt.encode(payload, secret, algorithm=ALGORITHM)

def decode_access_token(token: str, secret: str) -> dict:
    try:
        return jwt.decode(token, secret, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise TokenExpiredError("Access token expired")
    except jwt.InvalidTokenError:
        raise InvalidTokenError("Invalid access token")
```

### Authorization Pattern (qua dependency)
```python
# src/api/deps/auth.py
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: DbSession,
    settings: SettingsDep,
) -> User:
    payload = decode_access_token(token, settings.jwt_secret)
    user = await user_repo.get(db, UUID(payload["sub"]))
    if not user or not user.is_active:
        raise UnauthorizedError("User not found or inactive")
    return user

CurrentUser = Annotated[User, Depends(get_current_user)]

async def require_admin(user: CurrentUser) -> User:
    if user.role != "admin":
        raise ForbiddenError("Admin only")
    return user

AdminUser = Annotated[User, Depends(require_admin)]
```

### Frontend Token Storage
- **Access token**: in-memory (Zustand store), KHÔNG localStorage/sessionStorage
- **Refresh token**: httpOnly cookie + `SameSite=Strict` + `Secure`
- Refresh token KHÔNG accessible từ JS → chống XSS đánh cắp

```typescript
// apps/web/src/lib/auth/store.ts
import { create } from 'zustand';

interface AuthStore {
  accessToken: string | null;
  user: User | null;
  setAuth: (token: string, user: User) => void;
  clearAuth: () => void;
}

export const useAuthStore = create<AuthStore>((set) => ({
  accessToken: null,
  user: null,
  setAuth: (accessToken, user) => set({ accessToken, user }),
  clearAuth: () => set({ accessToken: null, user: null }),
}));
```

### Auto-refresh Pattern
```typescript
// API client interceptor: nếu 401 → refresh → retry
async function fetchWithRefresh(url: string, init?: RequestInit) {
  let response = await fetch(url, { ...init, credentials: 'include' });
  
  if (response.status === 401) {
    const refreshed = await refreshAccessToken();
    if (refreshed) {
      response = await fetch(url, { ...init, credentials: 'include' });
    } else {
      // Refresh failed → logout
      useAuthStore.getState().clearAuth();
      window.location.href = '/login';
    }
  }
  return response;
}
```

### Resource-level Authorization
- Check ownership ở service layer, KHÔNG ở route
- Pattern: `service.get(id, requesting_user)` raise `ForbiddenError` nếu không có quyền

```python
class OrderService:
    async def get(self, order_id: UUID, user: User) -> Order:
        order = await self.repo.get(order_id)
        if not order:
            raise OrderNotFoundError()
        if order.user_id != user.id and user.role != "admin":
            raise ForbiddenError("Cannot access this order")
        return order
```

### Security Rules
- Login fail: rate limit 5 lần/15 phút/IP, 10 lần/15 phút/email
- Login success: log `auth_login_success` với IP + user agent
- Login fail: log `auth_login_failed` (không log password)
- Password change: revoke ALL refresh tokens của user
- Logout: revoke refresh token hiện tại
- Logout all devices: revoke ALL refresh tokens

### Forbidden
- ❌ Lưu access token vào localStorage
- ❌ Refresh token không httpOnly
- ❌ Long-lived access token (>1h)
- ❌ Password trong response, log, error message
- ❌ Check role trong route handler (`if user.role != ...`)
- ❌ JWT payload chứa sensitive data (password hash, full email — chỉ user_id + role)
- ❌ Hardcode JWT secret (dùng env variable)

---

## 9. Validation

### Backend (Pydantic v2 + camelCase)
```python
# src/domain/models.py
from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

class CamelModel(BaseModel):
    """Base cho mọi DTO. Serialize camelCase, accept cả snake_case khi parse."""
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        str_strip_whitespace=True,
        str_max_length=1000,
        extra="forbid",
    )

class CreateOrderRequest(CamelModel):
    customer_id: UUID                # ← input/output: customerId
    items: list[OrderItem] = Field(min_length=1, max_length=100)
    notes: str | None = Field(default=None, max_length=500)
    
    @field_validator("items")
    @classmethod
    def items_unique(cls, v: list[OrderItem]) -> list[OrderItem]:
        ids = [item.product_id for item in v]
        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate items")
        return v

class OrderResponse(CamelModel):
    id: UUID
    customer_id: UUID                # ← serialize: customerId
    total: Decimal                   # ← serialize: "150.00"
    created_at: datetime             # ← serialize: createdAt (ISO 8601)
```

### Frontend (Zod)
```typescript
import { z } from 'zod';

export const createOrderSchema = z.object({
  customerId: z.string().uuid(),    // ← match camelCase từ BE
  items: z.array(orderItemSchema).min(1).max(100),
  notes: z.string().max(500).optional(),
});

export type CreateOrderInput = z.infer<typeof createOrderSchema>;
```

### Rules
- Validate ở mọi boundary (API request, form input, external API response)
- BE validate là bắt buộc (KHÔNG trust FE)
- FE validate cho UX (early feedback)
- Schema dùng chung concept giữa FE/BE
- `extra="forbid"` cho mọi request DTO
- Mọi DTO kế thừa `CamelModel` để auto camelCase

---

## 10. Logging

### Format (JSON structured)
```json
{
  "timestamp": "2024-01-15T10:30:00.000Z",
  "level": "INFO",
  "event": "order_created",
  "request_id": "uuid",
  "user_id": "uuid",
  "duration_ms": 45,
  "context": { "order_id": "uuid", "total": "150.00" }
}
```

> Note: Internal log fields dùng `snake_case` (Python convention), KHÔNG ảnh hưởng API JSON case.

### Levels
- `DEBUG`: dev only, KHÔNG production
- `INFO`: business event (`order_created`, `user_login`)
- `WARNING`: recoverable issue (retry, fallback, 4xx)
- `ERROR`: cần attention (5xx, failed payment, external API down)
- `CRITICAL`: system broken, alert page

### Naming
- Event: `snake_case`, verb-noun (`order_created`, `payment_failed`, `auth_login_success`)
- Avoid sentence: `"Order has been created successfully"` ❌
- Use field: `event="order_created"` + context fields ✅

### Implementation
```python
import structlog
logger = structlog.get_logger()
logger.info("order_created", order_id=order.id, user_id=user.id, total=str(total))
```

### Auth-specific Events (must log)
- `auth_register_success`, `auth_register_failed`
- `auth_login_success`, `auth_login_failed`
- `auth_logout`, `auth_logout_all_devices`
- `auth_token_refreshed`, `auth_token_refresh_failed`
- `auth_password_changed`
- `auth_token_theft_detected` (refresh token reuse)

### NEVER Log
- ❌ Password (plain hoặc hash), token, API key, secret
- ❌ Full credit card, SSN, PII
- ❌ Request body có sensitive field (mask trước khi log)
- ❌ Stack trace cho 4xx (chỉ ERROR/CRITICAL)

---

## 11. Performance

### Backend Budget
- API p95 latency: <200ms
- API p99: <500ms
- Database query: <50ms (alert nếu vượt)
- Background job: success rate >99%
- JWT decode: <1ms

### Backend Rules
- N+1 query: FORBIDDEN, dùng `selectinload`/`joinedload`
- Pagination cho mọi list endpoint (default limit 50, max 200)
- Cache user data 5 phút, config 1h, immutable data 24h
- Async cho IO-bound, process pool cho CPU-bound
- Background job cho task >1s

### Frontend Budget
- LCP: <2.5s
- INP: <200ms
- CLS: <0.1
- Initial bundle: <200kb gzipped
- Route bundle: <100kb gzipped

### Frontend Rules
- `next/image` với priority cho LCP image
- `next/font` local subset (không Google Fonts CDN)
- Dynamic import cho component nặng/below-the-fold
- Server Component default (giảm JS bundle)
- React Query với `staleTime` phù hợp

### Forbidden
- ❌ N+1 query (dùng eager loading)
- ❌ Sync IO trong async context
- ❌ Block event loop (CPU task không offload)
- ❌ Image không optimize (>200kb cho hero image)
- ❌ Import full library cho 1 helper nhỏ

---

## 12. Caching

### Strategy
| Layer | Tool | TTL |
|---|---|---|
| Browser | Cache-Control header | Static: 1y, dynamic: 0 |
| CDN | Cloudflare/Vercel | Static: 1y |
| App | Redis | User: 5min, config: 1h |
| DB | Postgres buffer pool | Auto |

### Rules
- Cache hot read data, KHÔNG cache write
- Key naming: `<entity>:<id>:<version>` (`user:uuid:v2`)
- Invalidate trên write: delete key thay vì update
- KHÔNG cache: balance, inventory, real-time data, auth state
- Cache stampede: dùng `SETNX` lock hoặc probabilistic early expiration

### Pattern
```python
async def get_user(id: UUID) -> User:
    cached = await redis.get(f"user:{id}:v1")
    if cached:
        return User.model_validate_json(cached)
    
    user = await user_repo.get(id)
    if user:
        await redis.set(f"user:{id}:v1", user.model_dump_json(), ex=300)
    return user
```

---

## 13. Testing

### Structure
```
apps/api/tests/
├── unit/           # Pure domain logic, no DB
├── integration/    # Service + repo với test DB (testcontainers)
└── e2e/            # API endpoint với httpx.AsyncClient

apps/web/tests/
├── unit/           # Pure function, hook
├── component/      # Vitest + Testing Library
└── e2e/            # Playwright
```

### Naming
```python
def test_create_order_when_valid_input_then_returns_order(): ...
def test_create_order_when_empty_items_then_raises_validation_error(): ...
def test_login_when_invalid_password_then_raises_invalid_credentials(): ...
```
Pattern: `test_<what>_when_<condition>_then_<expectation>`

### Coverage Threshold
- Domain layer: ≥90%
- Service layer: ≥80%
- Repository: ≥70%
- Route: smoke test (happy + 1 error case)
- Auth flow: 100% (critical path)
- Overall: ≥75%

### Mock Strategy
- Mock external (HTTP, email, payment), KHÔNG mock domain
- Mock DB chỉ ở unit test, integration test dùng testcontainers
- Mock JWT secret bằng test-specific secret
- Test data: builder pattern hoặc factory

### Rules
- Test behavior, KHÔNG test implementation
- 1 test = 1 logical assertion
- Setup ở `conftest.py`/fixture, KHÔNG inline
- Test phải deterministic, KHÔNG depend thời gian/random
- Slow test (>1s): mark `@pytest.mark.slow`

### Pattern
```python
# tests/conftest.py
@pytest.fixture
async def client(test_db, fake_user):
    app.dependency_overrides[get_db] = lambda: test_db
    app.dependency_overrides[get_current_user] = lambda: fake_user
    yield AsyncClient(app=app, base_url="http://test")
    app.dependency_overrides.clear()

# tests/integration/test_orders.py
async def test_create_order_when_valid_then_returns_201(client):
    response = await client.post("/orders", json={
        "customerId": "...",
        "items": [...]
    })
    assert response.status_code == 201
    assert response.json()["status"] == "pending"
```

---

## 14. Security

### Baseline (NON-NEGOTIABLE)
- HTTPS only (Cloudflare/Vercel handle)
- CORS strict (whitelist FE production domain)
- CSP header (Next.js middleware)
- Rate limiting: `slowapi` 100 req/min/IP, 1000 req/min/user
- Auth endpoints: 5 login fail/15min/IP, 3 register/hour/IP
- HSTS, X-Frame-Options, X-Content-Type-Options headers
- Dependabot bật, vá CVE trong 7 ngày (critical: 24h)

### Input Validation
- Mọi input validate ở BE (KHÔNG trust FE)
- SQL injection: SQLAlchemy ORM, KHÔNG raw SQL với f-string
- XSS: React escape default, sanitize HTML với `DOMPurify` nếu phải render
- Path traversal: validate filename, không cho `..`, absolute path
- SSRF: whitelist domain cho external request

### Secret Management
- `.env` không commit, `.env.example` chỉ có key
- Production secret: Vercel/Fly.io secret, AWS Secrets Manager
- JWT secret: ≥32 bytes random
- Rotate secret định kỳ (90 ngày)
- Audit log cho secret access

### PII & Data Protection
- Mã hoá at-rest: DB encryption
- Mã hoá in-transit: TLS 1.3
- PII: hash hoặc mã hoá (email plain, password hash với bcrypt)
- Right to be forgotten: support delete account + data
- Audit log: cho action sensitive (login, change password, delete data)

### Forbidden
- ❌ Secret hardcode
- ❌ Log sensitive data
- ❌ `eval()`, `new Function()`, dynamic code
- ❌ Trust FE input
- ❌ Disable CSRF protection
- ❌ Permissive CORS (`*`)

---

## 15. Observability

### 3 Pillars
| Pillar | Tool | Purpose |
|---|---|---|
| Metrics | Prometheus / Grafana Cloud | Latency, throughput, error rate |
| Logs | Better Stack / Axiom | Debug, audit |
| Traces | Sentry / OpenTelemetry | Request flow xuyên service |

### Required Metrics
**RED method** (mỗi service):
- **R**ate: requests/second per endpoint
- **E**rrors: error rate (4xx vs 5xx)
- **D**uration: latency p50/p95/p99

**USE method** (infrastructure):
- **U**tilization: CPU, memory, DB connection
- **S**aturation: queue depth, pending request
- **E**rrors: failed connection, timeout

### Tracing
- Correlation ID xuyên suốt request (header `X-Request-ID`)
- Tag span với `user_id`, `endpoint`
- Sample rate: 100% error, 10% success ở production

### Alerting
- Error rate >1% trong 5 phút → page on-call
- p95 latency >500ms trong 10 phút → warning
- 5xx spike → page ngay
- Auth failed rate >10% trong 5 phút → warning (có thể bị attack)
- Disk >80%, memory >85% → warning

### Health Check
```
GET /health      # Liveness: app running
GET /ready       # Readiness: DB, Redis OK
GET /metrics     # Prometheus metrics (internal only)
```

---

## 16. Background Jobs

### Tool: arq

### Pattern
```python
async def send_welcome_email(ctx, user_id: str):
    async with SessionLocal() as db:  # ← session mới
        user = await db.get(User, UUID(user_id))
        await email_client.send(user.email, ...)

async def cleanup_expired_refresh_tokens(ctx):
    async with SessionLocal() as db:
        await db.execute(
            delete(RefreshToken).where(RefreshToken.expires_at < datetime.now(UTC))
        )
        await db.commit()

class WorkerSettings:
    functions = [send_welcome_email, cleanup_expired_refresh_tokens]
    cron_jobs = [
        cron(cleanup_expired_refresh_tokens, hour=3, minute=0),  # 3 AM daily
    ]
    redis_settings = RedisSettings.from_dsn(settings.redis_url)
    max_jobs = 10
    job_timeout = 300
```

### Rules
- Job idempotent (có thể retry an toàn)
- Pass ID, KHÔNG pass object/session
- Tự mở DB session, KHÔNG share với request
- Timeout cho mọi job
- Retry: exponential backoff + jitter, max 3 lần
- Dead letter queue cho job fail vĩnh viễn
- Monitor: job duration, success rate, queue depth

### Forbidden
- ❌ Pass `db` session vào job
- ❌ Job không idempotent
- ❌ Job >5 phút (chia nhỏ)
- ❌ Heavy CPU job trong arq worker

---

## 17. Configuration & Environments

### Pydantic Settings
```python
# src/core/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)
    
    # Required
    database_url: str
    redis_url: str
    jwt_secret: str  # ≥32 bytes random
    
    # Auth config
    access_token_ttl_minutes: int = 15
    refresh_token_ttl_days: int = 30
    bcrypt_rounds: int = 12
    
    # CORS
    cors_origins: list[str] = []
    
    # Optional
    debug: bool = False
    sentry_dsn: str | None = None

@lru_cache
def get_settings() -> Settings:
    return Settings()

SettingsDep = Annotated[Settings, Depends(get_settings)]
```

### Environments
| Env | DB | Auto-deploy | Use case |
|---|---|---|---|
| local | Docker Postgres | - | Dev |
| preview | Branch DB (Neon) | Mỗi PR | PR review |
| staging | Staging DB | Merge `develop` | QA |
| production | Production DB | Merge `main` + manual | Live |

### Feature Flags
- Tool: PostHog, Unleash, hoặc tự build với DB table
- Naming: `enable_<feature>`, `experiment_<name>`
- Cleanup sau 30 ngày stable
- KHÔNG để feature flag thành config vĩnh viễn

---

## 18. Deployment & CI/CD (GitFlow)

### Branch Workflow
```
main (production)
  ↑ merge khi release
develop (staging)
  ↑ merge khi feature done
feat/xxx, fix/xxx (feature branches)
```

### Workflow Cụ Thể
1. **Feature**: branch từ `develop`, tên `feat/short-description`
2. **PR**: merge feature → `develop`, deploy staging tự động
3. **QA pass**: tạo `release/vX.Y.Z` từ `develop`
4. **Hotfix**: branch từ `main`, tên `hotfix/short-description`, merge vào CẢ `main` và `develop`
5. **Release**: merge `release/vX.Y.Z` → `main` (tag version) + merge ngược về `develop`

### CI Pipeline (mọi PR)
1. Lint (Ruff + Biome)
2. Type check (mypy + tsc)
3. Unit test
4. Integration test
5. Build (Docker, Next.js)
6. Security scan (Trivy, Snyk)

### CD Pipeline
- Merge vào `develop` → auto deploy staging
- Merge vào `main` → manual approve → deploy production
- Rollback: redeploy previous Docker image (1-click)
- Database migration: chạy trước code deploy

### Deployment Strategy
- **FE**: Vercel (preview cho mỗi PR)
- **BE**: Blue-green hoặc rolling update
- **DB**: Migration backward compatible bắt buộc
- **Zero downtime**: drain connection trước shutdown

### Release Rules
- Semver: `v1.2.3`
- Breaking change → bump major, support cũ ≥6 tháng
- Changelog: `CHANGELOG.md` theo Keep a Changelog
- Tag release ở Git, GitHub Release với note

---

## 19. Documentation

### Required Docs
- `README.md` (root): setup, run, deploy, troubleshoot
- `CHANGELOG.md`: theo Keep a Changelog
- `docs/architecture.md`: system overview, sequence diagram
- `docs/auth-flow.md`: JWT flow, refresh rotation, threat model
- `docs/adr/`: Architecture Decision Records
- API docs: auto-generate từ FastAPI `/docs`
- `CLAUDE.md` (file này): convention

### ADR Template
```markdown
# ADR-001: Self-built JWT Authentication

## Status: Accepted (2026-05-08)
## Context: Demo app, cần auth control hoàn toàn, không vendor lock-in
## Decision: Tự build JWT với access (15min) + refresh token rotation
## Consequences:
- (+) Full control, no cost
- (+) Học được nhiều về security
- (-) Tự maintain edge case (revoke, theft detection)
- (-) Cần tự handle email verification, password reset
## Alternatives: Clerk, Auth0, Supabase Auth
```

### Code Documentation
- Public function: docstring (Python) / JSDoc (TS)
- Complex logic: inline comment giải thích WHY, không WHAT
- TODO/FIXME: kèm issue link, không TODO orphan
- KHÔNG comment code đã out-of-date (xoá thay vì giữ)

---

## 20. Git & Code Review (GitFlow)

### Branch
- `main`: production (tagged release only)
- `develop`: staging, integration branch
- `feat/<short-desc>`: feature, từ `develop`
- `fix/<short-desc>`: bug fix, từ `develop`
- `hotfix/<short-desc>`: urgent prod fix, từ `main`
- `release/vX.Y.Z`: release prep, từ `develop`
- `chore/<short-desc>`, `docs/<short-desc>`, `refactor/<short-desc>`

### Commit (Conventional Commits)
```
feat(orders): add cancel order endpoint
fix(auth): refresh token rotation race condition
refactor(db): extract repository base class
chore(deps): bump fastapi to 0.115
docs(api): update auth flow
```

### PR Rules
- Title: theo Conventional Commits
- Description: mô tả what + why, link issue
- Size: <400 dòng (split nếu lớn hơn)
- Checklist: test pass, lint pass, doc updated
- Reviewer: ≥1 (≥2 cho critical: auth, DB schema, infra)
- Squash merge feature → develop
- Merge commit khi merge release → main (giữ history)

### Code Review Checklist
- [ ] Logic correct, edge case handle
- [ ] Test cover happy + error path
- [ ] Naming clear, không viết tắt khó hiểu
- [ ] Không leak abstraction (route không biết DB detail)
- [ ] Error handling đầy đủ
- [ ] Security: input validate, không log sensitive
- [ ] Performance: không N+1, không block event loop
- [ ] Documentation: docstring, ADR nếu cần
- [ ] JSON: camelCase ở API boundary

---

## 21. Accessibility (Frontend)

### Baseline (WCAG 2.1 AA)
- Semantic HTML: `<button>` cho clickable, `<a>` cho navigation
- Alt text cho mọi image (`alt=""` cho decorative)
- Form label đầy đủ, `aria-label` cho icon button
- Keyboard navigation: tab order logic, focus visible
- Color contrast ≥4.5:1 (text), ≥3:1 (UI element)
- Heading hierarchy đúng (`<h1>` → `<h2>` → `<h3>`)
- Loading state có `aria-busy`, `role="status"`
- Error message có `role="alert"`

### Tools
- ESLint plugin: `eslint-plugin-jsx-a11y`
- Test: `axe-core` trong Playwright
- Manual: keyboard-only navigation, screen reader

### Forbidden
- ❌ `<div onClick={...}>` cho clickable (dùng `<button>`)
- ❌ Click target <44x44px
- ❌ Color-only information (thêm icon, text)
- ❌ Auto-play audio/video không có pause control

---

## 22. Naming Conventions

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
- Header: standard names hoặc `X-<Pascal-Case>` (`X-Request-ID`)

### Git
- Branch: `kebab-case` (`feat/add-order-cancel`)
- Commit: Conventional Commits

---

## Reference Implementations

> Sau khi code vertical slice đầu tiên (User auth + CRUD), update path thật vào đây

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
pnpm dev:all                     # Chạy cả FE + BE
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
3. Hỏi qua PR comment trước khi tạo pattern mới
4. Update file này nếu phát hiện rule mới hoặc rule outdated
5. Tạo ADR nếu là quyết định kiến trúc

---

## Maintenance

- Owner: [Tên bạn]
- Review cadence: mỗi quý hoặc sau major refactor
- Update protocol: PR có tag `docs/conventions`, ≥1 reviewer

*Last updated: 2026-05-08*
