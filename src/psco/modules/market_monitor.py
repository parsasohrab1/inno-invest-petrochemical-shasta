"""Module 1 — market data integration and investee monitoring.

Spread identity, per ton of product:

    product price
    − feedstock price × feed factor
    − energy cost scaled by the energy index
    − freight cost scaled by the freight index
"""

from __future__ import annotations

import math

DISCREPANCY_GAP = 0.08
STALE_RUN = 3


def period_spread(company: dict, series: dict, index: int, multipliers: dict | None = None) -> float:
    """USD per ton. Multipliers scale product, feed, energy and freight."""
    mult = multipliers or {}
    product = series[company["product_series"]][index] * mult.get("product", 1.0)
    feed = series[company["feed_series"]][index] * company["feed_factor"] * mult.get("feed", 1.0)
    energy = company["energy_usd_per_ton"] * series["energy"][index] / 100.0 * mult.get("energy", 1.0)
    freight = company["freight_usd_per_ton"] * series["freight"][index] / 100.0 * mult.get("freight", 1.0)
    return product - feed - energy - freight


def operating_cash(company: dict, spread: float, volume: float | None = None) -> float:
    """Approximate quarterly operating cash before financing, in USD."""
    tons = company["volume_ton_q"] if volume is None else volume
    return spread * tons - company["fixed_opex_usd_q"]


def _gap_flags(series_name: str, primary: list[float], secondary: list[float], periods: list[str]) -> list[dict]:
    flags = []
    for index, (left, right) in enumerate(zip(primary, secondary)):
        if left == 0:
            continue
        gap = abs(right - left) / abs(left)
        if gap > DISCREPANCY_GAP:
            flags.append(
                {
                    "kind": "discrepancy",
                    "series": series_name,
                    "period": periods[index],
                    "gap": round(gap, 4),
                    "primary": round(left, 2),
                    "secondary": round(right, 2),
                    "detail": "اختلاف دو منبع قیمت از آستانه ۸ درصد گذشته است.",
                }
            )
    return flags


def _stale_flag(series_name: str, values: list[float], periods: list[str]) -> dict | None:
    if len(values) < STALE_RUN:
        return None
    tail = values[-STALE_RUN:]
    if len(set(tail)) == 1:
        return {
            "kind": "stale",
            "series": series_name,
            "period": periods[-1],
            "gap": 0,
            "primary": round(tail[-1], 2),
            "secondary": round(tail[-1], 2),
            "detail": f"آخرین {STALE_RUN} دوره بدون تغییر مانده و داده کهنه است.",
        }
    return None


def quality_report(book: dict) -> dict:
    periods = book["periods"]
    flags: list[dict] = []
    for name, secondary in book.get("secondary", {}).items():
        flags.extend(_gap_flags(name, book["series"][name], secondary, periods))
    stale = _stale_flag("freight_quote", book.get("stale_freight_quote", []), periods)
    if stale:
        flags.append(stale)
    return {
        "flags": flags,
        "coverage": {
            "periods": len(periods),
            "series": len(book["series"]),
            "companies": len(book["companies"]),
            "flags": len(flags),
        },
    }


def ingest_observations(book: dict, observations: list[dict]) -> dict:
    """Merge source observations into a copy of the book and rebuild quality flags.

    Each observation is ``{series, period, value, source}``. Unknown series or
    period names are rejected so a bad feed cannot silently extend the book.
    """
    updated = {
        **book,
        "series": {key: values[:] for key, values in book["series"].items()},
        "secondary": {key: values[:] for key, values in book.get("secondary", {}).items()},
    }
    rejected = []
    for obs in observations:
        series_name = obs["series"]
        source = obs.get("source", "primary")
        target = updated["secondary"] if source == "secondary" else updated["series"]
        if series_name not in target:
            rejected.append({"series": series_name, "reason": "سری ناشناخته"})
            continue
        try:
            index = updated["periods"].index(obs["period"])
        except ValueError:
            rejected.append({"series": series_name, "reason": "دوره ناشناخته"})
            continue
        target[series_name][index] = float(obs["value"])
    report = quality_report(updated)
    report["rejected"] = rejected
    report["accepted"] = len(observations) - len(rejected)
    updated["quality"] = report
    return updated


