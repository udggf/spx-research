# PREREG: three shadow columns on N6's forward ledger, one reading at 500 trades (v1)

Written 10 Dec 2026 (Brisbane), before any forward N6 trade exists (the first 20 forward sessions are warm-up; first possible trade early
January 2027). Owner: "Go" (10 Dec), to the plan in `fable_out/FABLE_2026-12-10_n6-review_01.md` section 3 ("declare (a), (d) and (e) today as
fixed shadow columns of the forward ledger, with one reading at 500 trades and a threshold of 0.05 / 3"). The frozen model, its rule, its
ledger and the existing slices (S1, S2, JC in `PREREG_2026-12-03_forward-slices-and-jump-continuation_v1.md`) are unchanged. Shadow columns
mark trades of the frozen rule; they never block, add or alter a trade.

## The three columns (each a yes / no mark on every forward N6 trade, known before the entry)
- **SH-a, non-calm:** the trade's `u` (decision row volatility unit / frozen median_dec_vol_train) >= 0.8.
- **SH-d, midday:** entry minute from 11:00 to 12:59 New York.
- **SH-e, big-day flag:** the day's flag R = same-day ATM implied volatility at 10:30 / VIX(d-1) is in the top fifth of R over the previous
  60 recorded sessions (rolling, no fixed cut), computed from the `opt_snap_recorder_v2` 10:30 snapshot (strike nearest the 10:30 SPY price;
  mean of call and put IV from the mids, Black-Scholes, rate and dividend 0, T = minutes to 16:00 / (365 x 1,440)) and the Cboe VIX close of
  the previous session. Days before 60 recorded sessions exist, or with no 10:30 snapshot, are unmarked (counted as "no"). Trades entered
  before 10:30 are marked from the same day's 10:30 value only for this column's reading and that is reported (it is not known at entry);
  the primary SH-e reading uses only trades entered at or after 10:35.

## The reading (once, when the frozen ledger reaches 500 counted trades)
- For each column: the marked trades' mean after the 9-cent cost, one-sided weekly bootstrap p (the read's `boot_p`, seed 20261203).
  **CONFIRMED:** mean > 0 and p <= 0.05 / 3. **CONTRADICTED:** whole 95% range (mean +- 1.96 x day-clustered se) below 0. **NOT CONFIRMED** otherwise.
- Shown: the unmarked trades, counts by year, and the frozen rule's own after-cost mean.
- Expectation (written first): NOT CONFIRMED on all three (Fable: about 8-20 years of trades would be needed for real power). They are
  declared so that no later look can choose them after seeing the forward data.

## Build (before the first forward trade)
- A small reader `n6_fwd_shadow_v1.py` computes the three marks from the ledger, the score files, the 10:30 snapshots and the VIX file,
  with a self-test on made-up rows; committed with its hash before the first forward trade. The nightly N6 job is not edited.

## Build (10 Dec 2026, Claude; before any forward trade exists)
`n6_fwd_shadow_v1.py`, **sha256 `491fba9349eba5865b8c7ef701bb1020e781d612af0360ae60393aebf7d6d3cc`**. The repo copy and
`~/mm/ag_work/n6_fwd_shadow_v1.py` on train2 are identical. Modes are `selftest` and `marks`.

**What it reads.**
- The forward trade list, `date, tm, action` only. No result column is read or written.
- `u` at full precision from `n6_fwd/scores/<date>.npz`.
- The 10:30 rows of `~/mm/gex_live/rec/optsnap2/<date>_SPY_snap.csv` and the recorder's `SPY_daily.csv`, for the previous session.
- The Cboe VIX file, fetched as `fgr_score_v3.py` does. A dated copy is kept in `~/mm/ag_work/n6_fwd_shadow/`.

**What it writes.**
- `n6_fwd/shadow_marks.csv` (marks only).
- `n6_fwd_shadow/shadow_R.csv` (R and its bar for each recorded day).

**[fill] choices:**
- The ATM strike is the one nearest the 10:30 SPY price among strikes with a two-sided call and put quote; on a tie, the lower strike.
- T runs from the snapshot's own receive time to 16:00, kept on half days.
- VIX(d-1) must be dated the recorder's previous session.
- A "recorded session" is a day whose R exists.
- The top fifth means R at or above numpy's default 80th percentile of the previous 60 recorded sessions.
- SH-d uses the ledger's `tm` (660-779), the S2 slice's definition.
- `sh_e_primary` = tm >= 635.

**Self-test PASS, 15 of 15 checks** (made-up data; the checks are listed in `NOTE_2026-12-10_n6-free-checks_v1.md` part D).

**First `marks` run (10 Dec).** There were no forward trades yet, so the marks file has a header only. There is one recorded day,
9 Dec 2026, with R = 1.716. SH-e can mark nothing before the recorder's 61st session, about early March 2027.
