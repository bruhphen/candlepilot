#!/usr/bin/env python3
"""Position sizing and order-ticket maths for CandlePilot.

The one rule this module enforces: decide how much money you are willing
to lose BEFORE you decide how many shares to buy.

    risk_amount = capital * risk_pct / 100
    qty         = floor(risk_amount / |entry - stop|)

Example: capital 100000, risk 1%, entry 250, stop 245
    risk_amount = 1000, per-share risk = 5, qty = 200 shares.

This is arithmetic, not financial advice. It cannot make a bad trade good;
it only stops one trade from hurting more than you planned.
"""

from __future__ import annotations

import argparse
import math
from dataclasses import asdict, dataclass


@dataclass
class OrderTicket:
    symbol: str
    side: str  # "LONG" or "SHORT"
    qty: int
    entry: float
    stop_loss: float
    target: float
    capital: float
    risk_pct: float
    risk_amount: float        # money lost if stop-loss is hit
    reward_amount: float      # money gained if target is hit
    position_value: float     # qty * entry
    reward_risk_ratio: float  # reward per 1 unit of risk (e.g. 2.0 = 2R)


def position_size(capital: float, risk_pct: float, entry: float, stop: float) -> int:
    """How many whole shares to buy so the loss at `stop` stays in budget."""
    if capital <= 0:
        raise ValueError("capital must be positive")
    if not 0 < risk_pct <= 100:
        raise ValueError("risk_pct must be between 0 and 100")
    if entry <= 0 or stop <= 0:
        raise ValueError("entry and stop must be positive prices")
    per_share_risk = abs(entry - stop)
    if per_share_risk == 0:
        raise ValueError("entry and stop cannot be the same price")
    risk_amount = capital * risk_pct / 100.0
    return math.floor(risk_amount / per_share_risk)


def make_ticket(
    symbol: str,
    capital: float,
    risk_pct: float,
    entry: float,
    stop: float,
    target: float,
) -> OrderTicket:
    """Build a full order ticket with qty, risk and reward worked out."""
    if target <= 0:
        raise ValueError("target must be a positive price")
    if entry == stop or entry == target:
        raise ValueError("entry, stop and target must all be different prices")
    # Direction is implied by where the target sits relative to entry.
    side = "LONG" if target > entry else "SHORT"
    if side == "LONG" and not stop < entry:
        raise ValueError("for a LONG trade the stop-loss must be below entry")
    if side == "SHORT" and not stop > entry:
        raise ValueError("for a SHORT trade the stop-loss must be above entry")

    qty = position_size(capital, risk_pct, entry, stop)
    risk_amount = qty * abs(entry - stop)
    reward_amount = qty * abs(target - entry)
    return OrderTicket(
        symbol=symbol.upper(),
        side=side,
        qty=qty,
        entry=entry,
        stop_loss=stop,
        target=target,
        capital=capital,
        risk_pct=risk_pct,
        risk_amount=round(risk_amount, 2),
        reward_amount=round(reward_amount, 2),
        position_value=round(qty * entry, 2),
        reward_risk_ratio=round(reward_amount / risk_amount, 2) if risk_amount else 0.0,
    )


def format_ticket(ticket: OrderTicket) -> str:
    """Human-readable order ticket, the way the reel shows it."""
    lines = [
        f"ORDER TICKET — {ticket.symbol} ({ticket.side})",
        f"  Qty        : {ticket.qty} shares",
        f"  Entry      : {ticket.entry:.2f}",
        f"  Stop-loss  : {ticket.stop_loss:.2f}",
        f"  Target     : {ticket.target:.2f}",
        f"  Position   : {ticket.position_value:,.2f}",
        f"  Risk       : {ticket.risk_amount:,.2f} "
        f"({ticket.risk_pct}% of {ticket.capital:,.2f})",
        f"  Reward     : {ticket.reward_amount:,.2f} "
        f"({ticket.reward_risk_ratio}R)",
    ]
    if ticket.qty == 0:
        lines.append("  WARNING    : qty is 0 — your risk budget is too small "
                     "for this stop distance. Skip the trade or widen the budget.")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="CandlePilot position sizing")
    parser.add_argument("--symbol", default="DEMO")
    parser.add_argument("--capital", type=float, required=True, help="total capital")
    parser.add_argument("--risk-pct", type=float, default=1.0,
                        help="percent of capital to risk on this trade (default 1)")
    parser.add_argument("--entry", type=float, required=True)
    parser.add_argument("--stop", type=float, required=True)
    parser.add_argument("--target", type=float, required=True)
    args = parser.parse_args()

    ticket = make_ticket(args.symbol, args.capital, args.risk_pct,
                         args.entry, args.stop, args.target)
    print(format_ticket(ticket))


if __name__ == "__main__":
    main()
