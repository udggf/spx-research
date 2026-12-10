# NOTE: free checks on frozen N6 after the reserved read, and the shadow-column reader (v1)

Written 10 Dec 2026 (Brisbane), after `PREREG_2026-12-10_n6-reserved-year-read_v1.md` RESULT (NOT CONFIRMED), on the checks that
`fable_out/FABLE_2026-12-10_n6-review_01.md` sections 1-2 call free. Builder: Claude. Everything here is descriptive; nothing changes the
frozen model, its rule, the forward ledger or any word already given.

**Limits kept.**
- No outcome was computed on an unread period. Part A reads bars of the reserved year, which the read has already used. Part B scores
  reserved-year rows but reads no outcome for them. Part C uses the development outcome arrays (to 19 Nov 2025), already seen.
- No 2016-2018 bar and nothing of 2021 was opened.
- No process was left running. The recorders, the crontab, the forward ledger's files, `v2/` and the crypto folders were not touched.
  The only additions on train2 are `~/mm/ag_work/n6_free_checks/` (check scripts and outputs), `~/mm/ag_work/n6_fwd_shadow_v1.py`,
  `~/mm/ag_work/n6_fwd_shadow/` (VIX copy and the R table) and the new `n6_fwd/shadow_marks.csv` (header only).

Scripts and outputs: `n6_free_checks_out/` (a_*.py for part A, `b_composition_v1.py`, `c_gate_trades_v1.py`, their json outputs).

## A. The three Nov 2026 trades: real market moves, not a data defect

Cents are N6's unit: the SPY move scaled to a $680 price (`sign x (exit / entry - 1) x 68,000`). Bars are moomoo one-minute bars, stamped
at the end of the minute. Entry is the close of the bar after the decision bar; exit is the close of the exit bar.

| day | side | decision | entry bar, close | exit bar, close | SPY move | result | u |
|---|---|---|---|---|---|---|---|
| Thu 19 Nov | put target | 12:05 | 12:06, 717.870 | 13:35, 722.650 | +4.780 | -452.78 | 1.233 |
| Fri 20 Nov | call target | 10:00 | 10:01, 717.610 | 10:22, 711.040 | -6.570 | -622.57 | 1.358 |
| Mon 23 Nov | put target | 09:45 | 09:46, 718.000 | 10:07, 722.465 | +4.465 | -422.87 | 1.561 |

Together -1,498.2 before cost and -1,525.2 after cost. Recomputed from the bars, each result matches the stored one to the cent.

**The bars.**
- Each day has 390 regular-session bars: no missing minute, no duplicate, no flat zero-volume (stale) bar.
- No bar opens more than 30 cents away from the previous bar's close.

**Second source.** The Yahoo store covers 20 and 23 Nov; nothing else held covers 19 Nov. Databento's SPY bars end on 29 Oct 2026, and
the option recorders start in December.
- 20 Nov: 390 of 390 minutes match. 95.9% of closes are within 1 cent, and the volume correlation is 0.94. The entry and exit closes are
  identical (717.61, 711.04). The largest difference ($1.10) is in the 16:00 bar.
- 23 Nov: 97.2% of closes are within 1 cent. The entry and exit closes are identical (718.00, 722.465).
- 19 Nov, checked against other markets from the same vendor: from entry to exit, SPY rose 0.67%, QQQ 0.78%, DIA 0.80% and IWM 0.99%. In the
  trade window, the one-minute returns of SPY and QQQ have a correlation of 0.988. The largest one-minute gap between SPY and 0.68 x QQQ
  in the window is 0.035%.
- On 20 and 23 Nov the other markets also moved with SPY (QQQ -1.46% and +0.86%), with in-window correlations of 0.965 and 0.958.

**The days.** These were among the most volatile sessions of the stretch. The Cboe VIX closed at 24.6 on 18 Nov, 28.4 on 19 Nov, 35.9 on
20 Nov (intraday high 40.0) and 26.6 on 23 Nov.
- 19 Nov: SPY opened 1.0% above the previous close (737.46) and closed at 715.87.
- 20 Nov: SPY fell 3.6%, from 713.56 to 689.81.
- 23 Nov: SPY opened 5.0% higher (724.33), fell to 713.53 by 09:42 and closed at 722.29.

In each trade N6 went with the move of the previous minutes, and the market turned back within the hold. That fits part C: the entries
follow the day's earlier direction.

