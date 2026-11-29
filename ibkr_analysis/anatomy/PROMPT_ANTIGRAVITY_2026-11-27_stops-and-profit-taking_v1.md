# Antigravity brief: stop-loss and profit-taking rules for a live SPX intraday strategy and for "Dip-buy calls v2.0"

Written 27 Nov 2026 20:01 AEST by Claude for the owner.

This is research only. You place no orders, log in to no broker, use no paid data and install nothing. You do not touch the cron jobs, the paper books or the VPS.

The owner reads the report on a phone, so write it in plain words and keep it short.

## The question (owner's words, shortened)

"Supposing we do have a live strategy, intraday and dip-buy: stop loss and profit taking, what are we going to do with those things?"

The owner wants a rule set they could follow on the day each strategy goes live, with evidence behind every line where evidence exists.

## Facts to start from (do not re-derive)

### The owner's setup

- Options only. The owner buys calls and puts and does not sell options. No margin. No holding SPY shares.
- Intraday trading is in SPX same-day options (0DTE). The dip-buy uses SPY calls.
- Up to 50% of the account may go on premium in one trade. That is a ceiling, not a target. The sizes found best were:
  - dip-buy: 15% for trigger A, 10% for B, 5% for C;
  - same-day calls: 2-5%.

### Where the strategies stand

- **Intraday:** no strategy with an edge exists yet. Over 6,000 entry rules failed after the bid / ask.
  - A mechanical copy of the owner's exits (take +8%, cut -11%, out in 5 or 15 minutes) lost 9-17% of premium a trade. It did no better than random entries (`D:\0dte\ibkr_analysis\PREREG_2026-11-27_owner-exit-style_v1.md`).
  - A same-day option costs about 4-6% of premium in bid / ask for each round trip.
- **Dip-buy calls v2.0:** `anatomy\STRATEGY_2026-11-25_dip-buy-calls-v2.0.md`. It is one strategy with three triggers:
  - A, fear: 5% out of the money, at least 30 days, sell after 5 days;
  - B, deep: 2% out of the money, at least 7 days, sell at the first close above the 5-day average;
  - C, ordinary: at the money, at least 7 days, same exit as B.
  - It has been on forward paper since 20 Nov 2026.

### Dip-buy exits that are closed (do not repeat)

Details are in `anatomy\PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md`, Parts AU-BE, and in your own `AG_REPORT_2026-11-25_exit-model_v2.md`, as checked in `CLAUDE_CHECK_2026-11-25_ag-exit-model_v2.md`.

- Already tested and not better than the baselines:
  - closing-only exits: take-profit and stop on the call, SPY +1% target, first down close, time stop on day 3;
  - daily swing, trend and VIX holds;
  - rolling into 1-day calls;
  - close-through-EMA exits;
  - the learned end-of-day exit model.
- At any minute:
  - optimal stopping and the logistic model were clearly worse;
  - profit plus give-back (F3) came out about even. It changed 21 trades and improved 11, but it sold three calls that went on to make +296% to +414%.
- The book is carried by a few very large winners. Any exit that sells early pays for that.
- Never tested:
  - a **hard stop at any minute** (on the call's bid, or on SPY's price);
  - **selling half on a spike and holding the other half** at minute quotes. This was an observation at closing prices only: half at +50%, the rest at the normal exit, was better in all 3 periods.

## Part 1: desk research, execution facts (do this first)

Use primary sources only: the broker's own pages, Cboe, OCC and the exchange. Mark every line SOURCE (with a link) or UNVERIFIED.

1. **IBKR and moomoo, US options:**
   - Which stop order types exist: stop, stop-limit, trailing, bracket and OCO.
   - What price triggers a stop on an option (last, bid / ask, or a "double bid/ask" style trigger method).
   - Whether stops rest on the exchange or at the broker.
   - Whether stops work outside regular hours.
   - What happens to a stop-market order in a wide 0DTE market.
2. **SPX 0DTE (SPXW):**
   - last trading time and settlement (PM, cash);
   - whether a position held into the close is settled automatically;
   - any order types the broker refuses on SPXW.
3. **SPY calls held near expiry:**
   - auto-exercise rules (OCC exercise by exception) and what IBKR / moomoo do when the account cannot pay for 100 shares. A SPY call exercised needs about $60,000 per contract, and the owner has no margin.
   - the broker's own deadline for closing or liquidating positions before expiry.
4. **Overnight gaps:** a stop does not protect against a gap open. State how far SPY has gapped against a dip-buy entry on the 85 v2.0 trades (from the data in Part 2).

## Part 2: dip-buy, stops and half-sales at any minute (data is ready)

### Data

