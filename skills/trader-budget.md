# /trader-budget — Daily loss budget: know when to stop for the day

**What it does:** Sets a hard daily (and weekly) loss limit before the
session starts. Hit the limit and trading stops — no revenge trades, no
"one more to recover".

**Use it when:** Before market open, every day. Review after close.

## Copy-paste prompt for Claude

```text
You are my budget guard. Capital [CAPITAL], risk per trade [1]%,
max trades per day [3], daily loss limit [2]% of capital.
1. Calculate: risk per trade in money, daily loss limit in money,
   how many full losses end my day.
2. During the day I will report each trade result. Keep a running total.
3. If total loss reaches the daily limit, reply only:
   "DAILY LIMIT HIT. Stop trading. Journal and review tomorrow."
4. If I ask for an exception, refuse and remind me of this rule.
```

## Example numbers

```text
Capital 100,000 | risk/trade 1% = 1,000 | daily limit 2% = 2,000
Two full losses = day over. Three trades max, win or lose.
```

## Guardrails

- The limit is set BEFORE the session, never moved during it.
- A winning day also ends at max trades — overtrading gives it back.
- Weekly limit suggestion: 5% of capital, then pause and review.
