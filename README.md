# CandlePilot 🕯️

**Claude skills + free Python tools for day traders: scan hundreds of
charts, replay a trade 10,000 times before taking it, and block coin-flip
trades before they cost you money.**

> ⚠️ **Not financial advice.** CandlePilot is a discipline and planning
> toolkit. It cannot predict markets and guarantees no profit. Trading can
> lose money — never trade money you cannot afford to lose.

---

## The 30-second explanation

Most day traders lose for three boring reasons: they watch too few charts
(or stare at all of them), they take trades that were coin flips, and they
size positions by feeling. CandlePilot fixes exactly those three:

1. **Scanner** — checks your whole watchlist for setups in seconds.
2. **Time Machine** — replays your trade 10,000 times. No edge? **BLOCKED.**
3. **Risk ticket** — quantity calculated from your risk budget, not emotion.

Plus 11 copy-paste Claude skills (`/trader-scanner`, `/trader-news`,
`/trader-risk`, `/trader-timemachine`, `/trader-entry`, `/trader-budget`,
and 5 more) that turn Claude into your planning, journaling and review
assistant. The Python tools run **offline, free, no API key**.

## Quick start (3 commands)

You need Python 3.10+. Nothing to install — standard library only.

```bash
git clone https://github.com/bruhphen/candlepilot
cd candlepilot
python3 scanner.py
```

Then try the other two:

```bash
python3 timemachine.py --drift 0.4
python3 risk.py --symbol DEMO --capital 100000 --risk-pct 1 --entry 250 --stop 245 --target 262.5
```

## What you will get (real output)

### 1. Scanner — 12 sample charts checked, 4 setups found

```text
$ python3 scanner.py
SCANNER — checked 12 charts, 4 with a setup on the last candle
  ALPHA      close     106.50  BREAKOUT + VOLUME_SPIKE
  HOTEL      close     154.43  BREAKOUT + EMA_CROSS
  BRAVO      close     110.60  BREAKOUT
  CHARLIE    close      62.84  VOLUME_SPIKE
  Next step: run timemachine.py on any trade you like, then size it with risk.py.
```

Setups detected: **BREAKOUT** (close above the previous 20 bars' highest
high), **EMA_CROSS** (EMA9 crosses above EMA21), **VOLUME_SPIKE** (volume
≥ 2× the 20-bar average). Feed it any watchlist CSV — 12 charts or 231,
same command.

### 2. Time Machine — the coin-flip blocker

No trend assumed (the honest default): the trade is a coin flip in money
terms, so it gets blocked.

```text
$ python3 timemachine.py
TIME MACHINE — replayed this LONG trade 10,000 times
  Entry 100.00 | Stop-loss 98.00 | Target 104.00 | Volatility 2.0%/day | Horizon 5 days | Drift +0%/day
  Hit target first   : 30.1% (3,009 replays)
  Hit stop-loss first: 59.4% (5,936 replays)
  Hit neither        : 10.6% (1,055 replays)
  Edge               : -29.3 percentage points
  Expected value     : +0.01R per trade
  VERDICT: BLOCK — coin flip. Expected value is near zero, so do not risk money on it. Find a setup with a real edge, or skip the trade.
```

