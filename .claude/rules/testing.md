---
paths:
  - "**/tests/**"
  - "**/*.test.ts"
  - "**/*.test.tsx"
  - "**/*.spec.ts"
  - "**/conftest.py"
---

# Testing Conventions

## Structure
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

## Naming
```python
def test_create_order_when_valid_input_then_returns_order(): ...
def test_create_order_when_empty_items_then_raises_validation_error(): ...
def test_login_when_invalid_password_then_raises_invalid_credentials(): ...
```
Pattern: `test_<what>_when_<condition>_then_<expectation>`

## Coverage Threshold
- Domain layer: ≥90%
- Service layer: ≥80%
- Repository: ≥70%
- Route: smoke test (happy + 1 error case)
- Auth flow: 100% (critical path)
- Overall: ≥75%

## Mock Strategy
- Mock external (HTTP, email, payment), KHÔNG mock domain
- Mock DB chỉ ở unit test, integration test dùng testcontainers
- Mock JWT secret bằng test-specific secret
- Test data: builder pattern hoặc factory

## Rules
- Test behavior, KHÔNG test implementation
- 1 test = 1 logical assertion
- Setup ở `conftest.py`/fixture, KHÔNG inline
- Test phải deterministic, KHÔNG depend thời gian/random
- Slow test (>1s): mark `@pytest.mark.slow`

## Pattern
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