**Verdict: the losses are real market moves.** The prices agree between vendors to the cent where a second source exists, and they track
the other markets where none does.

**Defects found on the way (Fable item 5: file boundaries and ex-dividend dates).** None changes these three results.
1. **Single-bar bad prints in the moomoo bars.** Five bars of the 100,817 in the stretch have a wick more than 8 times the day's median
   one-minute range and above $1.50:

   | bar (end stamp) | the bad print | check |
   |---|---|---|
   | 26 Jun 2026 16:00 | low 716.58, close 728.99 | Databento mid low 728.73 |
   | 7 Oct 14:53 | high 779.10 | Databento mid high 777.55 |
   | 4 Nov 10:01 | high 775.64; the neighbouring bars are about 768 | no second source |
   | 5 Nov 13:11 | high 744.50 | no second source |
   | 19 Nov 15:51 | high 731.89; the neighbouring bars are about 717 | no second source; after that day's exit at 13:35 |

   - They do not move any entry or exit price. Both are bar closes, and the target exit decides on closes.
   - The 4 Nov and 7 Oct prints widen those days' ranges (4 Nov: $6.59 to $13.00). This raises the 14-day volatility unit `u` of the
     three November trades by 3-4%: without the prints, 1.185, 1.309 and 1.510. No day type changes, and `u` is not part of the entry rule.
   - Range-based inputs on the same day after a print are affected. The 7 Oct call trade (decision at 14:55, two minutes after the print;
     -42.0 cents) may have been triggered by it. This is not quantified: it would need a rebuild from cleaned bars. The same vendor feeds
     the forward record, so forward bars can carry such prints too.
2. **Ex-dividend days:** 19 Dec 2025, 20 Mar, 18 Jun and 18 Sep 2026, found from steps in the moomoo adjustment ratio. Three trades fall on
   them: -66.1, +100.2 and +0.9 before cost. The one-minute bars are unadjusted, and the dividend drop is overnight, so intraday results
   are unaffected.
3. **File boundaries:** the moomoo month files join with ordinary overnight gaps. At the moomoo-to-Yahoo switch (after 25 Nov 2026) the
   two vendors agree on 24 and 25 Nov: 97.4% of closes within 1 cent, and closing prices of 716.70 against 716.71. The 27 Nov gap is the
   Thanksgiving overnight gap. The 27 Nov bar after 13:00 is dropped by D-S1.

## B. Score composition: the frozen model is about 94% additive, and the gate's 2022-2024 models were about 90% interaction

**Method.**
- Each model's stage-1 score is split into three parts by column block: the additive part (58 columns), the interaction part (840
  columns: 480 candle-momentum surface columns and 360 modulation columns) and the intercept.
- Variance shares are var(part) / var(score). The covariance term is also shown. "Attribution" is cov(part, score) / var(score), so the
  attributions sum to 1.
- Reserved-year rows: 18,546 rows on 259 sessions, built through the reserved read's input path. They are checked against the stored
  score files: every session's inputs hash is equal, and the largest unit difference is 1.6e-14.

**The frozen model (`n6_out/frozen_v1/`).**
- Penalties: main 1 x N and interaction 100 x N, with N = 423,648 (absolute values 423,648 and 42,364,800). The interaction penalty is at
  the grid ceiling and the main one is not.
- Intercepts: call target +0.586 and put target -0.268 units.

| rows | action | additive share | interaction share | 2 cov | attribution, additive / interaction (surfaces, modulations) |
|---|---|---|---|---|---|
| reserved year (18,546) | call target | 0.916 | 0.039 | 0.045 | 0.938 / 0.062 (-0.015, +0.076) |
| reserved year | put target | 0.940 | 0.043 | 0.017 | 0.949 / 0.051 (+0.009, +0.042) |
| reserved year | call minus put (the side) | 0.936 | 0.038 | 0.025 | 0.949 / 0.051 |
| development, the fit's own rows (423,648, four symbols) | call / put | 0.916 / 0.936 | 0.044 / 0.051 | 0.040 / 0.013 | 0.936 / 0.942 additive |
| development, SPY rows of the fit (105,912) | call / put | 0.921 / 0.939 | 0.043 / 0.048 | 0.036 / 0.013 | 0.939 / 0.945 additive |

**What drives the entries.**
- Of the reserved-year top-2% rows by entry score, 82.5% are also in the top 2% of the score with the interaction part removed. Only
  34.8% are in the top 2% of the score with the additive part removed. On the development fit rows the figures are 79.2% and 34.2%.
