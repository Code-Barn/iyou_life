# iyou_life Master Task & Milestone Tracker

**Last synced:** 2026-08-17
**Ecosystem Role:** Decentralized Memorialization & Sovereign Legacy Preservation (`life.iyou.me`)
**Palette:** `sky-500` (#0ea5e9) | **Auth:** PKCE OIDC (`did:key:...`)

---

## Phase 1: Greenfield Scaffolding & System Bootstrap

> **Status: COMPLETED**

- [x] Python 3.12+ / Django 5.2 configuration via `uv`
- [x] Passwordless PKCE OIDC auth backend (`apps/core/auth.py`) mapping `sub` -> DID
- [x] Session & CSRF cookie isolation (`life_sessionid`, `life_csrftoken`)
- [x] Subdomain geographic routing middleware (`apps/core/middleware.py`)
- [x] Relational schema: `MemorialProfile`, `Tribute`, `MemorialMergeRecord`
- [x] 3-tier cyber-grit UI templates (`_ecosystem_bar.html`, `_standard_header.html`, `_nav.html`)
- [x] 37/37 unit tests green + 0 Ruff violations

---

## Phase 2: Option 1 — Blossom Media Ingestion & Nostr Tribute Pipeline

> **Status: COMPLETED**

- [x] **Blossom (BUD-01) Media Pipeline**
  - [x] Client-side SHA-256 media hashing in browser (`crypto.subtle.digest`)
  - [x] Drag-and-drop avatar/portrait upload on memorial creation/edit
  - [x] Media dropzone for archival tribute photos (`media_hash` indexing)
  - [x] CDN integration helper for `https://cdn.iyou.me/blob/<hash>` resolution
- [x] **Nostr Event Signing & Loopback Bridge**
  - [x] Client-side loopback connector (`ws://127.0.0.1:9001` / `wss://home.iyou.me:9001`)
  - [x] Nostr Kind 1111 / Kind 1 tribute payload builder with tagging (`["e", memorial_uuid]`, `["rel", tag]`, `["t", type]`)
  - [x] Graceful 300ms bridge timeout probe with manual fallback modal
- [x] **Interactive Memorial Features**
  - [x] One-click virtual candle lighting with instant UI count increment
  - [x] Category filtration on Tribute Stream (All, Memories, Condolences, Candles, Photos)
  - [x] Custodian soft-hide toggle and pinning controls in view layer
  - [x] 59/59 unit tests green (37 Phase 1 + 22 Phase 2) + 0 Ruff violations

---

## Phase 3: Option 2 — `iyou_name` Kinship Attestation & Sovereign Claim Bridge

- [ ] **Genealogical Kinship Verification Engine**
  - [ ] Kinship attestation schema definition (Parent, Child, Sibling, Spouse)
  - [ ] DID graph matching against verified `iyou_name` family tree records
  - [ ] Next-of-kin verification handshake view (`MemorialClaimView`)
- [ ] **Custodianship Lifecycle & State Machine**
  - [ ] Automatic upgrade transition (`unclaimed` -> `claimed_family`)
  - [ ] Multi-steward family council support (co-custodian assignment)
  - [ ] Sovereign alias assignment for originators ("Memorial Creator" badge preservation)
- [ ] **Merge Deduplication Protocol**
  - [ ] Merge proposal resolution view with cryptographic tombstone audit logging
  - [ ] Tribute timeline re-parenting (zero memory loss during profile merges)

---

## Phase 4: Option 3 — Ecosystem Hub Integration & Cluster Seeding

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

- [ ] Commemoration Mode toggle (Bio immutable freeze during traffic spikes)
- [ ] Web-of-Trust (WoT) rate-limiting for unclaimed/public figure profiles
- [ ] Blossom asset audit trail and Merkle revision history for bios
