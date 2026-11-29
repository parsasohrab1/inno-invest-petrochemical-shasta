from fastapi.testclient import TestClient

from api.server import app
from psco.demo_data import build_demo
from psco.modules.turnaround import assess_turnaround

client = TestClient(app)


def _book(volume, capacity, fixed, options=None):
    level = [80] * 8
    feed = [40] * 8
    return {
        "disclaimer": "fixture",
        "periods": [f"q{i}" for i in range(8)],
        "series": {
            "product": level,
            "feed": feed,
            "energy": [100] * 8,
            "freight": [100] * 8,
            "fx": [500000] * 8,
        },
        "fx_link": {"feed": 0.0, "freight": 0.0, "energy": 0.0},
        "companies": [
            {
                "id": "loss",
                "name": "پتروشیمی زیان‌ده",
                "product": "محصول",
                "feedstock": "خوراک",
                "product_series": "product",
                "feed_series": "feed",
                "feed_factor": 1.0,
                "energy_usd_per_ton": 0,
                "freight_usd_per_ton": 0,
                "volume_ton_q": volume,
                "capacity_ton_q": capacity,
                "fixed_opex_usd_q": fixed,
                "ownership": 0.4,
            }
        ],
        "options": options or [],
    }


def test_demo_companies_are_profitable_so_no_stake_is_sold():
    report = assess_turnaround(build_demo())
    assert report["loss_count"] == 0
    assert report["sell_count"] == 0
    assert all(item["verdict"] == "profitable" for item in report["companies"])
    assert "هیچ شرکت زیان‌ده" in report["headline"]
    package = client.get("/api/package").json()
    assert package["turnaround"]["loss_count"] == 0


def test_spare_capacity_revives_a_loss_maker_without_a_sale():
    report = assess_turnaround(_book(volume=1000, capacity=2000, fixed=50_000))
    company = report["companies"][0]
    assert company["verdict"] == "revive"
    assert company["actions"][0]["lever"] == "volume"
    assert "واگذاری" not in company["path"]


def test_unsavable_loss_recommends_selling_the_stake_without_a_price():
    report = assess_turnaround(_book(volume=1000, capacity=1000, fixed=50_000))
    company = report["companies"][0]
    assert company["verdict"] == "sell"
    assert company["shortfall_usd"] > 0
    assert "واگذاری سهم 40 درصد" in company["path"]
    assert "قیمت فروش سهم را ندارد" in company["path"]


def test_one_positive_project_can_revive_when_operating_levers_fall_short():
    option = {
        "id": "yield",
        "kind": "development",
        "company_id": "loss",
        "name": "افزایش بازده",
        "capex_usd": 5_000,
        "build_quarters": 1,
        "volume_uplift_ton_q": 0,
        "spread_uplift_usd": 40,
        "freight_save_usd_per_ton": 0,
        "ownership_delta": 0,
        "risk": 0.1,
        "delay_choices": [0],
    }
    report = assess_turnaround(_book(volume=1000, capacity=1000, fixed=80_000, options=[option]))
    company = report["companies"][0]
    assert company["verdict"] == "revive"
    assert any(item["lever"] == "project" for item in company["actions"])
