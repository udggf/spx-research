# Pre-Registration: Non-Directional SPY Options (`MEIC` & Weekly Put `BWB`, `2022-2023` OPRA)

- **Date:** 2026-11-19 (AEST)
- **Script:** `D:\0dte\two_tier\ml\spy_meic_bwb.py`
- **Log:** `D:\0dte\two_tier\ml\spy_meic_bwb.log`
- **Data Lock:** Strictly `hf_spy_options_2022.parquet` (Discovery `2022`) and `hf_spy_options_2023.parquet` (Validation `2023`) + `spy_stock_to2023.parquet` + `cboe_vix_daily_pre20251103.csv` (`< 2024-01-01`). `2024-2025` OPRA files are NEVER read.
- **Paper Account Sizing:** `USD 2,000` benchmark (1-contract defined-risk SPY spreads, max risk `<= \$200` per spread).

## Realistic Execution & Cost Model
- **Primary Net P&L:** `\$0.01/leg` slippage on entry + `\$0.01/leg` on any closed leg (`\$0` if expiring worthless OTM), PLUS `\$0.65/leg` commission on entry and on any early closed leg (`\$0` on expired OTM legs).
- **Reference Columns:** Also report Gross P&L, Zero-Commission (`\$0.01` slip only), and Heavy-Slip (`\$0.02/leg` + `\$0.65/leg`).

## Pre-Registered Strategies (3 Total)
1. **`MEIC_RAW` (Tammy Chambless Spaced 0DTE SPY Iron Condor):**
   - Every 0DTE expiry date, up to 5 entries: `09:45, 10:15, 10:45, 11:15, 11:45 ET`.
   - Short put at `round(S * (1 - 0.0065 * sqrt(mins_left/390)))`, short call at `round(S * (1 + 0.0065 * sqrt(mins_left/390)))` (guaranteed at least `\$1` OTM from spot). Long wings `\$2` further OTM (`max width = \$2`).
   - Require net entry credit (after `\$0.01/leg` slip) `>= \$0.15` (`\$15`).
   - **MEIC Independent Per-Leg Stop:** On every subsequent 1m bar (`<= 15:55 ET`), if either the put spread or call spread's mark-to-market loss reaches `>= 1.0 * total_IC_credit`, close THAT side immediately at current bar close + `\$0.01/leg` slip + `\$0.65/leg` fee; leave the untouched side to run to expiry (`16:00 ET` intrinsic settlement).
2. **`MEIC_LOWVOL` (Move-Size-Gated MEIC):**
   - Identical to `MEIC_RAW`, gated strictly on opening `VIX_open < 20.0` AND prior-day SPY high-low range `< 1.25%`.
3. **`BWB_WEEKLY` (Seth Freudberg Weekly Put Broken Wing Butterfly on SPY):**
   - Every Monday at `10:00 ET` (Tuesday if Monday is a market holiday), targeting that week's Friday expiry (`3-4 DTE`).
   - Buy 1 put at `K_up = round(S * 0.99)`, Sell 2 puts at `K_mid = K_up - 2`, Buy 1 put at `K_lo = K_mid - 4` (`\$2` upper wing / `\$4` lower broken wing; max risk `<= \$200 - credit`, zero upside risk if opened for credit).
   - Require net credit after `\$0.01/leg` slip `>= \$0.05` (`\$5`).
   - Exit: close entire BWB on 1m bar if `SPY <= K_lo` (lower wing breached), OR if mark-to-market reaches `>= 50%` of theoretical max profit (`\$200 + credit`), OR at Friday `15:45 ET`.

## Pass Bar (`2022` Discovery -> `2023` Validation)
- Discovery (`2022`): primary net mean P&L `> \$0`, week-clustered `t >= 2.00`.
- Validation (`2023`): primary net mean P&L `> \$0`, week-clustered `t >= 1.50`.
- Max drawdown `< \$600` (`30%` of `\$2,000` paper account).

## Results (Executed 2026-11-19 ~23:36 AEST, Runtime 284.6s)

**VERDICT: `0 / 3` PASS.**

```text
Non-Directional SPY Options (2022 Disc -> 2023 Val, 2024+ LOCKED) | 1-contract defined-risk ($2,000 benchmark)
Primary NET: $0.01/leg slip + $0.65/leg comm ($0 exit on expired OTM legs). Pass: 2022 t>=2.0, 2023 t>=1.5, maxDD<$600.

=== MEIC_RAW (5x/day 0DTE IC, 1x-credit per-leg stop) -> FAIL ===
  2022 Disc (n=818): NET $-3.96/tr (tot $-3236, t=-1.14, win=37.9%, maxDD $4315)
  2023 Val  (n=886): NET $-2.70/tr (tot $-2395, t=-1.54, win=38.4%, maxDD $2974)
  Full 22-23(n=1704): NET $-3.30/tr (tot $-5631, t=-1.74, maxDD $6107) | avg credit $56.3
  Sensitivity (Full tot): Gross $+8922 | Zero-Comm $+102 | Heavy($0.02/leg) $-14451
  Stop mix: none=713 (42%), one_side=980 (58%), both=11 (1%)

=== MEIC_LOWVOL (VIX<20 & prev_range<1.25%) -> FAIL ===
  2022 Disc (n=27): NET $-18.78/tr (tot $-507, t=-2.46, win=14.8%, maxDD $507)
  2023 Val  (n=455): NET $-5.10/tr (tot $-2320, t=-2.52, win=35.8%, maxDD $2555)
  Full 22-23(n=482): NET $-5.86/tr (tot $-2827, t=-2.93, maxDD $3027) | avg credit $31.4
  Sensitivity (Full tot): Gross $+1404 | Zero-Comm $-1160 | Heavy($0.02/leg) $-5391
  Stop mix: none=169 (35%), one_side=308 (64%), both=5 (1%)

=== BWB_WEEKLY (Mon 10:00 -> Fri 15:45 Put BWB) -> FAIL ===
  2022 Disc (n=48): NET $-16.47/tr (tot $-791, t=-2.19, win=58.3%, maxDD $846)
  2023 Val  (n=26): NET $-3.62/tr (tot $-94, t=-0.39, win=65.4%, maxDD $301)
  Full 22-23(n=74): NET $-11.96/tr (tot $-885, t=-2.04, maxDD $928) | avg credit $24.7
  Sensitivity (Full tot): Gross $+92 | Zero-Comm $-500 | Heavy($0.02/leg) $-1477
  Exit mix: EXP_1545=50, STOP_KLO=23, TP_50PCT=1

OVERALL PASSED: none (0 of 3)
```

