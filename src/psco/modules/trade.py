"""Feedstock purchases and product sales for each investee.

Extra feedstock is recommended only for a development project the capital
allocation has actually funded. A rejected project does not justify buying
more raw material. If the latest spread move is led by a falling product
price, current output should be sold rather than stored.
"""

from __future__ import annotations

from psco.modules.spread_forecast import decompose_last_change

QUARTER_DAYS = 90
TARGET_FEED_DAYS = 45
TARGET_PRODUCT_DAYS = 35


def stock_position(company: dict, feed_ton: float, sales_ton: float) -> dict | None:
    """Days of cover and the tons needed to restore the feedstock target.

    Contract gap is the uncontracted share of this quarter's feedstock, kept
    separate from any extra tons a funded project adds.
    """
    if "feed_inventory_ton" not in company or feed_ton <= 0 or sales_ton <= 0:
        return None
    daily_feed = feed_ton / QUARTER_DAYS
    daily_sales = sales_ton / QUARTER_DAYS
    feed_days = company["feed_inventory_ton"] / daily_feed
    product_days = company.get("product_inventory_ton", 0) / daily_sales
    cover = company.get("contract_cover")
    contract_gap = feed_ton * (1 - cover) if cover is not None else 0.0
    return {
        "feed_days": round(feed_days, 1),
        "product_days": round(product_days, 1),
        "cover_ton": round(max(0.0, (TARGET_FEED_DAYS - feed_days) * daily_feed), 2),
        "contract_gap_ton": round(max(0.0, contract_gap), 2),
        "contract_cover": cover,
        "excess_product_ton": round(max(0.0, company.get("product_inventory_ton", 0) - TARGET_PRODUCT_DAYS * daily_sales), 2),
    }


def _funded_map(allocation: dict) -> dict:
    return {item["id"]: item for item in allocation.get("allocations", [])}


def assess_trade(book: dict, allocation: dict) -> dict:
    series = book["series"]
    last = len(book["periods"]) - 1
    funded = _funded_map(allocation)
    companies = []
    for company in book["companies"]:
        companies.append(_company_trade(company, book, series, last, funded))
    buys = [item for item in companies if item["feed_action"] == "buy"]
    holds = [item for item in companies if item["feed_action"] != "buy"]
    parts = []
    if buys:
        parts.append(
            "خرید اضافه مواد خام: "
            + "؛ ".join(f"{item['feedstock']} برای {item['strategy_names']}" for item in buys)
            + "."
        )
    if holds:
        parts.append(
            "خرید اضافه نشود: "
            + "؛ ".join(item["feedstock"] for item in holds)
            + "."
        )
    sellers = [item for item in companies if item["product_action"] == "sell_down"]
    if sellers:
        parts.append(
            "فروش موجودی محصول به‌خاطر افت قیمت: "
            + "، ".join(item["product"] for item in sellers)
            + "."
        )
    extras = [item for item in companies if item["extra_sales_ton"] > 0]
    if extras:
        parts.append(
            "فروش اضافه پس از راه‌اندازی طرح: "
            + "؛ ".join(f"{item['product']} {item['extra_sales_ton']:,.0f} تن در فصل" for item in extras)
            + "."
        )
    return {
        "companies": companies,
        "buy_count": len(buys),
        "hold_count": len(holds),
        "headline": " ".join(parts),
        "rule": (
            "حجم خرید خوراک از برنامه تولید فعلی به‌علاوه افزایش حجم طرح‌های مصوب می‌آید. "
            "طرح ردشده خوراک اضافه نمی‌گیرد. اگر افت قیمت محصول محرک غالب باشد، موجودی فروخته می‌شود. "
            f"هدف پوشش خوراک {TARGET_FEED_DAYS:.0f} روز و پوشش محصول {TARGET_PRODUCT_DAYS:.0f} روز است."
        ),
    }


