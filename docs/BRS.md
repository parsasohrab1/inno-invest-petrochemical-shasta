# Business Requirements Specification (BRS)

**Product:** InnoInvest Petrochemical — Shasta (IIPS)
**Version:** 1.0 · **Date:** 2026-11-28 · **Status:** Approved for TRL 4 build
**Related documents:** [SRS.md](SRS.md) · [VALIDATION.md](VALIDATION.md) · [README.md](../README.md)

---

## 1. Executive summary

Petrochemical megaprojects are among the most capital-intensive industrial investments, frequently requiring several hundred million to over one billion US dollars per asset. Today, opportunity screening inside large industrial holdings is fragmented across spreadsheets, personal models and email threads, so comparable opportunities are evaluated with inconsistent assumptions and technology risk is rarely made explicit.

InnoInvest Petrochemical — Shasta (IIPS) is a decision-support platform that centralizes petrochemical investment opportunities in a single catalog, standardizes first-pass financial feasibility (NPV, IRR, discounted payback, ROI) behind one auditable engine, makes technology readiness (TRL) a first-class attribute of every opportunity, and gives each investor a personal watchlist.

This document states the business requirements for the TRL 4 release. The software requirements that implement them are in the SRS; laboratory evidence that the requirements are met is in the validation report.

## 2. Business context and problem statement

2.1 **Capital concentration.** A single world-scale methanol or olefins plant typically represents USD 400M–1.2B of CAPEX. Errors in early screening are therefore extremely expensive: a project that should have been rejected enters costly engineering, or a viable project is discarded without a defensible rationale.

2.2 **Inconsistent screening.** Different desks apply different discount rates, price decks and ramp-up schedules. Results are not comparable, and no single source of truth exists for what was assumed when a go/no-go signal was produced.

2.3 **Invisible technology risk.** Technology readiness (TRL 1–9) is decisive for new routes such as green methanol, yet opportunity lists usually omit it, exposing the portfolio to deployment risk disguised as commercial risk.

2.4 **Holding context.** Within an industrial holding such as Shasta, subsidiary projects compete for capital across regions (South Pars / Assaluyeh, Mahshahr, Tabriz, Shiraz, Tehran) and product chains (methanol, olefins, aromatics, fertilizers, polymers). A unified desk view is a precondition for rational capital allocation.

## 3. Business objectives and success metrics

| ID | Business objective | Success metric (measurable) |
|---|---|---|
| BO-1 | Standardize first-pass screening of petrochemical opportunities | 100% of cataloged opportunities carry an engine-produced feasibility result computed by the shared engine |
| BO-2 | Reduce opportunity screening cycle time | A documented opportunity reaches a reproducible go/no-go screen within 1 business day of data entry |
| BO-3 | Make technology risk explicit | 100% of opportunities carry a TRL value; UI exposes TRL on every card and detail page |
| BO-4 | Guarantee auditability of decisions | Every feasibility result is reproducible bit-for-bit from stored project data plus recorded assumptions |
| BO-5 | Protect opportunity data | All catalog and watchlist access requires authentication; no anonymous read of business data |

## 4. Stakeholders and personas

| Stakeholder | Persona | Primary need |
|---|---|---|
| Investment analyst | Screens 5–20 opportunities per quarter | One tool that produces comparable NPV/IRR/payback with explicit assumptions |
| Portfolio manager | Allocates capital across subsidiaries | Catalog-wide view filtered by region/product/TRL; personal watchlist |
| Executive sponsor (holding board) | Approves megaproject budgets | Defensible, reproducible screening evidence |
| Technology scout | Tracks emerging routes | TRL visible per opportunity; early routes (TRL ≤ 6) flagged |
| Platform administrator | Operates the service | User management, health monitoring, safe credential handling |

## 5. Scope

### 5.1 In scope for TRL 4

- Opportunity catalog with 8 seeded petrochemical projects across 4 regions and 8 product chains (illustrative data).
- Feasibility engine: NPV, IRR (bisection), discounted payback, ROI, ramp-up modelling — validated against known-value test cases.
- Deterministic market context: monthly price series for 8 products, reproducible from a seed (lab-safe stand-in for live feeds).
- Personal watchlist per authenticated user.
- Authentication and roles (investor / analyst / admin) with JWT and scrypt hashing.
- Web dashboard: login, market strip, filterable project grid, feasibility calculator, watchlist page.
- A TRL 4 validation suite and generated validation report.

