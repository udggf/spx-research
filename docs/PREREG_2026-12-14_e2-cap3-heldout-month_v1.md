# PREREG 14 Dec 2026 (~18:25 Brisbane): E2 limit +3c on the held-out month 16 Nov - 11 Dec

Written before any number below is computed. Owner, 14 Dec: "Did we back test +3c on outsample". The +3c rule was found on 11-14 Dec paper rows (from 11 Dec 04:30 UTC).
My note of this morning said no held-out E2 data with book depth exists. That overlooked this set: it has recorded best asks, and best-level size for most rows.

**Data.** train2 `retrain_heldout_15m_rows_v1.parquet`: 8,465 coin-windows, BTC ETH SOL XRP, 16 Nov - 4 Dec (part A, old market wording) and 7 - 11 Dec 01:00 UTC (part B). Chance = `E2-R`, trained only on rows before 11 Nov. No overlap with the rows +3c was found on.
**Not untouched, disclosed.** This month was already read for E2 at the normal limit (235 trades, +10.13c), and earlier S1-type models compared margins on part A. E2 asks above the normal limit have not been read by me.

**Rule.** cap = min(floor((p - 0.0175 - 0.03) x 100) / 100, 0.60) as live. Extra trades = best ask of E2's side in (cap, cap + 0.03]. Entry at the best ask, fee 0.05 p(1-p) BTC, 0.01 others, official result. Where best-level size is recorded, under 5 shares there = no trade.
**Check first.** cap + 0 without the size rule must give 235 trades and +10.13c, or stop.

**Primary: the extra trades on BTC, ETH, SOL (the coins E2 orders live).** Day-block bootstrap (AEST days, 10,000 draws).
- PASS: mean >= +1c a share (the owner's bar) and the 95% lower bound > 0.
- CONTRADICTED: mean < 0.
- Otherwise NOT SHOWN.
CONTRADICTED means: recommend E2 stays on v1.21. NOT SHOWN: say so; the live trial rule stands and the owner decides.

**Reported, not gated:** all four coins; each coin; Up / Down; asks 1c, 2c, 3c above the cap; parts A and B; weeks; dollars a day and daily Sharpe at $4 for cap + 0 and cap + 3c; the June - Nov walk-forward history at assumed asks (`pm15_e2wf_v1`, weaker evidence because those asks are estimated). No other limit is chosen from this read.

## RESULT (14 Dec 2026, one run, `e2_cap3_heldout_v1.py`; train2 log `iw15/imp_e2cap3_heldout_v1.log`)

Check reproduced: 235 trades, +10.13c. Best-level size known on 100% of rows.

**VERDICT: NOT SHOWN.** Extra trades, BTC + ETH + SOL: 1,192, won 54.9% at 0.525, **+1.80c a share, 95% [-1.18, +4.76]**. On the three days where the rule was found it was +9.75c.

| E2, three coins, held-out month, $4 | trades a day | c a share | $ a day | daily swing (sd) | daily Sharpe | worst day |
|---|---|---|---|---|---|---|
| normal limit | 7.0 | +12.42 | +6.83 | 13.09 | 9.97 | -16.16 |
| limit + 3c | 54.7 | +3.16 | +13.37 | 28.98 | 8.81 | -38.55 |

- BTC -1.59c (513), ETH +3.75c (320), SOL +4.92c (359), XRP +2.27c (313); every interval includes 0. Up +2.55c, Down +1.11c: the large Up advantage of 11-13 Dec is not here.
- By week: +4.5c, +4.5c, -0.6c, -3.4c. Part B (7-11 Dec, new wording) -3.43c on 232.
- Weaker support: June - Nov walk-forward at assumed asks, BTC + ETH: extra trades +2.61c [+1.49, +3.75] on 8,562, normal limit +4.63c on 4,768.
- Reading: the extra trades are probably slightly positive, far below +9.75c. More dollars, more than twice the swing, lower Sharpe. By the owner's rule (highest Sharpe) the normal limit is preferred; the two Sharpes are not statistically different.
- No coin or sub-limit is chosen from this read.
