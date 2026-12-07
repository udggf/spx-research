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

## RESULT (7 Dec 2026): FOUND by the rule - one family, "late move" (half to all of the head start made in the last 10 seconds); price still unproven
Script `crypto_newrule_wide_scan_v1.py` (VPS; outputs `~/newrule_wide_scan_v1/`). One crash (z computed after vol was turned into a label) was fixed before
any result; the window data did not change. 50,874 windows, 8,589 with |H60| >= 3 bp, 394 cells.
- Survivors 3 (luck reruns: 0 in all 20). All three contain late = 0.5-1:
  - size 5-8 bp & late 0.5-1: discovery 61.0% (500), confirmation 62.3% (355); break-even at the 5-8 price (0.556, 53 windows) 57.3%: +4.9 points.
  - z high & late 0.5-1: 61.1% (645), 61.1% (589); against the overall break-even 58.3%: +2.9 points.
  - prior move against & late 0.5-1: 64.9% (707), 60.4% (517): +2.1 points.
- The family on its own: late 0.5-1 won 58.7% (1,733) and 59.4% (1,300); BTC 60.0 / 59.7%, ETH 57.6 / 59.2%. Late > 1 (the move overshoots) and late < 0
  are the weak ones (51-52% in confirmation). This is the pilot's own late-move filter (hs50f keeps 0-1), now with a sharper edge at 0.5-1.
- Large head starts (12+ bp) won 70%+ in confirmation but are few (116) and dear (0.59-0.63 a share); not survivors.
- Longer look-backs are worse: H120 54.7%, H300 51.3% in confirmation.
- Honest limits: (1) the luck check shuffles outcomes, which also removes the base 57% edge, so 0 by chance shows the signal is real, not that these cells beat
  the base; the cells add about 2-5 points over it. (2) The price is by size only, from 216 real windows; late-move windows may be priced higher, since the
  market sees the same move. (3) History is Binance-built; the rebuild matched 99.8% of settlements.
- Against what was written first ("a few survive; after price NOT FOUND more likely"): three survive and clear the price on paper, by 2-5 points.
- Next test (the rule says a forward paper book): a read-only watcher on the live new-rule markets that records the real ask at t0-5 s and books
  "|H| >= 3, late 0.5-1" (primary) and the three survivors, scored after 300 primary trades (prereg first; needs the owner's OK to start a process on the VPS).
