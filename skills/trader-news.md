# /trader-news — News that can move your stocks, nothing else

**What it does:** Filters the day's headlines down to the few that can
actually move the symbols on your watchlist, and marks anything dangerous
(earnings, results, regulatory action) before you enter a trade.

**Use it when:** Before market open, and before entering any trade.

## Copy-paste prompt for Claude

```text
You are my pre-market news filter. My watchlist is: [LIST SYMBOLS].
From the headlines I paste below, give me only:
1. RED FLAGS: earnings/results today, trading halts, regulatory or legal
   news, guidance cuts — anything that can gap a stock. Symbol + one line.
2. CATALYSTS: upgrades, big orders, sector news that supports a setup.
   Symbol + one line.
3. IGNORE: everything else, do not even list it.
If a symbol has a red flag, say "AVOID TODAY" next to it.
Do not predict prices. Do not give buy/sell advice.
Headlines: [PASTE HEADLINES HERE]
```

## Output format

```text
RED FLAGS
  DEMO — quarterly results after close today. AVOID TODAY.
CATALYSTS
  ALPHA — sector tailwind, breakout setup still valid.
```

## Guardrails

- Claude cannot browse live news unless your setup gives it a source.
  Paste real headlines; never trust invented ones.
- Earnings day = gap risk. A stop-loss does not protect against gaps.
- News explains moves after they happen. It is a risk filter, not a signal.
