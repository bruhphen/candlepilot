#!/usr/bin/env python3
"""Chart scanner: check a whole watchlist for simple setups in seconds.

Reads OHLCV candles from a CSV file (works fully offline with the bundled
sample data) and flags three classic day-trading setups on the last candle:

  BREAKOUT     last close is above the highest high of the previous bars
  EMA_CROSS    fast EMA (9) crossed above slow EMA (21) on the last bar
  VOLUME_SPIKE last volume is at least 2x the average of previous bars

CSV format (one row per candle):

    symbol,date,open,high,low,close,volume
    DEMO,2026-01-01,100,101,99,100.5,120000
    ...

Optional live data: if you install yfinance (`pip install yfinance`) you can
download real candles into the same CSV shape — see README. The scanner
itself needs no internet and no API key.

A flag is not a buy signal. It only says "look at this chart". Always run
the trade through timemachine.py and risk.py before risking money.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path

DEFAULT_CSV = Path(__file__).parent / "sample_data" / "watchlist.csv"
MIN_BARS = 25  # need enough history for EMA21 + breakout lookback


@dataclass
class Candle:
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass
class ScanHit:
    symbol: str
    last_close: float
    setups: list[str] = field(default_factory=list)

    @property
    def score(self) -> int:
        return len(self.setups)


def load_ohlc(csv_path: str | Path) -> dict[str, list[Candle]]:
    """Load candles grouped by symbol, oldest first."""
    by_symbol: dict[str, list[Candle]] = defaultdict(list)
    with open(csv_path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        required = {"symbol", "date", "open", "high", "low", "close", "volume"}
        if reader.fieldnames is None or not required.issubset(
            {name.strip().lower() for name in reader.fieldnames}
        ):
            raise ValueError(
                f"CSV must have columns: {', '.join(sorted(required))}"
            )
        for row in reader:
            row = {k.strip().lower(): v for k, v in row.items()}
            by_symbol[row["symbol"].strip().upper()].append(
                Candle(
                    date=row["date"].strip(),
                    open=float(row["open"]),
                    high=float(row["high"]),
                    low=float(row["low"]),
                    close=float(row["close"]),
                    volume=float(row["volume"]),
                )
            )
    for candles in by_symbol.values():
        candles.sort(key=lambda c: c.date)
    return dict(by_symbol)


def ema(values: list[float], period: int) -> list[float]:
    """Exponential moving average series, same length as `values`."""
    if not values:
        return []
    k = 2.0 / (period + 1)
    out = [values[0]]
    for value in values[1:]:
        out.append(value * k + out[-1] * (1 - k))
    return out


def detect_setups(candles: list[Candle]) -> list[str]:
    """Which setups fired on the LAST candle."""
    if len(candles) < MIN_BARS:
        return []
    setups: list[str] = []
    last = candles[-1]
    previous = candles[:-1]

    # BREAKOUT: close above the highest high of the previous 20 bars.
    lookback = previous[-20:]
    if last.close > max(c.high for c in lookback):
        setups.append("BREAKOUT")

    # EMA_CROSS: EMA9 was at/below EMA21 yesterday, above it today.
    closes = [c.close for c in candles]
    fast = ema(closes, 9)
    slow = ema(closes, 21)
    if fast[-2] <= slow[-2] and fast[-1] > slow[-1]:
        setups.append("EMA_CROSS")

    # VOLUME_SPIKE: volume at least double the previous 20-bar average.
    avg_volume = sum(c.volume for c in lookback) / len(lookback)
    if avg_volume > 0 and last.volume >= 2.0 * avg_volume:
        setups.append("VOLUME_SPIKE")

    return setups


def scan(csv_path: str | Path) -> tuple[list[ScanHit], int]:
    """Scan every symbol in the CSV. Returns (hits, charts_checked)."""
    data = load_ohlc(csv_path)
    hits: list[ScanHit] = []
    for symbol, candles in sorted(data.items()):
        setups = detect_setups(candles)
        if setups:
            hits.append(ScanHit(symbol=symbol,
                                last_close=candles[-1].close,
                                setups=setups))
    hits.sort(key=lambda h: (-h.score, h.symbol))
    return hits, len(data)


def format_hits(hits: list[ScanHit], charts_checked: int) -> str:
    lines = [f"SCANNER — checked {charts_checked} charts, "
             f"{len(hits)} with a setup on the last candle"]
    if not hits:
        lines.append("  No setups today. That is also an answer: sit out.")
    for hit in hits:
        lines.append(f"  {hit.symbol:<10} close {hit.last_close:>10.2f}  "
                     f"{' + '.join(hit.setups)}")
    lines.append("  Next step: run timemachine.py on any trade you like, "
                 "then size it with risk.py.")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="CandlePilot chart scanner")
    parser.add_argument("csv", nargs="?", default=str(DEFAULT_CSV),
                        help="OHLCV CSV file (default: bundled sample data)")
    parser.add_argument("--json", action="store_true", help="output JSON")
    args = parser.parse_args()

    hits, checked = scan(args.csv)
    if args.json:
        print(json.dumps(
            {"charts_checked": checked,
             "hits": [asdict(h) | {"score": h.score} for h in hits]},
            indent=2,
        ))
    else:
        print(format_hits(hits, checked))


if __name__ == "__main__":
    main()
