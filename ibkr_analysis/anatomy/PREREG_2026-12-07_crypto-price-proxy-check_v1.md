# PREREG 7 Dec 2026: is the "highest BUY print in [t0-30, t0-3)" a fair stand-in for the real ask at t0-5 s? (owner: "did we previously not record ask bid
# at start of 15m" - yes: the old pilot's decision records hold both books at t0-5 s for every window 16 Nov - 4 Dec 2026)

Written before the prints are joined. Research only; nothing on the VPS changed.

## Data
- Real books: `~/crypto_lab/data/headstart_paper/decisions_*.jsonl` (BTC / ETH, final records with upD / dnD, read at about t0-4.6 s), 3,416 windows,
  16 Nov - 4 Dec 16:45 UTC (old settlement rule).
- Prints: every public trade of the same markets (`crypto_newrule_prints_v1.py`, data API v2).
- Inputs for the splits: H60, late_share, rv60 from the development panel (same windows).

## Measures (both sides of every window; side "with H" = the side H60 points to)
- gap_pre = real best ask at t0-5 s minus the highest BUY print in [t0-30, t0-3) (the stand-in used by v1 Amendment 3 and v2).
- gap_open = real best ask minus the highest BUY print in [t0-10, t0+10) (the Amendment-1 stand-in).
- Shown: mean and median gap; split by with-H / against-H, by |H60| (< 3, 3 - 8, >= 8 bp), by late_share (< 0.5, >= 0.5), by rv60 tercile; also the
  t0-5 ask against the fitted decision-time price for the windows where the S1-base walk-forward would have traded (margin 0.05 and 0.03).

## Reading (fixed now)
- FAIR if the mean gap_pre on the traded side is within +-0.01 overall and in every split with >= 100 side-windows. UNDERSTATES if it is above +0.01
  (the real ask is dearer than the stand-in): then every development and 2024 / 2021 - 22 result priced with the stand-in is too high by about that gap,
  and the v2 choice is rescored with the stand-in plus the measured gap (by split) before any freeze.
- Caveat: these windows settled by the old rule; the check measures the stand-in's bias, not new-rule price levels.

## Expected, written first
- The stand-in understates the ask by 1 - 2 cents overall and more after late spikes (|H| >= 8, late share >= 0.5).
