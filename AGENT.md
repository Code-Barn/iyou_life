# AGENT.md — iyou_life (life.iyou.me)

## Mission & Role
Decentralized memorialization and legacy celebration platform for the iyou protocol ecosystem. Structured **Canonical Biopic** paired with fluid **Tribute Stream** — sovereign, DID-gated, subdomain-routed.

## Identity & Styling
- **Accent palette:** `sky` (`#0ea5e9`)
- **Theme:** Cyber-grit dark (`#0B0F19` onyx), `sky-500` accents, Tailwind CDN
- **3-tier presentation matrix:**
  - **Layer 0** — `_ecosystem_bar.html`: Fixed top onyx bar with 15-app ecosystem links
  - **Layer 1** — `_standard_header.html`: Branding, DID auth indicator, theme switch
  - **Layer 2** — `_nav.html`: Search, "Dedicate a Memorial", geographic scope pill
  - **Layer 3** — Main canvas: Deep slate/onyx with `sky-500` accents

## Core Invariants & Rules

1. **Passwordless DID ingress.** OIDC `sub` claim maps 1:1 to `User.username` as `did:key:z6Mk...`. Sole backend: `apps.core.auth.PKCEOIDCAuthenticationBackend`. Passwords strictly disabled.

2. **Isolated session/CSRF cookies.** `life_sessionid` / `life_csrftoken`. Secure in production, SameSite=Lax.

3. **Right-to-left subdomain geographic routing.** `GeographicRoutingMiddleware` extracts `request.geographic_scope` from host. `life.iyou.me` → global. `dkc.il.us.life.iyou.me` → `dkc.il.us`.

4. **Decoupled data model.** Structured **Canonical Biopic** (`MemorialProfile`) + fluid **Tribute Stream** (`Tribute`). Audit trail via `MemorialMergeRecord`.

5. **Commemoration Lock.** When `MemorialProfile.is_locked = True`, bio edits are rejected with a warning banner, but candles and tributes remain active. Toggle gated to custodian and `ADMIN_DID`.

6. **Zero-loss merge protocol.** `transaction.atomic()` — all tributes reparented, source profile tombstoned (`is_locked=True`, bio prepended with tombstone notice), `MemorialMergeRecord` audit trail.

## Routes

| Method | Path | View | Notes |
|---|---|---|---|
| GET | `/` | `home` | Discovery portal, scope-filtered |
| GET/POST | `/memorials/create/` | `memorial_create` | Auth required |
| GET | `/memorial/<slug>/` | `memorial_detail` | Biopic + Tribute Stream |
| GET/POST | `/memorial/<slug>/edit/` | `memorial_edit` | Custodian only, lock-guarded |
| POST | `/memorial/<slug>/tribute/` | `memorial_tribute` | Form or JSON, works when locked |
| POST | `/memorial/<slug>/candle/` | `candle_light` | One-click, works when locked |
| GET/POST | `/memorial/<slug>/claim/` | `memorial_claim` | Next-of-kin kinship attestation |
| GET/POST | `/memorial/<slug>/merge/` | `memorial_merge` | Atomic merge, custodian only |
| POST | `/memorial/<slug>/lock/` | `memorial_lock_toggle` | Custodian + admin |
| POST | `/tribute/<uuid>/pin/` | `tribute_toggle_pin` | Custodian only |
| POST | `/tribute/<uuid>/hide/` | `tribute_toggle_hide` | Custodian only |

## Test Suite

91 tests across 6 modules, 0 Ruff violations.

```bash
uv run python manage.py test apps.core                              # All
uv run python manage.py test apps.core.tests.test_auth              # OIDC auth
uv run python manage.py test apps.core.tests.test_middleware         # Subdomain routing
uv run python manage.py test apps.core.tests.test_memorials         # Models + views
uv run python manage.py test apps.core.tests.test_tributes          # Candle, filter, pin/hide
uv run python manage.py test apps.core.tests.test_claims_and_merges # Kinship + merge
uv run python manage.py test apps.core.tests.test_lock_and_container # Lock + containerization
```

## Docker

```bash
docker build -t iyou-life .
docker run -p 8000:8000 --env-file .env iyou-life
```

Multi-stage: builder (`python:3.12-slim` + `uv` + `collectstatic`) → runtime (`appuser:10001` + gunicorn, port 8000).


## MANDATORY EXECUTION INVARIANT: AUTO-COMMIT ON PASSING VERIFICATION
1. **Never Ask Permission to Commit:** NEVER conclude a build, fix, refactor, or test task with questions like "Would you like me to commit?", "Should I stage changes?", or "Ready to commit?". If system checks and tests pass, staging and committing is an immutable requirement.
2. **Atomic Execution:** Immediately upon successful verification (clean linters, passing tests, zero runtime errors), stage all modified and added files relevant to the task (`git add <files>`).
3. **Conventional Commit Message:** Commit immediately using conventional commit semantics (`feat:`, `fix:`, `refactor:`, `test:`, `docs:`) describing the exact change.
4. **Final Status Output:** Every final build report MUST end with the outputs of:
   - `git log -n 1 --oneline`
   - `git status --short`
