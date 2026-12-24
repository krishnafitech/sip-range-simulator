import csv
from pathlib import Path

import pytest

from siprange.cli import main
from siprange.simulate import Plan, deterministic_value, percentile, simulate

EX = Path(__file__).resolve().parents[1] / "examples"


def test_percentile_interpolates():
    v = [1.0, 2.0, 3.0, 4.0, 5.0]
    assert percentile(v, 50) == 3.0
    assert percentile(v, 10) == pytest.approx(1.4)
    assert percentile([7.0], 90) == 7.0


def test_zero_volatility_matches_formula():
    res = simulate(Plan(1000, 5, 0.08, 0.0, paths=20, seed=3))
    expected = deterministic_value(1000, 60, 0.08)
    for p in ("p10", "p50", "p90"):
        assert res["final"][p] == pytest.approx(expected, rel=1e-9)


def test_zero_return_zero_vol_is_just_contributions():
    res = simulate(Plan(500, 2, 0.0, 0.0, paths=10))
    assert res["final"]["p50"] == pytest.approx(12000)
    assert res["invested"] == 12000


def test_seeded_runs_repeat_and_seeds_differ():
    a = simulate(Plan(1000, 3, 0.1, 0.2, paths=200, seed=5))
    b = simulate(Plan(1000, 3, 0.1, 0.2, paths=200, seed=5))
    c = simulate(Plan(1000, 3, 0.1, 0.2, paths=200, seed=6))
    assert a["final"] == b["final"]
    assert a["final"] != c["final"]


def test_percentiles_ordered_and_mean_near_expected():
    res = simulate(Plan(1000, 10, 0.1, 0.15, paths=4000, seed=11))
    f = res["final"]
    assert f["p10"] < f["p50"] < f["p90"]
    assert res["mean_final"] == pytest.approx(res["no_randomness"], rel=0.03)
    assert [r["year"] for r in res["yearly"]] == list(range(1, 11))


def test_invalid_inputs():
    for bad in (Plan(0, 5, 0.1, 0.1), Plan(100, 0, 0.1, 0.1), Plan(100, 5, -1.5, 0.1), Plan(100, 5, 0.1, -0.1)):
        with pytest.raises(ValueError):
            simulate(bad)


def test_cli_end_to_end(tmp_path, capsys):
    assert main(["--plan", str(EX / "plan.json"), "--out", str(tmp_path)]) == 0
    rows = list(csv.DictReader(open(tmp_path / "yearly_percentiles.csv")))
    assert len(rows) == 10 and float(rows[-1]["invested"]) == 1_200_000
    assert "Not investment advice" in capsys.readouterr().out
    assert main(["--monthly", "100", "--out", str(tmp_path)]) == 2