def _company_trade(company: dict, book: dict, series: dict, last: int, funded: dict) -> dict:
    cause = decompose_last_change(company, book)
    product_price = series[company["product_series"]][last]
    feed_price = series[company["feed_series"]][last]
    sales_ton = company["volume_ton_q"]
    feed_ton = sales_ton * company["feed_factor"]
    adopted = []
    rejected = []
    extra_sales = 0.0
    for option in book.get("options", []):
        if option.get("company_id") != company["id"] or option.get("kind") != "development":
            continue
        choice = funded.get(option["id"])
        fraction = choice["fraction"] if choice else 0.0
        if fraction > 0:
            adopted.append(option["name"])
            extra_sales += option.get("volume_uplift_ton_q", 0) * fraction
        else:
            rejected.append(option["name"])
    extra_feed = extra_sales * company["feed_factor"]
    price_drop = cause["dominant_driver"] == "قیمت محصول" and cause["change"] < 0
    feed_pressure = cause["dominant_driver"] == "خوراک" and cause["change"] < 0

    if extra_feed > 0:
        feed_action = "buy"
        when = "برای دوره پس از ساخت"
        feed_text = (
            f"خرید اضافه {company['feedstock']}: {extra_feed:,.0f} تن در فصل {when}، "
            f"به خاطر {' و '.join(adopted)}. "
            f"برنامه جاری {feed_ton:,.0f} تن جدا می‌ماند."
        )
    elif feed_pressure:
        feed_action = "cover"
        feed_text = (
            f"فشار {company['feedstock']} غالب است. خرید جاری {feed_ton:,.0f} تن پوشش شود و زیاد نشود."
        )
    else:
        feed_action = "hold"
        feed_text = f"خرید {company['feedstock']} در حد برنامه تولید، {feed_ton:,.0f} تن در فصل، بماند."
    if adopted and extra_feed == 0:
        feed_text += f" استراتژی مصوب ({' و '.join(adopted)}) حجم خوراک را زیاد نمی‌کند."
    if rejected:
        feed_text += f" برای طرح ردشده ({'؛ '.join(rejected)}) خوراک اضافه خریده نشود."

    position = stock_position(company, feed_ton, sales_ton)
    if position and position["cover_ton"] > 0:
        feed_text += (
            f" پوشش خوراک {position['feed_days']:.0f} روز است و تا {TARGET_FEED_DAYS:.0f} روز، "
            f"{position['cover_ton']:,.0f} تن کم است."
        )
    if position and position["contract_gap_ton"] > 0:
        feed_text += (
            f" {position['contract_gap_ton']:,.0f} تن از خرید همین فصل هنوز قرارداد ندارد."
        )

    if price_drop:
        product_action = "sell_down"
        product_text = (
            f"فروش {company['product']}: موجودی انبار عرضه شود و تولید جاری {sales_ton:,.0f} تن ذخیره نشود."
        )
    else:
        product_action = "steady"
        product_text = f"فروش {company['product']} در حد برنامه جاری {sales_ton:,.0f} تن بماند."
    if extra_sales > 0:
        product_text += f" پس از راه‌اندازی، {extra_sales:,.0f} تن فروش اضافه در هر فصل برنامه‌ریزی شود."
    if price_drop and position and position["excess_product_ton"] > 0:
        product_text += (
            f" حدود {position['excess_product_ton']:,.0f} تن موجودی بالاتر از "
            f"{TARGET_PRODUCT_DAYS:.0f} روز پوشش است و باید فروخته شود."
        )

    return {
        "id": company["id"],
        "name": company["name"],
        "product": company["product"],
        "feedstock": company["feedstock"],
        "feed_ton": round(feed_ton, 2),
        "feed_price": round(feed_price, 2),
        "feed_usd": round(feed_price * feed_ton, 2),
        "sales_ton": round(sales_ton, 2),
        "product_price": round(product_price, 2),
        "sales_usd": round(product_price * sales_ton, 2),
        "extra_feed_ton": round(extra_feed, 2),
        "extra_sales_ton": round(extra_sales, 2),
        "feed_action": feed_action,
        "product_action": product_action,
        "strategy_names": " و ".join(adopted) if adopted else "بدون طرح مصوب",
        "rejected_names": rejected,
        "feed_text": feed_text,
        "product_text": product_text,
        "dominant_driver": cause["dominant_driver"],
        "feed_days": None if position is None else position["feed_days"],
        "product_days": None if position is None else position["product_days"],
        "cover_ton": 0 if position is None else position["cover_ton"],
        "contract_gap_ton": 0 if position is None else position["contract_gap_ton"],
        "excess_product_ton": 0 if position is None else position["excess_product_ton"],
    }
