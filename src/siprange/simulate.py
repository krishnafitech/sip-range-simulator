"""Monte Carlo simulation of a fixed monthly investment with lognormal monthly returns.

Monthly log returns are normal with standard deviation s = sigma / sqrt(12) and mean
m = ln(1 + mu) / 12 - s^2 / 2, so the expected growth over a year is 1 + mu.
Each month the amount is invested first, then that month's return is applied.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass

PERCENTILES = (10, 50, 90)


@dataclass
class Plan:
    monthly: float
    years: int
    annual_return: float
    annual_volatility: float
    paths: int = 5000
    seed: int = 1

    def validate(self) -> None:
        if self.monthly <= 0:
            raise ValueError("monthly amount must be > 0")
        if not 1 <= self.years <= 60:
            raise ValueError("years must be 1 to 60")
        if self.annual_return <= -1:
            raise ValueError("annual return must be above -100%")
        if self.annual_volatility < 0:
            raise ValueError("volatility must be >= 0")
        if self.paths < 10:
            raise ValueError("use at least 10 paths")


def percentile(sorted_values: list[float], p: float) -> float:
    """Linear interpolation between closest ranks, on an already sorted list."""
    if not sorted_values:
        raise ValueError("no values")
    k = (len(sorted_values) - 1) * p / 100.0
    lo = math.floor(k)
    hi = min(lo + 1, len(sorted_values) - 1)
    return sorted_values[lo] + (sorted_values[hi] - sorted_values[lo]) * (k - lo)


def deterministic_value(monthly: float, months: int, annual_return: float) -> float:
    """Value with the same expected growth every month and no randomness."""
    g = (1 + annual_return) ** (1 / 12)
    if abs(g - 1) < 1e-15:
        return monthly * months
    return monthly * g * (g ** months - 1) / (g - 1)


def simulate(plan: Plan) -> dict:
    plan.validate()
    rng = random.Random(plan.seed)
    s = plan.annual_volatility / math.sqrt(12)
    m = math.log(1 + plan.annual_return) / 12 - s * s / 2
    months = plan.years * 12
    yearly: list[list[float]] = [[] for _ in range(plan.years)]
    finals: list[float] = []
    for _ in range(plan.paths):
        value = 0.0
        for month in range(1, months + 1):
            value = (value + plan.monthly) * math.exp(rng.gauss(m, s))
            if month % 12 == 0:
                yearly[month // 12 - 1].append(value)
        finals.append(value)
    finals.sort()
    table = []
    for y, values in enumerate(yearly, start=1):
        values.sort()
        row = {"year": y, "invested": round(plan.monthly * 12 * y, 2)}
        row.update({f"p{p}": round(percentile(values, p), 2) for p in PERCENTILES})
        table.append(row)
    return {
        "invested": plan.monthly * months,
        "final": {f"p{p}": percentile(finals, p) for p in PERCENTILES},
        "mean_final": sum(finals) / len(finals),
        "no_randomness": deterministic_value(plan.monthly, months, plan.annual_return),
        "share_below_invested": sum(v < plan.monthly * months for v in finals) / len(finals),
        "yearly": table,
    }
