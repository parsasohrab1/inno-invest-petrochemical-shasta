"""Illustrative portfolio for product placement.

Figures are synthetic. They are not the accounts of شرکت سرمایه‌گذاری صنایع پتروشیمی
or of any operating company.
"""

from __future__ import annotations

import numpy as np

PERIODS = [
    "1402-Q1",
    "1402-Q2",
    "1402-Q3",
    "1402-Q4",
    "1403-Q1",
    "1403-Q2",
    "1403-Q3",
    "1403-Q4",
    "1404-Q1",
    "1404-Q2",
    "1404-Q3",
    "1404-Q4",
]


def _path(rng: np.random.Generator, start: float, drift: float, season: float, vol: float, floor: float) -> list[float]:
    t = np.arange(len(PERIODS))
    seasonal = season * np.sin(2 * np.pi * t / 4)
    noise = rng.normal(0, vol, len(PERIODS))
    values = start + drift * t + seasonal + noise
    return [round(float(max(v, floor)), 4) for v in values]


def build_demo() -> dict:
    rng = np.random.default_rng(14050824)
    series = {
        "methanol": _path(rng, 310, -0.6, 8, 3.0, 180),
        "gas_feed": _path(rng, 72, 0.35, 2, 1.2, 40),
        "urea": _path(rng, 355, 0.4, 10, 3.5, 200),
        "ammonia": _path(rng, 340, 0.5, 8, 3.0, 160),
        "ethylene": _path(rng, 880, -0.8, 18, 5.0, 500),
        "ethane": _path(rng, 190, 0.45, 4, 1.8, 80),
        "px": _path(rng, 1040, 0.7, 16, 4.5, 600),
        "naphtha": _path(rng, 640, 0.9, 12, 3.5, 350),
        "energy": _path(rng, 100, 0.4, 1.5, 0.8, 70),
        "freight": _path(rng, 100, 0.25, 2.0, 0.9, 70),
        "fx": _path(rng, 520000, 6500, 4000, 1500, 400000),
    }
    secondary = {
        "methanol": [round(v * (1 + float(rng.normal(0, 0.008))), 4) for v in series["methanol"]],
        "ethylene": [round(v * (1 + float(rng.normal(0, 0.01))), 4) for v in series["ethylene"]],
    }
    # A crossed quote the monitor must flag.
    secondary["methanol"][8] = round(series["methanol"][8] * 1.38, 4)
    stale_freight = series["freight"][:]
    stale_freight[-3:] = [stale_freight[-4]] * 3

    companies = [
        {
            "id": "meoh",
            "name": "پتروشیمی نمونه متانول",
            "product": "متانول",
            "feedstock": "گاز طبیعی",
            "product_series": "methanol",
            "feed_series": "gas_feed",
            "feed_factor": 0.82,
            "energy_usd_per_ton": 16,
            "freight_usd_per_ton": 24,
            "volume_ton_q": 250_000,
            "capacity_ton_q": 290_000,
            "fixed_opex_usd_q": 7_500_000,
            "ownership": 0.40,
            "ticker": "نمونه-متانول",
            "shares_outstanding": 1_800_000_000,
            "share_price_irr": 18_400,
            "feed_inventory_ton": 28_000,
            "product_inventory_ton": 40_000,
            "contract_cover": 0.55,
        },
        {
            "id": "urea",
            "name": "پتروشیمی نمونه اوره",
            "product": "اوره",
            "feedstock": "آمونیاک",
            "product_series": "urea",
            "feed_series": "ammonia",
            "feed_factor": 0.58,
            "energy_usd_per_ton": 22,
            "freight_usd_per_ton": 31,
            "volume_ton_q": 180_000,
            "capacity_ton_q": 210_000,
            "fixed_opex_usd_q": 5_200_000,
            "ownership": 0.30,
            "ticker": "نمونه-اوره",
            "shares_outstanding": 1_200_000_000,
            "share_price_irr": 9_600,
            "feed_inventory_ton": 62_000,
            "product_inventory_ton": 95_000,
            "contract_cover": 0.82,
        },
        {
            "id": "olefin",
            "name": "پتروشیمی نمونه الفین",
            "product": "اتیلن",
            "feedstock": "اتان",
            "product_series": "ethylene",
            "feed_series": "ethane",
            "feed_factor": 1.15,
            "energy_usd_per_ton": 48,
            "freight_usd_per_ton": 18,
            "volume_ton_q": 120_000,
            "capacity_ton_q": 150_000,
            "fixed_opex_usd_q": 9_000_000,
            "ownership": 0.25,
            "ticker": "نمونه-الفین",
            "shares_outstanding": 800_000_000,
            "share_price_irr": 22_100,
            "feed_inventory_ton": 75_000,
            "product_inventory_ton": 18_000,
            "contract_cover": 0.90,
        },
        {
            "id": "arom",
            "name": "پتروشیمی نمونه آروماتیک",
            "product": "پارازایلین",
            "feedstock": "نفتا",
            "product_series": "px",
            "feed_series": "naphtha",
            "feed_factor": 1.02,
            "energy_usd_per_ton": 36,
            "freight_usd_per_ton": 20,
            "volume_ton_q": 90_000,
            "capacity_ton_q": 110_000,
            "fixed_opex_usd_q": 4_400_000,
            "ownership": 0.50,
            "ticker": "نمونه-آروماتیک",
            "shares_outstanding": 1_500_000_000,
            "share_price_irr": 15_750,
            "feed_inventory_ton": 18_000,
            "product_inventory_ton": 22_000,
            "contract_cover": 0.40,
        },
    ]
    options = [
        {
            "id": "meoh-debottleneck",
            "kind": "development",
            "company_id": "meoh",
            "name": "رفع گلوگاه متانول",
            "capex_usd": 12_000_000,
            "build_quarters": 3,
            "volume_uplift_ton_q": 32_000,
            "spread_uplift_usd": 0,
            "freight_save_usd_per_ton": 0,
            "ownership_delta": 0,
            "risk": 0.16,
            "delay_choices": [0, 2],
        },
        {
            "id": "urea-logistics",
            "kind": "development",
            "company_id": "urea",
            "name": "کاهش هزینه حمل اوره",
            "capex_usd": 4_500_000,
            "build_quarters": 2,
            "volume_uplift_ton_q": 0,
            "spread_uplift_usd": 0,
            "freight_save_usd_per_ton": 14,
            "ownership_delta": 0,
            "risk": 0.12,
            "delay_choices": [0, 2],
        },
        {
            "id": "olefin-furnace",
            "kind": "development",
            "company_id": "olefin",
            "name": "بهینه‌سازی کوره الفین",
            "capex_usd": 20_000_000,
            "build_quarters": 5,
            "volume_uplift_ton_q": 0,
            "spread_uplift_usd": 22,
            "freight_save_usd_per_ton": 0,
            "ownership_delta": 0,
            "risk": 0.34,
            "delay_choices": [0, 2],
        },
        {
            "id": "px-yield",
            "kind": "development",
            "company_id": "arom",
            "name": "افزایش بازده پارازایلین",
            "capex_usd": 8_000_000,
            "build_quarters": 4,
            "volume_uplift_ton_q": 12_000,
            "spread_uplift_usd": 8,
            "freight_save_usd_per_ton": 0,
            "ownership_delta": 0,
            "risk": 0.22,
            "delay_choices": [0, 2],
        },
        {
            "id": "stake-meoh",
            "kind": "stake",
            "company_id": "meoh",
            "name": "افزایش ۵ واحد درصد سهم متانول",
            "capex_usd": 45_000_000,
            "build_quarters": 0,
            "volume_uplift_ton_q": 0,
            "spread_uplift_usd": 0,
            "freight_save_usd_per_ton": 0,
            "ownership_delta": 0.05,
            "risk": 0.18,
            "delay_choices": [0, 2],
        },
        {
            "id": "stake-arom",
            "kind": "stake",
            "company_id": "arom",
            "name": "افزایش ۵ واحد درصد سهم آروماتیک",
            "capex_usd": 28_000_000,
            "build_quarters": 0,
            "volume_uplift_ton_q": 0,
            "spread_uplift_usd": 0,
            "freight_save_usd_per_ton": 0,
            "ownership_delta": 0.05,
            "risk": 0.20,
            "delay_choices": [0, 2],
        },
    ]
    watchlist = [
        {
            "kind": "تعرفه",
            "title": "بازنگری تعرفه نمونه در زنجیره متانول",
            "impact": "متوسط",
            "chain": "متانول",
            "status": "در پایش",
        },
        {
            "kind": "رقیب",
            "title": "افزایش ظرفیت رقیب منطقه‌ای در الفین",
            "impact": "بالا",
            "chain": "اتیلن",
            "status": "در پایش",
        },
        {
            "kind": "سیاست تجاری",
            "title": "تغییر محدودیت حمل نمونه برای اوره",
            "impact": "بالا",
            "chain": "اوره",
            "status": "در پایش",
        },
        {
            "kind": "مالی",
            "title": "انحراف برنامه تولید آروماتیک نسبت به ظرفیت اسمی",
            "impact": "کم",
            "chain": "پارازایلین",
            "status": "در پایش",
        },
    ]
    return {
        "disclaimer": (
            "اعداد این نسخه نمونه و ساختگی‌اند و برای جانمایی محصول به کار می‌روند. "
            "صورت‌های مالی، قیمت‌های قطعی بازار یا مصوبه سرمایه‌گذاری نیستند."
        ),
        "periods": PERIODS[:],
        "series": series,
        "secondary": secondary,
        "stale_freight_quote": stale_freight,
        "fx_link": {"feed": 0.35, "freight": 0.60, "energy": 0.20},
        "companies": companies,
        "options": options,
        "watchlist": watchlist,
    }
