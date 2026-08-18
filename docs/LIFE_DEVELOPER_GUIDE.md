# iyou_life Developer Guide — life.iyou.me

Decentralized memorialization and legacy celebration platform for the iyou protocol ecosystem.

## Quick Start

```bash
# Install dependencies
uv sync --dev

# Apply migrations
uv run python manage.py migrate

# Run dev server
uv run python manage.py runserver

# Run tests
uv run python manage.py test apps.core

# Lint
uv run ruff check apps/
```

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `DJANGO_SECRET_KEY` | (dev fallback) | Production secret key |
| `DJANGO_DEBUG` | `true` | Debug mode |
| `DJANGO_ALLOWED_HOSTS` | `*` | Comma-separated allowed hosts |
| `DATABASE_URL` | `sqlite:///db.sqlite3` | Database (PostgreSQL in production) |
| `OIDC_BASE_URL` | `https://iyou.me` | iyou_idp base URL |
| `OIDC_RP_CLIENT_ID` | `iyou-life-satellite-client` | OIDC client ID |
| `LIFE_BASE_DOMAIN` | `life.iyou.me` | Base domain for subdomain routing |
| `STATICFILES_STORAGE` | `StaticFilesStorage` | `whitenoise.storage.CompressedManifestStaticFilesStorage` in prod |
| `ADMIN_DID` | (empty) | Ecosystem master admin DID for lock toggle override |

## Architecture

### Authentication
- Passwordless OIDC PKCE via `mozilla-django-oidc`
- `sub` claim → `User.username` as DID (`did:key:z6Mk...`)
- `AUTH_PASSWORD_VALIDATORS = []` — passwords strictly disabled
- Sole backend: `apps.core.auth.PKCEOIDCAuthenticationBackend`

### Cookie Isolation
- Session: `life_sessionid`
- CSRF: `life_csrftoken`
- Secure and SameSite=Lax in production

### Geographic Subdomain Routing
`GeographicRoutingMiddleware` parses `request.get_host()` right-to-left:

| Host | `request.geographic_scope` |
|---|---|
| `life.iyou.me` | `None` (global) |
| `dkc.il.us.life.iyou.me` | `dkc.il.us` |
| `pdx.or.us.life.iyou.me` | `pdx.or.us` |

### Models

**MemorialProfile** — Structured biographical legacy:
- Names (first, middle, last, maiden), dates, places, coordinates
- Blossom BUD-01 photo hash
- Canonical biography (markdown)
- Custodianship (unclaimed / claimed_family / public_trust)
- Geographic scope for localized discovery
- Anti-vandalism lock (`is_locked`)

**Tribute** — Fluid personal memories:
- Types: memory, condolence, candle, photo
- Relationship tags (Family, Friend, Neighbor, Colleague)
- Nostr event ID and Blossom media hash anchoring
- Custodian pinning and moderation (hide)

**MemorialMergeRecord** — Merge deduplication audit trail

### Presentation Layer (Three-Tier)
1. **Layer 0** — `_ecosystem_bar.html`: Fixed top onyx bar with 15-app ecosystem links
2. **Layer 1** — `_standard_header.html`: Branding, DID auth indicator, theme switch
3. **Layer 2** — `_nav.html`: Search, "Dedicate a Memorial", geographic scope pill
3. **Layer 3** — Main canvas: Deep slate/onyx dark mode with `sky-500` accents

## API Route Map

| Method | Path | View | Auth | Notes |
|---|---|---|---|---|
| GET | `/` | `home` | — | Discovery portal, scope-filtered |
| GET/POST | `/memorials/create/` | `memorial_create` | Required | Dedicate a memorial |
| GET | `/memorial/<slug>/` | `memorial_detail` | — | Biopic + Tribute Stream |
| GET/POST | `/memorial/<slug>/edit/` | `memorial_edit` | Custodian | Bio editor, blocked when locked |
| POST | `/memorial/<slug>/tribute/` | `memorial_tribute` | Optional | Form or JSON, works when locked |
| POST | `/memorial/<slug>/candle/` | `candle_light` | Optional | One-click candle, works when locked |
| GET/POST | `/memorial/<slug>/claim/` | `memorial_claim` | Required | Next-of-kin kinship attestation |
| GET/POST | `/memorial/<slug>/merge/` | `memorial_merge` | Custodian | Atomic merge, zero-loss |
| POST | `/memorial/<slug>/lock/` | `memorial_lock_toggle` | Custodian/Admin | Commemoration lock toggle |
| POST | `/tribute/<uuid>/pin/` | `tribute_toggle_pin` | Custodian | Pin tribute to top |
| POST | `/tribute/<uuid>/hide/` | `tribute_toggle_hide` | Custodian | Soft-hide tribute |

