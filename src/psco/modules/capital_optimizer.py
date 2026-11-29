"""Module 4 — capital allocation and development-project timing.

Timing is chosen per option by discounted cash flow. The mix is then a
budget-feasible grid search on the risk-adjusted value of those timings.
Unspent budget stays as a maintenance reserve.
"""

from __future__ import annotations

from psco.modules.spread_forecast import forecast_book

DISCOUNT = 0.025
HORIZON = 12
GRID_STEP = 0.25


def _npv(capex: float, benefit_q: float, delay: int, build: int, discount: float = DISCOUNT, horizon: int = HORIZON) -> float:
    value = -capex / (1 + discount) ** delay
    start_benefit = delay + build
    for quarter in range(start_benefit, horizon):
        value += benefit_q / (1 + discount) ** (quarter + 1)
    return value


def _benefit(option: dict, company: dict, mean_spread: float, mean_ocf: float) -> float:
    if option["kind"] == "stake":
        return option["ownership_delta"] * mean_ocf
    uplift = (
        option.get("volume_uplift_ton_q", 0) * mean_spread
        + option.get("spread_uplift_usd", 0) * company["volume_ton_q"]
        + option.get("freight_save_usd_per_ton", 0) * company["volume_ton_q"]
    )
    return uplift * company["ownership"]


def _score(fractions: list[float], prepared: list[dict], risk_aversion: float) -> float:
    value = 0.0
    penalty = 0.0
    for fraction, option in zip(fractions, prepared):
        value += fraction * option["npv"]
        penalty += (fraction * option["capex_usd"] * option["risk"]) ** 2
    return value - risk_aversion * penalty / 1_000_000


def _best_timing(option: dict, benefit_q: float) -> dict:
    timings = []
    for delay in option.get("delay_choices", [0]):
        timings.append(
            {
                "delay_quarters": delay,
                "npv": _npv(option["capex_usd"], benefit_q, delay, option["build_quarters"]),
            }
        )
    chosen = max(timings, key=lambda item: item["npv"])
    return {
        "delay_quarters": chosen["delay_quarters"],
        "npv": chosen["npv"],
        "timings": timings,
    }


def optimize_allocation(book: dict, budget_usd: float = 25_000_000, risk_aversion: float = 0.15, horizon: int = 4) -> dict:
    if budget_usd < 0:
        raise ValueError("budget must be non-negative")
    forecast = forecast_book(book, horizon=horizon)
    by_company = {item["id"]: item for item in forecast["companies"]}
    companies = {item["id"]: item for item in book["companies"]}
    prepared = []
    for option in book["options"]:
        company = companies[option["company_id"]]
        outlook = by_company[option["company_id"]]
        mean_ocf = outlook["ocf_total"] / horizon
        benefit_q = _benefit(option, company, outlook["spread_mean"], mean_ocf)
        timing = _best_timing(option, benefit_q)
        prepared.append(
            {
                **option,
                "benefit_q": benefit_q,
                "npv": timing["npv"],
                "delay_quarters": timing["delay_quarters"],
                "timings": timing["timings"],
            }
        )

    steps = int(round(1 / GRID_STEP))
    best_fractions = [0.0] * len(prepared)
    best_score = _score(best_fractions, prepared, risk_aversion)
    current = [0.0] * len(prepared)

    def walk(index: int) -> None:
        nonlocal best_score, best_fractions
        if index == len(prepared):
            spent = sum(fraction * option["capex_usd"] for fraction, option in zip(current, prepared))
            if spent <= budget_usd + 1e-6:
                score = _score(current, prepared, risk_aversion)
                if score > best_score + 1e-6:
                    best_score = score
                    best_fractions = current[:]
            return
        for step in range(steps + 1):
            current[index] = step / steps
            walk(index + 1)

    walk(0)
    spent = sum(fraction * option["capex_usd"] for fraction, option in zip(best_fractions, prepared))
    allocations = []
    for fraction, option in zip(best_fractions, prepared):
        allocations.append(
            {
                "id": option["id"],
                "name": option["name"],
                "kind": option["kind"],
                "company_id": option["company_id"],
                "capex_usd": option["capex_usd"],
                "fraction": round(fraction, 4),
                "spend": round(fraction * option["capex_usd"], 2),
                "delay_quarters": option["delay_quarters"],
                "npv_full": round(option["npv"], 2),
                "npv_selected": round(fraction * option["npv"], 2),
                "expected_quarterly_benefit": round(option["benefit_q"], 2),
                "risk": option["risk"],
                "timings": [
                    {"delay_quarters": item["delay_quarters"], "npv": round(item["npv"], 2)}
                    for item in option["timings"]
                ],
            }
        )
    alternatives = _alternatives(prepared, budget_usd, risk_aversion)
    return {
        "id": "allocation",
        "title": "بهینه‌سازی تخصیص سرمایه و زمان‌بندی پروژه‌های توسعه‌ای",
        "budget_usd": budget_usd,
        "spent": round(spent, 2),
        "reserve": round(budget_usd - spent, 2),
        "objective": round(best_score, 2),
        "risk_aversion": risk_aversion,
        "allocations": allocations,
        "alternatives": alternatives,
        "note": "مانده بودجه به‌عنوان ذخیره نگهداشت شرکت‌های موجود و نقد تخصیص‌نیافته گزارش می‌شود.",
    }


def _alternatives(prepared: list[dict], budget_usd: float, risk_aversion: float) -> list[dict]:
    ranked = []
    for index, option in enumerate(prepared):
        fractions = [0.0] * len(prepared)
        fractions[index] = min(1.0, budget_usd / option["capex_usd"]) if option["capex_usd"] else 0.0
        ranked.append(
            {
                "id": option["id"],
                "name": option["name"],
                "kind": option["kind"],
                "fraction_if_alone": round(fractions[index], 4),
                "spend": round(fractions[index] * option["capex_usd"], 2),
                "delay_quarters": option["delay_quarters"],
                "npv_full": round(option["npv"], 2),
                "risk": option["risk"],
                "score": round(_score(fractions, prepared, risk_aversion), 2),
            }
        )
    ranked.sort(key=lambda item: item["score"], reverse=True)
    for rank, item in enumerate(ranked, start=1):
        item["rank"] = rank
    return ranked
