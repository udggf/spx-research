# Toolkit pruning, then ONE final out-of-sample test (plan fixed before results)

Filed 2026-11-26 23:40 AEST (clock-read: 13:40 UTC), BEFORE any pruning result. Owner, 26 Nov 2026: "start pruning tool kit after all in to see
cut drawdown while not losing money then push toolkit on one final outsample test"; "why not use databento ones we created" -> "Sure".
Research, not advice; paper only.

## Inputs
- The grand book's 11 sleeves as frozen (`PREREG_2026-11-26_grand-book_v1.md`): daily bp per sleeve `~/fwdTT/grand/grand_book_sleeves_daily.csv`
  (2016-07 .. 2025-10), risk scales `grand_scales_v1.json` (1 / sd of active-day P&L in 2016-19; LITE 2020-23).
- One candidate from round 3: **FOMC** = PAPER-ON-20a (long ES 13:45 the day before a scheduled FOMC statement -> 13:45 statement day), daily bp
  from `r3_out/r3_trades.csv`; risk scale = 1 / sd of its trades in 2016-19.

## Pruning (fixed; uses 2016-07 .. 2023-12 only; 2024-25 is NOT read for any choice)
- **Book** = mean over the included sleeves of risk-scaled daily P&L (0 on idle days), i.e. capital split equally across sleeves.
- **Measures on 2016-23:** mean a day per period (2016-19, 2020-23), max drawdown of the cumulative book over 2016-23 pooled.
- **Backward elimination:** start from all 11. At each step, among sleeves whose removal (a) lowers the pooled max drawdown AND (b) keeps the
  book mean a day >= its current value in BOTH 2016-19 and 2020-23, remove the one giving the lowest drawdown. Stop when none qualifies.
  LITE has no 2016-19 out-of-sample days: in 2016-19 it is idle (0), as in the grand book.
- **Then FOMC:** added once if it meets (a) and (b) against the pruned book.
- Reported: the order of removals, each step's means and drawdown, the final list. 2024-25 is then printed for the full and pruned books
  once (reference only; it decides nothing, it has had many looks).

## Final out-of-sample test (one read)
- **Span:** SPY 3 Nov 2025 .. 25 Nov 2026 (main SPY series: moomoo trade bars built by Antigravity, checked minute by minute against
  bars built by Claude from the owner's Databento SPY 1-second quotes, 3 Nov 2025 - 29 Oct 2026; any day where they disagree by > 2 cents on
  > 5% of minutes is dropped and listed). VIX daily from Yahoo / Cboe.
- **Not fully fresh (disclosed):** SPY minutes Nov 2025 - Jul 2026 were opened once on 24 Nov for playbooks B and E (B = DIP trigger B base);
  the old 0DTE bot was tested on these option quotes. No grand-book sleeve as a book, R1-R4, LITE, CR1, TK2, GR2, GR3, NIGHT or FOMC has
  been run on this span. The book is also reported without DIP.
- **No ES after 3 Nov 2025:** NIGHT is replaced by SPY close (16:00) -> next open (09:30) in shares; R4's ES 08:29-09:29 by the SPY pre-market
  move over the same hour (stand-in quality measured on 2019-25 by Antigravity, task 3, before the read). FOMC uses SPY 13:45 -> 13:45.
- **Rules unchanged:** each sleeve's frozen code (`fwd_grand_book_v1.py`, `fwd_ta_time_v1.py`, frozen LITE cut-offs and risk scales) fed the
  out-of-sample bars through a data adapter; nothing refitted.
- **Reading:** both books (pruned and full), risk-equal. **PASS** = pruned book mean a day > 0 with the 90% bootstrap lower bound > 0, AND its max
  drawdown <= the full book's on the same span. Also reported: capital-equal bp a day, each sleeve, the book without DIP, and (secondary,
  no pass rule) the intraday sleeves priced as same-day ATM options from the Databento chain (buy at the ask at entry, sell at the bid at exit).
- Forward paper from 30 Nov 2026 continues either way (the grand book recorder).

---

## PRUNING RESULT (26 Nov 2026 23:45 AEST; `toolkit_prune_v1.py` on train2 -> `~/fwdTT/grand/toolkit_prune_v1.json`): NOTHING IS CUT
- Every single-sleeve removal **raises** the 2016-23 drawdown (full book -4.88 risk units; removals give -5.08 .. -6.12). The sleeves hedge one
  another, so even the losing ones (R1, R2, R3) lower drawdown; cutting them raises the mean but deepens the drawdown. No step passes, so the
  pruned book = the full 11-sleeve book.
  | minus | DIP | R1 | R2 | R3 | R4 | LITE | CR1 | TK2 | GR2 | GR3 | NIGHT |
  |---|---|---|---|---|---|---|---|---|---|---|---|
  | drawdown 2016-23 | -5.44 | -5.68 | -5.23 | -5.19 | -5.67 | -6.05 | -6.12 | -5.14 | -5.20 | -5.59 | -5.08 |
