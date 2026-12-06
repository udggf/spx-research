# PREREG 7 Dec 2026: wide scan of the pre-open signal under the NEW 15-minute rule, on 2026 history (owner: "Yes do a wide scan using that")

Written and committed before the scan runs. Research only: Binance public 1-second prices on the VPS, Polymarket public prints; nothing on the VPS changed.

## Base
- Windows: BTC and ETH 15-minute windows, 1 Feb - 14 Nov 2026 (`klines_1s` files). Outcome: the rebuilt new rule (end 60 s mean of log mid >= the 60 s mean
  before t0), which matched 431 of 432 real settlements (`PREREG_2026-12-07_crypto-headstart-newrule-history_v1.md`).
- Everything is known at t0-5 s (bars up to the one opening at t0-6), as for the pilot. Side = sign of H60 (the pilot's H) unless a cell says otherwise.
- DISCOVERY Feb - Jun; CONFIRMATION Jul - 14 Nov. Cut points (terciles) are fixed on discovery only.

## Families (levels)
- size: |H60| in [3,5), [5,8), [8,12), [12,20), [20, inf) bp.
- lookback (own side = sign Hk, |Hk| >= 3): H30, H120, H300 (newest bar minus the mean of the last k seconds); singles only.
- vol: standard deviation of 1-second log-mid changes over [t0-3600, t0-6), terciles.
- z: |H60| / vol, terciles.
- prior: the 15-minute move to t0-6 with H's side / against it.
- late: share of H made in the last 10 seconds, (mid[t0-6] - mid[t0-16]) / H: < 0, 0 - 0.5, 0.5 - 1, > 1.
- session (UTC hour): 0-8, 8-13, 13-21, 21-24. weekend: Sat/Sun or not. coin: BTC / ETH. confirm: ETH's H60 >= 3 bp the same way (BTC), or ETH itself.
- Cells: every single level (with |H60| >= 3), and every pair of levels from two different families (except lookback).

## Survivor rule (fixed)
- Discovery: n >= 300 and win rate >= 61.0%. Confirmation: n >= 150 and win rate >= 60.0%.
- Luck check: the whole scan rerun 20 times with each window's outcome replaced by another window's outcome of the same coin and month (seeded shuffle);
  the average number of survivors by chance is reported beside the real count.

## Price (real new-rule markets, 4 Dec 16:45 UTC to the run, BTC + ETH)
- Highest BUY print on the favoured side's token in [t0-10, t0+10), averaged by size level; break-even = P + 0.07 P (1 - P). Shown beside each survivor.
- FOUND if at least one survivor's confirmation win rate beats the break-even of its size level by >= 2 points (by the overall break-even if its size level has
  fewer than 20 priced windows) AND real survivors outnumber the luck average by at least 3 to 1. Otherwise NOT FOUND.
- FOUND leads to a forward paper book on live markets that records the real ask (prereg first). No money.

## Expected, written first
- Bigger |H| wins more but is priced higher; a few cells survive (large |H|, quiet vol); after price, NOT FOUND is more likely.
