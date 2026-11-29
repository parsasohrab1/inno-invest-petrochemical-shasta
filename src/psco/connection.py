"""How the dashboard is connected and where its numbers come from."""

from __future__ import annotations

from psco.modules.market_monitor import quality_report

SERIES_LABELS = {
    "methanol": ("متانول", "قیمت محصول"),
    "gas_feed": ("گاز خوراک متانول", "قیمت خوراک"),
    "urea": ("اوره", "قیمت محصول"),
    "ammonia": ("آمونیاک", "قیمت خوراک"),
    "ethylene": ("اتیلن", "قیمت محصول"),
    "ethane": ("اتان", "قیمت خوراک"),
    "px": ("پارازایلین", "قیمت محصول"),
    "naphtha": ("نفتا", "قیمت خوراک"),
    "energy": ("شاخص انرژی", "شاخص"),
    "freight": ("شاخص حمل", "شاخص"),
    "fx": ("نرخ ارز نمونه", "نرخ"),
}


def connection_profile(book: dict) -> dict:
    quality = quality_report(book)
    series = []
    for key, values in book["series"].items():
        label, kind = SERIES_LABELS.get(key, (key, "سری"))
        series.append(
            {
                "id": key,
                "label": label,
                "kind": kind,
                "points": len(values),
                "first": round(values[0], 2),
                "last": round(values[-1], 2),
                "channel": "منبع اصلی نمونه",
            }
        )
    secondary = [
        {
            "id": key,
            "label": SERIES_LABELS.get(key, (key, ""))[0],
            "points": len(values),
            "channel": "منبع دوم، فقط برای کشف اختلاف",
        }
        for key, values in book.get("secondary", {}).items()
    ]
    return {
        "collection": {
            "status": "کتاب نمونه داخل حافظه سرویس",
            "built_by": "build_demo",
            "seed": 14050824,
            "persisted": False,
            "live_feed": False,
        },
        "steps": [
            {
                "title": "مرورگر",
                "detail": "صفحه داشبورد را با GET / می‌گیرد. بعد از بار شدن صفحه، GET /api/package را صدا می‌زند.",
            },
            {
                "title": "FastAPI",
                "detail": "سرویس همان کتابی را که هنگام بالا آمدن ساخته به بسته تصمیم می‌دهد. کتاب بین درخواست‌ها در حافظه می‌ماند و در پایگاه ذخیره نمی‌شود.",
            },
            {
                "title": "کتاب داده",
                "detail": "دوازده فصل قیمت، چهار شرکت، طرح‌ها و فهرست پایش با بذر ثابت ۱۴۰۵۰۸۲۴ ساخته شده‌اند.",
            },
            {
                "title": "چهار ماژول",
                "detail": "پایش اسپرد و پرچم کیفیت را می‌سازد. پیش‌بینی و سناریو روی همان سری‌ها حساب می‌شوند. تخصیص فقط بودجه را جدا می‌گیرد.",
            },
            {
                "title": "پاسخ و نمودار",
                "detail": "JSON به مرورگر برمی‌گردد و Canvas نمودار را می‌کشد. محاسبه دوباره بودجه یا سناریو کتاب را عوض نمی‌کند.",
            },
        ],
        "endpoints": [
            {"method": "GET", "path": "/", "effect": "نمایش داشبورد"},
            {"method": "GET", "path": "/api/package", "effect": "خواندن کتاب و ساخت هر چهار ماژول"},
            {"method": "POST", "path": "/api/scenario", "effect": "سناریوی سفارشی، بدون نوشتن روی کتاب"},
            {"method": "POST", "path": "/api/allocation", "effect": "ترکیب بودجه، بدون نوشتن روی کتاب"},
            {"method": "GET", "path": "/api/connection", "effect": "همین نقشه اتصال و فهرست سری‌های بارگذاری‌شده"},
        ],
        "channels": [
            {"name": "قیمت محصول و خوراک", "state": "نمونه", "detail": "مسیر ساختگی با روند، فصل و نویز کوچک"},
            {"name": "انرژی، حمل و ارز", "state": "نمونه", "detail": "شاخص و نرخ نمایشی، نه خوراک بازار"},
            {"name": "منبع دوم قیمت", "state": "نمونه", "detail": "برای متانول و اتیلن، با یک مظنه خطادار عمدی"},
            {"name": "ظرفیت، حجم و مالکیت", "state": "ثابت", "detail": "قرارداد هر شرکت داخل کتاب، نه سامانه تولید"},
            {"name": "تعرفه، رقیب و برنامه تولید", "state": "فهرست ثابت", "detail": "متن پایش است و از خبر یا ERP خوانده نمی‌شود"},
            {"name": "دفتر کل و ERP", "state": "وصل نیست", "detail": "مسیر دریافت observation آماده است ولی درگاه HTTP و سامانه بیرونی ندارد"},
        ],
        "ingest": {
            "function": "ingest_observations",
            "http": False,
            "record": "series، period، value، source",
            "accepts": "فقط سری و دوره‌ای که از قبل در کتاب هست",
            "rejects": "سری ناشناخته یا دوره ناشناخته",
            "effect": "روی یک رونوشت از کتاب مقدار را می‌نویسد و پرچم کیفیت را دوباره می‌سازد",
        },
        "periods": {
            "count": len(book["periods"]),
            "from": book["periods"][0],
            "to": book["periods"][-1],
        },
        "companies": [
            {
                "name": company["name"],
                "product": company["product"],
                "feedstock": company["feedstock"],
                "product_series": company["product_series"],
                "feed_series": company["feed_series"],
            }
            for company in book["companies"]
        ],
        "series": series,
        "secondary": secondary,
        "quality": quality,
    }
