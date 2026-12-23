# /trader-alerts — Price alerts so you stop staring at charts

**What it does:** Converts your plan levels into an alert list: entry zone,
invalidation, target. Set them in your broker/charting app, close the
screen, and let the market come to you.

**Use it when:** After `/trader-plan`, before the session.

## Copy-paste prompt for Claude

```text
You are my alert planner. Here is tomorrow's plan: [PASTE PLAN]
For each symbol, list the exact alerts to set:
- ALERT ENTRY: price entering my entry zone
- ALERT INVALID: price crossing my invalidation level (plan cancelled)
- ALERT TARGET: price reaching target (review, do not auto-anything)
Format as a checklist I can tick while setting alerts in my app.
Remind me: an alert is information, not an instruction. The entry
checklist still runs before any order.
```

## Output format

```text
ALERTS TO SET
[ ] ALPHA crosses above 106.00  (entry zone — run checklist)
[ ] ALPHA crosses below 102.00  (invalid — cancel plan)
[ ] ALPHA crosses above 114.00  (target zone — review position)
```

## Guardrails

- Alerts replace screen-staring, not the checklist.
- Invalid alert fires = plan cancelled, even if price comes back later.
- Delete yesterday's alerts. Stale alerts cause random trades.
