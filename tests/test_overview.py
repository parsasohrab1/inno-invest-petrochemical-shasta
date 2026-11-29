from fastapi.testclient import TestClient

from api.server import app
from psco.demo_data import build_demo
from psco.live import pulse_book
from psco.modules.market_monitor import company_rows

client = TestClient(app)


def test_each_sample_company_has_a_bounded_share_quote():
    book = build_demo()
    rows = company_rows(book)
    assert all(row["share"] is None or row["share"]["sample"] for row in rows)
    pulsed = company_rows(pulse_book(book, step=6))
    for company, row in zip(book["companies"], pulsed):
        quote = row["share"]
        assert quote["ticker"].startswith("نمونه-")
        assert quote["sample"] is True
        assert abs(quote["price_irr"] - company["share_price_irr"]) / company["share_price_irr"] < 0.06
        assert quote["stake_value_irr"] > 0
    assert pulsed[0]["share"]["price_irr"] != company_rows(pulse_book(book, step=9))[0]["share"]["price_irr"]


def test_company_without_a_listing_has_no_quote():
    book = build_demo()
    for company in book["companies"]:
        company.pop("share_price_irr")
    assert all(row["share"] is None for row in company_rows(book))


def test_overview_lists_stake_spread_and_sample_price():
    page = client.get("/")
    assert page.status_code == 200
    assert "شرکت‌های زیرمجموعه" in page.text
    assert "قیمت سهم نمونه" in page.text
    assert "از تابلو بورس خوانده نمی‌شود" in page.text
    assert "تصمیم کمیته، سه‌بعدی" in page.text
    assert "محرک اسپرد، سه‌بعدی" in page.text
    body = client.get("/api/package", params={"live": 1}).json()
    assert len(body["market"]["companies"]) == 4
    assert all(item["share"]["sample"] for item in body["market"]["companies"])
