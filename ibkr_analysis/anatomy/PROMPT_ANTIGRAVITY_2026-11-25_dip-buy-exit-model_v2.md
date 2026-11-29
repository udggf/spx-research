# Brief for Antigravity (v2): build ONE proper exit model for "Dip-buy calls v2.0" - exits at ANY TIME of day

Written 25 Nov 2026 13:45 AEST by Claude for the owner. **This replaces `PROMPT_ANTIGRAVITY_2026-11-25_dip-buy-exit-model_v1.md`;
ignore v1.** The owner's correction: "check should be anytime, not start and end of day - they can be three percent different".
So the model may sell at any minute of any day of the trade, and every sale is priced on a REAL minute quote of that exact call.

Entries are settled (your grid search today said keep v2.0). Your job is the exit only.
Work only in `D:\0dte\ibkr_analysis\anatomy`. Research only: no orders, no paid data, no installs, nothing on the servers.
The owner reads the report on a phone: plain words, short.

## 1. What already failed (do not repeat; read Parts AU to BE of `PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md`)

All of these decided ONCE A DAY AT THE CLOSE:

| Exit idea | Result |
|---|---|
| Fixed 5 days vs first close above the 5-day average | both stay as the baselines (fear: 5 days; deep / ordinary: 5-day average) |
| Sell at the first down close; SPY +1% target; time stop day 3; take-profit / stop on the call | not better |
| Hold length from daily swing highs / trend state / VIX | not better (longer holds cost time value) |
| Rolling into 1-day calls | much worse |
| Two halves (half at +50%, half at the normal exit) | slightly better for deep dips, not the pre-registered pick: observation only |
| Learned exit model on END-OF-DAY inputs (`optB_partBE_exit_model_v1.py`) | failed on real quotes: it learned "hold longer"; winners 67% -> 38% |

What has never been tested: **selling during the day**. Example the owner raised: the deep-dip call bought at the 30 Sep 2021
close for $1.70. On 1 Oct its bid reached $3.32 during the day (+95%) and was $2.26 at 15:59 (+33%); on 4 Oct it was $0.73 at
15:59 (-57%). The closing-only rule never saw the $3.32.

## 2. Data (all local)

| What | Where |
|---|---|
| **1-minute real bid / ask of the exact call of each v2.0 trade, every session from the entry day to the last allowed day** (Databento OPRA consolidated quotes; 85 trades entered 2016-2025: 18 fear, 21 deep, 46 ordinary) | `optB_out_v1\spy_intraday_calls_v2trades_v1.parquet` (columns: date, minute, symbol, bid, ask). The file exists since 25 Nov 2026 15:10 AEST. If it is missing, STOP and tell the owner. |
| The trade list for that file (entry day, trigger, strike, expiry, symbol, price paid = the ask at the entry close, last allowed day) | `optB_out_v1\spy_intraday_v2trades_plan_v1_trades.csv` |
| SPY 1-minute bars 2016-01-04 to 2026-07-09 (d, m, open, high, low, close, volume; m = minute of the day, 570 = 09:30, 959 = 15:59) | `D:\0dte\ibkr_analysis\minute_matrix\holdout_work_massive\panel_massive_2025_26.parquet` |
| SPY daily + dividends; VIX daily | `optB_out_v1\stitched_daily_now.csv`, `optB_out_v1\stitched_div_now.csv`; `D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv` |
| SPY end-of-day option quotes 2014-2025 (the baselines were computed on these) | `D:\0dte\market_data\hf_gemini\batch4\spy_oi_by_strike_kaggle.parquet` |
| Entry logic, baseline exits, end-of-day paths | functions `entries`, `base_k`, `build_real`, `sell_value` in `optB_partBE_exit_model_v1.py` - reuse by `exec`, do not rewrite |

Quote timing: a quote row with `minute` = m is the market at the END of SPY 1-minute bar m (minute 570 = the quote at 09:31:00,
the end of the 09:30 bar). Minutes run 570 to 958; the quote at the 16:00 bell is not in the file, so "the close" here means the
quote at 15:59:00 (minute 958). A decision that uses SPY bars through bar T is filled at the BID of the first quote row of that
contract with minute >= T + 1 (one full minute later). Never fill at a quote from the decision minute or before it.

Python: `py -3.14 -I -X utf8`. Only numpy, pandas and pyarrow exist (no scikit-learn, scipy or lightgbm; none may be installed).

## 3. Step 0 - checks before any model

1. Run `optB_partBE_exit_model_v1.py` unchanged. Its test rows must read: A+B 45 trades, mean +45.8% -> +50.3%, winners
   67% -> 38%, money a year +11.50 -> +4.69 (2014-19) and +17.75 -> +15.12 (2020-25). If not, stop.
