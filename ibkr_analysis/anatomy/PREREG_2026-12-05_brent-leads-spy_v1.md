# PREREG: does Brent lead SPY inside the trading day? (5 Dec 2026, written before any run)

Owner, 5 Dec 2026: he watches the US 10-year yield and Brent, "they can lead spy spx overnight i found", "oil especially", "but dont always work"; he approved US$36.32 of ICE Brent 1-minute bars (bought, checked: `~/mm/in/brent/brent_brn_c0_1m_clean_v1.parquet`, main ICE feed only, rows with no price dropped). No ES (owner). Claude. A measurement on market data: nothing fitted beyond one regression per cell.

## Data and timing
- Brent: ICE front month (continuous `BRN.c.0`, not back-adjusted), 1-minute bars stamped at the START of the minute (Databento); a Brent bar starting at clock t is known at t + 1. Minutes where the front contract changes are excluded from any Brent return that spans them.
- SPY: 1-minute bars END-labelled (`lw_common`), regular hours, 26 Dec 2018 - Dec 2020 and 10 Jan 2022 - 19 Nov 2025 (allowed dates; no 2021, nothing after 19 Nov 2025).
- Decisions: every 5 minutes, clock 09:45 - 15:30 New York, at the close of SPY bar m (clock m). Brent past move over k = 5, 15, 30 minutes: last Brent close known at clock m divided by the Brent close k minutes earlier. SPY's own past move over the same k. SPY future move from clock m to m + H, H = 5, 15, 30 (basis points).

## Measures (9 cells k x H)
1. **Lead:** regression of SPY's future move on Brent's past move AND SPY's own past move (both in z-scores within each year), day-clustered t of the Brent coefficient.
2. **Null:** the same t with Brent shifted by whole days (Brent from a random other session at the same clock time), 200 shifts; the observed |t| against the 99th percentile.
3. **Big Brent moves:** decisions where Brent's past move is in its top or bottom 5% (within each year): mean SPY future move in the direction the regression sign says, in bp, against 4 bp (break-even of a same-day ATM option).
4. Splits: 2019-2020, 2022, 2023, 2024, 2025; first hour (09:45-10:30) vs rest.

## Reading (fixed now)
A **lead** in a cell needs: |t| >= 3, beyond the shift-null 99th percentile, and the same sign in at least 4 of the 5 periods. If no cell qualifies: no intraday lead from Brent in this form. A lead worth money also needs the big-move mean at or above 4 bp. The overnight session is not covered (no ES by the owner's choice; SPX does not trade overnight).

## Checks
Look-ahead test (Brent and SPY spoiled after the decision minute for 300 random decisions: inputs unchanged); a planted lead (SPY future move + 0.3 x Brent past z for one cell, in a copy) must be found and the others not; Qwen and Kimi read the code before the result is opened.

## Note (5 Dec 2026, before the real run): what the rehearsal already showed
The planted rehearsal (`BR_PLANT=1`, plant in the H = 15 cells only) printed every cell's t. The H = 5 and H = 30 cells there are the real, unplanted data: |t| 0.02-0.68 (null 99th percentiles 2.2-2.6). So those six cells were seen before the audit; the three H = 15 cells were not. The plant was found in all three H = 15 cells (t 27-51; the 5- and 30-minute Brent moves overlap the 15-minute one), none elsewhere.

## Amendment 1 (5 Dec 2026, after the Qwen and Kimi audits `qwen_out/br_audit_qwen.md`, `qwen_out/br_audit_kimi.md`; before the real run)
1. No staleness cut: the Brent move uses the last close known at m and the last close known at m - k, and is left out when both are the same bar or the contract changes anywhere in between.
2. Sessions: 2 Jan 2019 - 31 Dec 2020 and 10 Jan 2022 - 19 Nov 2025 exactly (the four Dec 2018 days and 3-7 Jan 2022 dropped); the five periods are 2019-2020, 2022, 2023, 2024, 2025.
3. The look-ahead test spoils Brent after the decision minute too (prices x 1.37), on 300 distinct decisions.
4. Big moves = Brent's past move at or below its 5th or at or above its 95th percentile within each year, on rows the regression uses; direction from the tail times the regression sign; the 4 bp test on the unrounded mean.
5. Day-shift null: no day keeps its own Brent (self-matches redrawn).
Planted rehearsal rerun after the fixes: the plant is found in the three H = 15 cells (t 27-51); look-ahead 0 of 300.
