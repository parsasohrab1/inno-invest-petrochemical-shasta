# Software Requirements Specification (SRS)

**Product:** InnoInvest Petrochemical — Shasta (IIPS)
**Version:** 1.0 · **Date:** 2026-11-28 · **Status:** Implemented at TRL 4
**Related documents:** [BRS.md](BRS.md) · [VALIDATION.md](VALIDATION.md)

---

## 1. Introduction

### 1.1 Purpose
This document specifies, to implementation level, the software requirements of the IIPS TRL 4 release: the backend API, the feasibility engine, the market service, the authentication scheme, the persistence layer and the web dashboard. Each requirement carries a stable identifier (e.g. `FR-FEA-02`) used for traceability in `docs/VALIDATION.md`.

### 1.2 Scope
IIPS is a two-tier web application: a Node.js/Express API and a React SPA. The TRL 4 release covers opportunity catalog management, feasibility computation, deterministic market context, watchlists, JWT-based authentication and a validation suite. Deferred capabilities (live feeds, PostgreSQL, i18n, scenarios) are listed in BRS §5.2.

### 1.3 Definitions and acronyms

| Term | Meaning |
|---|---|
| TRL | Technology Readiness Level, scale 1–9 (1 = basic principles, 9 = proven in operation) |
| NPV | Net Present Value of a cash-flow vector at a discount rate |
| IRR | Internal rate of return: the rate where NPV = 0 |
| ktpa | Thousand tonnes per annum (product capacity unit) |
| MUSD | Million US dollars |
| CAPEX / OPEX | Capital / operating expenditure |
| EBITDA | Earnings before interest, taxes, depreciation and amortization |
| Payback (discounted) | First point in time where cumulative discounted cash flow becomes non-negative |
| Ramp-up | Scheduled utilization: year 1 = 60%, year 2 = 85%, steady state = 95% |

### 1.4 References
BRS v1.0; Node.js 18+ runtime docs; RFC 7519 (JWT); RFC 6334 (scrypt, RFC 7914).

## 2. Overall description

### 2.1 Product perspective
Standalone lab system. Backend exposes `/api/v1/*` JSON API; SPA consumes it. Persistence is a single JSON file with atomic writes (`data/db.json`), seeded on first start.

### 2.2 User classes
- **investor** — reads catalog/market, runs feasibility, manages own watchlist (default role).
- **analyst** — same as investor (advanced tooling arrives at TRL 6).
- **admin** — reserved for administration endpoints (TRL 5); today role exists and is returned by auth endpoints.
- **public** — only `GET /api/v1/health`.

### 2.3 Operating environment
Node.js >= 18 (built-in `node:test`, `fetch`, `crypto.scrypt`); any modern browser for the SPA. No native addons, no external services.

### 2.4 Constraints
- PoC store: JSON file (single-process writer, atomic rename).
- Seeded, deterministic price series instead of live feeds.
- All timestamps ISO-8601 UTC; all monetary figures USD.

### 2.5 Assumptions
Lab usage over trusted network; single backend instance; demo credentials permitted (BRS RULE-3).

## 3. Functional requirements

Format: statement + acceptance criteria (AC).

### FR-AUTH — Authentication and roles

**FR-AUTH-01 Register.** `POST /api/v1/auth/register` with `{email, password, displayName?}` creates an `investor` account.
- AC1: valid request → `201` with `{token, user}`; `user` never contains `passwordHash`.
- AC2: malformed email → `400 INVALID_EMAIL`; password shorter than 8 chars → `400 WEAK_PASSWORD`.
- AC3: duplicate email (case-insensitive) → `409 EMAIL_TAKEN`.

**FR-AUTH-02 Login.** `POST /api/v1/auth/login` with `{email, password}`.
- AC1: correct credentials → `200 {token, user}` where token is a signed HS256 JWT with `sub`, `email`, `role`, `iat`, `exp` (7 days).
- AC2: wrong password or unknown email → `401 INVALID_CREDENTIALS` (identical response, no user enumeration).

