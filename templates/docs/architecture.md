# Architecture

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
