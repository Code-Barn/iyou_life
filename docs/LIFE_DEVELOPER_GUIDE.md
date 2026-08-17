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
| `DATABASE_URL` | `sqlite:///db.sqlite3` | Database connection string |
| `OIDC_BASE_URL` | `https://iyou.me` | iyou_idp base URL |
| `OIDC_RP_CLIENT_ID` | `iyou-life-satellite-client` | OIDC client ID |
| `LIFE_BASE_DOMAIN` | `life.iyou.me` | Base domain for subdomain routing |
| `STATICFILES_STORAGE` | `StaticFilesStorage` | Set to `whitenoise.storage.CompressedManifestStaticFilesStorage` in production |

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
- Anti-vandalism lock

**Tribute** — Fluid personal memories:
- Types: memory, condolence, candle, photo
- Relationship tags (Family, Friend, Neighbor, Colleague)
- Nostr event ID and Blossom media hash anchoring
- Custodian pinning and moderation (hide)

**MemorialMergeRecord** — Merge deduplication audit trail

### Presentation Layer (Three-Tier)
1. **Layer 0** — `_ecosystem_bar.html`: Fixed top onyx bar with 11+ iyou mesh app links
2. **Layer 1** — `_standard_header.html`: Branding, DID auth indicator, theme switch
3. **Layer 2** — `_nav.html`: Search, "Dedicate a Memorial", geographic scope pill
4. **Layer 3** — Main canvas: Deep slate/onyx dark mode with `sky-500` accents

### Views
- `home` — Discovery portal with scope-filtered memorials
- `memorial_detail` — Left: canonical biopic / Right: tribute stream
- `memorial_create` — Authenticated memorial dedication
- `memorial_tribute` — Post tributes to a memorial
- `memorial_claim` — Next-of-kin custodianship claiming
- `memorial_merge` — Merge duplicate memorials (custodian only)

## Project Structure

```
iyou_life/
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
│       ├── forms.py      # ModelForms and claim/merge forms
│       ├── admin.py      # Admin registrations with inlines
│       └── tests/        # 37 unit tests
├── templates/
│   ├── base.html
│   ├── core/             # Page templates
│   └── includes/         # Three-tier partials
└── static/
    ├── css/life.css
    └── js/theme.js
```

## Production Deployment

1. Set `STATICFILES_STORAGE=whitenoise.storage.CompressedManifestStaticFilesStorage`
2. Run `uv run python manage.py collectstatic`
3. Configure `DATABASE_URL` for PostgreSQL
4. Set `DJANGO_SECRET_KEY` and `DJANGO_DEBUG=false`
5. Configure `LIFE_BASE_DOMAIN` for your deployment
6. Ensure OIDC endpoints point to your `iyou_idp` instance

## Testing

```bash
uv run python manage.py test apps.core          # All tests
uv run python manage.py test apps.core.tests.test_auth      # Auth tests
uv run python manage.py test apps.core.tests.test_middleware # Middleware tests
uv run python manage.py test apps.core.tests.test_memorials # Model/view tests
```

37 tests covering OIDC mapping, subdomain routing, memorial CRUD, tributes, merging, and custodianship.
