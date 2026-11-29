import pytest

from psco.modules.market_monitor import ingest_observations, market_snapshot, period_spread


def test_spread_identity(tiny_book):
    company = tiny_book["companies"][0]
    series = tiny_book["series"]
    spread = period_spread(company, series, 7)
    expected = 110 - 45 * 1.0 - 10 * 1.03 - 5 * 1.03
    assert spread == pytest.approx(expected)


def test_feed_increase_cuts_spread(tiny_book):
    company = tiny_book["companies"][0]
    base = period_spread(company, tiny_book["series"], 7)
    shocked = period_spread(company, tiny_book["series"], 7, {"feed": 1.25})
    assert shocked < base


def test_flags_discrepancy_and_stale_quote(tiny_book):
    quality = market_snapshot(tiny_book)["quality"]
    kinds = {flag["kind"] for flag in quality["flags"]}
    assert "discrepancy" in kinds
    assert "stale" in kinds


def test_ingest_rejects_unknown_series(tiny_book):
    updated = ingest_observations(
        tiny_book,
        [
            {"series": "product", "period": "q8", "value": 112, "source": "primary"},
            {"series": "missing", "period": "q8", "value": 1, "source": "primary"},
        ],
    )
    assert updated["series"]["product"][-1] == 112
    assert updated["quality"]["accepted"] == 1
    assert updated["quality"]["rejected"][0]["reason"] == "سری ناشناخته"


def test_utilization_and_investable_profit(tiny_book):
    row = market_snapshot(tiny_book)["companies"][0]
    assert row["utilization"] == round(1000 / 1200, 4)
    assert row["investable_profit"] == max(row["attributed_ocf"], 0)
