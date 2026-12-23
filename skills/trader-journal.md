# /trader-journal — Journal every trade: the data that makes you better

**What it does:** Records each trade with setup, plan, execution, result in
R, and one lesson. After 30 journaled trades you stop guessing what works —
your own numbers tell you.

**Use it when:** Immediately after exiting any trade, win or lose.

## Copy-paste prompt for Claude

```text
You are my trade journal. Record this trade in a clean table row:
Date [DATE], symbol [SYMBOL], setup [SETUP], entry [ENTRY], stop [STOP],
target [TARGET], qty [QTY], exit [EXIT], result in R [calculate],
followed my plan? [YES/NO], emotion before entry [1-5], lesson [one line].
Then tell me:
1. Was the loss/win inside my risk budget?
2. One pattern you notice vs my previous entries I paste below.
Never praise or blame the outcome. Judge only whether I followed the plan.
Previous entries: [PASTE JOURNAL SO FAR]
```

## Output format

```text
2026-12-23 | DEMO | BREAKOUT | E 250 S 245 T 262.5 | Qty 200 |
Exit 262.5 | +2.5R | Plan: YES | Emotion: 2 |
Lesson: Waited for checklist, entry felt boring. Good.
```

## Guardrails

- Result is recorded in R, not money — R keeps you honest across sizes.
- "Followed plan? NO" trades get reviewed first, even if they won.
- No journal entry = the trade officially did not happen. Journal anyway.
