from copy import deepcopy

from fastapi.testclient import TestClient

from api.server import BOOK, app
from psco.demo_data import build_demo
from psco.live import pulse_book
from psco.modules.market_monitor import period_spread

client = TestClient(app)


def test_pulse_moves_latest_prices_without_touching_the_book():
    original = build_demo()
    before = deepcopy(original["series"]["methanol"])
    first = pulse_book(original, step=3)
    second = pulse_book(original, step=4)
    assert original["series"]["methanol"] == before
    assert first["series"]["methanol"][:-1] == before[:-1]
    assert first["series"]["methanol"][-1] != second["series"]["methanol"][-1]
    assert first["live"]["labels"][-1] == "اکنون"
    assert len(first["live"]["spreads"]["meoh"]) == 12


def test_live_package_reports_a_moving_monitor():
    response = client.get("/api/package", params={"live": 1, "budget_usd": 25000000})
    assert response.status_code == 200
    body = response.json()
    assert body["live"]["active"] is True
    assert body["live"]["synthetic"] is True
    company = body["market"]["companies"][0]
    assert company["history"][-1] == company["spread_last"]
    assert body["market"]["periods"][-1] == "اکنون"
    quiet = client.get("/api/package", params={"budget_usd": 25000000})
    assert "live" not in quiet.json()
    assert quiet.json()["market"]["companies"][0]["spread_last"] == round(
        period_spread(BOOK["companies"][0], BOOK["series"], len(BOOK["periods"]) - 1),
        2,
    )
