# RESULT 2026-12-12 - 15m in-window STEP 2: judged ONCE on 1-15 Nov 2026 -> every arm FAILS; no licence for step 3

PREREG `PREREG_2026-12-12_iw15-step2-rules_v1.md` (committed before any outcome). Logs: `step2_dev_v1_log.txt` (Oct), `step2_judge_v1_log.txt` (Nov).
Model: step 1 residual (val logloss 0.4313 vs P_fair 0.4345). Prints + conservative fill (first taker-BUY print of our side 1-10 s after the decision,
worse of that and print + h). Delay d = 2 s primary.

## DEV (October, 32 AEST days) - margin chosen by the prereg rule: 0.03
| arm | trades/day | won | mean fill | c/share | Sharpe | boot 95% (c) | info b [95%] |
|---|---|---|---|---|---|---|---|
| P m0.03 d2 (E2 not traded) | 102 | 70.8% | 0.694 | +0.80 | 2.9 | [-0.85, +2.53] | 0.05 [-0.32, +0.42] |
| P m0.03 d5 | 88 | 69.1% | 0.682 | +0.11 | 0.5 | | |
| P m0.03 d10 / d20 | 124 / 159 | 66.7 / 65.8% | | -1.54 / -2.56 | -7.0 / -10.6 | | |
| G2 early breakout | 82 | 82.2% | 0.837 | -1.91 | -6.5 | [-4.02, -0.07] | |
| G3 last 12-45 s | 3.0 | 80.0% | 0.774 | +2.25 | 2.8 | [-5.97, +8.79] | |
| G4 favourite 0.75-0.92 | 327 | 81.8% | 0.843 | -2.84 | -23.2 | [-3.63, -2.06] | (model q vs fill) 0.46 [0.32, 0.60] |

## JUDGE (1-15 Nov, 16 AEST days, 5,482 markets with prints)
| arm | trades/day | won | mean fill | c/share | $ at $3 | Sharpe | boot 95% (c) | info b [95%] | verdict |
|---|---|---|---|---|---|---|---|---|---|
| **P m0.03 d2** | 81 | 69.6% | 0.703 | **-1.34** | -72.68 | -4.6 | [-3.80, +1.12] | 0.21 [-0.17, +0.59] | **FAIL** (bar 1, 2, 3, 4) |
| P d5 | 66 | 68.5% | 0.691 | -1.31 | -58.99 | -5.1 | | -0.20 | |
| P d10 / d20 | 98 / 133 | 66.1 / 64.7% | | -2.18 / -3.43 | | | | | |
| P add-on (E2 traded) | 7.6 | 68.9% | 0.706 | -2.36 | -13.26 | -3.6 | | | shown |
| P all markets | 93 | 69.5% | 0.703 | -1.44 | -89.53 | -5.2 | | | shown |
| P with G1 avoid | 78 | 69.5% | 0.699 | -1.02 | -54.53 | -3.3 | | | shown |
| G2 early breakout | 61 | 82.7% | 0.836 | -1.36 | -48.57 | -4.1 | [-4.38, +1.86] | | **FAIL** |
| G3 last 12-45 s | 2.5 | 70.0% | 0.707 | -1.06 | -20.42 | -8.7 | [-17.7, +8.5] | -0.04 | **FAIL** (40 trades) |
| G4 favourite | 280 | 81.3% | 0.843 | -3.27 | -522.62 | -21.0 | [-4.52, -2.02] | (q vs fill) 0.41 [0.19, 0.63] | **FAIL** |
By coin, P d2: BTC +0.17c (705), ETH -4.57c (351), SOL -3.70c (129), XRP +1.88c (116) - the low-fee coins did NOT do better (G5 claim not supported).
Label flip Binance-vs-official (5 s before close): 0.8-1.5% by coin (small; not the cause).

## Why it failed (numbers, not excuses)
1. **The model knows almost nothing the in-window price does not.** Information term at the fill: Oct 0.05, Nov 0.21, both intervals span 0. In-window the market
   already prices the head start, the TWAP lock-in and E2-type inputs (as A20 / O9 / E14 found with simpler tools). Delay kills what is left: the c/share falls
   monotonically from d 2 to d 20 in both months, so the small Oct plus was a seconds-scale lag, not slow information.
2. **Adverse selection at the fill.** Signals that did NOT get a taker-BUY print within 10 s would have made +5.8c (Nov) / +3.8c (Oct); filled ones -1.3c / +0.8c.
   Prices that someone else also buys in the next seconds are the ones that are about to be wrong for us (or move up first) - a 5-7c gap. This is exactly the
   150 ms-hold / last-look cost Fable warned of, seen even in prints.
3. **Favourites at 0.75-0.92 are over-priced at the ask** by ~3c (G4 won 81% at 0.843) - the opposite of the practitioner claim (4); early 0.80 breakouts (claim 2)
   won 82-83% at 0.836, ~1-2c short of break-even after spread and fee.

## One lead for the next test (found on the judge rows, so it is a HYPOTHESIS, not a result)
- Inside G4's favourite trades the model's chance carries information beyond the fill price in BOTH months (b 0.46 [0.32, 0.60] Oct, 0.41 [0.19, 0.63] Nov):
  the model can tell good favourites from bad ones even though favourites as a group lose. A model-gated favourite cell (ask 0.75-0.92, q >= ask + fee + m)
  is the next candidate. Nov is spent; it can only be developed on Oct and judged on fresh real-ask data (our recordings, from 11 Dec).
