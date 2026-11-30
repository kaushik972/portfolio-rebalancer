# Portfolio Rebalancer

Your target allocation drifts as markets move. This tool reads your
current holdings and target weights (with optional min/max constraint
bands), then prints a **pre-trade summary**: exactly which assets to buy
or sell, by how many units and how much value, to get back to target —
plus a tracking-error-style deviation measure before and after the
proposed trades.

## Inputs

`holdings.csv` — what you own now:

```csv
asset,units,price
US_EQUITY,120,250.00
INTL_EQUITY,400,45.50
BONDS,900,102.30
GOLD,60,185.00
CASH,15000,1.00
```

`targets.csv` — where you want to be (targets must sum to 100;
`min_pct`/`max_pct` are optional constraint bands — a current weight
outside its band is flagged `BELOW MIN` / `ABOVE MAX`):

```csv
asset,target_pct,min_pct,max_pct
US_EQUITY,40,35,45
INTL_EQUITY,20,15,25
BONDS,25,20,30
GOLD,10,5,12
CASH,5,2,10
```

## How to run

Python 3, standard library only — nothing to install.

```bash
python3 rebalance.py
python3 rebalance.py --holdings my_holdings.csv --targets my_targets.csv
python3 rebalance.py --tolerance 1.0   # ignore drifts under 1 pp
```

Assets whose drift is inside the tolerance band are marked `HOLD` so
tiny drifts don't churn trades.

## Sample output

```
==============================================================================
PRE-TRADE REBALANCE SUMMARY
==============================================================================
Total portfolio value : 166,370.00
Deviation BEFORE      : 38.89 pp (root-sum-square vs target)
Deviation AFTER       : 0.00 pp

Asset          Now %  Target %  Drift pp  Action     Units         Value
------------------------------------------------------------------------
US_EQUITY      18.03     40.00    -21.97  BUY       146.19     36,548.00 BELOW MIN
INTL_EQUITY    10.94     20.00     -9.06  BUY       331.30     15,074.00 BELOW MIN
BONDS          55.34     25.00    +30.34  SELL     -493.43    -50,477.50 ABOVE MAX
GOLD            6.67     10.00     -3.33  BUY        29.93      5,537.00
CASH            9.02      5.00     +4.02  SELL    -6681.50     -6,681.50
------------------------------------------------------------------------
Total buys            : 57,159.00
Total sells           : 57,159.00
Net cash movement     : +0.00
```

Buys and sells balance exactly (net cash movement 0) because CASH is
itself one of the rebalanced assets.

## Skills shown

- CSV parsing and validation (weights must sum to 100%)
- Portfolio weight / drift arithmetic
- A root-sum-square deviation measure (tracking-error style)
- Constraint-band checking (min/max allocation limits)
- Formatted pre-trade reporting from the command line

Learning tool only — not financial advice.
