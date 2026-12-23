#!/usr/bin/env python3
"""The Time Machine: replay one trade 10,000 times before you take it.

How it works
------------
Your trade is just three prices: entry, stop-loss, target. The Time Machine
simulates thousands of possible price paths (a random walk scaled by the
stock's volatility) and checks, for every path, which price is touched
first — the target or the stop-loss.

    % hit target first   vs   % hit stop-loss first

The verdict uses expected value in R (reward per unit risked). With no
trend assumption the replay is a fair coin flip in money terms — expected
value near zero — and CandlePilot BLOCKS it. A trade only passes when you
can justify a drift (trend) from your setup and the replay then shows a
real edge. That is the point: no edge, no trade.

Honest limits
-------------
This is a Monte Carlo simulation, not a prediction. It assumes price moves
like a random walk with constant volatility and no drift. Real markets gap,
trend, and react to news. Use the verdict as a discipline check ("is this
trade even worth it?"), never as a guarantee.
"""

from __future__ import annotations

import argparse
import math
import random
from dataclasses import dataclass

# Expected value at or below this many R is a coin flip: block the trade.
COIN_FLIP_MAX_EV_R = 0.05


@dataclass
class ReplayResult:
    entry: float
    stop_loss: float
    target: float
    side: str
    simulations: int
    steps: int
    days: float
    drift_pct: float
    volatility_pct: float
    hit_target: int
    hit_stop: int
    hit_neither: int

    @property
    def hit_target_pct(self) -> float:
        return 100.0 * self.hit_target / self.simulations

    @property
    def hit_stop_pct(self) -> float:
        return 100.0 * self.hit_stop / self.simulations

    @property
    def hit_neither_pct(self) -> float:
        return 100.0 * self.hit_neither / self.simulations

    @property
    def edge_pct(self) -> float:
        return self.hit_target_pct - self.hit_stop_pct

    @property
    def expected_r(self) -> float:
        """Expected profit in R (multiples of the amount risked), ignoring
        paths that hit neither level (counted as 0R)."""
        risk = abs(self.entry - self.stop_loss)
        reward = abs(self.target - self.entry)
        return (self.hit_target_pct / 100.0) * (reward / risk) \
            - (self.hit_stop_pct / 100.0)

    @property
    def verdict(self) -> str:
        return "OK" if self.expected_r > COIN_FLIP_MAX_EV_R else "BLOCK"


def simulate_trade(
    entry: float,
    stop: float,
    target: float,
    volatility_pct: float = 2.0,
    days: float = 5.0,
    drift_pct: float = 0.0,
    steps: int = 100,
    simulations: int = 10_000,
    seed: int | None = 42,
) -> ReplayResult:
    """Replay the trade `simulations` times and count first touches.

    volatility_pct: typical daily move of the stock, in percent
                    (2.0 means the stock usually moves about 2% a day).
    days:           how many trading days each replay gets to reach a level.
    drift_pct:      assumed trend per day in percent. Default 0 = no edge,
                    which correctly blocks almost everything. Only raise it
                    if your setup/backtest justifies a trend.
    steps:          how many small price steps each replay is split into.
    """
    if entry <= 0 or stop <= 0 or target <= 0:
        raise ValueError("entry, stop and target must be positive prices")
    if entry == stop or entry == target:
        raise ValueError("entry, stop and target must all be different prices")
    if volatility_pct <= 0:
        raise ValueError("volatility_pct must be positive")
    if steps < 1 or simulations < 1:
        raise ValueError("steps and simulations must be at least 1")
    if days <= 0:
        raise ValueError("days must be positive")

    side = "LONG" if target > entry else "SHORT"
    if side == "LONG" and not stop < entry:
        raise ValueError("for a LONG trade the stop-loss must be below entry")
    if side == "SHORT" and not stop > entry:
        raise ValueError("for a SHORT trade the stop-loss must be above entry")

    rng = random.Random(seed)
    # Split daily volatility and drift across the steps of one replay.
    step_sigma = (volatility_pct / 100.0) * math.sqrt(days / steps)
    step_mu = (drift_pct / 100.0) * (days / steps)
    if side == "SHORT":
        step_mu = -step_mu  # drift is stated in the trade's favour

    hit_target = hit_stop = hit_neither = 0
    for _ in range(simulations):
        price = entry
        outcome = "neither"
        for _step in range(steps):
            price *= math.exp(rng.gauss(step_mu, step_sigma))
            if side == "LONG":
                if price >= target:
                    outcome = "target"
                    break
                if price <= stop:
                    outcome = "stop"
                    break
            else:
                if price <= target:
                    outcome = "target"
                    break
                if price >= stop:
                    outcome = "stop"
                    break
        if outcome == "target":
            hit_target += 1
        elif outcome == "stop":
            hit_stop += 1
        else:
            hit_neither += 1

    return ReplayResult(
        entry=entry, stop_loss=stop, target=target, side=side,
        simulations=simulations, steps=steps, days=days, drift_pct=drift_pct,
        volatility_pct=volatility_pct,
        hit_target=hit_target, hit_stop=hit_stop, hit_neither=hit_neither,
    )


def format_result(result: ReplayResult) -> str:
    lines = [
        f"TIME MACHINE — replayed this {result.side} trade "
        f"{result.simulations:,} times",
        f"  Entry {result.entry:.2f} | Stop-loss {result.stop_loss:.2f} | "
        f"Target {result.target:.2f} | Volatility {result.volatility_pct}%/day | "
        f"Horizon {result.days:g} days | Drift {result.drift_pct:+g}%/day",
        f"  Hit target first   : {result.hit_target_pct:.1f}% "
        f"({result.hit_target:,} replays)",
        f"  Hit stop-loss first: {result.hit_stop_pct:.1f}% "
        f"({result.hit_stop:,} replays)",
        f"  Hit neither        : {result.hit_neither_pct:.1f}% "
        f"({result.hit_neither:,} replays)",
        f"  Edge               : {result.edge_pct:+.1f} percentage points",
        f"  Expected value     : {result.expected_r:+.2f}R per trade",
    ]
    if result.verdict == "BLOCK":
        lines.append(
            "  VERDICT: BLOCK — coin flip. Expected value is near zero, "
            "so do not risk money on it. Find a setup with a real edge, "
            "or skip the trade."
        )
    else:
        lines.append(
            "  VERDICT: OK — the replay shows an edge. "
            "Still size the position with risk.py before entering."
        )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="CandlePilot Time Machine")
    parser.add_argument("--entry", type=float, default=100.0)
    parser.add_argument("--stop", type=float, default=98.0)
    parser.add_argument("--target", type=float, default=104.0)
    parser.add_argument("--volatility", type=float, default=2.0,
                        help="typical daily move in percent (default 2)")
    parser.add_argument("--days", type=float, default=5.0,
                        help="trading days each replay gets (default 5)")
    parser.add_argument("--drift", type=float, default=0.0,
                        help="assumed trend %%/day in the trade's favour "
                             "(default 0 = no edge)")
    parser.add_argument("--steps", type=int, default=100)
    parser.add_argument("--simulations", type=int, default=10_000)
    parser.add_argument("--seed", type=int, default=42,
                        help="fixed seed = same result every run")
    args = parser.parse_args()

    result = simulate_trade(
        entry=args.entry, stop=args.stop, target=args.target,
        volatility_pct=args.volatility, days=args.days,
        drift_pct=args.drift, steps=args.steps,
        simulations=args.simulations, seed=args.seed,
    )
    print(format_result(result))


if __name__ == "__main__":
    main()
