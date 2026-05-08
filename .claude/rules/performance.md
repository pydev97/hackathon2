# Performance, Caching & Observability

> Luôn load — không scope theo path.

## 1. Performance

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

## 2. Caching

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

## 3. Observability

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
