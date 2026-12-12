# PREREG 2026-12-12 - 15m in-window IMPROVEMENT 5: DOGE and BNB (fee 0.01), model coverage first, v1

Item 5 of "NEXT IMPROVEMENTS". Written before any DOGE/BNB in-window row is built or scored.

## Model (program `iw15_build_v5.py`, driver `iw15_imp5_run_v1.sh`, runs after improvement 3)
One 6-coin model: the 4-coin training rows + DOGE/BNB rows (Binance 1 s, 1 Jan 2025 - 14 Nov 2026 = end of spot1s_full; same sampling, 6 random seconds per window),
DOGE/BNB use BTC as the "other" coin, coin_id 4/5. Feature set and seeds = improvement 2's coded verdict (v2 + 10 seeds if both gates passed, else v1, 1 seed).
Cut 1 Sep 2026; nothing from Polymarket is trained on.

## Gate (Binance, out of sample: rows t0 in [1 Sep, 11 Nov 2026), tau 300-871 = the traded zone)
PASS only if all hold:
1. DOGE and BNB each: 6-coin model logloss < P_fair recalibrated on that coin's own training rows, AND calibration slope in [0.90, 1.10];
2. the 4 old coins: 6-coin model logloss <= the 4-coin model (same features, same cut) + 0.0005 (adding coins must not hurt the coins we trade).

## What this cannot show, and the next step (fixed now)
No real-ask DOGE/BNB in-window books exist: ct-bookstream records BTC/ETH/SOL/XRP only, PMData has 24 free units left (one coin-day).
So a pass means "the model covers them", NOT an edge. The trading test needs >= 7 recorded days of DOGE/BNB 15m in-window books: adding the two coins to the
recorder is a change on the live VPS and is handed to the owner as a ready step (load ~+50% of the recorder's ~25% of one core, ~+1.5 GB/day).
Then: same cell / bar as addendum 4 (>= 50 fills, >= +2c a share, info b lower 95% > 0, d5 > 0), judged once on the first 7 full recorded days.
Gate FAIL -> DOGE/BNB not added; the per-coin numbers say why.
