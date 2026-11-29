> **SUPERSEDED 25 Nov 2026 13:45 AEST by `PROMPT_ANTIGRAVITY_2026-11-25_dip-buy-exit-model_v2.md`** (owner: exits must be checkable at any time of day, not only at the close). Do not use this version.

# Brief for Antigravity: build ONE proper exit model for "Dip-buy calls v2.0"

Written 25 Nov 2026 13:25 AEST by Claude for the owner. The owner's view: "we need almost another agent or strategy to determine
when to exit". Entries are settled (your own grid search today said keep v2.0). Your job is the exit only: a model that looks at
an open trade and decides HOLD or SELL, judged on real option prices it was not fitted on.

Work only in `D:\0dte\ibkr_analysis\anatomy`. Research only: no orders, no paid data, no installs, nothing on the servers.
The owner reads the report on a phone: plain words, short.

## 1. What already failed (do not repeat; read Parts AU to BE of `PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md`)

| Exit idea | Result |
|---|---|
| Fixed 5 days vs first close above the 5-day average | both stay as the baselines (fear: 5 days; deep / ordinary: 5-day average) |
| Sell at the first down close; SPY +1% target; time stop day 3; take-profit / stop on the call | not better |
| Hold length from daily swing highs / trend state / VIX | not better (longer holds cost time value) |
| Rolling into 1-day calls | much worse |
| Two halves (half at +50%, half at the normal exit) | slightly better in all periods for deep dips, but not the pre-registered pick: observation only |
| **Learned exit model on END-OF-DAY inputs** (`optB_partBE_exit_model_v1.py`: optimal stopping by ridge regression, trained on 1994-2013 estimated call paths) | **failed on real quotes: it learned "hold longer"; winners 67% -> 38%, money a year worse in both halves** |

Lesson: one price a day on about 170 trades is not enough. **The only information not yet used is INTRADAY: how each day of the
trade unfolded.** That is what you are to use.

## 2. The design that keeps the verdict honest

There are no intraday prices for these multi-day calls, only one real bid / ask at each close. So:

- **The model decides once a day, at the close, using that day's minute-by-minute SPY behaviour plus the end-of-day inputs.**
  A SELL is filled at that close's real BID. This makes every verdict number a real quote.
- An intraday sale (selling at 11:00, say) could only be priced by a formula. You may report it as "estimate only", clearly
  separated, and it never counts toward the verdict.

## 3. Data (all local)

| What | Where |
|---|---|
| SPY 1-minute bars, 2016-01-04 to 2026-07-09 (columns d, m, open, high, low, close, volume; m = minute of the day, 570 = 09:30, 959 = 15:59) | `D:\0dte\ibkr_analysis\minute_matrix\holdout_work_massive\panel_massive_2025_26.parquet` |
| SPY daily + dividends | `optB_out_v1\stitched_daily_now.csv`, `optB_out_v1\stitched_div_now.csv` |
| VIX daily | `D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv` |
| SPY end-of-day option quotes 2014-2025 | `D:\0dte\market_data\hf_gemini\batch4\spy_oi_by_strike_kaggle.parquet` |
| The trade paths (entries, contracts, daily real bids, baseline exits) | functions `entries`, `build_real`, `sell_value`, `base_k` in `optB_partBE_exit_model_v1.py` - reuse them by `exec`, do not rewrite |

Minute data starts in 2016, so the test period is **entries from 2016-01-04 to 2025-12-23**.
Python: `py -3.14 -I -X utf8`. Only numpy, pandas and pyarrow exist (no scikit-learn, scipy or lightgbm, and none may be installed),
so models are ones you can write in numpy: ridge / logistic regression, or a short rule list.

## 4. Step 0 - reproduce before anything else

Run `optB_partBE_exit_model_v1.py` unchanged (arguments: the anatomy folder, the option parquet). It must print, for the test rows:

| Row (real quotes 2014-2025) | Trades | Mean, baseline -> model | Winners | Money a year at 10% sizing, 2014-19 ; 2020-25 |
|---|---|---|---|---|
| A+B | 45 | +45.8% -> +50.3% | 67% -> 38% | +11.50 -> +4.69 ; +17.75 -> +15.12 |
| C | 55 | +10.1% -> +25.7% | 62% -> 49% | -10.65 -> -4.62 ; +17.72 -> +22.66 |

