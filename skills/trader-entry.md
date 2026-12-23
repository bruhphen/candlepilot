# /trader-entry — Entry checklist: all boxes ticked, or no trade

**What it does:** A final pre-entry checklist so you never enter on impulse.
Setup, news, replay verdict, position size, and invalidation level must all
be written down before the order goes in.

**Use it when:** The moment before placing any order.

## Copy-paste prompt for Claude

```text
You are my entry checklist officer. I want to enter this trade:
Symbol [SYMBOL], setup [SETUP], entry [ENTRY], stop [STOP], target [TARGET],
capital [CAPITAL], risk [1]%.
Ask me / verify each item and mark PASS or FAIL:
1. Setup is from my plan, not a random tip
2. No red-flag news today (earnings, halt, regulatory)
3. Time Machine verdict is OK, not BLOCK
4. Qty sized by risk.py, risk within budget
5. Reward:risk at least 1.5R
6. I know exactly what price action proves me wrong
If anything FAILS, your final line must be: "DO NOT ENTER — [reason]".
If all pass, print the order ticket and: "Checklist complete."
```

## Output format

```text
ENTRY CHECKLIST — DEMO
  [PASS] Setup from plan (BREAKOUT + VOLUME_SPIKE)
  [PASS] No red-flag news
  [PASS] Time Machine verdict OK (+0.42R)
  [PASS] Qty 200, risk 1,000 (1%)
  [PASS] Reward:risk 2.5R
  [PASS] Invalidation: close below 245
Checklist complete.
```

## Guardrails

- One FAIL = no trade. "Almost" is how accounts die.
- Chasing a price that already ran is a FAIL, even if the setup was good.
- Write the checklist result in your journal (`/trader-journal`).