- The side is set mostly by the intercept gap. Call minus put is +0.854 units, while the additive and interaction parts average about 0
  on the call-minus-put difference.
- So 57% of all reserved rows, and 86.5% of their top-2% rows, favour the call side. The read's trades were 83% calls.

**Fable's suspicion is right:** what was frozen is essentially an additive model with a fixed call tilt.

**The gate-fold models, refitted exactly.** The fold models were not stored. Stage 1 was refitted from `n6_gate_train2_v1.py`'s own code
(its head and `stage1_fit`, run unchanged) on each fold's development rows. These are the outcomes the gate already used; no new period
was read.

Checks:
- The refit of the final fit equals the frozen model: largest beta and intercept difference 0, and the same penalties.
- Folds 2022 and 2023 had no stage 2. Their refitted scores reproduce the stored entry score of every gate trade to 1.6e-15 cents.
- Folds 2024 and 2025 differ (by up to 1.9 and 6.9 cents) because stage 2 changed their final scores in the gate. Their stage 1 alone is
  compared here.

| model (stage 1) | training rows | penalties (main, interaction) x N | additive share, call / put (reserved rows) | top 2%: share that are calls | top 2% in the additive-only top 2% |
|---|---|---|---|---|---|
| fold 2022 | 144,288 | 100, 100 | 0.025 / 0.012 | 18.9% | 2.4% |
| fold 2023 | 215,136 | 100, 100 | 0.050 / 0.177 | 22.1% | 41.5% |
| fold 2024 | 287,136 | 100, 100 | 0.078 / 0.141 | 90.6% | 42.3% |
| fold 2025 | 359,712 | 1, 100 | 0.880 / 0.926 | 87.6% | 80.9% |
| frozen (final) | 423,648 | 1, 100 | 0.916 / 0.940 | 86.5% | 82.5% |

The penalties are the ones `gate.log` shows. The same figures on the gate's test rows (SPY, 10 Jan 2022 - 19 Nov 2025) differ by at most
0.01 in share.

**Overlap of the top-2% rows between the five models** (share of model 1's top 2% that is also in model 2's top 2%). Spearman correlation
of the entry scores in brackets.

| reserved-year rows | 2023 | 2024 | 2025 | frozen |
|---|---|---|---|---|
| 2022 | 57.4% (0.62) | 16.2% (0.30) | 12.7% (0.07) | 14.6% (0.06) |
| 2023 | | 30.2% (0.34) | 19.9% (0.21) | 22.6% (0.24) |
| 2024 | | | 33.2% (0.19) | 33.4% (0.15) |
| 2025 | | | | 84.6% (0.92) |

The gate's test rows give nearly the same table. For example: 2022 against frozen 11.5%; 2024 against frozen 36.5%; 2025 against frozen
82.0%.

**What this means for N6's record.**
- The gate's 2022-2024 trades (725 trades, +15.4 before cost) came from interaction-dominated models. Their top rows share only 15-33% with
  the frozen model's.
- Only fold 2025 (182 trades, +28.2 before cost) is the same kind of model as the one frozen and read.
- So the gate's evidence for the interaction design mostly does not carry over to the frozen model. The reserved read tested a mostly
  additive model, whose step-1 counterpart (Arm 0) had a top of -2.8 +- 2.7.
- The main penalty moved from 100 x N to 1 x N once 2024-2025 entered the fit, and the score changed character with it. This instability
  is Fable's diagnosis item 3, now measured.

## C. Gate trades (seen data, descriptive): the entry minute adds little over the same side's other minutes that day

907 gate trades, before cost, cents. Errors are clustered by day. Bands are by the trade's `u`: calm < 0.8, normal 0.8-1.3, volatile >= 1.3.

| action | calm: n, mean +- se | normal | volatile |
|---|---|---|---|
| call target | 230, +5.8 +- 7.7 | 78, +23.5 +- 16.8 | 46, +51.9 +- 40.4 |
| put target | 271, +8.2 +- 8.7 | 159, +17.7 +- 15.7 | 123, +46.7 +- 26.3 |
| both | 501, +7.1 +- 5.8 | 237, +19.6 +- 11.6 | 169, +48.1 +- 21.8 |

All calls: 354 trades, +15.7 +- 8.2. All puts: 553 trades, +19.5 +- 8.6.