| What | Where |
|---|---|
| Real 1-minute bid / ask of the exact call of each v2.0 trade, entry day to last allowed day (85 trades, 2016-2025: 18 A, 21 B, 46 C) | `anatomy\optB_out_v1\spy_intraday_calls_v2trades_v1.parquet` (date, minute, symbol, bid, ask) |
| Trade list | `anatomy\optB_out_v1\spy_intraday_v2trades_plan_v1_trades.csv` (entry, trigger, strike, expiry, symbol, paid_ask_close, last_day) |
| SPY 1-minute bars | `D:\0dte\ibkr_analysis\minute_matrix\holdout_work_massive\panel_massive_2025_26.parquet` (d, m, open, high, low, close, volume; m 570 = 09:30) |
| Your own loaders and the baseline exits | `anatomy\ag_exit_model_v2.py`. Reuse it; do not rewrite it. |

### Conventions (same as your v2 work)

- Quote row `minute` = m is the market at the END of SPY bar m. Rows run from 570 to 958.
- A decision made on data through bar T fills at the bid of the first row with minute >= T + 1 and a positive bid.
- No sale on the entry day.
- A trade never sold is sold at the last bid of its last allowed day.
- Return r = (sale bid - paid_ask_close - 0.014) / paid_ask_close.
- Money a year at 10% sizing = sum of ln(1 + 0.10 r) / years x 100.

### Step 0

Reproduce your v2 baseline: A+B and C, for 2016-19 and for 2020-25. If it does not match `ag_exit_trades_v2.csv`, stop.

### Arms (fixed now; nothing added after results)

Every arm keeps the trigger's normal exit for whatever it does not sell.

| Arm | Rule |
|---|---|
| S50 | Sell all if the call's bid is at or below 50% of the price paid, at any minute |
| S70 | Same, at 30% of the price paid (-70%) |
| SL | Sell all if a SPY 1-minute close is below the entry day's low (the dip low) |
| H50 | Sell half the first time the bid is at or above 1.5 x the price paid. The other half takes the normal exit |
| H100 | Same, at 2.0 x the price paid |
| H50+S70 | H50 and S70 together |

### Scoring

- Paired against the baseline on the same trades. Primary line: A+B (39 trades). Report C separately.
- For each arm, report:
  - the difference in money a year for 2016-19 and for 2020-25;
  - trades better / worse;
  - a 90% trade-bootstrap range;
  - the result without the 2 best trades;
  - the worst single trade;
  - the largest drop at 10% sizing.
- **CONFIRMED** only if the difference is positive in BOTH halves AND the bootstrap range is above 0.
  - Stop arms only: also report how many stopped trades would have ended above the price paid under the baseline ("stopped then recovered").
- Six arms means one will look good by luck. Say so, and do not pick a winner that fails the bar.

## Part 3: intraday SPX 0DTE, which exit structure keeps an edge

No intraday entry has an edge. An exit rule on random entries cannot make money; it only reshapes the results and adds spread cost. So judge exits by **how much of a known, planted edge they keep after the bid / ask.**

### Data

- The owner's SPY option chain, every contract, cbbo-1m, 3 Nov 2025 - 30 Oct 2026, on train2: `~/mm/in/owner_spy_chain_20251103_20261030/options/<date>.parquet`.
  - Rows are stamped at the END of the minute. Read the schema with pyarrow first.
  - Use 249 usable days; 30 Oct is partial.
  - It stands in for SPX (SPX is about 10.03 x SPY).
- SPY price: the chain's own `raw/` SPY 1-second quotes, or `D:\0dte\market_data\moomoo\1m\SPY` (time_key = END of the bar).
- Optional replication of the top 3 exits only, on real SPXW quotes Jan 2024 - Oct 2025: train2 `~/spxday/quotes/<date>.parquet`.
  - **Use only strikes within 10 points of the price.** Wider strikes leak that day's future high / low.
- Run on train2 with `nice`, at most 4 workers, and delete temporary big files. The owner's IBKR trades never go to train2.

### Entries

- Random decision minutes, 10:00-15:00 New York, about 20 a day.
- At each minute, take the same-day SPY call or put at the strike nearest the price (coin flip for call or put).
- Buy at the ask of the first row stamped after the decision minute. Mark every later minute at the bid.

### Planted edge

- For each entry, draw a hidden horizon H from {10, 20, 30, 45, 60} minutes. Label the entry "right" if SPY moved its way over H.
- Build entry sets with a hit rate of 50% (no edge), 55%, 60% and 65% by sampling right / wrong entries.
- Exits never see H or the label.
- The trap: time exits that match H look good. Report each exit per H, and mixed over H.

### Exits (fixed now; at most 12)

| Exit | Rule |
|---|---|
| T15, T30, T60 | Time exit at 15, 30 or 60 minutes |
| TC | Time exit at the 15:55 quote |
| S35+T30 | Cut at a -35% bid, else out at 30 minutes |
| S50+T60 | Cut at a -50% bid, else out at 60 minutes |
| P50+S35+T30 | Take +50%, else cut at -35%, else out at 30 minutes |
| P100+S50+T60 | Take +100%, else cut at -50%, else out at 60 minutes |
| G | After the bid reaches +20%, sell when it gives back 30% of its best gain; else out at 60 minutes |
| U+T30 | Sell if SPY moves 0.15% against the trade; else out at 30 minutes |
| E1 | The owner's style: +8% / -11% / 5 minutes |
| E2 | The owner's style: +8% / -11% / 15 minutes |

