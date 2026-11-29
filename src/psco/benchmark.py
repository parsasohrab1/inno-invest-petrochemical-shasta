"""Capability benchmark against commercial chemical-margin and planning systems.

Scores describe this product after the gaps that can be closed inside it.
They are not a claim that sample prices match ICIS, Argus, or S&P assessments.
"""

from __future__ import annotations

from psco.modules.spread_forecast import forecast_book
from psco.modules.trade import QUARTER_DAYS, TARGET_FEED_DAYS, TARGET_PRODUCT_DAYS, stock_position

OUTLOOK_HORIZON = 8
BULL_PRODUCT = 1.08
BEAR_PRODUCT = 0.85

PEERS = [
    {
        "brand": "ICIS",
        "product": "Chemical Foresight و Clarity",
        "role": "قیمت، حاشیه و پیش‌بینی تا ۱۸ ماه، همراه عرضه و تقاضا",
    },
    {
        "brand": "Chemical Market Analytics by OPIS",
        "product": "Market Advisory Service",
        "role": "چشم‌انداز قیمت و حاشیه پلیمر تا دو سال؛ شرکت Dow Jones",
    },
    {
        "brand": "S&P Global",
        "product": "Chemical Market Insights",
        "role": "داشبورد هفتگی، چشم‌انداز یک تا دو سال، و مسیر قیمت تا ۲۰۵۰",
    },
    {
        "brand": "Argus Media",
        "product": "Chemical Outlook",
        "role": "پیش‌بینی غلطان ۲۴ ماهه و چشم‌انداز پنج‌ساله متانول، الفین و آروماتیک",
    },
    {
        "brand": "Wood Mackenzie",
        "product": "Aromatics و Petrochemical Feedstocks",
        "role": "موازنه عرضه، تجارت، هزینه و حاشیه تا ۲۰۵۰",
    },
    {
        "brand": "AspenTech",
        "product": "Aspen PIMS و PIMS-AO",
        "role": "برنامه‌ریزی خطی خوراک و سبد محصول در پالایش و الفین",
    },
    {
        "brand": "AVEVA",
        "product": "Unified Supply Chain",
        "role": "برنامه‌ریزی، زمان‌بندی و توزیع چندسایته",
    },
    {
        "brand": "Honeywell",
        "product": "Forge و UOP Connected Plant",
        "role": "بهینه‌سازی نزدیک به لحظه روی داده مورخ واحد",
    },
]

ADVANTAGES = [
    "تصمیم هلدینگ در یک بسته است: اسپرد، سناریو، بودجه پروژه و خرید خوراک به هم وصل‌اند.",
    "افزایش سهم و پروژه توسعه با یک سقف بودجه مقایسه می‌شوند؛ سامانه‌های قیمت این کار را نمی‌کنند.",
    "خوراک اضافه فقط برای طرح مصوب خریده می‌شود و طرح ردشده خوراک نمی‌گیرد.",
    "اگر احیای شرکت زیان‌ده ممکن نباشد، مسیر واگذاری سهم گفته می‌شود و قیمت فروش ساخته نمی‌شود.",
    "فرمول اسپرد و قاعده تخصیص در کد است و با آزمون خودکار سنجیده می‌شود.",
    "زبان و چیدمان برای هیئت مدیره همین هلدینگ است، نه برای اتاق کنترل یک واحد.",
]

GAPS = [
    "قیمت‌ها ارزیابی مستقل بازار نیستند و از ICIS، Argus یا S&P خوانده نمی‌شوند.",
    "خالص‌بها و اسپرد منطقه‌ای (آسیا، اروپا، ساحل خلیج آمریکا، خاورمیانه) وجود ندارد.",
    "پایگاه ظرفیت، تجارت و پروژه‌های جهانی تا ۲۰۵۰ وجود ندارد.",
    "برنامه‌ریزی خطی نمونه برای خوراک و سبد محصول هست؛ اختلاط بازگشتی، کتاب اسی و مدل کامل Aspen PIMS هنوز نیست.",
    "پایش لحظه‌ای موج نمونه است و به مورخ کارخانه یا Honeywell Forge وصل نیست.",
    "اتصال به ERP، API قیمت یا انبار داده مشتری ساخته نشده است.",
    "قیمت سهم مظنه نمونه است و تابلو بورس نیست.",
]