**FR-AUTH-03 Current user.** `GET /api/v1/auth/me` with `Authorization: Bearer <jwt>` returns the authenticated user object.
- AC1: valid token → `200` with `email` matching the token subject.
- AC2: missing/invalid/expired token → `401`.

**FR-AUTH-04 Token guard.** Every business route (projects, feasibility, market, watchlist) requires a valid bearer token.
- AC1: request without token → `401 NO_TOKEN`; with tampered/expired token → `401 INVALID_TOKEN`.
- AC2: passwords are stored as `scrypt` hashes (`salt:hash`, timing-safe comparison); plaintext is never persisted or logged.

### FR-PROJ — Opportunity catalog

**FR-PROJ-01 List with filters.** `GET /api/v1/projects` supports `q` (substring on name/description), `region`, `product`, `minTrl` (integer 1–9).
- AC1: authenticated call → `200` array of all 8 seeded projects when unfiltered.
- AC2: `region=Assaluyeh` returns exactly 2 projects; `product=methanol` returns exactly 1; `minTrl=9` returns only projects with TRL 9; `q` matches case-insensitively.

**FR-PROJ-02 Detail.** `GET /api/v1/projects/:id`.
- AC1: known id → `200` with full record (id, code, name, product, region, feedstock, capacityKtpa, capexMusd, opexPctRevenue, basePriceUsdT, lifetimeYears, trl, status, emissionsKgCo2PerTon, description).
- AC2: unknown id → `404 PROJECT_NOT_FOUND`.

**FR-PROJ-03 TRL mandatory.** Every catalog record carries an integer `trl` in 1–9.
- AC1: for every seeded project `Number.isInteger(trl) && 1 <= trl <= 9` holds.

### FR-FEA — Feasibility engine

**FR-FEA-01 Compute.** `POST /api/v1/feasibility` with `{projectId, assumptions?}` returns a deterministic result:
`{projectId, assumptions, annualRevenueMusd, annualEbitdaMusd, cashFlows, npvMusd, irrPct, discountedPaybackYears, roiPct}`.
- AC1: same inputs repeated → byte-identical outputs (BR-07 reproducibility).
- AC2: steady-state year (year ≥ 3) satisfies `annualRevenueMusd = capacityKtpa × 1000 × 0.95 × priceUsdT / 1e6` and `annualEbitdaMusd = revenue × (1 − opexPctRevenue/100)` within 1e-6 MUSD.
- AC3: unknown projectId → `404 PROJECT_NOT_FOUND`.

**FR-FEA-02 Assumption bounds.** `assumptions = {discountRatePct?, priceUsdT?, utilizationPct?}`.
- AC1: bounds — `discountRatePct ∈ [1, 60]`, `priceUsdT > 0`, `utilizationPct ∈ [30, 100]`; violation → `400 INVALID_ASSUMPTIONS` with a `details[]` array naming each violation. Rejection, never clamping (BRS RULE-2).

**FR-FEA-03 Defaults.** Omitted assumptions resolve to: `discountRatePct = 18`, `priceUsdT = project.basePriceUsdT`, utilization = engine ramp schedule (60% / 85% / 95%) — `utilizationPct` overrides the schedule when provided.
- AC1: `POST` with `{projectId}` only → result equals documented default run.

**FR-FEA-04 Engine correctness (known values).** Core math validated in unit tests:
- AC1: NPV of `[-1000, 300, 400, 500, 600]` at 10% = `388.7713` (±0.001).
- AC2: IRR of `[-100, 110]` = 10% (±1e-6 relative); for any vector with a sign change, `NPV(IRR(v), v) ≈ 0`.
- AC3: IRR of all-positive or all-negative vectors → `null` (no sign change).
- AC4: discounted payback of `[-1000, 250×5]` at 0% = exactly 4.0 years; at 10% → `null` (never recovered within horizon).
- AC5: ROI = `(Σ CF(t≥1) − CAPEX) / CAPEX × 100`.