All exits are out by 15:55 at the latest.

### Measure, per exit and per planted level

- Mean % of premium after the bid / ask, median, win rate, 5th percentile and the worst day.
- **Edge kept** = the mean at 55 / 60 / 65% minus the mean at 50%.

### Split

- Build: Nov 2025 - Apr 2026. Check: May - Oct 2026.
- An exit counts only if its rank by edge kept holds in both halves (rank correlation is reported).
- Judge by days, not minutes: day-block bootstrap.

## Part 4: the playbook (the deliverable the owner will use)

One page per strategy: "SPX intraday" and "Dip-buy calls v2.0". Each line is labelled TESTED (with the number), SOURCE (with a link), BOOK RULE (with book and page; the skills in `anatomy\.claude\skills` hold McMillan, Passarelli and Augen) or OPERATIONAL CHOICE (no evidence; say why it is sensible).

Each page covers:

- Maximum loss per trade, as the share of the account spent on premium. For a bought option, the size IS the stop.
- The stop, or why there is none.
- The take-profit, or why there is none.
- The time stop.
- Daily and weekly loss limits (intraday).
- The order types to use at the broker, and which to avoid.
- What to do on a partial fill, a gap open, an expiry-day position and a halted or very wide market.
- A short "never" list.

## Rules of work

- Work in `D:\0dte\ibkr_analysis\anatomy`. New files only, prefixed `ag_stops_`. Do not edit or delete existing files.
- **Before any result, write `PREREG_2026-11-27_ag-stops-and-profit-taking_v1.md`** with the clock time and the arms, exits and pass rules above. Amend only before results, and say so.
- Read the clock with Python: `py -3.14 -I -c "import datetime,zoneinfo;print(datetime.datetime.now(zoneinfo.ZoneInfo('Australia/Brisbane')))"`. Git Bash's `TZ=` prints UTC on this laptop. Times are in AEST.
- Python on the laptop: `py -3.14 -I -X utf8`, with numpy, pandas and pyarrow only. Install nothing.
- Do not open, read or use any of these confidential files:
  - `trading_strategy_v1.txt`
  - `STRATEGY_V3_SPX_2026-11-27.md`
  - `layer4_identify_owner_v1.py`
  - `layer58_owner.py`
  - `reversal_0dte_quotes_v*.py`
  - `optB_partAV_reversal_exit_v1.py`
  - anything in `D:\0dte\ibkr_analysis\paper_bots\`
  - the owner's IBKR fills
- No look-ahead. "The day's high" means the high so far. Never fill at a quote from the decision minute or before it.
- If a result looks too good, assume a bug and check 5 trades by hand against the raw quotes.

## What to hand back

1. `ag_stops_dipbuy_v1.py` and `ag_stops_dipbuy_trades_v1.csv` (one row per trade and arm).
2. `ag_stops_intraday_v1.py`, run on train2, with its output table copied back to the laptop.
3. `AG_REPORT_2026-11-27_stops-and-profit-taking_v1.md`, at most three pages:
   - the verdict in two sentences;
   - the Part 1 facts;
   - the Part 2 table;
   - the Part 3 table (edge kept per exit, in both halves);
   - the two playbook pages;
   - what could not be checked.

Nothing here is proven or advice. A rule that passes is a candidate for forward paper only.

## What I (Claude) would have done

1. **Part 1 first.** It is cheap and probably the most useful part.
   - The SPY call auto-exercise question can cost more than any stop rule: one exercised contract needs about $60,000 in a no-margin account.
   - Stop-market orders on wide 0DTE options can fill far below the trigger. Settle these before any testing.
2. **Part 2 next.** The data and loaders are ready, so it is about two hours.
   - My expectation: hard stops (S50, S70, SL) cost money. Dip-buy calls often trade lower before the bounce, so the stop sells near the bottom, and the book lives on a few huge winners.
   - The half-sale (H50) is the only arm with any earlier hint. If H50 passes, it is the one rule I would put on forward paper beside v2.0.
   - The likely honest answer for the dip-buy: no price stop. The size (15 / 10 / 5%) is the stop, the existing time exits stay, and every call is closed before its expiry day to avoid exercise.
3. **Part 3 last, and keep it small.**
   - The risk is the planted-edge design. If H leaks into the exits, short time exits look best. Report per H, and do not trust a winner that only wins at one H.
   - My expectation: tight stops and small targets (E1, E2) throw away most of a planted edge to the spread. Time exits with a wide stop (S50+T60) keep the most.
4. **Skip:** any learned or ML exit model (two failed on this book), trailing-stop grids, and more than the 12 exits listed.
5. **Stop and ask the owner** if:
   - Step 0 does not reproduce;
   - a train2 file is missing;
   - Part 3 would need more than about 2 hours of train2 CPU;
   - a broker fact changes the plan (for example, stops not allowed on SPXW).
