"""Stack, algorithms and the latest measured test coverage."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COVERAGE_PATH = ROOT / "reports" / "coverage.json"

STACK = [
    {"layer": "محاسبه", "name": "Python 3.10", "role": "چهار ماژول عددی، بدون کتابخانه یادگیری ماشین"},
    {"layer": "خدمت", "name": "FastAPI و Pydantic", "role": "رابط تصمیم، سناریو و تخصیص"},
    {"layer": "اجرا", "name": "Uvicorn", "role": "سرویس محلی داشبورد"},
    {"layer": "نمایش", "name": "HTML، CSS و Canvas", "role": "نمودار توصیفی راست‌به‌چپ، بدون کتابخانه نمودار"},
    {"layer": "آزمون", "name": "pytest و pytest-cov", "role": "آزمون واحد و پوشش دستورها"},
]

ALGORITHMS = [
    {
        "id": "spread-identity",
        "module": "پایش بازار",
        "name": "اتحاد اسپرد",
        "formula": "قیمت محصول − خوراک × ضریب مصرف − انرژی × شاخص − حمل × شاخص",
        "detail": "جریان نقدی عملیاتی تقریبی برابر است با اسپرد ضربدر حجم، منهای هزینه ثابت. سود قابل سرمایه‌گذاری بخش مثبت همین جریان ضربدر سهم مالکیت است.",
    },
    {
        "id": "quality",
        "module": "پایش بازار",
        "name": "کنترل کیفیت داده",
        "formula": "اختلاف نسبی دو منبع بیش از ۸٪؛ سه مشاهده پایانیِ برابر",
        "detail": "مشاهده با سری یا دوره ناشناخته رد می‌شود و وارد محاسبه اسپرد نمی‌شود.",
    },
    {
        "id": "holt",
        "module": "پیش‌بینی",
        "name": "هموارسازی نمایی خطی هولت",
        "formula": "سطح تازه = ۰٫۵ × مشاهده + ۰٫۵ × (سطح + روند)؛ روند تازه = ۰٫۳ × تغییر سطح + ۰٫۷ × روند",
        "detail": "مسیر خوراک، محصول، انرژی، حمل و ارز برای چهار فصل ساخته می‌شود. اسپرد دوباره از اتحاد بازار حساب می‌شود تا شوک خوراک نتواند اسپرد را بالا ببرد.",
    },
    {
        "id": "fx-pass",
        "module": "پیش‌بینی",
        "name": "گذر نرخ ارز به بهای تمام‌شده",
        "formula": "(۱ − سهم ارزی) + سهم ارزی × ضریب ارز",
        "detail": "سهم ارزی خوراک ۰٫۳۵، انرژی ۰٫۲۰ و حمل ۰٫۶۰ است. معادل ریالی سود منتسب جداگانه با نرخ نمونه ضرب می‌شود.",
    },
    {
        "id": "decompose",
        "module": "پیش‌بینی",
        "name": "تجزیه جمع‌پذیر تغییر اسپرد",
        "formula": "Δقیمت + Δخوراک + Δانرژی + Δحمل = Δاسپرد",
        "detail": "محرکی که بیشترین سهم منفی را دارد، اقدام اصلاحی همان شرکت را تعیین می‌کند.",
    },
    {
        "id": "scenarios",
        "module": "ریسک",
        "name": "سناریو و حساسیت تفاضل محدود",
        "formula": "اثر = سود سناریو − سود پایه؛ حساسیت با افزایش ۱۰٪ هر محرک",
        "detail": "سناریوها قیمت، خوراک، ارز، محدودیت فروش و حمل، توقف تولید، تأخیر و اثر ترکیبی را می‌پوشانند.",
    },
    {
        "id": "risk-stats",
        "module": "ریسک",
        "name": "نوسان نمونه‌ای و تمرکز هرفیندال",
        "formula": "انحراف معیار با مخرج n−۱؛ HHI = جمع مربع سهم سود مثبت",
        "detail": "بدترین سناریوی نام‌گذاری‌شده به‌عنوان آزمون تنش گزارش می‌شود.",
    },
    {
        "id": "npv",
        "module": "تخصیص",
        "name": "ارزش فعلی تنزیل‌شده",
        "formula": "نرخ ۲٫۵٪ در هر فصل، افق ۱۲ فصل؛ شروع صفر یا دو فصل، هر کدام ارزش بالاتری بدهد",
        "detail": "هزینه در فصل شروع کسر می‌شود و منافع بعد از پایان ساخت می‌آید. افزایش سهم از سود عملیاتی شرکت سهم می‌گیرد، نه از افزایش حجم.",
    },
    {
        "id": "production-lp",
        "module": "برنامه تولید",
        "name": "برنامه‌ریزی خطی خوراک و سبد",
        "formula": "بیشینه حاشیه، با Ax ≤ b و x ≥ ۰؛ سیمپلکس با قاعده بلند",
        "detail": "حاشیه هر حالت تولید از قیمت محصول، قیمت خوراک، انرژی و حمل ساخته می‌شود. ظرفیت دستگاه و سقف خوراک قید هستند. اولویت سرمایه از حل دوباره با ظرفیت اضافه‌شده می‌آید.",
    },
    {
        "id": "grid",
        "module": "تخصیص",
        "name": "جست‌وجوی شبکه‌ای بودجه",
        "formula": "گام ۲۵٪؛ هدف = ارزش فعلی − ۰٫۱۵ × (سهم × هزینه × ریسک)² / یک میلیون",
        "detail": "فقط ترکیب‌هایی که جمع هزینه‌شان از بودجه بیشتر نیست بررسی می‌شوند. مانده بودجه ذخیره نگهداشت است.",
    },
]

LABELS = {
    "server.py": "رابط وب",
    "demo_data.py": "داده نمونه",
    "capital_optimizer.py": "تخصیص سرمایه",
    "market_monitor.py": "پایش بازار",
    "scenario_risk.py": "سناریو و ریسک",
    "spread_forecast.py": "پیش‌بینی اسپرد",
    "service.py": "بسته تصمیم",
    "technology.py": "فناوری و پوشش",
    "live.py": "پایش لحظه‌ای",
    "turnaround.py": "احیا یا واگذاری",
    "trade.py": "خرید خوراک و فروش",
    "benchmark.py": "بنچ‌مارک",
    "production_plan.py": "برنامه تولید",
}


def count_tests() -> int:
    total = 0
    for path in sorted((ROOT / "tests").glob("test_*.py")):
        total += len(re.findall(r"^def test_", path.read_text(encoding="utf-8"), re.MULTILINE))
    return total


def load_coverage() -> dict:
    if not COVERAGE_PATH.exists():
        return {
            "available": False,
            "percent": None,
            "statements": 0,
            "covered": 0,
            "missing": 0,
            "files": [],
            "source": "گزارش پوشش هنوز ساخته نشده است. pytest --cov را اجرا کنید.",
        }
    raw = json.loads(COVERAGE_PATH.read_text(encoding="utf-8"))
    totals = raw["totals"]
    files = []
    for name, payload in raw["files"].items():
        summary = payload["summary"]
        filename = Path(name).name
        if summary["num_statements"] < 10:
            continue
        files.append(
            {
                "file": filename,
                "label": LABELS.get(filename, filename),
                "percent": round(summary["percent_covered"], 1),
                "statements": summary["num_statements"],
                "missing": summary["missing_lines"],
            }
        )
    files.sort(key=lambda item: item["percent"])
    return {
        "available": True,
        "percent": round(totals["percent_covered"], 1),
        "statements": totals["num_statements"],
        "covered": totals["covered_lines"],
        "missing": totals["missing_lines"],
        "files": files,
        "source": "reports/coverage.json از آخرین اجرای pytest --cov",
    }


def technology_profile() -> dict:
    return {
        "stack": STACK,
        "algorithms": ALGORITHMS,
        "tests": count_tests(),
        "coverage": load_coverage(),
    }
