# Authentication & Security

> Luôn load — không scope theo path vì security áp dụng mọi nơi.

## 1. Authentication (Self-built JWT)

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

### Auth Forbidden
- ❌ Lưu access token vào localStorage
- ❌ Refresh token không httpOnly
- ❌ Long-lived access token (>1h)
- ❌ Password trong response, log, error message
- ❌ Check role trong route handler (`if user.role != ...`)
- ❌ JWT payload chứa sensitive data (password hash, full email — chỉ user_id + role)
- ❌ Hardcode JWT secret (dùng env variable)

---

## 2. Security Baseline (NON-NEGOTIABLE)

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

### Security Forbidden
- ❌ Secret hardcode
- ❌ Log sensitive data
- ❌ `eval()`, `new Function()`, dynamic code
- ❌ Trust FE input
- ❌ Disable CSRF protection
- ❌ Permissive CORS (`*`)