### 5.2 Out of scope for TRL 4 (explicitly deferred)

- Live market data integration (IME/MOSC feeds) — TRL 7.
- Persian/RTL localization — TRL 5.
- PostgreSQL persistence, CI pipeline, refresh tokens — TRL 5.
- Scenario comparison, sensitivity analysis, PDF board packs — TRL 6.
- Multi-tenant SaaS, SSO, billing — TRL 8–9.
- Any real-money transaction capability (never in scope for this product class).

## 6. Business requirements (MoSCoW)

| ID | Priority | Requirement | Satisfied by |
|---|---|---|---|
| BR-01 | Must | Provide a single centralized catalog of petrochemical opportunities with capacity, CAPEX, feedstock, region, product and TRL | FR-PROJ-01..03 |
| BR-02 | Must | Restrict all business data behind authentication with role-based access (investor/analyst/admin) | FR-AUTH-01..04 |
| BR-03 | Must | Produce standardized feasibility results (NPV, IRR, discounted payback, ROI) from one shared, versioned engine | FR-FEA-01..04 |
| BR-04 | Must | Display technology readiness (TRL 1–9) on every opportunity representation | FR-PROJ-02, UI |
| BR-05 | Should | Provide market price context per product chain | FR-MKT-01..02 |
| BR-06 | Should | Provide a personal watchlist per user | FR-WATCH-01..03 |
| BR-07 | Should | Reproducibility: identical inputs must always yield identical outputs (deterministic engine and market series) | FR-FEA-01, FR-MKT-02 |
| BR-08 | Could | Scenario comparison across assumption sets | Deferred (TRL 6) |
| BR-09 | Could | Persian localization with RTL layout | Deferred (TRL 5) |
| BR-10 | Must | Ship laboratory validation evidence for the TRL 4 gate | FR-VAL-01..02 |

## 7. Business rules

| Rule | Statement |
|---|---|
| RULE-1 | Default discount rate for screening is 18% p.a. (holding hurdle-rate placeholder); the analyst may override within 1%–60%. |
| RULE-2 | Feasibility may only run within validated assumption bounds (see SRS §3 FR-FEA-02); out-of-bounds input is rejected, never silently clamped. |
| RULE-3 | Seeded demo credentials exist only for the lab environment and must be removed before any external exposure. |
| RULE-4 | Catalog and watchlist data are confidential; anonymous read access is prohibited. Only `/health` is public. |
| RULE-5 | Seed data is illustrative and carries a not-investment-advice disclaimer in the README. |

## 8. Value and revenue model (post-PoC)

The TRL 4 release is an internal capability. From TRL 7 onward the platform can be licensed as an investment-desk SaaS to industrial holdings and petrochemical investors (per-seat + data-feed tiering), and extended with paid integration of live price feeds. Value proposition: faster, comparable, auditable screening that prevents misallocation of nine-figure CAPEX decisions.

## 9. Risks and assumptions

| # | Risk / assumption | Mitigation / note |
|---|---|---|
| R-1 | Seed figures diverge from real market fundamentals | Explicitly labeled illustrative; TRL 7 replaces with feed adapters |
| R-2 | Feedstock pricing volatility invalidates single price decks | Assumption override per run; scenario engine deferred to TRL 6 |
| R-3 | JSON file store unsuitable beyond lab scale | Accepted for TRL 4; PostgreSQL is the first TRL 5 task |
| A-1 | Deterministic seeded price series are acceptable lab evidence at TRL 4 | Yes — reproducibility is a BR-07 requirement |
| A-2 | Users access the lab instance over a trusted network | Documented; production hardening deferred |

## 10. Roadmap and TRL plan

| TRL | Meaning for IIPS | Exit evidence |
|---|---|---|
| 4 (this release) | Core algorithms and integration validated in lab | Full test suite green + live API smoke + UI build — `docs/VALIDATION.md` |
| 5 | Validated with representative data volume (PostgreSQL, CI, i18n) | Load test + CI green on main |
| 6 | Demonstrated to stakeholders in relevant workflow | Board-demo sign-off, scenario engine accepted |
| 7 | Operational pilot with one investment desk | Pilot KPIs (BO-1..BO-4) measured in production-like env |
| 8–9 | Production system, SaaS rollout | Uptime SLOs, security audit, paying tenants |
