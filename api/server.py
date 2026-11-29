"""HTTP API for the PSCO decision package."""

from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from psco.demo_data import build_demo
from psco.live import INTERVAL_SECONDS, pulse_book
from psco.modules.capital_optimizer import optimize_allocation
from psco.modules.scenario_risk import assess_risk
from psco.service import decision_package
from psco.technology import technology_profile
from psco.connection import connection_profile

FRONTEND = ROOT / "frontend" / "dashboard.html"
BOOK = build_demo()

app = FastAPI(title="PSCO", version="1.0.0")


class AllocationRequest(BaseModel):
    budget_usd: float = Field(ge=0, le=500_000_000)
    risk_aversion: float = Field(default=0.15, ge=0, le=5)
    live: bool = False


class ScenarioRequest(BaseModel):
    name: str = "سناریوی سفارشی"
    product: float = Field(default=1.0, ge=0.2, le=3)
    feed: float = Field(default=1.0, ge=0.2, le=3)
    energy: float = Field(default=1.0, ge=0.2, le=3)
    freight: float = Field(default=1.0, ge=0.2, le=3)
    fx: float = Field(default=1.0, ge=0.2, le=3)
    volume_factor: float = Field(default=1.0, ge=0, le=1.5)
    live: bool = False


def _source(live: bool):
    if not live:
        return BOOK
    return pulse_book(BOOK, step=int(time.time()) // INTERVAL_SECONDS)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "product": "PSCO"}


@app.get("/api/package")
def package(budget_usd: float = 25_000_000, live: int = 0) -> dict:
    if budget_usd < 0:
        raise HTTPException(status_code=422, detail="budget must be non-negative")
    return decision_package(_source(bool(live)), budget_usd=budget_usd)


@app.post("/api/allocation")
def allocation(body: AllocationRequest) -> dict:
    return optimize_allocation(_source(body.live), budget_usd=body.budget_usd, risk_aversion=body.risk_aversion)


@app.post("/api/scenario")
def scenario(body: ScenarioRequest) -> dict:
    custom = {
        "id": "custom",
        "name": body.name,
        "family": "سفارشی",
        "multipliers": {
            "product": body.product,
            "feed": body.feed,
            "energy": body.energy,
            "freight": body.freight,
            "fx": body.fx,
        },
        "volume_factor": body.volume_factor,
        "halt": None,
    }
    report = assess_risk(_source(body.live), extra=custom)
    return next(item for item in report["scenarios"] if item["id"] == "custom")


@app.get("/api/technology")
def technology() -> dict:
    return technology_profile()


@app.get("/api/connection")
def connection() -> dict:
    return connection_profile(BOOK)


@app.get("/")
def dashboard() -> FileResponse:
    return FileResponse(FRONTEND)
