from fastapi.testclient import TestClient

from api.server import app
from psco.service import OUTCOMES, decision_package

client = TestClient(app)


def test_letter_modules_and_outcomes():
    package = decision_package()
    assert [item["id"] for item in package["modules"]] == ["market", "forecast", "risk", "allocation"]
    assert len(package["outcomes"]) == len(OUTCOMES) == 9
    assert package["letter"]["acronym"] == "PSCO"
    assert package["tax_credit"]["registry"] == "https://etebar14.ir"
    assert package["fuel_certificate"]["venue"] == "بورس انرژی ایران"
    assert package["fuel_certificate"]["not_on"] == "فرابورس"


def test_technology_profile_reports_algorithms_and_coverage():
    response = client.get("/api/technology")
    assert response.status_code == 200
    body = response.json()
    assert body["tests"] >= 21
    if body["coverage"]["available"]:
        assert body["coverage"]["percent"] >= 90
    names = {item["id"] for item in body["algorithms"]}
    assert {"holt", "grid", "spread-identity", "npv"} <= names


def test_connection_profile_lists_loaded_series():
    response = client.get("/api/connection")
    assert response.status_code == 200
    body = response.json()
    assert body["collection"]["live_feed"] is False
    assert body["collection"]["seed"] == 14050824
    assert body["periods"]["count"] == 12
    assert {item["id"] for item in body["series"]} >= {"methanol", "energy", "fx"}
    assert body["ingest"]["function"] == "ingest_observations"
    assert body["ingest"]["http"] is False
    assert any(item["path"] == "/api/package" for item in body["endpoints"])


def test_health_and_dashboard():
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["product"] == "PSCO"
    page = client.get("/")
    assert page.status_code == 200
    assert "پیش‌بینی اسپرد" in page.text
    assert "فناوری و پوشش تست" in page.text
    assert "اتصال و جمع‌آوری داده" in page.text
    assert "پایش لحظه‌ای" in page.text
    overview = page.text.split('<main id="panel-dashboard">')[1].split("</main>")[0]
    assert "سازوکار اعتبار مالیاتی" not in overview
    assert "گواهی کاهش مصرف سوخت" not in overview
    assert "اگر طرحی مصرف سوخت" not in overview
    assert "شرح کامل در تب" not in overview
    assert "outcome-3d" in overview
    assert "گذار از گزارش گذشته‌نگر" not in overview
    assert "اعتبار مالیاتی و گواهی سوخت" in page.text


def test_package_and_allocation_endpoint():
    package = client.get("/api/package", params={"budget_usd": 25000000})
    assert package.status_code == 200
    body = package.json()
    assert body["market"]["companies"]
    assert body["risk"]["scenarios"]
    allocation = client.post("/api/allocation", json={"budget_usd": 10000000, "risk_aversion": 0.15})
    assert allocation.status_code == 200
    assert allocation.json()["spent"] <= 10000000


def test_custom_scenario_endpoint():
    response = client.post(
        "/api/scenario",
        json={"name": "شوک خوراک", "feed": 1.4, "volume_factor": 0.95},
    )
    assert response.status_code == 200
    assert response.json()["id"] == "custom"
    assert response.json()["delta_vs_base"] < 0
