# InnoInvest Petrochemical — Shasta

این مخزن دو محصول را کنار هم دارد.

## PSCO — پیش‌بینی اسپرد و تخصیص سرمایه

<div dir="rtl">

جانمایی نامه پتروپالاتوس به شرکت سرمایه‌گذاری صنایع پتروشیمی. نام انگلیسی: Petrochemical Spread & Capital Optimizer.

اعداد داخل سامانه نمونه و ساختگی‌اند و صورت مالی یا قیمت قطعی بازار نیستند.

### چهار ماژول

1. یکپارچه‌سازی داده‌های بازار و پایش شرکت‌های سرمایه‌پذیر
2. پیش‌بینی اسپرد، سودآوری و جریان نقدی
3. تحلیل سناریو و ارزیابی ریسک پرتفوی
4. بهینه‌سازی تخصیص سرمایه و زمان‌بندی طرح‌های توسعه

### اجرا

```bash
pip install -r requirements.txt
python -m uvicorn api.server:app --host 127.0.0.1 --port 8077
```

داشبورد: [http://127.0.0.1:8077](http://127.0.0.1:8077)

در ویندوز می‌توان `run.bat` را اجرا کرد. آزمون‌ها با `pytest` اجرا می‌شوند.

- [نیاز کسب‌وکار](docs/psco-BRS.md)
- [نیاز نرم‌افزار](docs/psco-SRS.md)
- [معماری](docs/ARCHITECTURE.md)

</div>

## IIPS — ارزیابی امکان‌سنجی سرمایه‌گذاری

Investment intelligence and feasibility platform for petrochemical megaprojects, at TRL 4.

| Module | What it does |
|---|---|
| Project Catalog | Capacity, CAPEX, feedstock, TRL, region |
| Feasibility Engine | NPV, IRR, discounted payback, ROI |
| Market Data | Deterministic monthly price series |
| Watchlist | Per-investor project tracking |
| Auth & Roles | JWT and role-based access |
| Web Dashboard | React SPA |

```bash
cd backend && npm install && npm start
# http://localhost:4600/api/v1/health

cd frontend && npm install && npm run dev
# http://localhost:5173
```

Lab accounts and the TRL 4 validation steps are in the backend tests and `scripts/validate-trl4.mjs`.

- [Business requirements](docs/BRS.md)
- [Software requirements](docs/SRS.md)
- [Validation report](docs/VALIDATION.md)

Seed data is illustrative and is not investment advice.