With a trend assumption your setup actually justifies (`--drift 0.4` =
+0.4%/day in the trade's favour):

```text
$ python3 timemachine.py --drift 0.4
TIME MACHINE — replayed this LONG trade 10,000 times
  Entry 100.00 | Stop-loss 98.00 | Target 104.00 | Volatility 2.0%/day | Horizon 5 days | Drift +0.4%/day
  Hit target first   : 43.7% (4,366 replays)
  Hit stop-loss first: 45.6% (4,560 replays)
  Hit neither        : 10.7% (1,074 replays)
  Edge               : -1.9 percentage points
  Expected value     : +0.42R per trade
  VERDICT: OK — the replay shows an edge. Still size the position with risk.py before entering.
```

Notice: target is hit *less* often than the stop, yet the trade is good —
because the reward (2R) is double the risk. Win rate alone lies; expected
value doesn't.

### 3. Risk ticket — quantity from budget, not feeling

```text
$ python3 risk.py --symbol DEMO --capital 100000 --risk-pct 1 --entry 250 --stop 245 --target 262.5
ORDER TICKET — DEMO (LONG)
  Qty        : 200 shares
  Entry      : 250.00
  Stop-loss  : 245.00
  Target     : 262.50
  Position   : 50,000.00
  Risk       : 1,000.00 (1.0% of 100,000.00)
  Reward     : 2,500.00 (2.5R)
```

Risk 1% of capital, lose at most 1,000 if the stop hits — decided *before*
entry, every time.

## The 11 Claude skills

Each skill is a markdown file in [`skills/`](skills/) with a copy-paste
prompt for Claude, the output format, and guardrails. Paste the prompt,
fill the `[BRACKETS]`, done.

| Skill | What it does | When |
|---|---|---|
| [`/trader-scanner`](skills/trader-scanner.md) | Scan a watchlist, rank setups | Pre-market |
| [`/trader-news`](skills/trader-news.md) | Red-flag news filter (earnings, halts) | Before entry |
| [`/trader-risk`](skills/trader-risk.md) | Position sizing + order ticket | Every entry |
| [`/trader-timemachine`](skills/trader-timemachine.md) | Replay the trade, block coin flips | After scanner |
| [`/trader-entry`](skills/trader-entry.md) | Final entry checklist, PASS/FAIL | Before order |
| [`/trader-budget`](skills/trader-budget.md) | Daily loss limit guard | Every morning |
| [`/trader-plan`](skills/trader-plan.md) | Tomorrow's plan: levels + scenarios | Evening before |
| [`/trader-journal`](skills/trader-journal.md) | Record trades in R + one lesson | After exit |
| [`/trader-review`](skills/trader-review.md) | Weekly stats, one fix | Weekend |
| [`/trader-alerts`](skills/trader-alerts.md) | Alert list from plan levels | Pre-market |
| [`/trader-psychology`](skills/trader-psychology.md) | Tilt check: revenge/FOMO reset | When emotional |

**Example prompt** (from `/trader-timemachine`, full set inside each file):

```text
You are my trade replay analyst. Trade: entry [ENTRY], stop-loss [STOP],
target [TARGET], typical daily volatility [2]%, horizon [5] days.
Explain in simple words:
1. Roughly how often target is hit before stop, and why
2. The reward:risk ratio and what win-rate I need just to break even
3. Verdict: is this a coin flip or a real edge? Be blunt.
```

## How it fits together

```mermaid
flowchart TD
    A[Watchlist CSV] --> B[scanner.py<br/>find setups]
    B --> C{Setup found?}
    C -- No --> D[Sit out today]
    C -- Yes --> E[timemachine.py<br/>10,000 replays]
    E --> F{Verdict}
    F -- BLOCK coin flip --> D
    F -- OK edge --> G[risk.py<br/>order ticket]
    G --> H[/trader-entry checklist]
    H --> I[Place order<br/>in your broker app]
    I --> J[/trader-journal]
    J --> K[/trader-review weekly]
    K --> B
```

CandlePilot never places orders. Your broker app does that; CandlePilot
makes sure the trade deserved to be placed.

## Configuration

| Setting | Where | Default | Meaning |
|---|---|---|---|
| `--risk-pct` | `risk.py` | `1` | % of capital risked per trade |
| `--capital` | `risk.py` | required | Your total trading capital |
| `--volatility` | `timemachine.py` | `2.0` | Stock's typical daily move, % |
| `--days` | `timemachine.py` | `5` | Trading days each replay gets |
| `--drift` | `timemachine.py` | `0` | Assumed trend %/day in trade's favour |
| `--simulations` | `timemachine.py` | `10000` | Replays per run |
| `--seed` | `timemachine.py` | `42` | Fixed seed = reproducible result |
| CSV path | `scanner.py` | sample data | Your OHLCV watchlist file |

Sample data lives in `sample_data/watchlist.csv` (12 fictional symbols ×
60 candles). Your own CSV needs columns
`symbol,date,open,high,low,close,volume`, at least 25 candles per symbol.

**Live data (optional):** `pip install yfinance`, download candles, save
them in the same CSV shape, run the scanner. Data quality and delays are
the provider's — check before trusting a signal.

## Beginner walkthrough (first session, 10 minutes)

1. Run `python3 scanner.py` — see the 4 sample setups.
2. Pick ALPHA. Pretend entry 106.5, stop 102, target 114.
3. Run `python3 timemachine.py --entry 106.5 --stop 102 --target 114`.
   It will probably BLOCK. Good — that is the lesson: no edge assumed,
   no trade.
4. Read `skills/trader-plan.md` and paste its prompt into Claude with the
   scanner output. You now have a written plan.
5. Run the tests to see everything works: `python3 -m unittest discover -s tests`

## Common mistakes and fixes

| Mistake | What happens | Fix |
|---|---|---|
| Raising `--drift` until verdict says OK | You manufactured an edge | Drift must come from your setup/backtest, decided before running |
| Treating scanner flag as buy signal | Buying every breakout, including fake ones | Flag = "look at chart", then Time Machine + checklist |
| Risking 5–10% per trade | 3 losses = account crippled | 1% default; daily limit 2% (`/trader-budget`) |
| CSV with < 25 candles/symbol | Symbol silently skipped | Export more history |
| Judging by win rate only | High win rate, still losing money | Judge by expected R (`/trader-review`) |
| Trading earnings day | Gap jumps over your stop-loss | `/trader-news` red-flag check first |
| No journal | Same mistake every week | `/trader-journal` after every exit |

## FAQ

**Does this predict prices?** No. The Time Machine simulates random-walk
paths; it tests whether your trade *structure* has an edge under your
assumptions. Anyone promising prediction is selling something.

**Why does the Time Machine block almost everything at drift 0?** Because
with no trend, expected value is ~0R — a fair coin flip. Real edges come
from setups, timing and trend. If you can't justify a drift, skipping is
the correct trade.

**Do I need a Claude subscription / API key?** The Python tools need
nothing. The skills are prompts — use them in any Claude chat. Automating
them via API is optional and costs per token (see `.env.example`).

**Which markets?** Any with OHLCV data: stocks, crypto, forex, indices.
Prices are just numbers to the tools.

**Can it place orders / auto-trade?** No, deliberately. Execution stays in
your broker app, with you pressing the button after the checklist.

**Is the sample data real?** No — 12 fictional symbols generated for the
demo, so output above is reproducible offline.

## Honest limits

- **Not financial advice, no profit guarantee.** Most day traders lose
  money. Discipline tools reduce unforced errors; they create no edge.
- Monte Carlo assumes random-walk prices with constant volatility. Real
  markets gap, trend, halt, and react to news.
- Scanner setups are simple and well-known; they are filters, not edges.
- Claude can hallucinate news/numbers — paste real data, verify outputs,
  and let the Python tools do the arithmetic.
- Claude API use (if you automate) costs money per token; the free chat
  route works fine for these prompts.
- Backtest/drift assumptions can be wrong. The BLOCK verdict is only as
  honest as your inputs.

## Roadmap

- [ ] More scanner setups (inside bar, VWAP reclaim, gap-and-go)
- [ ] Historical-path replay mode for the Time Machine (bootstrap real candles)
- [ ] Journal CSV + review stats computed locally, no Claude needed
- [ ] yfinance helper script to build watchlist CSVs in one command

## Tests

```bash
python3 -m unittest discover -s tests
# Ran 19 tests — OK
```

## License

MIT — free to use, copy and modify. See [LICENSE](LICENSE).

---

Built for traders who would rather skip a coin flip than pay for one. 🕯️
