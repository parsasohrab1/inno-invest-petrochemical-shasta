from psco.benchmark import assess_benchmark
from psco.demo_data import build_demo
from psco.modules.capital_optimizer import optimize_allocation
from psco.modules.trade import assess_trade
from psco.service import decision_package


def test_outlook_band_orders_price_shock():
    report = assess_benchmark(build_demo())
    outlook = report["outlook"]
    assert outlook["horizon"] == 8
    assert len(outlook["base"]) == 8
    assert outlook["bear_total"] < outlook["base_total"] < outlook["bull_total"]
    assert report["score"] > 2
    brands = {item["brand"] for item in report["peers"]}
    assert {"ICIS", "Argus Media", "AspenTech", "Honeywell"} <= brands
    assert any(not item["closed"] for item in report["criteria"])


def test_inventory_cover_is_separate_from_funded_feedstock():
    book = build_demo()
    report = assess_trade(book, optimize_allocation(book))
    rows = {item["id"]: item for item in report["companies"]}
    methanol = rows["meoh"]
    olefin = rows["olefin"]
    urea = rows["urea"]
    assert methanol["cover_ton"] > 0
    assert methanol["contract_gap_ton"] > 0
    assert methanol["extra_feed_ton"] == round(32_000 * 0.82, 2)
    assert olefin["cover_ton"] == 0
    assert olefin["extra_feed_ton"] == 0
    assert urea["excess_product_ton"] > 0
    assert "باید فروخته شود" in urea["product_text"]
    assert "قرارداد ندارد" in methanol["feed_text"]


def test_package_carries_benchmark_and_page_names_it():
    package = decision_package()
    assert package["benchmark"]["outlook"]["horizon"] == 8
    assert package["forecast"]["horizon"] == 4
    from fastapi.testclient import TestClient
    from api.server import app

    page = TestClient(app).get("/")
    assert "بنچ‌مارک جهانی" in page.text
    assert "هشت فصل" in page.text
