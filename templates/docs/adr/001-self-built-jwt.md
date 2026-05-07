# ADR-001: Self-built JWT Authentication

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
