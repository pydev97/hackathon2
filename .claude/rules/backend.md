---
paths:
  - "apps/api/**/*.py"
---

# Backend Conventions (FastAPI + Python)

## 1. Architecture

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

## 5. Validation (Pydantic v2 + camelCase)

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

### Rules
- Validate ở mọi boundary (API request, form input, external API response)
- BE validate là bắt buộc (KHÔNG trust FE)
- FE validate cho UX (early feedback)
- Schema dùng chung concept giữa FE/BE
- `extra="forbid"` cho mọi request DTO
- Mọi DTO kế thừa `CamelModel` để auto camelCase

---

## 6. Logging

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

## 7. Background Jobs (arq)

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

## 8. Configuration & Environments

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
