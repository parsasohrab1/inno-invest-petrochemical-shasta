"""Synthetic clock on the sample book so the dashboard can move.

Each step nudges the latest price and volume inside a fixed band. The walk is
deterministic for a given step. It is not a market feed, and the base book is
left unchanged.
"""

from __future__ import annotations

import math
from copy import deepcopy

from psco.modules.market_monitor import period_spread

WINDOW = 12
INTERVAL_SECONDS = 2

_SALT = {
    "methanol": 0.4,
    "gas_feed": 1.1,
    "urea": 2.0,
    "ammonia": 2.7,
    "ethylene": 3.3,
    "ethane": 4.1,
    "px": 4.8,
    "naphtha": 5.4,
    "energy": 6.2,
    "freight": 6.9,
    "fx": 7.5,
}

_AMP = {
    "methanol": 0.02,
    "gas_feed": 0.015,
    "urea": 0.018,
    "ammonia": 0.016,
    "ethylene": 0.015,
    "ethane": 0.014,
    "px": 0.016,
    "naphtha": 0.014,
    "energy": 0.01,
    "freight": 0.012,
    "fx": 0.006,
}


def _factor(step: int, salt: float, amplitude: float) -> float:
    return 1.0 + amplitude * math.sin(step * 0.7 + salt) + amplitude * 0.35 * math.sin(step * 0.31 + salt * 2)


def _series_at(book: dict, step: int) -> dict:
    series = {}
    for name, values in book["series"].items():
        copied = values[:]
        factor = _factor(step, _SALT.get(name, 1.0), _AMP.get(name, 0.01))
        copied[-1] = round(max(copied[-1] * factor, 0.01), 4)
        series[name] = copied
    return series


def pulse_book(book: dict, step: int, window: int = WINDOW) -> dict:
    """Return a copy whose latest point and a short spread trail follow ``step``."""
    step = int(step)
    updated = deepcopy(book)
    pulsed = _series_at(book, step)
    updated["series"] = pulsed
    for name, values in updated.get("secondary", {}).items():
        base = book["series"].get(name)
        if not base or not base[-1]:
            continue
        values[-1] = round(values[-1] * (pulsed[name][-1] / base[-1]), 4)
    for company in updated["companies"]:
        salt = _SALT.get(company["product_series"], 1.0)
        factor = _factor(step, salt + 0.2, 0.025)
        volume = company["volume_ton_q"] * factor
        company["volume_ton_q"] = round(min(volume, company["capacity_ton_q"] * 0.98), 2)

    last = len(book["periods"]) - 1
    labels = []
    spreads = {company["id"]: [] for company in book["companies"]}
    for offset in range(window - 1, -1, -1):
        labels.append("اکنون" if offset == 0 else f"{offset * INTERVAL_SECONDS}ث")
        frame = _series_at(book, step - offset)
        for company in book["companies"]:
            spreads[company["id"]].append(round(period_spread(company, frame, last), 2))
    updated["live"] = {
        "active": True,
        "synthetic": True,
        "step": step,
        "interval_seconds": INTERVAL_SECONDS,
        "labels": labels,
        "spreads": spreads,
    }
    return updated
