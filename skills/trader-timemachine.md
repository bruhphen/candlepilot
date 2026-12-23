# /trader-timemachine — Replay the trade 10,000 times before you take it

**What it does:** Monte Carlo simulation of your exact trade (entry,
stop-loss, target). It replays the trade 10,000 times and reports how often
price hits the target first vs the stop-loss first. If the expected value
is near zero, the trade is a coin flip and CandlePilot **blocks** it.

**Use it when:** After the scanner finds a setup, before sizing the position.

## Copy-paste prompt for Claude

```text
You are my trade replay analyst. Trade: entry [ENTRY], stop-loss [STOP],
target [TARGET], typical daily volatility [2]%, horizon [5] days.
Explain in simple words:
1. Roughly how often target is hit before stop, and why
2. The reward:risk ratio and what win-rate I need just to break even
3. Verdict: is this a coin flip or a real edge? Be blunt.
Remind me to run timemachine.py for the actual simulation numbers.
Do not promise profits. This is discipline, not prediction.
```

## Run it without Claude (offline)

```bash
# No trend assumed -> honest coin flip -> BLOCK
python3 timemachine.py

# With a justified trend assumption from your setup
python3 timemachine.py --entry 100 --stop 98 --target 104 \
    --volatility 2 --days 5 --drift 0.4
```

## Output format (real output)

```text
TIME MACHINE — replayed this LONG trade 10,000 times
  Entry 100.00 | Stop-loss 98.00 | Target 104.00 | Volatility 2.0%/day | Horizon 5 days | Drift +0.4%/day
  Hit target first   : 43.7% (4,366 replays)
  Hit stop-loss first: 45.6% (4,560 replays)
  Hit neither        : 10.7% (1,074 replays)
  Edge               : -1.9 percentage points
  Expected value     : +0.42R per trade
  VERDICT: OK — the replay shows an edge. Still size the position with risk.py before entering.
```

## Guardrails

- Drift is YOUR assumption. Default 0 blocks almost everything — correctly.
  Only raise it when your setup/backtest justifies a trend.
- Simulation assumes random-walk prices. Real markets gap and trend.
- A BLOCK verdict means skip or redesign the trade. Never override it
  because you "feel" the stock will move.