**Same-day placebo.**
- For each trade, the placebo is the mean outcome of the same action at the day's other decision minutes. The development outcome arrays
  (`ag_n1_dataset.npz` `Y_moves`) hold all 72 minutes, so this needs no new outcome. It averages 71 other minutes a trade.
- "Earlier" and "later" are the other minutes before and after the decision. "No overlap" drops the minutes whose hold overlaps the
  trade's hold.
- For reference, every SPY minute in 2022-2025 averages +1.5 (call target) and -0.4 (put target).

| | n | trade | placebo, all other minutes | trade - placebo | no overlap: trade - placebo | earlier minutes | later minutes | trade - later |
|---|---|---|---|---|---|---|---|---|
| all | 907 | +18.0 +- 6.0 | +17.2 +- 2.8 | **+0.8 +- 5.5** | +2.4 +- 5.8 | +58.1 +- 5.3 | +3.3 +- 3.0 | **+15.1 +- 5.7** (893) |
| calls | 354 | +15.7 | +19.5 | -3.8 +- 6.9 | -3.6 +- 7.3 | +76.1 | +0.4 | +15.5 +- 7.6 |
| puts | 553 | +19.5 | +15.7 | +3.8 +- 7.9 | +6.3 +- 8.3 | +47.4 | +5.1 | +14.8 +- 8.1 |
| calm | 501 | +7.1 | +14.3 | -7.3 +- 5.4 | -7.2 +- 5.7 | +50.0 | +3.3 | +3.3 +- 5.3 |
| normal | 237 | +19.6 | +17.6 | +2.0 +- 10.8 | +4.5 +- 11.3 | +54.9 | +1.8 | +18.0 +- 11.6 |
| volatile | 169 | +48.1 | +25.0 | +23.1 +- 19.7 | +27.9 +- 21.0 | +86.0 | +5.1 | +46.0 +- 19.9 |
| 2022 | 242 | +29.5 | +11.8 | +17.6 +- 14.0 | +20.4 +- 14.9 | +50.7 | -3.0 | +32.5 +- 14.7 |
| 2023 | 270 | +5.9 | +12.0 | -6.1 +- 8.0 | -5.1 +- 8.3 | +37.1 | +3.6 | +2.2 +- 7.7 |
| 2024 | 213 | +11.6 | +19.2 | -7.6 +- 7.9 | -7.9 +- 8.4 | +59.5 | -0.7 | +11.7 +- 7.9 |
| 2025 | 182 | +28.2 | +29.6 | -1.4 +- 13.5 | +1.8 +- 14.0 | +108.0 | +15.8 | +14.9 +- 13.7 |

By action and band, trade minus all other minutes:

| | calm | normal | volatile |
|---|---|---|---|
| calls | -9.1 +- 7.0 | +2.4 +- 15.3 | +12.4 +- 30.0 |
| puts | -5.7 +- 7.9 | +1.8 +- 14.3 | +27.1 +- 25.3 |

Full table: `n6_free_checks_out/c_gate_trades.json`.

**Reading.**
- Against all the day's other minutes, the gate's entries are worth +0.8 +- 5.5 cents. N6's before-cost result is what holding the same
  side at a random minute of the same day gives.
- That day-level result is not something tradable that N6 found. The same action at earlier minutes made +58. N6 picks the side the day
  has already moved in; its inputs see that move, and the earlier minutes' outcomes are what made the side look right.
- After the decision the same side earns +3.3 at later minutes, close to the all-days baseline. So the trend does not carry on through
  the rest of the day.
- The entry beats the later minutes by +15.1 +- 5.7 (2.6 se). The gap is largest on volatile days (+46.0 +- 19.9) and smallest on calm
  days (+3.3 +- 5.3).
- So the gate's before-cost result was momentum caught at the point of the move: going with the move just made, on the side the day
  favoured, mostly on volatile days. It is not a minute-specific pattern beyond that.
- In the reserved year (calm, with 6 volatile-day trades) the same mechanism gave nothing, and the three November whipsaw days show its
  failure mode: the move reversed inside the hold.
- Calm-day entries are 7.3 +- 5.4 cents below their own day's other minutes.
- These are seen trades: one look, not a test, and nothing is chosen from it.

## D. Shadow reader `n6_fwd_shadow_v1.py` (PREREG_2026-12-10_n6-forward-shadow-columns_v1.md)

