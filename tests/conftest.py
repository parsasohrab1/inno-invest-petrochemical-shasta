import pytest

from psco.demo_data import build_demo


@pytest.fixture()
def tiny_book():
    return {
        "disclaimer": "fixture",
        "periods": ["q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8"],
        "series": {
            "product": [100, 102, 101, 104, 106, 105, 108, 110],
            "feed": [40, 40, 41, 42, 42, 43, 44, 45],
            "energy": [100, 100, 101, 102, 100, 101, 102, 103],
            "freight": [100, 100, 100, 101, 101, 102, 102, 103],
            "fx": [500000, 505000, 510000, 515000, 520000, 525000, 530000, 535000],
        },
        "secondary": {
            "product": [100, 102, 101, 104, 130, 105, 108, 110],
        },
        "stale_freight_quote": [10, 11, 12, 13, 14, 15, 15, 15],
        "fx_link": {"feed": 0.35, "freight": 0.6, "energy": 0.2},
        "companies": [
            {
                "id": "c1",
                "name": "شرکت نمونه",
                "product": "محصول",
                "feedstock": "خوراک",
                "product_series": "product",
                "feed_series": "feed",
                "feed_factor": 1.0,
                "energy_usd_per_ton": 10,
                "freight_usd_per_ton": 5,
                "volume_ton_q": 1000,
                "capacity_ton_q": 1200,
                "fixed_opex_usd_q": 20000,
                "ownership": 0.5,
            }
        ],
        "options": [
            {
                "id": "weak",
                "kind": "development",
                "company_id": "c1",
                "name": "طرح کم‌بازده",
                "capex_usd": 500_000,
                "build_quarters": 4,
                "volume_uplift_ton_q": 10,
                "spread_uplift_usd": 0,
                "freight_save_usd_per_ton": 0,
                "ownership_delta": 0,
                "risk": 0.4,
                "delay_choices": [0, 2],
            },
            {
                "id": "strong",
                "kind": "development",
                "company_id": "c1",
                "name": "طرح پربازده",
                "capex_usd": 10_000,
                "build_quarters": 1,
                "volume_uplift_ton_q": 5000,
                "spread_uplift_usd": 0,
                "freight_save_usd_per_ton": 0,
                "ownership_delta": 0,
                "risk": 0.1,
                "delay_choices": [0, 2],
            },
        ],
        "watchlist": [{"kind": "تعرفه", "title": "تعرفه نمونه", "impact": "کم", "chain": "محصول", "status": "در پایش"}],
    }


@pytest.fixture()
def demo_book():
    return build_demo()