def share_quote(company: dict, spread_change: float, step: int | None) -> dict | None:
    """Sample rial quote. It moves with the live clock and is not an exchange print."""
    if not company.get("share_price_irr") or not company.get("shares_outstanding"):
        return None
    base = float(company["share_price_irr"])
    salt = sum(ord(char) for char in company["id"]) / 10.0
    drift = max(-0.03, min(0.03, spread_change / 800.0))

    def price_at(at: int | None) -> float:
        wave = 0.0 if at is None else 0.015 * math.sin(at * 0.7 + salt)
        return base * (1.0 + wave + drift)

    current = price_at(step)
    previous = price_at(None if step is None else step - 1)
    change = 0.0 if previous == 0 else (current - previous) / previous
    price = round(current)
    return {
        "ticker": company.get("ticker", ""),
        "price_irr": price,
        "change": round(change, 4),
        "shares_outstanding": company["shares_outstanding"],
        "stake_value_irr": round(price * company["shares_outstanding"] * company["ownership"]),
        "sample": True,
    }


def company_rows(book: dict) -> list[dict]:
    last = len(book["periods"]) - 1
    rows = []
    for company in book["companies"]:
        spread_last = period_spread(company, book["series"], last)
        spread_prev = period_spread(company, book["series"], last - 1)
        ocf = operating_cash(company, spread_last)
        attributed = ocf * company["ownership"]
        rows.append(
            {
                "id": company["id"],
                "name": company["name"],
                "product": company["product"],
                "feedstock": company["feedstock"],
                "ownership": company["ownership"],
                "utilization": round(company["volume_ton_q"] / company["capacity_ton_q"], 4),
                "spread_last": round(spread_last, 2),
                "spread_change": round(spread_last - spread_prev, 2),
                "ocf_last": round(ocf, 2),
                "attributed_ocf": round(attributed, 2),
                "investable_profit": round(max(attributed, 0.0), 2),
                "share": share_quote(company, spread_last - spread_prev, (book.get("live") or {}).get("step")),
                "history": [
                    round(period_spread(company, book["series"], index), 2)
                    for index in range(len(book["periods"]))
                ],
            }
        )
    return rows


def market_snapshot(book: dict) -> dict:
    rows = company_rows(book)
    quality = quality_report(book)
    live = book.get("live") or {}
    periods = book["periods"]
    if live.get("spreads"):
        for row in rows:
            trail = live["spreads"].get(row["id"])
            if trail:
                row["history"] = trail
        periods = live.get("labels") or periods
    return {
        "id": "market",
        "title": "یکپارچه‌سازی داده‌های بازار و پایش شرکت‌های سرمایه‌پذیر",
        "periods": periods,
        "companies": rows,
        "watchlist": book.get("watchlist", []),
        "quality": quality,
        "chain_indicators": _chain_indicators(rows),
    }


def _chain_indicators(rows: list[dict]) -> list[dict]:
    buckets: dict[str, dict] = {}
    for row in rows:
        bucket = buckets.setdefault(
            row["feedstock"],
            {"feedstock": row["feedstock"], "companies": 0, "attributed_ocf": 0.0, "spread": 0.0},
        )
        bucket["companies"] += 1
        bucket["attributed_ocf"] += row["attributed_ocf"]
        bucket["spread"] += row["spread_last"]
    indicators = []
    for bucket in buckets.values():
        indicators.append(
            {
                "feedstock": bucket["feedstock"],
                "companies": bucket["companies"],
                "mean_spread": round(bucket["spread"] / bucket["companies"], 2),
                "attributed_ocf": round(bucket["attributed_ocf"], 2),
            }
        )
    return indicators
