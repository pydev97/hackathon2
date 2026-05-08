# Authentication Flow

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
