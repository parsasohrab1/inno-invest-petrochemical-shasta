from psco.modules.scenario_risk import assess_risk


def _by_id(report):
    return {item["id"]: item for item in report["scenarios"]}


def test_named_shocks_reduce_portfolio(tiny_book):
    report = assess_risk(tiny_book)
    scenarios = _by_id(report)
    base = scenarios["base"]["portfolio_total"]
    assert scenarios["feed_shock"]["portfolio_total"] < base
    assert scenarios["price_down"]["portfolio_total"] < base
    assert scenarios["sanctions"]["portfolio_total"] < base
    assert scenarios["combined"]["portfolio_total"] < scenarios["feed_shock"]["portfolio_total"]
    assert report["recommendations"]


def test_fx_jump_changes_irr_translation(demo_book):
    report = assess_risk(demo_book)
    scenarios = _by_id(report)
    assert scenarios["fx_jump"]["delta_vs_base"] != 0
    assert {item["id"] for item in report["scenarios"]} >= {
        "base",
        "price_down",
        "feed_shock",
        "fx_jump",
        "sanctions",
        "halt",
        "delay",
        "combined",
    }


def test_custom_scenario_is_attached(tiny_book):
    custom = {
        "id": "custom",
        "name": "خوراک شدید",
        "family": "سفارشی",
        "multipliers": {"feed": 1.8},
        "volume_factor": 1.0,
        "halt": None,
    }
    report = assess_risk(tiny_book, extra=custom)
    scenarios = _by_id(report)
    assert scenarios["custom"]["portfolio_total"] < scenarios["base"]["portfolio_total"]
