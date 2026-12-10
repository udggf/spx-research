# PREREG 7 Dec 2026: the pilot's head-start signal against the NEW settlement rule, rebuilt on 2026 history (owner: "why not use the new rule on old data")

Written and committed before any history result is computed. Research only: Binance public prices, Polymarket public data; nothing on the VPS changed.

## Idea
- The new rule (from 4 Dec 16:45 UTC): Up if the 60-second TWAP at the END of the 15-minute window >= the 60-second TWAP at its start. That can be rebuilt from
  1-second prices for any past window, so the signal can be judged on months of windows instead of the 228 live ones (53.1%, `PREREG_2026-12-07_crypto-pilot-new-rule-check_v1.md`).
- History says whether the signal still picks the winner. It cannot say what the market charges under the new rule: that price is measured on the real
  new-rule markets (4 - 6 Dec).

## Rebuilt pieces (Binance 1-second bars, mid = (high + low) / 2, logs)
- H (the pilot's head start): log mid of bar t0-6 minus the mean log mid of bars t0-60 .. t0-6, in bp; needs >= 50 of those bars. Checked against the pilot's recorded h_bp.
- New-rule outcome, convention A: mean log mid of [t0+840, t0+900) >= mean of [t0-60, t0). Convention B: start = [t0, t0+60) instead.
  Calibration on the settled new-rule markets (BTC + ETH, 4 Dec 16:45 - 6 Dec): the convention that agrees more often with the real settlement is used.
  If it agrees on fewer than 95% of windows, the history result is marked UNRELIABLE.
- Old-rule outcome (check of the method only): mean log mid of [t0, t0+900) >= mean of [t0-60, t0); calibrated the same way on 24 Nov - 4 Dec 16:30.

## Price (measured on the real new-rule markets, 4 Dec 16:45 - 6 Dec, BTC + ETH, |H| >= 3 bp)
- P = average of the HIGHEST BUY print on the favoured side's token in [t0-10, t0+10) (no print = not counted). Break-even win rate = P + 0.07 P (1 - P).

## Test (history, fixed)
- Windows: BTC and ETH, 1 Feb - 14 Nov 2026 (the local 1-second files; days missing from them are skipped). |H| >= 3 bp; side = sign H.
- Second line: the pilot's ETH confirmation (BTC only when ETH's H >= 3 bp the same way).
- PASS if the new-rule win rate > break-even with a one-sided binomial p < 0.01, AND above break-even for BTC and for ETH on their own, AND in both halves
  (Feb - Jun, Jul - 14 Nov). FAIL if the win rate <= break-even. Otherwise UNCLEAR.
- Also shown: the win rate under the rebuilt OLD rule on the same windows (should be near the old live paper's ~57%; if far off, the method is suspect), and the
  price at which the new-rule win rate would break even.
- A PASS leads to a paper book on live new-rule markets (prereg first), not to money. Live only after paper and the owner's word.

## Expected, written first
- New-rule win rate around 52-55%, below the break-even at the real price: FAIL.

## RESULT (7 Dec 2026): FAIL, narrowly - the signal still wins 57% under the new rule, but the market now charges about 57 cents
Script `crypto_headstart_history_v1.py` (VPS; outputs `~/headstart_history_v1/`).
- Method checks: rebuilt new-rule outcome (convention A) agrees with the real settlement on 431 of 432 windows (99.8%; B 95.8%), so A is used and the result
  is reliable. Rebuilt H matches the pilot's recorded h_bp (correlation 0.9999, same side on every |H| >= 3 window, median gap 0.04 bp). The rebuilt OLD rule
  agrees only 83.5% (its start price is not the 60 s mean), so the old-rule figures below are rough.
- Price on the real new-rule markets: highest BUY print on the favoured side in [t0-10, t0+10) averaged 0.566 (median 0.57, 218 windows); break-even 58.3%.
- PRIMARY (BTC + ETH, 1 Feb - 14 Nov 2026, 8,589 signals of 50,874 windows): new-rule win rate 57.05%, below 58.3% (p 0.99). FAIL.
  BTC 57.5% (3,697), ETH 56.7% (4,892); ETH confirmation 57.4% (7,566); Feb - Jun 57.8%, Jul - 14 Nov 56.1%. Best month February 59.3% (538), 7 of 10 months below 58.3%; November 55.2%.
- The signal would pay at a price up to 0.553. The live pilot's fills were 0.55 - 0.56 and the print proxy runs about 1 cent dear, so the true margin is
  about zero either way: no edge worth money.
- Rough old-rule figure on the same windows: 61.4% (the old rule gave the head start about 4 points more; this is what the change took away).
- The 53.1% of the first 228 live new-rule windows looks like bad luck inside a ~57% rate, not the true rate.
- Against what was written first ("52-55%, FAIL"): FAIL, but the win rate is higher than expected (57%) and the price, not the signal, decides it.
- Next test: pay only when the price is below the signal's fair value. Fix a table of new-rule win rate by |H| size from Feb - Jun, check it on Jul - Nov, then a
  paper book on live markets that buys only when the real ask is at least 2 cents under the table's value (prereg first; the book must record the real ask).
