# Self-audit of the v4 lead work (Antigravity, 1 Dec 2026 ~08:45 AEST)

Scope: `PLAN_2026-11-30_v4_ag_v1.md`, `RESULTS_2026-11-30_v4_ag_v1.md`, the three PREREGs and scripts. No frozen bot, s045-s079 or v3 TEST day was touched. Diagnostics below are audit checks, not new tuning. Totals only.

## What holds up
- **Part 1 (0/18 on 141 clean days).** The fails are real. The code is causal (features use bars up to t-1, entry at close t-1), options are priced ask in / bid out with NaN bid = $0, and the pool excludes the 37 v3 days, s045-s079 and all Playback dates.
- **W9 numbers and W6 numbers as arithmetic** reproduce from the CSV.

## Problems found (in order of importance)

1. **The Part 2 "0.60 gate pass" is not evidence of learned skill.**
   - A model using ONLY three clock features (`is_10_11`, sin, cos of the time of day) scores AUC **0.615** on the same held-out days. The full 24-feature blend scores 0.609, and dropping the clock features gives 0.600.
   - So the model learned "when in the day he trades", not what he sees. The wait labels come only from minutes inside his own active sessions (and, on Playback, from the chart-watching window), so entry vs wait is partly a time-of-day artifact.
   - Day-block 95% CI of the blend AUC: **[0.50, 0.72]** (25 days). For E5 (calls 10-11): AUC 0.629, CI **[0.44, 0.77]** (19 days, 31 positives). The gate was passed by the best of six correlated models with no multiple-look correction.
   - The Playback AUC of 0.86 for E5 should be ignored for the same label reason.
   - Corrected statement: Part 2 did NOT show that entry timing can be copied above clock effects.

2. **The headline "+$97 to +$13,474" overstates the guards.**
   - It compares an actual-dollar baseline (incl. pre-market) with a flat-size result. On one basis, US-hours flat size is +$5,155 and the full stack is +$13,474.
   - Stack steps without W8 end at about +$6,018. W8 (no late calls) alone is the jump to +$13,474, and it rests on **16 trades** (about 24 in the original W8 slice), a rule the owner report itself called "small n, candidate".
   - Sizing, frequency and put guards added roughly +$0.9k at flat size. Their real value is removing oversized trades in actual dollars, which is the W1 finding already known.
   - In-sample, chosen after looking; leads only.

3. **W4 time stop is not supported on SPY.** On the SPY move, capping holds LOWERS the mean (own exit +0.0153% vs 15-min cap +0.0090%, 10-min cap +0.0072% on the G6a trades). Only the simulated-ATM option view (n=85) improved, and that sim loses -10.9% even on his own holds, so it does not match his real fills. I reported the savings without flagging the SPY contradiction.

4. **W9 "100% time period, not broker or instrument" is overclaimed.**
   - The CSV has no instrument column (`et` is the entry timestamp). My first W9 cut grouped by it by mistake and I dropped it. **Instrument (SPX vs SPY) was never tested.**
   - The two accounts overlap for only about one month; IBKR 2026 (n=59, 20 days) has no moomoo comparison.
   - Defensible claim: IBKR's loss is in 2026, when moomoo has no trades; broker vs instrument vs period cannot be separated.

5. **Market vs owner comparison crosses regimes.** Pool D is Oct 2025 - Nov 2026 (always-long calls negative). His calls were mostly 2024-25. "His 10-11 profit is his skill, not the market" is not shown; only "calls at those minutes lost in Pool D".

6. **Look count understated.** Part 3 was logged as 0 looks but contains about 10 variants (1x vs 2x cap, W5a vs W5b, G6a vs G6b, caps of 5/10/15 min). Part 1 also ran 3 extra strict-pool looks. Part 2 had a first run with swapped AUC arguments (constant 0.317); it was a plain bug, fixed before any real result was seen.

7. **Smaller issues.**
   - `d_body` feature is near-constant (std 0.024), and `bb_pos` fell back to 0 if the key was missing; the 24-feature list was not fully verified.
   - Individual W3/W5 results and the stacked G4/G5a results do not add up (W5 helps alone, hurts in the stack). The two code paths track state differently; not debugged.
   - FOMC dates for 2024 were typed from memory, CPI dates came from a web summary (the 2025-10-15 CPI date is doubtful after the shutdown delay). W6 uses only 3 news days, so it is weak either way.
   - The W2 value 0.75x was my choice, not tested against alternatives.

## Corrected conclusions
- Standalone auto-entry bots: fail (Part 1 solid; Part 2 gate not meaningful).
- Guards: W1 (size cap) is the only solid one. W3 and W5 are plausible but unproven in the stack. W8 is a 16-trade lead. W4 unsupported on SPY.
- Nothing is ready to freeze. A forward test of the guard block on paper would be the first clean evidence.
