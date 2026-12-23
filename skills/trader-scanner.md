# /trader-scanner — Scan hundreds of charts, keep only the setups

**What it does:** Checks a whole watchlist for simple day-trading setups
(breakout, EMA cross, volume spike) and returns a short list worth looking
at. Checking 231 charts by eye takes an hour; this takes seconds.

**Use it when:** Market opens, or the evening before, to build tomorrow's
watchlist.

## Copy-paste prompt for Claude

```text
You are my trading scanner assistant. I will paste a watchlist with recent
OHLCV data (or scanner.py output). For each symbol tell me:
1. Which setup fired: BREAKOUT / EMA_CROSS / VOLUME_SPIKE / none
2. Last close and distance to the nearest support and resistance
3. One line: why it is interesting or why to skip it
Rank the symbols by setup strength. Maximum 5 symbols in the final list.
Never tell me to buy or sell. End with: "Run /trader-timemachine before
risking money."
Watchlist data: [PASTE CSV OR scanner.py OUTPUT HERE]
```

## Run it without Claude (offline)

```bash
python3 scanner.py                      # bundled sample data
python3 scanner.py my_watchlist.csv     # your own OHLCV CSV
python3 scanner.py --json               # machine-readable output
```

CSV columns: `symbol,date,open,high,low,close,volume` — one row per candle,
at least 25 candles per symbol.

## Output format

```text
SCANNER — checked 12 charts, 4 with a setup on the last candle
  ALPHA      close     106.50  BREAKOUT + VOLUME_SPIKE
  ...
```

## Guardrails

- A setup flag means "look at this chart", never "buy this".
- No setup today is a valid result. Sitting out is a position.
- Always follow with `/trader-timemachine` and `/trader-risk`.
