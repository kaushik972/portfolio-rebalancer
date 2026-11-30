#!/usr/bin/env python3
"""Portfolio Rebalancer.

Reads current holdings (units x price) and target weights with optional
min/max constraint bands from two CSV files, then computes:

  * current weight of every asset and its drift vs target
  * a tracking-error-style deviation measure (root-sum-square of weight
    differences, in percentage points) BEFORE rebalancing
  * the exact buy/sell trades (units and value) needed to hit target
  * the same deviation AFTER the proposed trades (should be ~0)
  * a pre-trade summary table

CSV formats
-----------
holdings.csv : asset,units,price
targets.csv  : asset,target_pct,min_pct,max_pct   (min/max optional)

Usage:
    python3 rebalance.py [--holdings holdings.csv] [--targets targets.csv]
                         [--tolerance 0.5]

Trades smaller than the tolerance band (in percentage points of drift)
are reported as HOLD to avoid churning tiny trades.

Standard library only. Learning tool — not financial advice.
"""

import argparse
import csv
import math
import sys


def load_holdings(path):
    holdings = {}
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            asset = row["asset"].strip()
            holdings[asset] = {
                "units": float(row["units"]),
                "price": float(row["price"]),
            }
    return holdings


def load_targets(path):
    targets = {}
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            asset = row["asset"].strip()
            targets[asset] = {
                "target_pct": float(row["target_pct"]),
                "min_pct": float(row["min_pct"]) if row.get("min_pct") else None,
                "max_pct": float(row["max_pct"]) if row.get("max_pct") else None,
            }
    return targets


def deviation(weights, targets):
    """Root-sum-square of (current - target) weights, in percentage points.

    A simple tracking-error-style measure of how far the portfolio sits
    from its target allocation.
    """
    return math.sqrt(
        sum((weights.get(a, 0.0) - t["target_pct"]) ** 2 for a, t in targets.items())
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description="Portfolio rebalancer")
    parser.add_argument("--holdings", default="holdings.csv")
    parser.add_argument("--targets", default="targets.csv")
    parser.add_argument(
        "--tolerance", type=float, default=0.5,
        help="drift band in percentage points; smaller drifts = HOLD (default 0.5)",
    )
    args = parser.parse_args(argv)

    holdings = load_holdings(args.holdings)
    targets = load_targets(args.targets)

    missing = set(targets) - set(holdings)
    if missing:
        print(f"Error: assets in targets but not in holdings: {sorted(missing)}")
        return 1
    total_target = sum(t["target_pct"] for t in targets.values())
    if abs(total_target - 100.0) > 0.01:
        print(f"Error: target weights sum to {total_target:.2f}%, must be 100%.")
        return 1

    total_value = sum(h["units"] * h["price"] for h in holdings.values())
    weights = {
        a: h["units"] * h["price"] / total_value * 100
        for a, h in holdings.items()
    }
    dev_before = deviation(weights, targets)

    rows = []
    post_weights = {}
    total_buys = 0.0
    total_sells = 0.0
    for asset, t in targets.items():
        h = holdings[asset]
        current_value = h["units"] * h["price"]
        target_value = total_value * t["target_pct"] / 100
        drift = weights[asset] - t["target_pct"]
        trade_value = target_value - current_value
        if abs(drift) <= args.tolerance:
            action, trade_units, trade_value = "HOLD", 0.0, 0.0
        else:
            trade_units = trade_value / h["price"]
            action = "BUY" if trade_value > 0 else "SELL"
            if trade_value > 0:
                total_buys += trade_value
            else:
                total_sells += -trade_value
        post_value = current_value + trade_value
        post_weights[asset] = post_value / total_value * 100
        band = ""
        if t["min_pct"] is not None and weights[asset] < t["min_pct"]:
            band = " BELOW MIN"
        if t["max_pct"] is not None and weights[asset] > t["max_pct"]:
            band = " ABOVE MAX"
        rows.append({
            "asset": asset, "current_pct": weights[asset],
            "target_pct": t["target_pct"], "drift": drift,
            "action": action, "units": trade_units, "value": trade_value,
            "band": band,
        })
    dev_after = deviation(post_weights, targets)

    print("=" * 78)
    print("PRE-TRADE REBALANCE SUMMARY")
    print("=" * 78)
    print(f"Total portfolio value : {total_value:,.2f}")
    print(f"Deviation BEFORE      : {dev_before:.2f} pp (root-sum-square vs target)")
    print(f"Deviation AFTER       : {dev_after:.2f} pp")
    print()
    header = f"{'Asset':<12}{'Now %':>8}{'Target %':>10}{'Drift pp':>10}  {'Action':<6}{'Units':>10}{'Value':>14}"
    print(header)
    print("-" * len(header))
    for r in rows:
        print(
            f"{r['asset']:<12}{r['current_pct']:>8.2f}{r['target_pct']:>10.2f}"
            f"{r['drift']:>+10.2f}  {r['action']:<6}{r['units']:>10.2f}"
            f"{r['value']:>14,.2f}{r['band']}"
        )
    print("-" * len(header))
    print(f"Total buys            : {total_buys:,.2f}")
    print(f"Total sells           : {total_sells:,.2f}")
    print(f"Net cash movement     : {total_buys - total_sells:+,.2f}")
    print()
    print("Note: trades inside the tolerance band are marked HOLD.")
    print("Learning tool only — not financial advice.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
