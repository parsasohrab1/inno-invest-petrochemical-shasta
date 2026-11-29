import pytest

from psco.modules.capital_optimizer import optimize_allocation


def test_budget_is_respected(tiny_book):
    result = optimize_allocation(tiny_book, budget_usd=8_000)
    assert result["spent"] <= 8_000 + 1e-6
    assert result["reserve"] == pytest.approx(8_000 - result["spent"])
    assert all(0 <= item["fraction"] <= 1 for item in result["allocations"])


def test_zero_budget_funds_nothing(tiny_book):
    result = optimize_allocation(tiny_book, budget_usd=0)
    assert result["spent"] == 0
    assert all(item["fraction"] == 0 for item in result["allocations"])


def test_large_budget_funds_positive_project_and_skips_weak_one(tiny_book):
    result = optimize_allocation(tiny_book, budget_usd=1_000_000)
    chosen = {item["id"]: item for item in result["allocations"]}
    assert chosen["strong"]["fraction"] == 1
    assert chosen["weak"]["fraction"] == 0
    assert chosen["strong"]["npv_full"] > 0
    assert result["alternatives"][0]["id"] == "strong"


def test_negative_budget_is_rejected(tiny_book):
    with pytest.raises(ValueError):
        optimize_allocation(tiny_book, budget_usd=-1)


def test_demo_mix_stays_inside_default_budget(demo_book):
    result = optimize_allocation(demo_book, budget_usd=25_000_000)
    assert result["spent"] <= 25_000_000 + 1e-6
    assert result["reserve"] >= 0
    funded = [item for item in result["allocations"] if item["fraction"] > 0]
    assert funded
    assert all(item["delay_quarters"] in (0, 2) for item in result["allocations"])