- **FOMC not added (near miss):** it cuts the drawdown from -4.88 to -3.66 (-25%) and lifts 2020-23 (0.0198 -> 0.0208), but lowers 2016-19
  slightly (0.0088 -> 0.0084), which the rule does not allow. Kept out as planned; adding it now would be a choice made after seeing results,
  and is the owner's call (it would be labelled so).
- 2024-25 reference (decides nothing): full = pruned, Sharpe 2.02.
- The final out-of-sample test therefore runs on the full 11-sleeve book (and FOMC is reported beside it, no pass rule).

## OOS data, Databento side (26 Nov 2026 ~23:50 AEST; data only, no returns or signals computed)
`dbn_spy_bars_v1.py` -> train2 `~/mm/oos/dbn_spy_1m/{2025,2026}.parquet` (date, minute, M_open/high/low/close = quote midpoints, bid_close,
ask_close, spread_med, n_quotes; minute 570 = quotes in (09:30:00, 09:31:00]) + `qa_days.csv`.
- 249 files: 247 full days with all 390 minutes, 2 early closes (2025-11-28, 2025-12-24), 2026-04-03 (Good Friday) has no regular-hours quotes.
- **The EQUS.MINI quote is wider than the national best:** median spread 3 cents (SPY's national spread is usually 1 cent); 109 days have more
  than 10 minutes with a spread above 5 cents. Midpoints are fine for bars; option pricing will use the OPRA chain itself. The moomoo trade bars
  remain the main series; this set is the cross-check.

## Amendment 1 (23:46 AEST, clock-read 13:46 UTC; data-quality numbers only, no return, signal or P&L on the OOS span seen)
**Moomoo side** (Antigravity, `D:\0dte\market_data\oos_2025_11\REPORT.md`, copied to train2 `~/mm/oos/moomoo`, sha256 = manifest): 268 / 268 sessions
2025-11-03 .. 2026-11-25 (266 full, 2 early closes), 0 missing regular-hours minutes; on the 2024-25 overlap 99.1% of minutes match the lockbox to
under half a cent, unadjusted like the lockbox; SPY pre-market 08:29 -> 09:29 vs ES on 2019-25: r = 0.9993, same sign on 893 / 893 days with
|ES| >= 10 bp (the R4 stand-in is near exact).
1. **Cross-check rule replaced.** The planned rule (drop a day if > 5% of minutes differ by > 2 cents from the Databento midpoint) was set before
   the EQUS.MINI spread was known (median 3 cents wide): a trade prints at the bid or ask, 1.5 cents from the mid, so it would flag 189 of 249
   days for spread noise. Replaced by: **drop a day if > 20% of its minutes have the moomoo trade close outside the Databento bid / ask +- 1 cent.**
   Result: alignment confirmed (no shift: median |diff| 0.5 cent, 96.9% inside the quote; +-1 minute shift: 10.5 cents, 13%); worst day 10.0%
   outside (2026-06-17), median day 2.8% -> **no day dropped.**
2. **Closing bar.** Moomoo's minute 959 includes the official closing auction (matches the official close on 456 / 456 overlap days); the
   lockbox's 959 close is the last trade before the auction (median 4 cents away, max $5.25 on 2025-04-09). **Main read: moomoo as built**
   (official close = what a market-on-close order gets). **Sensitivity (reported, decides nothing):** minute 959 close replaced by minute 958's
   close, the history's convention as near as these bars allow.

## v2: allocation study (filed 23:49 AEST, clock-read 13:49 UTC, BEFORE any v2 result; written after the v1 pruning numbers on 2016-23 were seen)
Owner, 27 Nov: "V2 pruning approved. Try optimise using optimisation study: when one is cut it doesn't mean the fund goes to another one directly;
can go to best performing ones or consistent ones or be on hold. I'd not design a minute-level replay." -> daily sleeve P&L only.
- **Sleeves:** the 11 grand-book sleeves + FOMC (12), risk-scaled daily P&L as v1. **Capital fixed:** book = sum of w_s x sleeve, w_s >= 0,
  sum w <= 1; the rest is cash (0 return). v1's equal split = 1/11 each.
- **Allocators (fixed list):**
  A. equal split of all 12;  B. keep a sleeve only if its fit-period Sharpe > 0, each kept sleeve 1/12, cut capital on hold (cash);
  C. weights proportional to consistency = min(Sharpe in each half of the fit period), 0 if <= 0 ("consistent ones");
  D. weights proportional to fit-period Sharpe, 0 if <= 0 ("best performing");
  E. optimiser: maximise fit-period return per max drawdown, 0 <= w <= 0.25, sum w <= 1 (SLSQP from equal start, 20 random starts);
  F. rolling: each month, weights proportional to trailing-252-day Sharpe (0 if <= 0 = on hold), sum 1, from realised history only (causal).
  C / D / E / F normalised to sum 1 where any weight is positive; sleeves with no fit-period data get 0.
- **Choice (2-fold, by time):** fit on 2016-19 -> score on 2020-23, and fit on 2020-23 -> score on 2016-19 (F needs no fit, is scored on both).
  Score = held-out return per max drawdown; an allocator is eligible only if its held-out mean a day is >= 90% of allocator A's in BOTH folds.
  Winner = highest average held-out score among eligible ones (A if none). The winner is refitted on 2016-23 and frozen with its weights.
- 2024-25 printed once for reference (decides nothing). The frozen v2 book then goes to the one final out-of-sample test beside v1 (full 11),
  with the same pass rule as above (mean > 0, 90% lower bound > 0; drawdown <= v1's).

## v2 RESULT (23:50 AEST; `toolkit_alloc_v2.py` on train2 -> `~/fwdTT/grand/toolkit_alloc_v2.json`): EQUAL SPLIT OF ALL 12 WINS
| allocator | held-out 2020-23 (fit 16-19): mean / maxdd / score | held-out 2016-19 (fit 20-23) | avg score | eligible |
|---|---|---|---|---|
| A equal 12 | 0.0208 / -3.64 / 1.44 | 0.0084 / -2.69 / 0.79 | **1.11** | yes |
| B drop losers, cash | 0.0093 / -6.70 / 0.35 | 0.0081 / -2.50 / 0.82 | 0.59 | no |
| C consistency weights | 0.0270 / -32.3 / 0.21 | 0.0035 / -1.97 / 0.44 | 0.33 | no |
| D Sharpe weights | 0.0245 / -15.0 / 0.41 | 0.0064 / -1.44 / 1.13 | 0.77 | no |
| E optimiser | 0.0198 / -5.23 / 0.95 | 0.0008 / -2.19 / 0.09 | 0.52 | no |
| F rolling 12-month | 0.0070 / -17.0 / 0.10 | 0.0184 / -4.53 / 1.03 | 0.57 | no |
- Every weighting chosen on one period does worse on the other: the sleeves that look best in one period are not the best in the next, and
  concentrating on them deepens the drawdown (C and D 3-9x deeper). Equal weight is the most robust choice.
- **Frozen v2 book = the 11 sleeves + FOMC, 1/12 each, no cash.** Against v1 (11 equal): drawdown 2016-19 -3.19 -> -2.69, 2020-23 -4.88 -> -3.64
  (2024-25 reference -3.93 -> -3.59); mean a day 0.0088 -> 0.0084, 0.0198 -> 0.0208 (2024-25 0.0265 -> 0.0257).
- Both v1 and v2 go to the one final out-of-sample read (adapter next).

## Final replay: frozen v2 on the out-of-sample span, US$5,000 (filed 23:55 AEST, clock-read 13:55 UTC, BEFORE any OOS result)
Owner, 27 Nov: "do a minute by minute replay using toolkit v2, 5000 starting, on outsample; unlock approved". This is THE one read of v1 / v2.
- **Engine:** each sleeve's own history script, unchanged except YEARS -> 2026 and the 2025-11-28 / 2025-12-24 early closes, run on an extended
  build (lockbox 2016 .. 2025-10 + moomoo minutes 2025-11-03 .. 2026-11-25); every entry, stop and exit fills on 1-minute bars as in history.
  Stand-ins (no ES): PRE = SPY pre-market close 08:29 -> 09:29 (minutes 508 -> 568); ON = prior day's minute-958 close -> today's 09:29; NIGHT =
  SPY official close -> next 09:30 open; FOMC = SPY 13:45 -> next day 13:45 (2025-12-10, 2026-01-28, 03-18, 04-29, 06-17, 07-29, 09-16, 10-28
  statement days, checked on federalreserve.gov before the read). LITE = its frozen 2016-23 fit and cut-offs (0.4566 / 0.5449). DIP = the forward
  tracker's signal code on SPY daily closes.
- **Money:** start US$5,000, no leverage. v2 risk-equal in cash: sleeve s trades a notional of equity x scale_s / sum(scale) (sum over the 12; so
  even with every sleeve active at once exposure <= 100%); equity rebalanced daily (compounding); 1 bp a round trip on the notional. v1 the same
  over its 11. Short legs are shares sold short: that needs a margin account (owner trades options, no margin), so they are a reference;
  the same book long-only (short legs skipped, capital idle) is also reported.
- **Reported:** end equity, return, daily Sharpe, max drawdown ($ and %), per sleeve $ P&L and trades; the closing-bar sensitivity (959 -> 958).
  **PASS** as above (v2 mean a day > 0 with 90% lower bound > 0, and its drawdown <= v1's). No change to any rule or weight after this read;
  further optimisation is judged on forward paper only.

## FINAL REPLAY RESULT (00:02 AEST 27 Nov, clock-read 14:02 UTC; train2 `~/mm/oos/code/grand_oos_v1.py` -> `~/mm/oos/out_main/grand_oos_v1.json`): **FAIL**
Span 2025-11-03 .. 2026-11-25 (266 full days), start US$5,000, risk-equal in cash, daily rebalanced, 1 bp a round trip.
Check passed first: the replay's 2016-07 .. 2025-10 sleeves equal the grand book's daily file on every day (max diff 0.0); the only extra rows are
last-week-of-October 2025 trades whose multi-day exits now have data (CR1 1, TK2 6, GR2 3 days, all before the span).
| book | end equity | return | bp a day (90% lower bound) | Sharpe | max drawdown |
|---|---|---|---|---|---|
| **v2 (12 sleeves)** | $5,010.99 | +0.22% | +0.09 (-1.00) | 0.13 | -1.49% ($74) |
| v1 (11 sleeves) | $5,025.97 | +0.52% | +0.20 (-1.05) | 0.26 | -1.66% ($83) |
| v2 long only (reference) | $5,064.74 | +1.29% | +0.49 (-0.37) | 0.89 | -0.99% ($49) |
| v2 without DIP | $4,988.64 | -0.23% | -0.08 (-1.14) | -0.12 | -1.71% ($85) |
| closing-bar sensitivity, v2 | $5,008.74 | +0.17% | +0.07 (-1.02) | 0.10 | -1.56% |
- **PASS = False:** v2's drawdown is smaller than v1's (-1.49% vs -1.66%), but its mean a day is not distinguishable from zero.
- Sleeve $ (v2): NIGHT +$62.8, DIP +$21.9, GR3 +$18.8, R1 +$10.7, R3 +$7.7, GR2 +$0.5 | TK2 -$34.0, R4 -$25.8, CR1 -$21.1, R2 -$16.3,
  FOMC -$11.6 (8 meetings), LITE -$2.7.
- The history Sharpe (0.9 / 1.0 / 2.0) does not carry into the unseen year: the intraday direction sleeves (TK2, R4, CR1, R2, LITE) lose; what
  makes money is long-side drift (overnight hold, dip buying, buy after 3 down closes). That is an observation after the read, not a finding:
  no rule or weight is changed on this year; any new version is judged on forward paper (recorders from 30 Nov).
- LITE note: refitting the grand book's way gives cut-offs 0.4536 / 0.5540 (the forward recorder's frozen 0.4566 / 0.5449 came from
  combo_lite_v1's own fit); the history matches the grand book exactly, so the replay is the grand book's LITE.

## After the read (27 Nov, descriptive): dip-buy calls v2.0 on the unseen year with real quotes (`dipcalls_oos_v1.py` -> train2 `~/mm/oos/out_dipcalls`)
Frozen v2.0 rule (card of 25 Nov, sizes 15 / 10 / 5%), the tracker's own signals, owner's Databento chain 3 Nov 2025 - 29 Oct 2026, entry / exit at 15:55.
| version | end from $5,000 | trades (winners) |
|---|---|---|
| limit at mid, fractional contracts | $5,637.59 (+12.8%) | 9 (6): A 1 +57.6%, B 1 -22.1%, C 7 mean +17.3% |
| full spread, fractional | $5,508.68 (+10.2%) | 9 (5) |
| limit at mid, whole contracts | $6,508.50 (+30.2%) | 5 (4); 8 signals skipped (C stake < 1 contract), the free position then took 4 B trades |
| full spread, whole contracts | $6,425.00 (+28.5%) | 5 (4) |
Caveat: dip-buy's playbook B base had one earlier read on Nov 2025 - Jul 2026. The toolkit v2 book made +0.2% on the same year.
Goal (owner, 27 Nov): $50,000 a year from $5,000 (+1,000%). At +10-13% a year this rule would need about $385k-490k for $50k a year.
Findings page: https://claude.ai/artifact/PHuYQuAAR7x4oHTtnremvE