### FR-MKT — Market context

**FR-MKT-01 Products.** `GET /api/v1/market/products` → list of 8 products `{code, name, unit, basePriceUsdT}`.
- AC1: length 8; codes cover all seeded product chains; unit is `USD/t`.

**FR-MKT-02 Deterministic series.** `GET /api/v1/market/prices?product=X&months=N&seed=S`.
- AC1: identical query repeated → identical JSON (deterministic seeded generator).
- AC2: `months` clamped to `[6, 60]` (default 24); each point is `{month: 'YYYY-MM', priceUsdT}` strictly positive.
- AC3: unknown product code → `404 PRODUCT_NOT_FOUND`.

### FR-WATCH — Watchlist

**FR-WATCH-01 Add.** `POST /api/v1/watchlist {projectId}` adds to the caller's list.
- AC1: `201 {projectIds}` containing the id; unknown project → `404 PROJECT_NOT_FOUND`; duplicate → `409 WATCHLIST_ITEM_EXISTS`.

**FR-WATCH-02 List.** `GET /api/v1/watchlist` → `{projectIds, projects}` (embedded project objects).
- AC1: scope is per-user; user B never sees user A's items.

**FR-WATCH-03 Remove.** `DELETE /api/v1/watchlist/:projectId`.
- AC1: `204` on success; removing an absent id → `404 WATCHLIST_ITEM_NOT_FOUND`.

### FR-SYS — System

**FR-SYS-01 Health.** `GET /api/v1/health` (public) → `{status:'ok', service, version, uptimeSec, projects}`.
- AC1: HTTP 200 with `status:'ok'` while the process serves traffic.

### FR-VAL — Validation (TRL 4 gate)

**FR-VAL-01 Test suite.** `npm test` in `backend/` runs unit + integration suites on `node:test`; all green.
**FR-VAL-02 Validation report.** `node scripts/validate-trl4.mjs` runs tests, builds the SPA, executes a live API smoke sequence and writes `docs/VALIDATION.md` with pass/fail counts and the traceability matrix.

## 4. API specification

Base URL: `/api/v1`. Success bodies are JSON objects; every error uses the envelope:

```json
{ "error": { "code": "MACHINE_CODE", "message": "human readable", "details": [] } }
```

| # | Method & path | Auth | Purpose | Success | Key errors |
|---|---|---|---|---|---|
| 1 | `GET /health` | – | liveness + seed count | 200 | – |
| 2 | `POST /auth/register` | – | create investor | 201 `{token,user}` | 400/409 |
| 3 | `POST /auth/login` | – | issue JWT | 200 `{token,user}` | 401 |
| 4 | `GET /auth/me` | Bearer | current user | 200 | 401 |
| 5 | `GET /projects?q&region&product&minTrl` | Bearer | filtered catalog | 200 `[]` | 401 |
| 6 | `GET /projects/:id` | Bearer | opportunity detail | 200 | 401/404 |
| 7 | `POST /feasibility` | Bearer | run engine | 200 result | 400/401/404 |
| 8 | `GET /market/products` | Bearer | product meta | 200 `[]` | 401 |
| 9 | `GET /market/prices?product&months&seed` | Bearer | price series | 200 | 401/404 |
| 10 | `GET /watchlist` | Bearer | my watchlist | 200 | 401 |
| 11 | `POST /watchlist` | Bearer | add project | 201 | 401/404/409 |
| 12 | `DELETE /watchlist/:projectId` | Bearer | remove project | 204 | 401/404 |

## 5. Data model (PoC JSON store)

```text
db.json
├── users[]                 { id, email, displayName, role, passwordHash, createdAt }
├── projects[]              { id, code, name, product, region, feedstock, capacityKtpa,
│                            capexMusd, opexPctRevenue, basePriceUsdT, lifetimeYears,
│                            trl, status, emissionsKgCo2PerTon, rampup{1,2,steady},
│                            description }
└── watchlists              { <userId>: [projectId, ...] }
```

