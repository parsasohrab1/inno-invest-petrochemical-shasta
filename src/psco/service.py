"""Decision package that places the letter's four modules on one screen."""

from __future__ import annotations

from psco.benchmark import assess_benchmark
from psco.demo_data import build_demo
from psco.modules.capital_optimizer import optimize_allocation
from psco.modules.market_monitor import market_snapshot
from psco.modules.production_plan import assess_production
from psco.modules.scenario_risk import assess_risk
from psco.modules.spread_forecast import forecast_book
from psco.modules.turnaround import assess_turnaround
from psco.modules.trade import assess_trade

LETTER = {
    "date": "1405/08/24",
    "annex_no": "1405-08-20-08",
    "to": "محمدحسین صابر، مدیرعامل شرکت سرمایه‌گذاری صنایع پتروشیمی",
    "subject": "اعلام آمادگی پیاده‌سازی محصول هوشمند و سازوکار اعتبار مالیاتی",
    "product_fa": "سامانه هوشمند پیش‌بینی اسپرد محصولات پتروشیمی و بهینه‌سازی تخصیص سرمایه",
    "product_en": "Petrochemical Spread & Capital Optimizer",
    "acronym": "PSCO",
}

OUTCOMES = [
    {
        "id": "forward",
        "text": "گذار از گزارش گذشته‌نگر به پیش‌بینی اسپرد و تصمیم مبتنی بر سناریو",
        "module": "forecast",
    },
    {
        "id": "integrate",
        "text": "یکپارچه‌سازی داده بازار، عملیات و مالی شرکت‌های سرمایه‌پذیر",
        "module": "market",
    },
    {
        "id": "cashflow",
        "text": "پیش‌بینی سودآوری و جریان نقدی شرکت‌های تابعه در شرایط مختلف بازار",
        "module": "forecast",
    },
    {
        "id": "risk",
        "text": "شناسایی ریسک‌های اصلی پرتفوی و ارزیابی اثر ترکیبی آن‌ها",
        "module": "risk",
    },
    {
        "id": "allocate",
        "text": "بهینه‌سازی تخصیص سرمایه و زمان‌بندی پروژه‌های توسعه‌ای",
        "module": "allocation",
    },
    {
        "id": "speed",
        "text": "افزایش سرعت و دقت تصمیم مدیریت ارشد سرمایه‌گذاری",
        "module": "allocation",
    },
    {
        "id": "advisor",
        "text": "تصمیم‌یار مدیران با پیش‌بینی، تحلیل علت و اقدام اصلاحی",
        "module": "forecast",
    },
    {
        "id": "method",
        "text": "روش بومی و مدون پیش‌بینی اسپرد و بهینه‌سازی تخصیص سرمایه",
        "module": "market",
    },
    {
        "id": "rd",
        "text": "زیرساخت توسعه داخلی و شبیه‌سازی اثر بازار و برنامه تولید",
        "module": "risk",
    },
]

TAX_CREDIT = {
    "basis": "بند «ب» ماده ۱۱ قانون جهش تولید دانش‌بنیان",
    "registry": "https://etebar14.ir",
    "approver": "معاونت علمی و فناوری ریاست جمهوری",
    "eligible_costs": [
        "خرید ماشین‌آلات و تجهیزات",
        "هزینه‌های نیروی انسانی",
        "خرید مواد اولیه، اجزا و قطعات",
        "هزینه آزمون‌ها و تست‌ها",
    ],
    "conditions": [
        "طرح نظام‌مند، نوآورانه و فناورانه باشد.",
        "خروجی مشخص، مانند تولید محصول یا بهبود فرآیند، داشته باشد.",
        "نیازهای مطرح‌شده برای پیاده‌سازی از پیش طرح شده باشد.",
    ],
}

FUEL_CERTIFICATE = {
    "title": "گواهی کاهش مصرف سوخت",
    "legal_name": "گواهی صرفه‌جویی انرژی",
    "venue": "بورس انرژی ایران",
    "not_on": "فرابورس",
    "approved": "۲۶ اسفند ۱۳۹۹، شورای عالی بورس و اوراق بهادار",
    "summary": (
        "اگر طرحی مصرف سوخت را کم کند، پس از اندازه‌گیری خط مبنا و صحت‌سنجی، "
        "گواهی صرفه‌جویی انرژی به سرمایه‌گذار داده می‌شود. فروش این گواهی در بورس انرژی ایران است "
        "و در فرابورس معامله نمی‌شود. دارنده می‌تواند گواهی را بفروشد یا تحویل فیزیکی حامل انرژی را بخواهد."
    ),
    "kinds": [
        {
            "name": "محقق‌شده",
            "text": "طرح اجرا شده و صرفه‌جویی اندازه‌گیری شده است. دارایی پایه همان سوخت یا حامل انرژی است و گواهی در بازار ثانویه بورس انرژی فروخته می‌شود.",
        },
        {
            "name": "تأمین مالی",
            "text": "ناشر، مانند شرکت ملی گاز یا توانیر، اوراق را بر مبنای بیع سلف می‌فروشد و وجوه را فقط برای همان طرح صرفه‌جویی خرج می‌کند.",
        },
    ],
    "steps": [
        "طرح پیش از اجرا به کمیسیون صرفه‌جویی انرژی می‌رود و مصرف پایه اندازه‌گیری می‌شود.",
        "پس از اجرا، مصرف دوباره اندازه‌گیری و صحت‌سنجی می‌شود.",
        "به اندازه سوخت صرفه‌جویی‌شده، گواهی محقق‌شده صادر و به سرمایه‌گذار منتقل می‌شود.",
        "گواهی در بورس انرژی فروخته می‌شود، یا دارنده واجد شرایط تحویل فیزیکی حامل را درخواست می‌کند.",
    ],
    "carriers": [
        "برق و گاز اکنون در بورس انرژی معامله می‌شوند.",
        "گواهی نفت‌گاز (گازوئیل) در شهریور ۱۴۰۴ پذیرش شده و نماد صنفتگاز برای آن معرفی شده است. اندازه هر قرارداد یک لیتر است.",
    ],
    "limit": "حجم و قیمت فروش گواهی در این داشبورد حساب نمی‌شود، چون به اندازه‌گیری مستقل طرح وصل است.",
}


def decision_package(book: dict | None = None, budget_usd: float = 25_000_000, risk_aversion: float = 0.15) -> dict:
    source = book if book is not None else build_demo()
    market = market_snapshot(source)
    forecast = forecast_book(source)
    risk = assess_risk(source)
    allocation = optimize_allocation(source, budget_usd=budget_usd, risk_aversion=risk_aversion)
    turnaround = assess_turnaround(source)
    modules = [
        {"id": market["id"], "title": market["title"]},
        {"id": forecast["id"], "title": forecast["title"]},
        {"id": risk["id"], "title": risk["title"]},
        {"id": allocation["id"], "title": allocation["title"]},
    ]
    package = {
        "letter": LETTER,
        "disclaimer": source["disclaimer"],
        "modules": modules,
        "outcomes": OUTCOMES,
        "tax_credit": TAX_CREDIT,
        "fuel_certificate": FUEL_CERTIFICATE,
        "market": market,
        "forecast": forecast,
        "risk": risk,
        "allocation": allocation,
        "turnaround": turnaround,
        "trade": assess_trade(source, allocation),
        "benchmark": assess_benchmark(source),
        "production": assess_production(source),
    }
    live = source.get("live")
    if live:
        package["live"] = {
            "active": True,
            "synthetic": True,
            "step": live["step"],
            "interval_seconds": live["interval_seconds"],
        }
    return package
