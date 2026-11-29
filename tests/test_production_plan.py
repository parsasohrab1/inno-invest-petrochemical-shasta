from psco.demo_data import build_demo
from psco.modules.production_plan import assess_production, linprog_max
from psco.service import decision_package


def test_simplex_respects_a_binding_capacity():
    solution, shadow = linprog_max([1.0], [[1.0]], [3.0])
    assert solution == [3.0]
    assert shadow[0] == pytest_approx(1.0)

    solution, shadow = linprog_max([3.0, 2.0], [[1.0, 1.0], [1.0, 0.0], [0.0, 1.0]], [4.0, 2.0, 3.0])
    assert solution[0] == pytest_approx(2.0)
    assert solution[1] == pytest_approx(2.0)
    assert shadow[1] == pytest_approx(1.0)


def test_plan_beats_current_slate_and_obeys_capacity():
    plan = assess_production(build_demo())
    assert plan["uplift"] > 0
    assert plan["margin"] > plan["current_margin"]
    assert all(unit["used"] <= unit["capacity"] + 1 for unit in plan["units"])
    modes = {item["id"]: item for item in plan["modes"]}
    assert modes["crack-naphtha"]["margin_per_ton"] < 0
    assert modes["crack-naphtha"]["optimal_ton"] == 0
    assert modes["reform-px"]["optimal_ton"] > modes["reform-bz"]["optimal_ton"]
    assert any(unit["binding"] and unit["shadow"] > 0 for unit in plan["units"])
    methanol = next(item for item in plan["projects"] if item["id"] == "meoh-debottleneck")
    assert methanol["uplift_q"] > 0
    assert plan["projects"][0]["rank"] == 1


def test_package_and_page_include_the_planning_tab():
    package = decision_package()
    assert package["production"]["title"] == "بهینه‌سازی برنامه‌ریزی تولید"
    assert package["production"]["feeds"]
    assert package["production"]["products"]
    from fastapi.testclient import TestClient
    from api.server import app

    page = TestClient(app).get("/")
    assert "بهینه‌سازی برنامه‌ریزی تولید" in page.text
    assert "ترکیب خوراک" in page.text
    assert "اولویت سرمایه" in page.text


def pytest_approx(value, abs=1e-6):
    import pytest

    return pytest.approx(value, abs=abs)
