# PREREG: pause bets against a whole-market slide confirmed by the S&P 500 (9 Dec 2026, 13:27 AEST, Claude) - before any number

**Owner, 9 Dec:** "Spy quote as input. If whole market slide maybe we pause" (after two Up bets lost at 12:30 / 12:45 in a slide where BTC, ETH, SOL
and XRP all fell four windows in a row while RSI read oversold).

## What is new, what is not
- Already failed (8 Dec, same 574 trades): crypto-only market-wide filters (A4, A4x3: all four coins against us; B2 - B4: BTC runs) removed about
  two wins per loss. Ledger: S&P / T-bond minutes as model inputs (B26) and "SPY leads BTC" (O3) failed as DIRECTION signals.
- New here: the S&P 500 used only as a CONFIRMATION that a fall is a whole-market (risk-off) slide, to pause bets against it.

## Data
- Trades: the same 574 real-ask trades of the live rule (crypto_cap_real_fee_v1.py, f07 margin 0.03; 16 Nov - 4 Dec, new-rule results) used by the
  8 Dec loss-cut tests (already read many times; stated). Forward check: the live pilot's own trades from 8 Dec 19:20 AEST to the 14 Dec read.
- S&P 500: Dukascopy USA500IDXUSD one-minute bid candles (nearly 24 h on weekdays; none at weekends), files ~/ctouch/data/macro (to 13 Nov) +
  ~/mm/crypto1s/spx_fill (13 Nov - 8 Dec). spx30 = log(close of the minute starting t0-120 s / close of the minute starting t0-1920 s) in bp
  (last minute fully closed before the decision at t0-5 s). No S&P minute in either place -> the rule does not act (weekends).

## Rules (all "skip the bet", nothing else changes)
- **P-a:** skip a bet AGAINST the S&P move when |spx30| >= 15 bp (an Up bet when spx30 <= -15; a Down bet when spx30 >= +15).
- **P-b:** as P-a AND all four coins' now-ending 15-minute move (r15m) is in the same direction as the S&P move (whole market sliding together).
- **P-c (the owner's literal pause):** skip EVERY bet (either side) while spx30 <= -15 AND all four coins' r15m < 0.
- Shown, not judged: P-a at 10 and 20 bp.

## Bar (unchanged from the 8 Dec loss-cut prereg, the owner's bar)
A rule is a LOSS CUT only if: losses removed >= wins removed (and > 0), worst drop AND worst day smaller than flat, total >= 75% of flat. The strict
bar (Sharpe +1, total >= 90%, better in >= 2 of 3 weeks, beats 95% of random same-size cuts) is reported beside it. A pass goes to the 14 Dec forward
read (the live trades since 8 Dec), unchanged; any live change is the owner's call.

## Expected, written first
- S&P falls of 15 bp in 30 minutes are not common (perhaps 5 - 10% of weekday windows), so each rule touches few trades (~10 - 40).
  Chance any rule is a LOSS CUT by the owner's bar ~20%; by the strict bar ~5%.

## RESULT (9 Dec 2026, 13:41 AEST): NONE is a loss cut - bets placed during S&P-confirmed slides still won 56 - 62% and made money
`crypto_pause_spx_slide_v1.py` (train2; ~/mm/crypto1s/pause_spx_v1.out). S&P reading on 490 of 574 trades (weekends have none); |spx30| >= 15 bp on 123.
Flat: 574 trades, total +91.6, Sharpe 13.7, worst day -12.9, worst drop 17.7.

| rule | skipped | skipped won | skipped a trade | losses / wins removed | total kept | Sharpe | worst day | drop | verdict |
|---|---|---|---|---|---|---|---|---|---|
| P-a 15 bp | 81 | 59% | +14.2% | 33 / 48 | 87% | 13.3 | -6.4 | 14.1 | not a loss cut |
| P-b 15 bp + all coins | 66 | 62% | +18.7% | 25 / 41 | 87% | 12.4 | -7.4 | 16.9 | not a loss cut |
| P-c pause all (owner's) | 59 | 56% | +6.8% | 26 / 33 | 96% | 13.8 | -8.4 | 15.4 | not a loss cut |
| P-a 10 bp (shown) | 116 | 61% | +18.0% | 45 / 71 | 77% | 13.1 | -4.5 | 14.5 | not a loss cut |
| P-a 20 bp (shown) | 67 | 57% | +7.5% | 29 / 38 | 94% | 14.0 | -8.4 | 14.5 | not a loss cut |

- Every rule removes more wins than losses, so none meets the owner's bar; none meets the strict bar.
- What they do: all of them shrink the worst day (-12.9 to -4.5 ... -8.4) and the worst drop, and P-c keeps 96% of the profit with the same Sharpe
  (13.8 vs 13.7) - a smoother ride at almost no cost, but not a loss cut: the bets it pauses earned +6.8% a trade on average.
- P-a 20 bp has the highest Sharpe (14.0) but it was a "shown" variant: choosing it now would be picking after the fact, so it is not put forward.
- Reading: like the crypto-only version on 8 Dec, most whole-market slides bounce inside the window often enough that the dip bets pay; S&P
  confirmation makes the skipped group a little less profitable (P-c +6.8% vs +14 - 19% for the others) but still positive.
- Against what was written first: touched 59 - 116 trades (expected 10 - 40); loss cut chance written 20% - none.
