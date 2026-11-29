"""Module 2 — spread, profit and cash-flow forecast.

Driver paths use Holt linear smoothing. Spread is then rebuilt from the
identity in the market module, so a shocked feedstock price cannot raise the
forecast spread.
"""

from __future__ import annotations

from psco.modules.market_monitor import operating_cash


def holt(values: list[float], horizon: int = 4, alpha: float = 0.5, beta: float = 0.3) -> list[float]:
    if len(values) < 2:
        raise ValueError("series shorter than 2")
    if horizon < 1:
        raise ValueError("horizon must be positive")
    level = float(values[0])
    trend = float(values[1]) - float(values[0])
    for raw in values[1:]:
        previous = level
        level = alpha * float(raw) + (1 - alpha) * (level + trend)
        trend = beta * (level - previous) + (1 - beta) * trend
    return [level + (step + 1) * trend for step in range(horizon)]


def _fx_factor(multiplier: float, passthrough: float) -> float:
    return (1 - passthrough) + passthrough * multiplier


def forecast_company(
    company: dict,
    book: dict,
    horizon: int = 4,
    multipliers: dict | None = None,
    volume_factor: float = 1.0,
) -> dict:
    mult = {"product": 1.0, "feed": 1.0, "energy": 1.0, "freight": 1.0, "fx": 1.0}
    mult.update(multipliers or {})
    link = book.get("fx_link", {"feed": 0.0, "freight": 0.0, "energy": 0.0})
    product_path = holt(book["series"][company["product_series"]], horizon)
    feed_path = holt(book["series"][company["feed_series"]], horizon)
    energy_path = holt(book["series"]["energy"], horizon)
    freight_path = holt(book["series"]["freight"], horizon)
    fx_path = holt(book["series"]["fx"], horizon)

    feed_scale = mult["feed"] * _fx_factor(mult["fx"], link.get("feed", 0.0))
    energy_scale = mult["energy"] * _fx_factor(mult["fx"], link.get("energy", 0.0))
    freight_scale = mult["freight"] * _fx_factor(mult["fx"], link.get("freight", 0.0))
    volume = company["volume_ton_q"] * volume_factor

    quarters = []
    for step in range(horizon):
        product = product_path[step] * mult["product"]
        feed = feed_path[step] * company["feed_factor"] * feed_scale
        energy = company["energy_usd_per_ton"] * energy_path[step] / 100.0 * energy_scale
        freight = company["freight_usd_per_ton"] * freight_path[step] / 100.0 * freight_scale
        spread = product - feed - energy - freight
        ocf = operating_cash(company, spread, volume)
        attributed = ocf * company["ownership"]
        quarters.append(
            {
                "spread": round(spread, 2),
                "volume": round(volume, 2),
                "ocf": round(ocf, 2),
                "attributed_ocf": round(attributed, 2),
                "investable_profit": round(max(attributed, 0.0), 2),
                "fx": round(fx_path[step] * mult["fx"], 2),
                "attributed_irr": round(attributed * fx_path[step] * mult["fx"], 2),
            }
        )
    return {
        "id": company["id"],
        "name": company["name"],
        "quarters": quarters,
        "spread_mean": round(sum(item["spread"] for item in quarters) / horizon, 2),
        "ocf_total": round(sum(item["ocf"] for item in quarters), 2),
        "attributed_total": round(sum(item["attributed_ocf"] for item in quarters), 2),
    }


def decompose_last_change(company: dict, book: dict) -> dict:
    """Attribute the last quarterly spread move to price, feed, energy and freight."""
    series = book["series"]
    last = len(book["periods"]) - 1
    prev = last - 1
    product = series[company["product_series"]]
    feed = series[company["feed_series"]]
    energy = series["energy"]
    freight = series["freight"]
    parts = {
        "product": product[last] - product[prev],
        "feed": -(feed[last] - feed[prev]) * company["feed_factor"],
        "energy": -(
            company["energy_usd_per_ton"] * (energy[last] - energy[prev]) / 100.0
        ),
        "freight": -(
            company["freight_usd_per_ton"] * (freight[last] - freight[prev]) / 100.0
        ),
    }
    total = sum(parts.values())
    labels = {
        "product": "قیمت محصول",
        "feed": "خوراک",
        "energy": "انرژی",
        "freight": "حمل",
    }
    ordered = sorted(parts, key=lambda key: parts[key])
    weakest = ordered[0]
    advice = {
        "product": "افت قیمت محصول؛ قبل از افزایش سرمایه، سناریوی فروش و موجودی بازبینی شود.",
        "feed": "فشار خوراک غالب است؛ پوشش خوراک یا تغییر ترکیب خوراک بررسی شود.",
        "energy": "سهم انرژی در افت اسپرد غالب است؛ شدت انرژی واحد بازبینی شود.",
        "freight": "هزینه حمل غالب است؛ مسیر لجستیک و زمان‌بندی ارسال بازبینی شود.",
    }
    return {
        "company_id": company["id"],
        "change": round(total, 2),
        "parts": {labels[key]: round(value, 2) for key, value in parts.items()},
        "dominant_driver": labels[weakest],
        "recommendation": advice[weakest] if parts[weakest] < 0 else "محرک غالب منفی نیست؛ پایش ادامه یابد.",
    }


def forecast_book(book: dict, horizon: int = 4, multipliers: dict | None = None, volume_factor: float = 1.0, halt: dict | None = None) -> dict:
    companies = []
    for company in book["companies"]:
        factor = volume_factor
        if halt and halt.get("company_id") == company["id"]:
            factor *= halt.get("volume_factor", 1.0)
        companies.append(forecast_company(company, book, horizon, multipliers, factor))
    portfolio = []
    for step in range(horizon):
        attributed = sum(item["quarters"][step]["attributed_ocf"] for item in companies)
        portfolio.append(round(attributed, 2))
    return {
        "id": "forecast",
        "title": "پیش‌بینی هوشمند اسپرد و سودآوری محصولات و شرکت‌ها",
        "horizon": horizon,
        "companies": companies,
        "portfolio_attributed": portfolio,
        "portfolio_total": round(sum(portfolio), 2),
        "causes": [decompose_last_change(company, book) for company in book["companies"]],
    }
