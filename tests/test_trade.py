from psco.demo_data import build_demo
from psco.modules.capital_optimizer import optimize_allocation
from psco.modules.trade import assess_trade


def _by_id(report):
    return {item["id"]: item for item in report["companies"]}


def test_funded_projects_add_feedstock_and_rejected_ones_do_not():
    book = build_demo()
    report = assess_trade(book, optimize_allocation(book))
    rows = _by_id(report)
    methanol = rows["meoh"]
    arom = rows["arom"]
    olefin = rows["olefin"]
    urea = rows["urea"]
    assert methanol["feed_action"] == "buy"
    assert methanol["extra_feed_ton"] == round(32_000 * 0.82, 2)
    assert methanol["extra_sales_ton"] == 32_000
    assert "رفع گلوگاه متانول" in methanol["strategy_names"]
    assert arom["feed_action"] == "buy"
    assert arom["extra_feed_ton"] == round(12_000 * 1.02, 2)
    assert olefin["feed_action"] != "buy"
    assert olefin["extra_feed_ton"] == 0
    assert any("کوره" in name for name in olefin["rejected_names"])
    assert "خوراک اضافه خریده نشود" in olefin["feed_text"]
    assert urea["extra_feed_ton"] == 0
    assert "حجم خوراک را زیاد نمی‌کند" in urea["feed_text"]
    assert all(item["sales_usd"] > item["feed_usd"] for item in report["companies"])
    assert "خرید اضافه مواد خام" in report["headline"]


def test_zero_budget_buys_no_extra_feedstock():
    book = build_demo()
    report = assess_trade(book, optimize_allocation(book, budget_usd=0))
    assert all(item["feed_action"] != "buy" for item in report["companies"])
    assert all(item["extra_feed_ton"] == 0 for item in report["companies"])