The reader lives on train2 at `~/mm/ag_work/n6_fwd_shadow_v1.py`. **sha256
`491fba9349eba5865b8c7ef701bb1020e781d612af0360ae60393aebf7d6d3cc`** (the same in the repo and on train2). It has two modes:
`selftest` and `marks`.

**What it reads, and what it never touches.**
- From `n6_fwd/n6_forward_trades.csv` it reads only `date, tm, action` (`usecols`), so no result column is read or written.
- `u` is taken at full precision from `n6_fwd/scores/<date>.npz`. The ledger rounds it to 3 places, so 0.79996 would show as 0.8.
- The 10:30 rows (slot `10:30`, same-day expiry) come from `~/mm/gex_live/rec/optsnap2/<date>_SPY_snap.csv`, written by
  `opt_snap_recorder_v2.py`. Its columns are recv_ny, slot, spy, code, expiry, type, strike, bid, ask, last, delta, iv, gamma and oi.
- The previous session comes from the recorder's `SPY_daily.csv`.
- The Cboe `VIX_History.csv` is fetched with the same URL and headers as `fgr_score_v3.fetch_vix` and kept as one dated copy a day in
  `~/mm/ag_work/n6_fwd_shadow/`. It reads closes only; the Cboe file's intraday low of 15.39 on 23 Nov 2026 looks like a bad print but is
  not used.

**What it writes.**
- `marks` writes `n6_fwd/shadow_marks.csv`: date, tm, action, u, sh_a, sh_d, sh_e, sh_e_primary, R, R_bar, R_prior_sessions and
  sh_e_status.
- It also writes `n6_fwd_shadow/shadow_R.csv`, one row for each recorded day.
- Both are written atomically. It writes no P&L, never changes the trades and is not part of the nightly job.

**Rules as built.**
- SH-a: u >= 0.8.
- SH-d: 660 <= tm <= 779, the S2 slice's definition.
- SH-e: R = 100 x ATM IV / VIX(d-1).
  - ATM is the strike nearest the 10:30 SPY price among strikes with a two-sided call and put quote, the lower strike on a tie.
  - The IV is the mean of the call and put IVs from the mids, by Black-Scholes bisection with rate and dividend at 0.
  - T = minutes from the snapshot's recv_ny to 16:00 / (365 x 1,440), kept on half days as the PREREG says.
  - VIX(d-1) is the Cboe close of the latest date before d, which must be the recorder's previous session.
  - A day is marked when R is at or above the 80th percentile (numpy default) of the previous 60 recorded sessions, which are days whose
    R exists. Otherwise it is unmarked, and the reason is written.
  - `sh_e_primary` = tm >= 635: the trades the primary SH-e reading uses.

**Self-test: PASS, 15 of 15 checks**, on made-up data in a temporary folder that is then removed. The made-up data are 75 sessions, with
option quotes priced by Black-Scholes from planted volatilities. The checks:
1. The IV is recovered from the mids to within 1e-6.
2. R = 100 x IV / VIX(d-1).
3. The 11:30 slot and other expiries are ignored.
4. A missing file is not a recorded session; a file without the 10:30 slot is unmarked, with its reason.
5. A missing VIX(d-1) leaves the day unmarked, with its reason.
6. The first 60 recorded sessions are unmarked.
7. The top fifth agrees with an independent loop.
8. A planted big day is marked and a planted quiet day is not.
9. SH-a uses full precision: 0.79996 is not marked, although the ledger shows 0.8.
10. SH-d boundaries: 655 no, 660 yes, 775 yes, 780 no.
11. SH-e primary boundaries: 630 no, 635 yes.
12. A trade's SH-e equals its day's flag.
13. A trade on a day with no snapshot is unmarked.
14. The marks file has no result column.
15. There is one marks row for each trade.

**First `marks` run (10 Dec 2026, on real files).**
- Forward trades: 0, since the ledger is still in warm-up. The marks file is header only.
- One recorded day so far, 9 Dec 2026: SPY 724.52 at 10:30:05, strike 725, call mid 2.485, put mid 2.955, IV 37.5% / 37.4%, mean 37.45%.
  With VIX on 8 Dec at 21.83, R = 1.716. The status is "fewer than 60 recorded sessions".
- The recorder began on 9 Dec 2026, so **SH-e cannot mark any trade before its 61st recorded session, about early March 2027**. Forward
  trades before then count as "no" in the SH-e column, as the PREREG says.
- The ledger's files were unchanged by the run (file times checked).