### Commemoration Lock
When `MemorialProfile.is_locked = True`:
- Bio editing is blocked with an amber warning banner
- Tribute creation (form and JSON) remains open
- Candle lighting remains open
- Lock/unlock toggle available to custodian and `ADMIN_DID`
- System tribute audit record created on each toggle

## Project Structure

```
iyou_life/
├── AGENT.md                  # Ecosystem agent standards
├── Dockerfile                # Multi-stage (builder + runtime)
├── docker-entrypoint.sh      # Migrate + gunicorn
├── .dockerignore
├── .env.example
├── manage.py
├── pyproject.toml
├── TODO.md                   # Milestone tracker
├── config/
│   ├── settings.py           # Environment-configured Django settings
│   ├── urls.py               # Root URL config
│   └── wsgi.py
├── apps/
│   └── core/
│       ├── auth.py           # Passwordless OIDC PKCE backend
│       ├── middleware.py      # Geographic subdomain routing
│       ├── models.py         # MemorialProfile, Tribute, MemorialMergeRecord
│       ├── views.py          # All view functions
│       ├── urls.py           # App URL patterns
│       ├── forms.py          # ModelForms, kinship claim, merge forms
│       ├── admin.py          # Admin registrations with inlines
│       └── tests/            # 91 unit tests
│           ├── test_auth.py
│           ├── test_middleware.py
│           ├── test_memorials.py
│           ├── test_tributes.py
│           ├── test_claims_and_merges.py
│           └── test_lock_and_container.py
├── templates/
│   ├── base.html
│   ├── core/                 # Page templates
│   └── includes/             # Three-tier partials
└── static/
    ├── css/life.css
    └── js/
        ├── theme.js
        └── blossom_signer.js
```

## Test Matrix (91 tests)

| Module | Tests | Coverage |
|---|---|---|
| `test_auth` | OIDC mapping, DID extraction | Phase 1 |
| `test_middleware` | Subdomain routing, scope extraction | Phase 1 |
| `test_memorials` | Model CRUD, views, profile creation | Phase 1 |
| `test_tributes` | Candle, filter, pin/hide, JSON POST | Phase 2 |
| `test_claims_and_merges` | Kinship claim, atomic merge, tombstoning | Phase 3 |
| `test_lock_and_container` | Lock toggle, edit guard, candle/tribute when locked | Phase 5 |

```bash
uv run python manage.py test apps.core                              # All 91
uv run python manage.py test apps.core.tests.test_auth              # OIDC auth
uv run python manage.py test apps.core.tests.test_middleware         # Subdomain routing
uv run python manage.py test apps.core.tests.test_memorials         # Models + views
uv run python manage.py test apps.core.tests.test_tributes          # Candle, filter, pin/hide
uv run python manage.py test apps.core.tests.test_claims_and_merges # Kinship + merge
uv run python manage.py test apps.core.tests.test_lock_and_container # Lock + containerization
```

## Docker Deployment

```bash
# Build
docker build -t iyou-life .

# Run
docker run -p 8000:8000 --env-file .env iyou-life
```

### Multi-stage Dockerfile
- **Builder stage**: `python:3.12-slim`, installs `uv`, syncs deps, runs `collectstatic`
- **Runtime stage**: `python:3.12-slim`, non-root `appuser` (UID 10001), gunicorn on port 8000
- Entrypoint runs `migrate --noinput` then starts gunicorn (4 workers, 60s timeout)

### Production Checklist
1. Set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=false`
2. Set `DATABASE_URL` to PostgreSQL
3. Set `STATICFILES_STORAGE=whitenoise.storage.CompressedManifestStaticFilesStorage`
4. Set `LIFE_BASE_DOMAIN` and `ADMIN_DID`
5. Configure `OIDC_BASE_URL` to point to your `iyou_idp` instance
6. Build and run container

## Phases

| Phase | Commit | Status |
|---|---|---|
| Phase 1: Greenfield Scaffolding | `4350923` | COMPLETED |
| Phase 2: Blossom & Nostr Pipeline | `d0cb4e9` | COMPLETED |
| Phase 3: Kinship Claims & Merge | `ae0a459` | COMPLETED |
| Phase 4: Ecosystem Hub Integration | — | PENDING (external repos) |
| Phase 5: Lock & Containerization | `ed5df99` | COMPLETED |
| Phase 6: Documentation Finalization | (this) | COMPLETED |