If not, stop and report. Then recompute the BASELINE exits on your 2016-2025 trade set and show them: that is the line to beat.

"Money a year at 10% sizing" = sum of ln(1 + 0.10 x r) over the trades / years x 100, where r is the trade's return on premium.

## 5. What "proper" means here (fixed rules; write them into your plan before any model result)

1. **Declare first, then run.** Before fitting anything, write `PREREG_2026-11-25_antigravity-exit-model_v1.md` with the clock
   time: the inputs (at most 8, each defined exactly, each known at the close it is used), the model family, how thresholds are
   set, and these judging rules.
2. **At most THREE model families**, for example: (a) optimal stopping by regression (as Part BE) with intraday inputs;
   (b) a logistic "the bounce is over" classifier; (c) a rule list of at most 3 conditions. Nothing is added after results are seen.
3. **Every setting is chosen inside the training years only.** Evaluation is leave-one-year-out over 2016-2025: fit on the other
   nine years' trades, decide the held-out year's trades, repeat for all ten years, and score the stitched decisions.
   No threshold, weight or input list may be chosen by looking at the stitched score.
4. **Primary line: triggers A + B together** (the two that matter). The model is CONFIRMED only if ALL hold:
   - its stitched money a year at 10% sizing beats the baseline exits in BOTH 2016-2019 and 2020-2025;
   - its win rate is not more than 10 points below the baseline's;
   - it beats at least 98.3% of placebo runs over 2016-2025 (see 5; 98.3% because three families are tried).
5. **Placebo:** rerun the identical leave-one-year-out procedure 300 times with the intraday inputs shuffled between trade-days
   (end-of-day inputs left alone). This shows what the procedure earns from luck and from the end-of-day inputs alone.
6. **Say what it learned.** Report days held against the baseline, how often it sold earlier / later, and the three most
   influential inputs. If it has again simply learned "hold longer" or "sell at once", say so.
7. Also report (no verdict): each trigger alone, trigger C, the result without the 2 best trades, and the largest drop at 10% sizing.
8. If nothing passes, the answer is "keep the simple exits". That is an acceptable result; do not rescue it with a fourth idea.

Ideas for intraday inputs (choose and define your own; these are examples): where the close sits in the day's range; the
last-hour return; the first-hour return; the gap at the open; the day's high as a gain over the entry close (did the bounce
already happen intraday and fade?); close against the day's volume-weighted average price; intraday range against the 20-day
average range; volume against its 20-day average.

Be realistic: there are about 40 fear + deep trades and about 45 ordinary ones in 2016-2025. Keep the model small.

## 6. Rules of work

- New files only, prefixed `ag_exit_`. Do not edit or delete existing files. Do not touch `train2`, cron jobs or paper books.
- Do not open, read or use `trading_strategy_v1.txt`, `layer4_identify_owner_v1.py`, `layer58_owner.py`,
  `reversal_0dte_quotes_v*.py` or `optB_partAV_reversal_exit_v1.py` (the owner's own rule is confidential).
- No look-ahead: an input at close t uses minute bars up to and including 15:59 of day t only. A decision at close t is filled
  at close t's bid.
- A day with no bid cannot be sold on; a trade with no bid at its last allowed day uses the last available bid (as `sell_value`).
- Read the clock for every time you write (`Get-Date`); times in AEST.
- If a result looks too good, assume a bug and check 5 trades by hand against the raw quotes.

## 7. What to hand back

1. `ag_exit_model_v1.py`, `ag_exit_trades_v1.csv` (one row per trade: entry, trigger, baseline exit day and return, model exit
   day and return, the inputs on the exit day).
2. `AG_REPORT_2026-11-25_exit-model_v1.md`, at most two pages:
   - the verdict in one sentence;
   - Step 0 table;
   - per family: baseline against model (trades, winners, mean, money a year in each half, days held), the placebo percentile;
   - what the model learned, in plain words;
   - what could not be checked.

Anything that passes is a candidate for forward paper trading only. Do not call it proven, and do not call it advice.
