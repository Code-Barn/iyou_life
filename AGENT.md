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
1. **Asking to Commit Is a HARD FAILURE:** NEVER — under any circumstance — end a task with "Would you like me to commit?", "Should I commit?", "Ready to commit?", or any equivalent question. Treat the commit question itself as a violation that will not be accepted.
2. **Commit Immediately — No Exceptions:** The moment your task is complete, stage it (`git add <files>`) and commit it (`git commit`) in the task's repository. Do not wait for approval, do not stop to ask, and do not leave the working tree dirty "for inspection". There is no "want me to commit?" step.
3. **Conventional Commit Message:** Use conventional semantics (`feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `chore:`) describing the exact change. Where the repo's own local convention differs, match it.
4. **Final Status Output:** Every final build/code report MUST end with the outputs of:
   - `git log -n 1 --oneline`
   - `git status --short`
5. **No Question-Containing Final Lines:** Any report whose final line is a question ("Want me to...", "Should I...", "Do you want...") is a failed handoff. Never end on an open-ended commit prompt.

## CANONICAL COPY & TEMPLATE SSOT (FEDERATION POINTER)
1. **Read the canonical roster:** `docs/ecosystem_shared/ECOSYSTEM_CANONICAL_ROSTER.md` (generated from `omni_social/scripts/generate_templates.py`) is the sole source of truth for app names, URLs, colors, statuses, uppercase `descriptor` taglines, and `mission` subtitles. Never guess or paraphrase canonical app copy.
2. **Never drift canonical copy locally:** Do not alter any `descriptor` or `mission` string without an explicit word-for-word instruction from the user.
3. **Never hand-edit generated templates:** `_ecosystem_bar.html`, `_standard_header.html`, `_footer.html`, `_persona_enclave.html`, and `_tailwind_safe_init.html` are generated artifacts. Apply approved changes centrally in `omni_social`: edit `ECOSYSTEM_CATALOG`, run `.venv/bin/python scripts/regenerate_all.py`, then `.venv/bin/python scripts/sync_ecosystem_specs.py`.
