"""Module 3 — scenario analysis and portfolio risk.

Shocks are applied to the forecast drivers from module 2. Currency risk enters
through the feedstock, energy and freight pass-through rates on the book.
"""

from __future__ import annotations

import math

from psco.modules.market_monitor import operating_cash, period_spread
from psco.modules.spread_forecast import forecast_book

SCENARIOS = [
    {
        "id": "base",
        "name": "پایه",
        "family": "مرجع",
        "multipliers": {},
        "volume_factor": 1.0,
        "halt": None,
    },
    {
        "id": "price_down",
        "name": "افت قیمت محصول",
        "family": "قیمت",
        "multipliers": {"product": 0.85},
        "volume_factor": 1.0,
        "halt": None,
    },
    {
        "id": "feed_shock",
        "name": "شوک خوراک",
        "family": "قیمت",
        "multipliers": {"feed": 1.25},
        "volume_factor": 1.0,
        "halt": None,
    },
    {
        "id": "fx_jump",
        "name": "جهش نرخ ارز",
        "family": "ارز",
        "multipliers": {"fx": 1.20},
        "volume_factor": 1.0,
        "halt": None,
    },
    {
        "id": "sanctions",
        "name": "محدودیت فروش و حمل",
        "family": "تحریم",
        "multipliers": {"product": 0.92, "freight": 1.40},
        "volume_factor": 0.70,
        "halt": None,
    },
    {
        "id": "halt",
        "name": "توقف تولید الفین",
        "family": "توقف تولید",
        "multipliers": {},
        "volume_factor": 1.0,
        "halt": {"company_id": "olefin", "volume_factor": 0.10},
    },
    {
        "id": "delay",
        "name": "تأخیر در برنامه تولید",
        "family": "تأخیر",
        "multipliers": {},
        "volume_factor": 0.92,
        "halt": None,
    },
    {
        "id": "combined",
        "name": "اثر ترکیبی خوراک و حمل",
        "family": "ترکیبی",
        "multipliers": {"feed": 1.15, "freight": 1.25},
        "volume_factor": 0.90,
        "halt": None,
    },
]


def _historical_portfolio(book: dict) -> list[float]:
    totals = []
    for index in range(len(book["periods"])):
        attributed = 0.0
        for company in book["companies"]:
            spread = period_spread(company, book["series"], index)
            attributed += operating_cash(company, spread) * company["ownership"]
        totals.append(attributed)
    return totals


def _std(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    mean = sum(values) / len(values)
    variance = sum((value - mean) ** 2 for value in values) / (len(values) - 1)
    return math.sqrt(variance)


def _hhi(companies: list[dict]) -> float:
    weights = [max(item["attributed_total"], 0.0) for item in companies]
    total = sum(weights)
    if total <= 0:
        return 1.0
    return sum((weight / total) ** 2 for weight in weights)


def run_scenario(book: dict, scenario: dict, horizon: int = 4) -> dict:
    forecast = forecast_book(
        book,
        horizon=horizon,
        multipliers=scenario.get("multipliers") or {},
        volume_factor=scenario.get("volume_factor", 1.0),
        halt=scenario.get("halt"),
    )
    return {
        "id": scenario["id"],
        "name": scenario["name"],
        "family": scenario.get("family", "سفارشی"),
        "portfolio_total": forecast["portfolio_total"],
        "portfolio_path": forecast["portfolio_attributed"],
        "companies": [
            {"id": item["id"], "name": item["name"], "attributed_total": item["attributed_total"]}
            for item in forecast["companies"]
        ],
    }


def _sensitivity(book: dict, base_total: float, horizon: int) -> list[dict]:
    probes = [
        ("product", "قیمت محصول", {"product": 1.10}),
        ("feed", "خوراک", {"feed": 1.10}),
        ("energy", "انرژی", {"energy": 1.10}),
        ("freight", "حمل", {"freight": 1.10}),
        ("fx", "نرخ ارز", {"fx": 1.10}),
    ]
    rows = []
    for key, label, multipliers in probes:
        shocked = run_scenario(
            book,
            {"id": key, "name": label, "family": "حساسیت", "multipliers": multipliers, "volume_factor": 1.0, "halt": None},
            horizon,
        )
        rows.append(
            {
                "driver": key,
                "label": label,
                "delta": round(shocked["portfolio_total"] - base_total, 2),
            }
        )
    rows.sort(key=lambda row: row["delta"])
    return rows


def _recommendations(hhi: float, scenarios: list[dict], sensitivity: list[dict]) -> list[str]:
    by_id = {item["id"]: item for item in scenarios}
    base = by_id["base"]["portfolio_total"]
    notes = []
    worst_driver = sensitivity[0]
    if worst_driver["delta"] < 0:
        notes.append(
            f"حساس‌ترین محرک پرتفوی «{worst_driver['label']}» است؛ "
            "اثر آن در ترکیب سرمایه و پوشش هزینه دیده شود."
        )
    sanctions = by_id.get("sanctions")
    if sanctions and base > 0 and (base - sanctions["portfolio_total"]) / base > 0.15:
        notes.append("سناریوی محدودیت فروش و حمل بیش از ۱۵ درصد سود منتسب را کم می‌کند؛ وابستگی صادراتی کاهش یابد.")
    if hhi > 0.34:
        notes.append("تمرکز سود پرتفوی بالا است؛ افزایش سهم فقط در زنجیره‌ای انجام شود که تمرکز را شدیدتر نکند.")
    combined = by_id.get("combined")
    feed = by_id.get("feed_shock")
    if combined and feed and combined["portfolio_total"] < feed["portfolio_total"]:
        notes.append("اثر هم‌زمان خوراک و حمل از شوک خوراک به‌تنهایی شدیدتر است؛ ریسک‌ها جداگانه جمع نشوند.")
    halt = by_id.get("halt")
    if halt and base > 0 and (base - halt["portfolio_total"]) / base > 0.08:
        notes.append("توقف الفین بخش محسوسی از سود منتسب را حذف می‌کند؛ تداوم تولید این واحد جداگانه پایش شود.")
    if not notes:
        notes.append("هیچ آستانه ریسک فعال نشده است؛ پایش دوره‌ای ادامه یابد.")
    return notes


def assess_risk(book: dict, horizon: int = 4, extra: dict | None = None) -> dict:
    catalog = [dict(item) for item in SCENARIOS]
    if extra:
        catalog.append(extra)
    results = [run_scenario(book, scenario, horizon) for scenario in catalog]
    base = next(item for item in results if item["id"] == "base")
    for item in results:
        item["delta_vs_base"] = round(item["portfolio_total"] - base["portfolio_total"], 2)
    history = _historical_portfolio(book)
    named = [item for item in results if item["id"] != "custom"]
    stress = min(named, key=lambda item: item["portfolio_total"])
    hhi = _hhi(base["companies"])
    sensitivity = _sensitivity(book, base["portfolio_total"], horizon)
    return {
        "id": "risk",
        "title": "تحلیل سناریو و ارزیابی ریسک پرتفوی",
        "scenarios": results,
        "historical_volatility": round(_std(history), 2),
        "stress": {
            "id": stress["id"],
            "name": stress["name"],
            "loss_vs_base": round(base["portfolio_total"] - stress["portfolio_total"], 2),
        },
        "concentration_hhi": round(hhi, 4),
        "sensitivity": sensitivity,
        "recommendations": _recommendations(hhi, results, sensitivity),
    }
