# DRAFT SPEC: the confirmation dataset, 2 Dec 2025 to 25 Nov 2026 (inputs first, outcomes sealed)

Written 3 Dec 2026 (Claude, A-line) while Antigravity reviews the design. **Nothing is built by this document.** The owner chose this period for the single final confirmation of the next tree design ("1. 2025 to 2026"). To be read and corrected by Antigravity (it owns the builders) before it is used.

## 1. What it is for
One read, at the end, by a design that is already frozen and hashed. Until that read, no outcome of this period is opened by anyone, and nothing learnt from the period may change the design.

## 2. Window
- Decisions: 2 Dec 2025 to 25 Nov 2026 (the same end as window 2 of `PREREG_2026-12-02_reserved-year-reads_v1.md`).
- 20 Nov to 1 Dec 2025 stays a margin: no decision row, bars used as lookback only.
- Calendar 2021 is not touched by any of this.

## 3. What is on file (listed, not opened)
- One-minute bars on train2, `~/mm/in/moomoo/1m/<SYM>/`, monthly files to `2026-11` for all 14 symbols: SPY, QQQ, IWM, DIA, VXX, TLT, HYG, GLD, SMH, XLF, XLE, NVDA, AAPL, MSFT. To check at build time, by date only: that the November 2026 files reach 25 Nov and that the last outcome window (the runner exit) closes inside the data.
- VIX daily: `~/mm/oos/VIX_History_ext.csv` (file dated 26 Nov 2026) and the nightly `a17_fwd/VIX_History_fwd.csv`. Only the prior day's close is ever an input.

## 4. Build rules
1. **Same code.** Copies of `ag_n1_prep_symbol_train2_v1.py` and `ag_n1_build_train2_v1.py` with exactly two changes: the cutoff date, and a switch that selects the window. The diff against the originals is part of the audit; any other changed line stops the build.
2. **Two files, not one.**
   - Inputs: decision date, minute, symbol, the context / one-minute / five-minute inputs, the 42 other-market columns, the volatility unit.
   - Outcomes: the eight action results, their exit minutes, the 15-minute move. Written to a separate folder that is closed to reading (mode 000) the moment it is written, with its sha256 in the build log.
3. **The build log prints counts, dates and hashes only.** No mean, no win rate, no sign of any outcome.
4. **Lookback.** Bars from before 2 Dec 2025 are read for lookback only (daily and 4-hour context, the 10-day scales of the other markets, the 100-minute band, the 20-bar medians). The build starts its bar reading at least 14 months before the window.
5. **The guard stays.** `holdout_2021.py` is not edited. The build of this file, and later the one confirmation script, are the only two commands run with `HOLDOUT_READ=1`, and each is named in the plan before it is run.
6. **Any design-dependent treatment (bands, caps, scales) is NOT applied here.** Tercile cuts and the like come from the training rows of the frozen fit and are applied at read time, so this file holds raw inputs only.

## 5. Checks before the inputs file is accepted (none of them reads an outcome of the window)
1. **The copy changed nothing:** the modified code, run with the old cutoff, reproduces `ag_n1_dataset.npz` exactly (sha256 `c6ec53c8b21172f1`, 425,088 rows).
2. **No hindsight in the inputs:** the frozen-future test (`ag_next_design/n1_frozen_future_test_v1.py` method) on at least 200 random decision moments of the new window: every bar after the decision minute is removed, the inputs are rebuilt, and they must be identical. 0 mismatches or the file is rejected.
3. **Calendar:** 72 decisions on every full session for each symbol; sessions equal the exchange calendar for the window; early closes handled as in the development data and listed.
4. **Other markets:** no missing value; forward-filled minutes counted by symbol and reported; one symbol recomputed independently on 20 days.
5. **Continuity:** the last 20 development sessions (to 19 Nov 2025) rebuilt by the new code equal the development file.
6. **Shift report, inputs only:** quantiles of each input in the window against development. Reported, decides nothing, and may not be used to change the design.

## 6. Open points for the full plan (need a decision before the build)
- **The entry bar at the start of the window.** The 2% bar needs the scores of the previous 60 sessions. Scores on the last development sessions are in-sample for the final models, so they would set the bar too high. My recommendation: as in the gate, the first 20 sessions of the window are scored but not traded, and the bar uses window sessions only. Cost: about a month of the 12 is not traded.
- **Five-minute or one-minute grid.** The plan decides; the one-minute copy of the builder (`ag_n1m_*`) follows the same rules.
- **Who builds.** Antigravity builds, Claude audits, or the reverse. Not the same agent for both.
- **Option quotes.** If the final read is also to be scored on real option bid and ask (as the sealed read of the old trees was), the quote files for the window must be listed now and their coverage checked by date only.

## 7. What is already known about this period (so that nobody calls it untouched)
- The S3 scorecard votes were read on it once (2 Dec 2026): FAIL, -8.6 cents.
- May to Oct 2026 was the sealed read of the old trees (frozen tree +2.6 cents before cost; the others lost).
- No model of the N-family has ever been scored on it, and its builder has never read a bar after 19 Nov 2025.
- Everyone knows roughly what the market did in 2026. The protection is not ignorance of the year; it is that the design is fixed, hashed and audited before the outcomes file is opened, and that it is opened once.

## 8. The read itself (to be written into the plan, not here)
One script, one run: hash of the frozen models and of the plan first; pass rule already written; results appended to the plan and the log whatever they are; the outcomes folder stays closed afterwards except by the owner's word.
