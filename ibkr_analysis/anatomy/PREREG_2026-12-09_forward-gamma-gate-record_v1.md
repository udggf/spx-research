# PREREG: forward paper record of the dealer-gamma rules with real same-day option quotes (v1)

Written 9 Dec 2026 ~20:00 AEST (before the first recorded session, 9 Dec New York). Owner, 9 Dec: "yes" (forward record; a daily GEX
file needed). Why forward: every open year 2016-2023 has been looked at for the gamma state (`rb2`, `fs1`, `gmt`); 2024-25 opens only
after a PASS. Paper only: nothing is ever sent to a broker.

## Data (all free)
- `D:\0dte\gex_live\opt_snap_recorder_v1.py` (moomoo, read-only quotes): at 10:30, 11:30, 12:30, 13:30, 14:30, 15:30, 15:55 New York
  (half days 10:30, 11:30, 12:30, 12:55) the SPY price and the bid / ask of every same-day SPY option within 6 strikes; after the close
  the day's 1-minute and daily SPY bars. Files in `D:\0dte\gex_live\rec\optsnap\`.
- Daily GEX: SqueezeMetrics `DIX.csv`, downloaded BY HAND by the owner from their site (their terms forbid scraping; no script fetches
  it), saved as `D:\0dte\gex_live\rec\optsnap\DIX.csv`. Day d uses the row for the latest date before d (as `rb2`).
- VIX previous close: the Cboe public `VIX_History.csv`, read at scoring time (as `ag_a17_fetch_bars`).
A day with a missing snapshot, missing bars, or no GEX row before it is not scored (counted).

## The two rules (fixed now)
Shared, as `rb2`: GEX_norm = GEX / ADV20$ (ADV20$ = mean of the 20 earlier daily dollar volumes, close x volume from the daily bars);
LOW gamma = GEX_norm(d-1) at or below its median over the 126 earlier days; sigma_hyb = min(VIX(d-1)/100, 1.15 x RV20(d-1)) / sqrt(252);
move m = SPY at the snapshot / previous close - 1; k = 0.75 x sqrt(0.5 + 0.5 x minutes since 09:30 / 390) x sigma_hyb.
- **A, FOLLOW (low gamma)**: at 10:30, 11:30, 12:30 on LOW-gamma days, when |m| >= k: buy the ITM1 same-day option on the side of m
  (calls: highest strike at or below SPY - 1; puts: lowest strike at or above SPY + 1) at the snapshot ASK; sell at the next snapshot's BID
  (one hour later). 10:30-12:30 and ITM1 were chosen after `gmt` showed the morning and in-the-money rows lose least; that choice was made
  on seen years, which is why it is judged only forward.
- **B, BOUNCE (high gamma)**: at 10:30, 11:30, 12:30 on HIGH-gamma days, when m <= -k: buy the ITM1 same-day CALL at the ask, sell at the
  next snapshot's bid. (From the `fs1` base rates: falls continued only about 46% on high-gamma days; seen there, not tested.)
- Baseline for each: the ITM1 call bought and sold at the same snapshots on the same days.
- Shown, not judged: the same with ATM strikes and at every snapshot hour; direction right % against always-up.

## Reading
At 60 scored trading days with at least 40 trades in a rule (and again at 120). **PASS** per rule: mean P&L per trade (exit bid / entry
ask - 1) above 0 with a day-clustered t of 2.0+, and above the baseline. **LEAN**: mean above 0 and above the baseline, t 1.0+.
**FAIL** otherwise. Before the reading only counts are looked at (days recorded, trades per rule), not P&L.
A PASS on A also allows the one 2024-25 read of `rb2` (rules unchanged), and a money test there if quotes exist.

## Expectation, written first
A: FAIL or LEAN (gmt: ITM1 -2.0% judged, morning hours best but seen). B: open.

## Files
`opt_snap_recorder_v1.py`, `run_opt_snap_day.bat` (recorder); the scorer `fgr_score_v1.py` is written and committed before day 60.

## Note (9 Dec 2026 ~20:40 AEST, before the first session)
Recording moved to train2 on the owner's word ("put opend on train2"): moomoo OpenD 10.12.7208 (command-line build, checksum matched) logged in by the owner in tmux session `opend`; both recorders copied to `~/mm/gex_live/` and run from train2 crontab at 13:00 UTC on weekdays (each waits for its NY window). Files now land in `train2:~/mm/gex_live/rec/optsnap/`; the DIX.csv the owner downloads goes there too (or on the laptop path, copied over). If train2 restarts, OpenD needs the owner to log in again.

## Superseded (9 Dec 2026 ~23:00 AEST)
Rules and reading replaced by `PREREG_2026-12-09_forward-gamma-gate-record_v2.md` before any forward result was looked at.
