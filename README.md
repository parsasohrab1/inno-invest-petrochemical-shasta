# InnoInvest Petrochemical — Shasta (IIPS)

**Investment intelligence and feasibility platform for petrochemical megaprojects.**
Delivered as a product scaffold at **Technology Readiness Level 4 (TRL 4)**: the core algorithms (feasibility engine), the full API surface and the user interface are implemented and validated end-to-end in a controlled laboratory environment.

> شستا | سکوی هوشمند ارزیابی و سرمایه‌گذاری پروژه‌های پتروشیمی — نمونهٔ اولیهٔ محصول در سطح آمادگی فناوری TRL 4 (اعتبارسنجی در محیط آزمایشگاهی)

---

## 1. Product modules

| Module | What it does | TRL 4 status |
|---|---|---|
| Project Catalog | Curated petrochemical investment opportunities: capacity, CAPEX, feedstock, TRL, region, emissions | Implemented + tested |
| Feasibility Engine | NPV, IRR, discounted payback, ROI with ramp-up modelling | Implemented + validated against known values |
| Market Data | Deterministic monthly price series for 8 petrochemical products (reproducible by seed) | Implemented + tested |
| Watchlist | Per-investor project tracking | Implemented + tested |
| Auth & Roles | JWT (HS256) + scrypt password hashing, role-based access (investor / analyst / admin) | Implemented + tested |
| Web Dashboard | React SPA: market strip, project grid, feasibility calculator, watchlist | Implemented, production build verified |

## 2. Architecture

```text
+--------------------------+        HTTP/JSON         +---------------------------+
|  frontend (React + Vite) |  ----------------------> |  backend (Node.js/Express)|
|  hash-routed SPA         |     /api/v1/*            |  /api/v1 routes           |
|  dashboard, calculator   | <----------------------  |  feasibility engine       |
+--------------------------+        JSON              |  JWT auth (HS256)         |
                                                     +-------------+-------------+
                                                                   |
                                                        +----------v----------+
                                                        | JSON file store     |
                                                        | (PoC; seed: 8 projs)|
                                                        +---------------------+
```

The PoC store is a single JSON file with atomic writes. Migrating to PostgreSQL is the first TRL 5 task (see roadmap).

## 3. Quickstart (requires Node.js >= 18)

```bash
# 1) Backend API
cd backend
npm install
npm start
# -> http://localhost:4600/api/v1/health

# 2) Frontend (second terminal)
cd frontend
npm install
npm run dev
# -> http://localhost:5173  (dev server proxies /api to :4600)
```

Seeded demo accounts (lab environment only):

| Email | Password | Role |
|---|---|---|
| demo@shasta.ir | Demo1234! | investor |
| analyst@shasta.ir | Analyst1234! | analyst |
| admin@shasta.ir | Admin1234! | admin |

## 4. TRL 4 validation

```bash
cd backend && npm test            # unit + API integration suites (node:test)
node scripts/validate-trl4.mjs    # full pipeline: tests, UI build, live API smoke
                                  # -> writes docs/VALIDATION.md
```

`docs/VALIDATION.md` is generated evidence: per-suite pass/fail counts, a requirement-to-test traceability matrix, and live API smoke transcripts.

## 5. Documentation

| Document | Content |
|---|---|
| [docs/BRS.md](docs/BRS.md) | Business Requirements Specification (objectives, stakeholders, BR-01..BR-10, business rules) |
| [docs/SRS.md](docs/SRS.md) | Software Requirements Specification (FR-x IDs, API spec, data model, algorithms, NFRs) |
| [docs/VALIDATION.md](docs/VALIDATION.md) | TRL 4 laboratory validation report (generated) |

## 6. Configuration

| Env var | Default | Purpose |
|---|---|---|
| `PORT` | `4600` | Backend listen port |
| `JWT_SECRET` | dev-only value | HMAC secret — **must be set in any real deployment** |
| `IIPS_DATA_DIR` | `backend/data` | Directory of the JSON store (`db.json`) |
| `CORS_ORIGIN` | `*` | Allowed browser origin |
| `VITE_API_BASE` | `/api/v1` | Base URL the frontend calls |

## 7. Roadmap beyond TRL 4

| Stage | Scope |
|---|---|
| TRL 5 | PostgreSQL + migrations, refresh-token rotation, GitHub Actions CI, FA/EN i18n with RTL |
| TRL 6 | Scenario comparison, sensitivity tornado, PDF export, audit log UI |
| TRL 7 | Hosted pilot with one investment desk, live price feeds (IME/MOSC adapters) |
| TRL 8–9 | Production hardening, SSO, multi-tenant SaaS packaging |

---

Notes: seed project data is illustrative (ballpark public figures) for proof-of-concept purposes only and is not investment advice. Never commit real credentials: the repository owner should rotate any personal access token that has been shared in plain text.
