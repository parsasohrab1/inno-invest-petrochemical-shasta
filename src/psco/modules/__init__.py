"""Four modules named in the Shasta petrochemical-investment letter."""

from psco.modules.capital_optimizer import optimize_allocation
from psco.modules.market_monitor import market_snapshot
from psco.modules.scenario_risk import assess_risk
from psco.modules.spread_forecast import forecast_book

__all__ = [
    "market_snapshot",
    "forecast_book",
    "assess_risk",
    "optimize_allocation",
]