def assess_benchmark(book: dict) -> dict:
    outlook = forecast_book(book, horizon=OUTLOOK_HORIZON)
    bull = forecast_book(book, horizon=OUTLOOK_HORIZON, multipliers={"product": BULL_PRODUCT})
    bear = forecast_book(book, horizon=OUTLOOK_HORIZON, multipliers={"product": BEAR_PRODUCT})
    positions = [_company_position(company) for company in book["companies"]]
    covered = [item for item in positions if item["known"]]
    inventory_ready = bool(covered) and len(covered) == len(positions)
    criteria = _criteria(inventory_ready)
    score = round(sum(item["score"] for item in criteria) / len(criteria), 2)
    return {
        "score": score,
        "score_max": 5,
        "peers": PEERS,
        "advantages": ADVANTAGES,
        "gaps": GAPS,
        "criteria": criteria,
        "positions": positions,
        "outlook": {
            "horizon": OUTLOOK_HORIZON,
            "labels": [f"ف{step}" for step in range(1, OUTLOOK_HORIZON + 1)],
            "base": outlook["portfolio_attributed"],
            "bull": bull["portfolio_attributed"],
            "bear": bear["portfolio_attributed"],
            "base_total": outlook["portfolio_total"],
            "bull_total": bull["portfolio_total"],
            "bear_total": bear["portfolio_total"],
            "note": (
                "چشم‌انداز هشت فصل است. باند بالا قیمت محصول را ۸ درصد بالا می‌برد و باند پایین ۱۵ درصد پایین. "
                "این باند سناریوی داخلی است و پیش‌بینی ICIS، Argus یا S&P نیست."
            ),
        },
        "targets": {
            "feed_days": TARGET_FEED_DAYS,
            "product_days": TARGET_PRODUCT_DAYS,
            "quarter_days": QUARTER_DAYS,
        },
        "headline": (
            f"امتیاز قابلیت پس از بستن شکاف‌های داخلی {score:.2f} از ۵ است. "
            "افق به هشت فصل رسیده و روز پوشش موجودی و شکاف قرارداد خوراک محاسبه می‌شود. "
            "قیمت مستقل بازار، برنامه‌ریزی خطی واحد و اتصال مورخ هنوز باز است."
        ),
    }


def _company_position(company: dict) -> dict:
    sales = company["volume_ton_q"]
    feed = sales * company["feed_factor"]
    position = stock_position(company, feed, sales)
    if position is None:
        return {
            "id": company["id"],
            "product": company["product"],
            "known": False,
            "feed_days": None,
            "product_days": None,
            "cover_ton": 0,
            "contract_gap_ton": 0,
            "excess_product_ton": 0,
        }
    return {"id": company["id"], "product": company["product"], "known": True, **position}


def _criteria(inventory_ready: bool) -> list[dict]:
    inventory_score = 4 if inventory_ready else 1
    return [
        {
            "name": "تصمیم یکپارچه هلدینگ",
            "psco": "اسپرد، سناریو، بودجه و خوراک در یک بسته",
            "market": "ندارد",
            "plant": "برنامه واحد، نه پرتفوی سهام",
            "operations": "توصیه واحد، نه کمیته سرمایه",
            "score": 5,
            "closed": True,
        },
        {
            "name": "افق پیش‌بینی",
            "psco": "هشت فصل با باند بالا و پایین",
            "market": "۱۸ تا ۲۴ ماه، و در S&P و وود مکنزی تا ۲۰۵۰",
            "plant": "افق برنامه عملیاتی",
            "operations": "نزدیک به لحظه",
            "score": 3,
            "closed": False,
        },
        {
            "name": "موجودی و قرارداد خوراک",
            "psco": "روز پوشش و تن بدون قرارداد، روی داده نمونه",
            "market": "موجودی بازار، نه انبار شرکت",
            "plant": "پیش‌بینی موجودی داخل مدل برنامه‌ریزی",
            "operations": "موجودی لحظه‌ای واحد",
            "score": inventory_score,
            "closed": inventory_ready,
        },
        {
            "name": "قیمت مستقل و منطقه‌ای",
            "psco": "سری نمونه، بدون خالص‌بهای منطقه‌ای",
            "market": "ارزیابی قیمت و چند منطقه",
            "plant": "قیمت ورودی مدل است",
            "operations": "قیمت ورودی است",
            "score": 1,
            "closed": False,
        },
        {
            "name": "برنامه‌ریزی خطی کارخانه",
            "psco": "حل خطی خوراک، سبد و ظرفیت روی داده نمونه",
            "market": "ندارد",
            "plant": "هسته Aspen PIMS و AVEVA، با اختلاط و اسی",
            "operations": "مدل سینتیک و بازده",
            "score": 3,
            "closed": False,
        },
        {
            "name": "داده زنده صنعتی",
            "psco": "موج نمونه هر دو ثانیه، بدون خوراک بیرونی",
            "market": "ارزیابی و هشدار خبری",
            "plant": "داده برنامه و زمان‌بندی",
            "operations": "مورخ و Forge",
            "score": 2,
            "closed": False,
        },
        {
            "name": "تخصیص سرمایه هلدینگ",
            "psco": "ارزش فعلی، تأخیر ساخت و سقف بودجه",
            "market": "ندارد",
            "plant": "ارزیابی اقتصادی کیس، نه سهم سهامدار",
            "operations": "ندارد",
            "score": 5,
            "closed": True,
        },
        {
            "name": "روش قابل حسابرسی",
            "psco": "فرمول صریح و آزمون خودکار",
            "market": "روش ارزیابی منتشرشده فروشنده",
            "plant": "ماتریس برنامه‌ریزی خطی",
            "operations": "مدل سازنده",
            "score": 5,
            "closed": True,
        },
    ]
