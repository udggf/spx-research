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

## RESULT (7 Dec 2026): the stand-in is fair on average but NOT on the trades the model picks - their real ask is 2.8 - 3.6 cents above the fitted price
Script `crypto_price_proxy_check_v1.py` (train2). 3,416 windows with real t0-5 books; prints for 3,572 windows (18 fetch errors); 6,796 side-windows,
5,037 with a pre-open print.
- gap_pre (real ask minus highest BUY print in [t0-30, t0-3)): mean -0.007, median 0.00 overall (the stand-in is a touch HIGH on average).
  With H +0.007 / against H -0.022; |H| < 3 -0.005, 3 - 8 -0.009, >= 8 -0.021; vol low / mid / high -0.009 / -0.006 / -0.006.
  With H and late share >= 0.5: +0.017 (1,009 side-windows) - the one split outside +-0.01: after a late spike the ask on the head-start side is dearer
  than the stand-in, as the Carbon review warned. Against H after a late spike: -0.035.
- gap_open (vs [t0-10, t0+10)): -0.017 overall (the open stand-in over-charges by about 1.7 cents).
- Reading by the rule: FAIR overall, UNDERSTATES in the with-H late-spike split.
- The deciding line: on the windows the S1-base walk-forward would have traded, the real t0-5 ask against the fitted decision-time price:
  margin 0: 1,736 trades, fitted 0.537, real 0.565 (+0.028); margin 0.03: 409, 0.550 vs 0.586 (+0.035); margin 0.05: 92, 0.559 vs 0.595 (+0.036).
  The fitted price (the stand-in fitted on 4 - 6 Dec against model p) under-charges the model's picks by about 3 - 3.5 cents. Caveat: these windows settled
  by the old rule, whose head-start side cost about 1 cent more than under the new rule (with-H 3 - 8 bp: 0.562 old asks vs ~0.55 new prints).
- Consequence: development and 2024 results priced with the fitted price are too high by roughly 5 - 6 points a trade (3.5 cents on ~0.58). S1-base's
  +8.2% becomes roughly +2 to +3%; v1's +6.5% on 2024 roughly +1%. Not proven either way; the dry-run book's real asks under the new rule decide.
- Against what was written first ("understates by 1 - 2 cents overall, more after late spikes"): fair overall, but 3 - 3.5 cents on the model's own picks.
- Next: (1) price model from real asks (stage 2b) on the dry-run book as it fills, and on these 3,416 old-rule books as a start; (2) the pilot's order cap
  (limit <= p_side - fee - 0.02) already refuses to buy when the real ask leaves less than 2 points of edge - the dry-run order ledger
  (data/newrule_live_dryrun/intents.csv) shows how often that bites.
