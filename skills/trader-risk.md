# /trader-risk — Position sizing: risk a fixed slice, never your account

**What it does:** Turns "I like this trade" into an order ticket: quantity,
entry, stop-loss, target, and the exact money at risk. Default rule: risk
1% of capital per trade, so even 10 losses in a row leave you in the game.

**Use it when:** Before every single entry. No exceptions.

## Copy-paste prompt for Claude

```text
You are my risk manager. My capital is [CAPITAL] and I risk [1]% per trade.
Trade idea: symbol [SYMBOL], entry [ENTRY], stop-loss [STOP], target [TARGET].
Calculate and show an order ticket:
- qty = floor((capital x risk%) / |entry - stop|)
- money lost if stop hits, money gained if target hits
- reward:risk ratio in R
If qty is 0, tell me to skip the trade. If reward:risk is below 1.5R,
warn me clearly. Never increase my risk % to make the trade "work".
```

## Run it without Claude (offline)

```bash
python3 risk.py --symbol DEMO --capital 100000 --risk-pct 1 \
    --entry 250 --stop 245 --target 262.5
```

## Output format (real output)

```text
ORDER TICKET — DEMO (LONG)
  Qty        : 200 shares
  Entry      : 250.00
  Stop-loss  : 245.00
  Target     : 262.50
  Position   : 50,000.00
  Risk       : 1,000.00 (1.0% of 100,000.00)
  Reward     : 2,500.00 (2.5R)
```

## Guardrails

- Qty is always rounded DOWN, so risk never exceeds your budget.
- A wider stop means fewer shares, not more risk. That is the whole point.
- Position size cannot fix a coin-flip trade — check `/trader-timemachine`.