2. **Check the new quote file against the old one:** for every trade-day, the last intraday bid of the session against the
   end-of-day file's bid for the same contract. Report the median and the worst difference. If the median ABSOLUTE difference
   is more than 5% of the price, stop and report.
   Claude's own check when the file was built (25 Nov 2026 15:10 AEST): 235,459 rows, 599 of 599 days, 85 contracts;
   signed median -0.4%, median absolute 3.7%, 90th percentile 12.8% (the end-of-day file is quoted a little after 15:59, and
   cheap calls near expiry differ most). The ask at 15:59 on the entry day against the price paid: median 0.0%, median
   absolute 3.7%, worst +15%. You should reproduce numbers close to these.
   Known features of the file, not errors: four half-days have about 225 rows (2018-12-24, 2019-07-03, 2023-07-03,
   2024-12-24); 38 contract-days contain rows with bid 0 (calls that had become worthless: these minutes cannot be sold on);
   64 rows have no bid.
3. Compute the BASELINE exits (fear: close of day 5; deep / ordinary: first close above the 5-day average) for the 85 trades,
   sold at the last intraday bid of that session. This is the line to beat. Show it for A+B and for C, for 2016-19 and 2020-25.
4. Descriptive table, no verdict: for each trade, the best bid seen at any minute before the baseline exit, against the price
   paid and against the baseline sale price. This shows how much is on the table (the owner's "three percent" point).

"Money a year at 10% sizing" = sum of ln(1 + 0.10 x r) over the trades / years x 100; r = (sale bid - price paid - 0.014) / price paid.

## 4. What "proper" means here (fixed rules; write them into your plan before any model result)

1. **Declare first, then run.** Before fitting anything, write `PREREG_2026-11-25_antigravity-exit-model_v2.md` with the
   clock time: the inputs (at most 8, each defined exactly and known at the minute it is used), the model families, how
   thresholds are set, how often the model looks (every minute, or every 5 / 15 minutes - choose and state it), and these rules.
2. **At most THREE model families**, for example:
   (a) optimal stopping by regression with intraday inputs;
   (b) a logistic "the bounce is over" classifier with a threshold;
   (c) a rule list of at most 3 conditions, such as "sell when the call is up X% AND SPY has given back Y% from the day's high".
   Nothing is added after results are seen.
3. **Every setting is chosen inside the training years only.** Evaluation is leave-one-year-out over 2016-2025: fit on the
   other nine years' trades, run the held-out year's trades minute by minute, repeat for all ten years, score the stitched result.
4. **Primary line: triggers A + B together.** CONFIRMED only if ALL hold:
   - stitched money a year at 10% sizing beats the baseline exits in BOTH 2016-2019 and 2020-2025;
   - the win rate is not more than 10 points below the baseline's;
   - it beats at least 98.3% of placebo runs over 2016-2025.
5. **Placebo (300 runs):** the same trades, each sold at a random minute, with the holding times drawn from the model's own
   holding times (shuffled between trades). A model that only wins by holding shorter or longer on average will not beat this.
6. **Say what it learned,** in plain words: when it tends to sell (time of day, day of the trade), the three most influential
   inputs, minutes held against the baseline, and whether it sold the 1 Oct 2021 trade well.
7. Also report (no verdict): each trigger alone, trigger C, the result without the 2 best trades, the largest drop at 10%
   sizing, and the result if every fill is one further minute late (to show sensitivity to speed).
8. If nothing passes, the answer is "keep the simple exits". Do not rescue it with a fourth idea.

Examples of intraday inputs (choose and define your own): call bid / price paid; SPY gain since the entry close; give-back from
the highest SPY price since entry; minutes since the day's high; time of day; day of the trade; SPY against the day's
volume-weighted average price; the last 30 minutes' return; the day's range against its 20-day average.

Be realistic: 39 fear + deep trades and 46 ordinary ones. Each trade has thousands of minutes, but they are NOT independent:
the sample size is the number of trades. Keep the model small and judge it by trades and years, never by minutes.

## 5. Rules of work

- New files only, prefixed `ag_exit_`. Do not edit or delete existing files. Do not touch `train2`, cron jobs or paper books.
- Do not open, read or use `trading_strategy_v1.txt`, `layer4_identify_owner_v1.py`, `layer58_owner.py`,
  `reversal_0dte_quotes_v*.py` or `optB_partAV_reversal_exit_v1.py` (the owner's own rule is confidential).
- No look-ahead of any kind: an input at minute T uses data through minute T only; "the day's high" means the high SO FAR.
- No sale on the entry day (the call is bought at that close). A minute with no bid, or with bid <= 0, cannot be sold on.
  A trade never sold by the model is sold at the last bid of its last allowed day.
- Read the clock for every time you write (`Get-Date`); times in AEST.
- If a result looks too good, assume a bug and check 5 trades by hand against the raw quote file.

## 6. What to hand back

1. `ag_exit_model_v2.py`, `ag_exit_trades_v2.csv` (one row per trade: entry, trigger, price paid, baseline exit time and
   return, model exit day, minute and return, best bid before the baseline exit).
2. `AG_REPORT_2026-11-25_exit-model_v2.md`, at most two pages: the verdict in one sentence; the Step 0 tables; per family the
   baseline against the model (trades, winners, mean, money a year in each half, time held) and the placebo percentile; what
   the model learned; what could not be checked.

Anything that passes is a candidate for forward paper trading only. Do not call it proven, and do not call it advice.
