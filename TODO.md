# iyou_life Master Task & Milestone Tracker

**Last synced:** 2026-08-17
**Ecosystem Role:** Decentralized Memorialization & Sovereign Legacy Preservation (`life.iyou.me`)
**Palette:** `sky-500` (#0ea5e9) | **Auth:** PKCE OIDC (`did:key:...`)
**Test Suite:** 91/91 green | 0 Ruff violations

---

## Phase 1: Greenfield Scaffolding & System Bootstrap

> **Status: COMPLETED** — commit `4350923`

- [x] Python 3.12+ / Django 5.2 configuration via `uv`
- [x] Passwordless PKCE OIDC auth backend (`apps/core/auth.py`) mapping `sub` -> DID
- [x] Session & CSRF cookie isolation (`life_sessionid`, `life_csrftoken`)
- [x] Subdomain geographic routing middleware (`apps/core/middleware.py`)
- [x] Relational schema: `MemorialProfile`, `Tribute`, `MemorialMergeRecord`
- [x] 3-tier cyber-grit UI templates (`_ecosystem_bar.html`, `_standard_header.html`, `_nav.html`)
- [x] 37/37 unit tests green + 0 Ruff violations

---

## Phase 2: Blossom Media Ingestion & Nostr Tribute Pipeline

> **Status: COMPLETED** — commit `d0cb4e9`

- [x] **Blossom (BUD-01) Media Pipeline**
  - [x] Client-side SHA-256 media hashing in browser (`crypto.subtle.digest`)
  - [x] Drag-and-drop avatar/portrait upload on memorial creation/edit
  - [x] Media dropzone for archival tribute photos (`media_hash` indexing)
  - [x] CDN integration helper for `https://cdn.iyou.me/blob/<hash>` resolution
- [x] **Nostr Event Signing & Loopback Bridge**
  - [x] Client-side loopback connector (`ws://127.0.0.1:9001` / `wss://home.iyou.me:9001`)
  - [x] Nostr Kind 1111 / Kind 1 tribute payload builder with tagging
  - [x] Graceful 300ms bridge timeout probe with manual fallback modal
- [x] **Interactive Memorial Features**
  - [x] One-click virtual candle lighting with instant UI count increment
  - [x] Category filtration on Tribute Stream (All, Memories, Condolences, Candles, Photos)
  - [x] Custodian soft-hide toggle and pinning controls in view layer
  - [x] 59/59 unit tests green (37 Phase 1 + 22 Phase 2) + 0 Ruff violations

---

## Phase 3: `iyou_name` Kinship Attestation & Sovereign Claim Bridge

> **Status: COMPLETED** — commit `ae0a459`

- [x] **Genealogical Kinship Verification Engine**
  - [x] Kinship attestation schema definition (Spouse, Child, Parent, Sibling, Grandchild, Executor)
  - [x] DID graph matching via `iyou_name_tree_ref` optional field on claim form
  - [x] Next-of-kin verification handshake view (`memorial_claim`) with consent attestation
- [x] **Custodianship Lifecycle & State Machine**
  - [x] Automatic upgrade transition (`unclaimed` -> `claimed_family`) with `transaction.atomic()`
  - [x] Single-custodian enforcement (existing custodian can re-assert, others blocked)
  - [x] Originator badge preservation (`creator_did` immutable, subtle `Originator: did:key:...` badge)
- [x] **Merge Deduplication Protocol**
  - [x] Atomic merge with `transaction.atomic()` — zero tribute/photo loss
  - [x] Source tombstoning (`is_locked=True`, bio prepended with tombstone notice linking to target)
  - [x] `MemorialMergeRecord` audit trail with `merged_by_did`, `reason`, `source_memorial_id`
  - [x] Self-merge rejection, nonexistent source handling, custodian authorization gate
  - [x] 76/76 unit tests green (37 + 22 + 17) + 0 Ruff violations

---

## Phase 4: Ecosystem Hub Integration & Cluster Seeding

> **Status: PENDING (External repos — not in scope for iyou_life)**

- [ ] **`omni_social` Central Hub Registration**
  - [ ] Register `life` (`sky` accent, `https://life.iyou.me`) in `generate_templates.py`
  - [ ] Update ecosystem navigation bar and coordination indices
- [ ] **`iyou_idp` Public Client Seeding**
  - [ ] Provision `iyou-life-satellite-client` in `seed_clients.py` with PKCE requirements
- [ ] **`k3s_vm` Production Deployment Pipeline**
  - [ ] Scaffold Helm chart `apps/iyou-life/` with Traefik wildcard ingress (`*.life.iyou.me`)
  - [ ] Author cross-VM deployment script `scripts/deploy-life-remote.sh`
  - [ ] Configure ExternalSecrets and HashiCorp Vault mappings

---

## Phase 5: Anti-Vandalism & Commemoration Lock Hardening

> **Status: COMPLETED** — commit `ed5df99`

- [x] Commemoration Lock toggle (`/memorial/<slug>/lock/`) — custodian + admin gated, system tribute audit
- [x] Edit guard: locked memorials reject bio edits with warning, tributes and candles remain open
- [x] Lock banner: amber/slate warning at top of detail page when `is_locked=True`
- [x] Custodian lock/unlock button with CSRF protection
- [x] `ADMIN_DID` setting for ecosystem master override
- [x] Multi-stage Dockerfile (builder + runtime), docker-entrypoint.sh, .dockerignore, .env.example
- [x] gunicorn 22.0+ production WSGI server
- [x] 91/91 unit tests green (37 + 22 + 17 + 15) + 0 Ruff violations

---

## Phase 6: Documentation Finalization

> **Status: COMPLETED** — commit (this)

- [x] `AGENT.md` — ecosystem agent standards, invariants, routes, test matrix
- [x] `docs/LIFE_DEVELOPER_GUIDE.md` — full reference with env vars, routes, test breakdown, Docker spec
- [x] `TODO.md` — all in-repo phases sealed with commit hashes