Seed content: 8 projects — Assaluyeh methanol expansion (1,650 ktpa, 850 MUSD, TRL 9), Mahshahr ethylene cracker (1,000 ktpa, 1,200 MUSD, TRL 9), Tabriz PET chain (600 ktpa, 420 MUSD, TRL 9), Shiraz urea & ammonia (500 ktpa, 520 MUSD, TRL 9), Tehran polymer compounding (80 ktpa, 65 MUSD, TRL 8), Bandar Imam MTBE (300 ktpa, 310 MUSD, TRL 9), Mahshahr BTX aromatics (450 ktpa, 540 MUSD, TRL 8), Assaluyeh green-methanol pilot (20 ktpa, 95 MUSD, TRL 5). Figures are illustrative (BRS RULE-5).

## 6. Algorithms

6.1 **Cash flows.** `CF(0) = −capexMusd`. For year `t = 1..lifetimeYears`: utilization `u(t) = rampup[t]` or steady 0.95; `revenue(t) = capacityKtpa × 1000 × u(t) × priceUsdT / 1e6`; `CF(t) = revenue(t) × (1 − opexPctRevenue/100)` (EBITDA proxy — tax/financing excluded at TRL 4).

6.2 **NPV.** `NPV(r, CF) = Σ_{t=0..N} CF(t) / (1+r)^t`, with `r` decimal.

6.3 **IRR.** Bisection on `[−0.9, 3.0]`: if `NPV` does not change sign over the bracket → `null`; else 80 halvings to machine precision.

6.4 **Discounted payback.** Walk cumulative discounted CF; return fractional year `t − 1 + |prev| / (cross − prev)` at the first sign crossing; `null` if never recovered.

6.5 **ROI.** `ROI% = (Σ_{t≥1} CF(t) − capexMusd) / capexMusd × 100`.

6.6 **Market generator.** Mulberry32 PRNG seeded by `seed + f(product)`; monthly multiplier = trend `(1 + 0.4%/month·i)` × seasonal `(1 + 5%·sin(2πi/12))` × noise `(1 ± 4%)`; prices rounded to 0.1 USD/t; strictly positive by construction.

## 7. Non-functional requirements

| ID | Category | Requirement | TRL 4 evidence |
|---|---|---|---|
| NFR-1 | Performance | `GET /health` and catalog list respond < 100 ms p95 on the lab host | smoke transcript timing |
| NFR-2 | Security | scrypt(64B) + random 16B salt; timing-safe compares; HS256 JWT with 7-day exp; no plaintext credentials persisted | auth unit tests |
| NFR-3 | Reliability | store writes are atomic (`tmp + rename`); corrupt file fails fast at startup | code review note in VALIDATION.md |
| NFR-4 | Maintainability | zero native addons; ESM; unit + integration suites under `node:test`; engine decoupled from persistence | `npm test` green |
| NFR-5 | Auditability | engine is pure and deterministic; assumptions echoed in every result | FR-FEA-01 AC1 |
| NFR-6 | Portability | runs on Node >= 18 without external services | validation environment block |

## 8. TRL 4 exit criteria and traceability

TRL 4 (lab validation) is declared when, in one clean run of `scripts/validate-trl4.mjs`:

1. Backend unit suite passes (engine known values, auth primitives) — covers FR-FEA-04, FR-AUTH primitives.
2. Backend API integration suite passes (end-to-end flows over real HTTP) — covers FR-AUTH-01..04, FR-PROJ-01..03, FR-FEA-01..03, FR-MKT-01..02, FR-WATCH-01..03, FR-SYS-01.
3. Frontend production build succeeds — covers the UI requirements of BRS BR-04/05/06.
4. Live smoke sequence succeeds: health → login → catalog → feasibility → market → watchlist on a booted server — proves integration of all modules in a running system.
5. `docs/VALIDATION.md` is generated with counts, timings and the requirement→test matrix — covers FR-VAL-01..02, BR-10.

The full requirement→test mapping is embedded in the generated validation report.
