# sip-range-simulator

For teaching only. This is not investment advice. The returns and volatility are assumptions that you choose, and real markets do not follow them.

Shows the range of outcomes a fixed monthly investment plan (a SIP, systematic investment plan) can have when returns vary from month to month. The point is to see a spread of results instead of one number.

It takes a few numbers on the command line or in a JSON file. It does not fetch any market data. Standard library only.

## What it computes

- Monthly log returns are drawn from a normal distribution, so monthly growth is lognormal. Standard deviation is annual volatility / sqrt(12). The mean is set so that the expected growth over a year equals 1 + the annual return you give.
- Each month the amount is invested first, then that month's return is applied.
- Many paths are simulated with a fixed seed, so the same inputs give the same output.
- Output: total invested, 10th, 50th and 90th percentile final values, the value with no randomness for comparison, the share of paths that end below the amount invested, and a yearly percentile table.

## Install

```
pip install -e .
```

## Use

```
siprange --monthly 10000 --years 10 --return 0.10 --volatility 0.15 --paths 2000 --seed 7 --out out
siprange --plan examples/plan.json --out out
```

Writes `out/yearly_percentiles.csv` (year, invested, p10, p50, p90) and `out/summary.txt`, and prints the summary. Flags override values in the plan file.

## Input

Plan JSON keys: `monthly`, `years`, `annual_return` (0.10 means 10 percent), `annual_volatility`, `paths` (default 5000), `seed` (default 1).

The file in `examples/` holds invented numbers, not a forecast.

## Tests

```
pip install pytest
pytest -q
```

## Limits

- Returns are independent from month to month, with one fixed mean and volatility. Real returns have crashes, long flat periods and changing volatility that this model does not have.
- No fees, taxes, inflation, step-ups or missed instalments.
- The 10th to 90th percentile band is a property of the assumptions, not a promise. Outcomes outside it happen.
- For teaching only. Not investment advice.

## License

Copyright (c) 2026 Krishna Singh. All rights reserved.

You may read this code and run it for your own learning and evaluation. You may not redistribute it, sell it or reuse it in other software without written permission. See [LICENSE](LICENSE).
