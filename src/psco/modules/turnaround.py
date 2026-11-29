"""Loss-making investees: a bounded path back to profit, or a stake sale.

A company is loss-making when last-quarter operating cash is negative or any
of the next four forecast quarters is negative. Recovery may use only four
levers: spare capacity while the spread is positive, removing the whole freight
cost, a 15 percent cut in feedstock and energy cost, and at most one
development project whose own discounted cash flow is positive. If those
levers leave a cash hole, the stake should be sold. This module does not
invent a sale price.
"""

from __future__ import annotations

from psco.modules.capital_optimizer import _best_timing
from psco.modules.market_monitor import operating_cash, period_spread
from psco.modules.spread_forecast import forecast_book

FEED_CUT = 0.15
ENERGY_CUT = 0.15


def _parts(company: dict, book: dict) -> dict:
    series = book["series"]
    last = len(book["periods"]) - 1
    product = series[company["product_series"]][last]
    feed = series[company["feed_series"]][last] * company["feed_factor"]
    energy = company["energy_usd_per_ton"] * series["energy"][last] / 100.0
    freight = company["freight_usd_per_ton"] * series["freight"][last] / 100.0
    return {
        "product": product,
        "feed": feed,
        "energy": energy,
        "freight": freight,
        "spread": product - feed - energy - freight,
    }


def _project_gain(option: dict, company: dict, mean_spread: float) -> float:
    if option.get("kind") != "development" or option.get("company_id") != company["id"]:
        return 0.0
    gain = (
        option.get("volume_uplift_ton_q", 0) * mean_spread
        + option.get("spread_uplift_usd", 0) * company["volume_ton_q"]
        + option.get("freight_save_usd_per_ton", 0) * company["volume_ton_q"]
    )
    if gain <= 0:
        return 0.0
    timing = _best_timing(option, gain)
    if timing["npv"] <= 0:
        return 0.0
    return gain


def _take(remaining: float, available: float) -> float:
    if remaining <= 0 or available <= 0:
        return 0.0
    return min(remaining, available)


