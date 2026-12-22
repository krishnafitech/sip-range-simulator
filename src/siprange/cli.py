"""Simulate a range of outcomes for a monthly investment plan. For teaching only, not investment advice."""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

from .simulate import Plan, simulate

NOTE = ("For teaching only. Not investment advice. Returns and volatility are assumptions you chose; "
        "real markets do not follow them.")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="siprange", description=__doc__)
    p.add_argument("--plan", help="JSON file with monthly, years, annual_return, annual_volatility, paths, seed")
    p.add_argument("--monthly", type=float)
    p.add_argument("--years", type=int)
    p.add_argument("--return", type=float, dest="annual_return", help="expected annual return, e.g. 0.10")
    p.add_argument("--volatility", type=float, dest="annual_volatility", help="annual volatility, e.g. 0.15")
    p.add_argument("--paths", type=int)
    p.add_argument("--seed", type=int)
    p.add_argument("--out", default="out")
    a = p.parse_args(argv)

    data: dict = {"paths": 5000, "seed": 1}
    if a.plan:
        data.update(json.loads(Path(a.plan).read_text(encoding="utf-8")))
    for k in ("monthly", "years", "annual_return", "annual_volatility", "paths", "seed"):
        if getattr(a, k) is not None:
            data[k] = getattr(a, k)
    missing = [k for k in ("monthly", "years", "annual_return", "annual_volatility") if k not in data]
    if missing:
        print(f"ERROR missing: {', '.join(missing)}", file=sys.stderr)
        return 2
    try:
        plan = Plan(**data)
        res = simulate(plan)
    except (ValueError, TypeError) as e:
        print(f"ERROR {e}", file=sys.stderr)
        return 1

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "yearly_percentiles.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["year", "invested", "p10", "p50", "p90"])
        w.writeheader()
        w.writerows(res["yearly"])
    fin = res["final"]
    lines = [
        f"Plan: {plan.monthly:,.0f} per month for {plan.years} years, assumed return {plan.annual_return:.1%}, "
        f"assumed volatility {plan.annual_volatility:.1%}, {plan.paths} paths, seed {plan.seed}",
        f"Total invested: {res['invested']:,.0f}",
        f"Final value 10th percentile: {fin['p10']:,.0f}",
        f"Final value 50th percentile: {fin['p50']:,.0f}",
        f"Final value 90th percentile: {fin['p90']:,.0f}",
        f"Value with no randomness: {res['no_randomness']:,.0f}",
        f"Paths ending below total invested: {res['share_below_invested']:.1%}",
        NOTE,
    ]
    text = "\n".join(lines) + "\n"
    (out / "summary.txt").write_text(text, encoding="utf-8")
    print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
