# Seller-side power check (19 Nov 2026), owner "Go four approved": defined-risk premium sale on SPY

Rule (19 Nov): a pass/fail test runs only if expected t >= bar + 0.3 (bar 2.0 -> 2.3).
Inputs: already-measured decay data (`ml/decay_1to5.parquet`, 2018-2023, ATM straddle bought 10:00). No new data opened;
2024 untouched. Seller = short ATM straddle, sold at last - $0.01, $0.65 a leg, settled at intrinsic at the expiry close
(best case: as if cash-settled, no exit cost; SPY itself is physically settled, so a real SPY trade must close at
~15:55 and pays more).

| days to expiry | n | seller net / trade, 2018-23 | SD | t | 2022-23 net | 2022-23 t |
|---|---|---|---|---|---|---|
| 0 | 1022 | +$7.86 | $181 | 1.39 | +$5.49 | 0.52 |
| 1 | 1028 | +$7.92 | $303 | 0.84 | -$3.71 | -0.21 |
| 2 | 1021 | +$8.67 | $395 | 0.70 | +$7.01 | 0.30 |
| 3 | 1016 | +$11.70 | $458 | 0.81 | +$29.32 | 1.12 |
| 4 | 1010 | +$3.78 | $507 | 0.24 | +$18.55 | 0.63 |
| 5 | 927 | +$21.59 | $554 | 1.19 | +$33.41 | 1.04 |

Even the UNHEDGED straddle sale in the cheapest exit case reaches t 0.2-1.4 (premium ~1-3% of the straddle, SD ~80% of it).
A defined-risk version (iron butterfly / condor) lowers the SD but also the mean: the bought wings lose their own premium
and add two legs of costs ($2 slippage + $2.60 fees), and closing at 15:55 instead of intrinsic gives back most of the
0DTE edge (seller gross +3.1% at 15:55 vs +5.3% at the close). Expected t of a defined-risk sale: about 1 or below.
-> Below 2.3: NOT run as a pass/fail test (no pre-registration scored). 2018-23 straddle returns are already seen, so a
train/validation test here would also not be clean; only locked 2024 or forward data could judge it.
