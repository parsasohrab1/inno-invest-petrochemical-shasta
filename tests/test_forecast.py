from psco.modules.market_monitor import period_spread
from psco.modules.spread_forecast import decompose_last_change, forecast_book, holt


def test_holt_horizon_and_flat_series():
    path = holt([10, 10, 10, 10], horizon=4)
    assert len(path) == 4
    assert path[-1] == pytest_approx(10)


def test_decomposition_sums_to_spread_change(tiny_book):
    company = tiny_book["companies"][0]
    cause = decompose_last_change(company, tiny_book)
    delta = period_spread(company, tiny_book["series"], 7) - period_spread(company, tiny_book["series"], 6)
    assert cause["change"] == pytest_approx(delta, abs=0.02)
    assert abs(sum(cause["parts"].values()) - cause["change"]) < 0.05


def test_feed_shock_lowers_forecast_cash(tiny_book):
    base = forecast_book(tiny_book)
    shocked = forecast_book(tiny_book, multipliers={"feed": 1.5})
    assert shocked["portfolio_total"] < base["portfolio_total"]
    assert len(base["portfolio_attributed"]) == 4


def test_halt_hits_only_named_company(demo_book):
    base = forecast_book(demo_book)
    halted = forecast_book(demo_book, halt={"company_id": "olefin", "volume_factor": 0.1})
    base_map = {item["id"]: item["attributed_total"] for item in base["companies"]}
    halt_map = {item["id"]: item["attributed_total"] for item in halted["companies"]}
    assert halt_map["olefin"] < base_map["olefin"]
    assert halt_map["meoh"] == base_map["meoh"]


def pytest_approx(value, abs=1e-6):
    import pytest

    return pytest.approx(value, abs=abs)