def _assess_one(company: dict, book: dict, outlook: dict) -> dict:
    parts = _parts(company, book)
    spread = parts["spread"]
    ocf_last = operating_cash(company, spread)
    ahead = [quarter["ocf"] for quarter in outlook["quarters"]]
    hole = min([ocf_last, *ahead])
    cushion = spread - company["fixed_opex_usd_q"] / company["volume_ton_q"]
    base = {
        "id": company["id"],
        "name": company["name"],
        "product": company["product"],
        "ownership": company["ownership"],
        "ocf_last": round(ocf_last, 2),
        "ocf_forecast_min": round(min(ahead), 2),
        "spread": round(spread, 2),
        "breakeven_spread": round(company["fixed_opex_usd_q"] / company["volume_ton_q"], 2),
        "cushion_usd_per_ton": round(cushion, 2),
    }
    if hole >= 0:
        return {
            **base,
            "verdict": "profitable",
            "label": "سودده",
            "actions": [],
            "shortfall_usd": 0,
            "path": (
                f"{company['name']} سودده است. جریان نقدی عملیاتی آخرین قرائت "
                f"{ocf_last:,.0f} دلار است و هیچ‌کدام از چهار فصل آینده منفی نیست. "
                f"فاصله اسپرد تا سربه‌سر {cushion:,.0f} دلار بر تن است."
            ),
        }

    remaining = -hole
    actions = []
    spare = company["capacity_ton_q"] - company["volume_ton_q"]
    if spread > 0 and spare > 0:
        used = _take(remaining, spare * spread)
        if used > 0:
            tons = used / spread
            actions.append(
                {
                    "lever": "volume",
                    "title": "پر کردن ظرفیت خالی",
                    "effect_usd": round(used, 2),
                    "detail": f"حدود {tons:,.0f} تن در فصل به حجم اضافه شود؛ اسپرد هنوز مثبت است.",
                }
            )
            remaining -= used
    freight_used = _take(remaining, parts["freight"] * company["volume_ton_q"])
    if freight_used > 0:
        actions.append(
            {
                "lever": "freight",
                "title": "حذف هزینه حمل",
                "effect_usd": round(freight_used, 2),
                "detail": "سقف این راهکار حذف کل هزینه حمل فعلی است، نه بیشتر.",
            }
        )
        remaining -= freight_used
    energy_used = _take(remaining, ENERGY_CUT * parts["energy"] * company["volume_ton_q"])
    if energy_used > 0:
        actions.append(
            {
                "lever": "energy",
                "title": "کاهش ۱۵ درصد هزینه انرژی",
                "effect_usd": round(energy_used, 2),
                "detail": "بیش از ۱۵ درصد شدت انرژی در این ارزیابی پذیرفته نمی‌شود.",
            }
        )
        remaining -= energy_used
    feed_used = _take(remaining, FEED_CUT * parts["feed"] * company["volume_ton_q"])
    if feed_used > 0:
        actions.append(
            {
                "lever": "feed",
                "title": "کاهش ۱۵ درصد هزینه خوراک",
                "effect_usd": round(feed_used, 2),
                "detail": "بیش از ۱۵ درصد بهای خوراک در این ارزیابی پذیرفته نمی‌شود.",
            }
        )
        remaining -= feed_used

    best = None
    best_gain = 0.0
    for option in book.get("options", []):
        gain = _project_gain(option, company, outlook["spread_mean"])
        if gain > best_gain:
            best = option
            best_gain = gain
    project_used = _take(remaining, best_gain)
    if project_used > 0 and best is not None:
        actions.append(
            {
                "lever": "project",
                "title": best["name"],
                "effect_usd": round(project_used, 2),
                "detail": "فقط یک طرح با ارزش فعلی مثبت لحاظ می‌شود و طرح‌ها روی هم جمع نمی‌شوند.",
            }
        )
        remaining -= project_used

    if remaining <= 1:
        steps = "؛ ".join(item["title"] for item in actions)
        return {
            **base,
            "verdict": "revive",
            "label": "قابل احیا",
            "actions": actions,
            "shortfall_usd": 0,
            "path": (
                f"{company['name']} زیان‌ده است و با این راهکارها به سود عملیاتی برمی‌گردد: {steps}. "
                "افزایش سرمایه یا خرید سهم بیشتر پیشنهاد نمی‌شود."
            ),
        }

    stake = round(company["ownership"] * 100)
    return {
        **base,
        "verdict": "sell",
        "label": "واگذاری سهم",
        "actions": actions,
        "shortfall_usd": round(remaining, 2),
        "path": (
            f"{company['name']} زیان‌ده است و با ظرفیت خالی، حذف حمل، کاهش ۱۵ درصد خوراک و انرژی، "
            f"و یک طرح با ارزش فعلی مثبت هنوز {remaining:,.0f} دلار کسری فصلی می‌ماند. "
            f"پیشنهاد: واگذاری سهم {stake} درصد. این مدل قیمت فروش سهم را ندارد."
        ),
    }


def assess_turnaround(book: dict) -> dict:
    outlooks = {item["id"]: item for item in forecast_book(book)["companies"]}
    companies = [_assess_one(company, book, outlooks[company["id"]]) for company in book["companies"]]
    revive = [item for item in companies if item["verdict"] == "revive"]
    sell = [item for item in companies if item["verdict"] == "sell"]
    if not revive and not sell:
        headline = (
            "هیچ شرکت زیان‌دهی شناسایی نشد. جریان نقدی عملیاتی هر شرکت در آخرین قرائت "
            "و در چهار فصل آینده مثبت است، پس فروش سهم پیشنهاد نمی‌شود."
        )
    else:
        parts = [f"{len(revive) + len(sell)} شرکت زیان‌ده شناسایی شد."]
        if revive:
            parts.append("قابل احیا: " + "؛ ".join(item["name"] for item in revive) + ".")
        if sell:
            parts.append("واگذاری سهم: " + "؛ ".join(item["name"] for item in sell) + ".")
        headline = " ".join(parts)
    return {
        "companies": companies,
        "loss_count": len(revive) + len(sell),
        "revive_count": len(revive),
        "sell_count": len(sell),
        "profitable_count": len(companies) - len(revive) - len(sell),
        "headline": headline,
        "rule": (
            "احیا فقط با ظرفیت خالی در اسپرد مثبت، حذف کل حمل، کاهش ۱۵ درصد خوراک و انرژی، "
            "یا یک طرح با ارزش فعلی مثبت سنجیده می‌شود. اگر کسری بماند، پیشنهاد واگذاری سهم است و قیمت فروش اعلام نمی‌شود."
        ),
    }
