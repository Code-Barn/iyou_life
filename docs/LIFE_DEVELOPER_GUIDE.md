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
| `DATABASE_URL` | `sqlite:///db.sqlite3` | Database connection string (PostgreSQL in production) |
| `OIDC_BASE_URL` | `https://iyou.me` | iyou_idp base URL |
| `OIDC_RP_CLIENT_ID` | `iyou-life-satellite-client` | OIDC client ID |
| `LIFE_BASE_DOMAIN` | `life.iyou.me` | Base domain for subdomain routing |
| `STATICFILES_STORAGE` | `StaticFilesStorage` | Set to `whitenoise.storage.CompressedManifestStaticFilesStorage` in production |
| `ADMIN_DID` | (empty) | Ecosystem master admin DID for lock toggle override |

## Architecture

### Authentication
- Passwordless OIDC PKCE via `mozilla-django-oidc`
- The OIDC `sub` claim maps 1:1 to `User.username` as a DID string (`did:key:z6Mk...`)
- `AUTH_PASSWORD_VALIDATORS = []` — passwords strictly disabled
- Sole auth backend: `apps.core.auth.PKCEOIDCAuthenticationBackend`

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

**MemorialProfile** — Structured biographical legacy with:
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
1. **Layer 0** — `_ecosystem_bar.html`: Fixed top onyx bar with iyou mesh app links
2. **Layer 1** — `_standard_header.html`: Branding, DID auth indicator, theme switch
3. **Layer 2** — `_nav.html`: Search, "Dedicate a Memorial", geographic scope pill
4. **Layer 3** — Main canvas: Deep slate/onyx dark mode with `sky-500` accents

### Views
- `home` — Discovery portal with scope-filtered memorials
- `memorial_detail` — Left: canonical biopic / Right: tribute stream
- `memorial_create` — Authenticated memorial dedication
- `memorial_edit` — Custodian bio editing (blocked when locked)
- `memorial_tribute` — Post tributes (JSON or form, works when locked)
- `candle_light` — One-click candle (works when locked)
- `memorial_claim` — Next-of-kin kinship attestation
- `memorial_merge` — Atomic merge with tombstoning (custodian only)
- `memorial_lock_toggle` — Commemoration lock (custodian + admin)

### Commemoration Lock
When `MemorialProfile.is_locked = True`:
- Bio editing is blocked with a warning banner
- Tribute creation (form and JSON) remains open
- Candle lighting remains open
- Lock/unlock toggle available to custodian and `ADMIN_DID`
- System tribute audit record created on each toggle

## Project Structure

```
iyou_life/
├── Dockerfile              # Multi-stage (builder + runtime)
├── docker-entrypoint.sh    # Migrate + gunicorn
├── .dockerignore
├── .env.example
├── manage.py
├── pyproject.toml
├── config/
│   ├── settings.py      # Environment-configured Django settings
│   ├── urls.py           # Root URL config
│   └── wsgi.py
├── apps/
│   └── core/
│       ├── auth.py       # Passwordless OIDC PKCE backend
│       ├── middleware.py  # Geographic subdomain routing
│       ├── models.py     # MemorialProfile, Tribute, MemorialMergeRecord
│       ├── views.py      # All view functions
│       ├── urls.py       # App URL patterns
│       ├── forms.py      # ModelForms, kinship claim, merge forms
│       ├── admin.py      # Admin registrations with inlines
│       └── tests/        # 91 unit tests
├── templates/
│   ├── base.html
│   ├── core/             # Page templates
│   └── includes/         # Three-tier partials
└── static/
    ├── css/life.css
    └── js/
        ├── theme.js
        └── blossom_signer.js
```

## Docker Deployment

```bash
# Build
docker build -t iyou-life .

# Run
docker run -p 8000:8000 --env-file .env iyou-life
```

The multi-stage Dockerfile:
- **Builder stage**: `python:3.12-slim`, installs `uv`, syncs deps, runs `collectstatic`
- **Runtime stage**: `python:3.12-slim`, non-root `appuser` (UID 10001), gunicorn on port 8000
- Entrypoint runs `migrate --noinput` then starts gunicorn (4 workers, 60s timeout)

## Testing

```bash
uv run python manage.py test apps.core                              # All 91 tests
uv run python manage.py test apps.core.tests.test_auth              # OIDC auth
uv run python manage.py test apps.core.tests.test_middleware         # Subdomain routing
uv run python manage.py test apps.core.tests.test_memorials         # Models + views
uv run python manage.py test apps.core.tests.test_tributes          # Candle, filter, pin/hide
uv run python manage.py test apps.core.tests.test_claims_and_merges # Kinship + merge
uv run python manage.py test apps.core.tests.test_lock_and_container # Lock + containerization
```
