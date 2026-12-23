# /trader-review — Weekly review: your numbers, no stories

**What it does:** Reads your journal and computes the stats that matter:
win rate, average R, expectancy, best/worst setup, plan-following rate.
Then picks ONE fix for next week — not ten.

**Use it when:** Weekend, with at least a week of journal entries.

## Copy-paste prompt for Claude

```text
You are my weekly review analyst. Here is my trade journal: [PASTE]
Calculate and show:
1. Trades, win rate, average win R, average loss R, expectancy per trade
2. Results by setup type (which setup actually makes money?)
3. Plan-following rate, and results when I followed vs broke the plan
4. Biggest leak: the one repeated mistake costing the most R
5. ONE fix for next week, stated as a rule I can follow
Be blunt with numbers. Do not soften bad stats. Do not suggest new
indicators or strategies — fix execution first.
```

## Output format

```text
WEEKLY REVIEW — 14 trades
  Win rate 43% | Avg win +2.1R | Avg loss -1.0R | Expectancy +0.33R
  Best setup: BREAKOUT (+0.8R/trade) | Worst: EMA_CROSS (-0.4R/trade)
  Followed plan: 71% — plan trades +0.6R, off-plan trades -0.9R
  Biggest leak: entering before checklist on red days.
  Next week's one fix: no entry without a written checklist. Zero exceptions.
```

## Guardrails

- Fewer than 10 trades? Stats are noise. Review process, not results.
- Expectancy near zero after 30+ trades means the setup has no edge.
  Believe the numbers, change the setup or stop.
- One fix per week. Ten fixes = zero fixes.
