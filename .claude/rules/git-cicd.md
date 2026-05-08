# Git Workflow & CI/CD (GitFlow)

> Luôn load — không scope theo path.

## Branch Workflow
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

### Branch Naming
- `main`: production (tagged release only)
- `develop`: staging, integration branch
- `feat/<short-desc>`: feature, từ `develop`
- `fix/<short-desc>`: bug fix, từ `develop`
- `hotfix/<short-desc>`: urgent prod fix, từ `main`
- `release/vX.Y.Z`: release prep, từ `develop`
- `chore/<short-desc>`, `docs/<short-desc>`, `refactor/<short-desc>`

## Commit (Conventional Commits)
```
feat(orders): add cancel order endpoint
fix(auth): refresh token rotation race condition
refactor(db): extract repository base class
chore(deps): bump fastapi to 0.115
docs(api): update auth flow
```

## PR Rules
- Title: theo Conventional Commits
- Description: mô tả what + why, link issue
- Size: <400 dòng (split nếu lớn hơn)
- Checklist: test pass, lint pass, doc updated
- Reviewer: ≥1 (≥2 cho critical: auth, DB schema, infra)
- Squash merge feature → develop
- Merge commit khi merge release → main (giữ history)

## Code Review Checklist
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

## CI Pipeline (mọi PR)
1. Lint (Ruff + Biome)
2. Type check (mypy + tsc)
3. Unit test
4. Integration test
5. Build (Docker, Next.js)
6. Security scan (Trivy, Snyk)

## CD Pipeline
- Merge vào `develop` → auto deploy staging
- Merge vào `main` → manual approve → deploy production
- Rollback: redeploy previous Docker image (1-click)
- Database migration: chạy trước code deploy

## Deployment Strategy
- **FE**: Vercel (preview cho mỗi PR)
- **BE**: Blue-green hoặc rolling update
- **DB**: Migration backward compatible bắt buộc
- **Zero downtime**: drain connection trước shutdown

## Release Rules
- Semver: `v1.2.3`
- Breaking change → bump major, support cũ ≥6 tháng
- Changelog: `CHANGELOG.md` theo Keep a Changelog
- Tag release ở Git, GitHub Release với note

---

## Documentation

### Required Docs
- `README.md` (root): setup, run, deploy, troubleshoot
- `CHANGELOG.md`: theo Keep a Changelog
- `docs/architecture.md`: system overview, sequence diagram
- `docs/auth-flow.md`: JWT flow, refresh rotation, threat model
- `docs/adr/`: Architecture Decision Records
- API docs: auto-generate từ FastAPI `/docs`
- `CLAUDE.md`: convention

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
