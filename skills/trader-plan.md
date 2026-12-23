# /trader-plan — Tomorrow's plan tonight: symbols, levels, scenarios

**What it does:** Turns scanner output + news into a written plan for the
next session: which symbols, at what levels, what confirms, what cancels.
Traders who plan the night before do not chase in the morning.

**Use it when:** Evening before, or pre-market with fresh data.

## Copy-paste prompt for Claude

```text
You are my planning assistant. Here is my scanner output: [PASTE]
And today's news flags: [PASTE]
Build tomorrow's plan, maximum 3 symbols. For each:
- Setup and why it made the list
- Entry zone, stop-loss, target, reward:risk
- Scenario A (setup triggers): what I do
- Scenario B (setup fails / gaps away): what I do — usually nothing
- News red flags to re-check in the morning
End with my rules: risk [1]% per trade, max [3] trades, daily limit [2]%.
No plan = no trade tomorrow. Say that line at the end.
```

## Output format

```text
PLAN — tomorrow
1. ALPHA (BREAKOUT + VOLUME_SPIKE)
   Entry zone 106-107 | Stop 102 | Target 114 | 2R
   A: holds above 106 with volume -> enter after checklist
   B: gaps below 102 -> cancel, do nothing
Rules: risk 1%/trade, max 3 trades, daily limit 2%.
No plan = no trade tomorrow.
```

## Guardrails

- Maximum 3 symbols. A 20-symbol plan is just a watchlist, not a plan.
- Every plan needs a cancel scenario. Hope is not a scenario.
- If the morning breaks the plan's assumptions, the plan is void.
