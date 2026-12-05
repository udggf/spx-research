# PREREG: the owner's full read as one rule set, arms A (his weights) and B (learned weights) (final v1, 5 Dec 2026 23:40 AEST; written before any code or result)

Supersedes `PREREG_2026-12-05_owner-full-read_v1_DRAFT.md` (kept for the record). Source of the read: `research/OWNER_READ_2026-12-05_trend-levels-candle-story_v2.md` (his words, drawings of cases 3-7, his answers). The draft was reviewed by Qwen (`qwen_out/fr_design_qwen.md`) and Kimi (`qwen_out/fr_design_kimi.md`); their points adopted below are marked (R). Owner approvals of 5 Dec: soft scores, no AND gate, his weights (level 1.5, others 1), arm B "model learn weight", the failure analysis, Fable for the final audit. Owner went to sleep at 23:30 AEST and asked work to continue; any change from the draft that he has not seen is listed in section 11 for his morning review, and the real run is only made if every check in section 9 passes.

## 1. Data and conventions
- SPY 1-minute bars END-labelled (`lw_common`, bar m covers clock m-1..m), with volume. Allowed dates: training 2 Jan 2019 - 31 Dec 2020; judged 10 Jan 2022 - 19 Nov 2025. Calendar 2021 and 20 Nov 2025 onward untouched.
- 5m candles end at multiples of 5 (bars e-4..e), 15m at multiples of 15; only complete candles are used. At a decision at the close of 1m bar t, only candles ending at or before t exist (R: no partial candles).
- Indicators run causally over the continuous series of regular-hours bars (prior sessions seed the opening, so there is no warm-up gap) (R): EMA 9 and 20 on 1m; EMA 9, 20, 50 on 5m; Bollinger 20 / 2 on 1m and 5m; session VWAP from 09:30 with typical price (h + l + c) / 3 and 1m volume.
- Volatility unit U = the running mean high-low range of the day's complete 5m candles so far (at least 3 candles; before that, the previous session's mean).

## 2. Swings and trend type (timeframes 1m, 5m, 15m; background 1h, 4h, daily)
- Zigzag with a minimum reversal of 1 x U for every intraday timeframe (R: one unit, as agreed on case 4: "yep perfect"). A swing is usable only from the minute it is confirmed (price came back by U from the running extreme) (R).
- Trend type from the last two confirmed swing lows and highs, compared with a tolerance of 0.5 x U (R; case 5's 449.2 -> 448.9 counts as level, not lower): up = the last swing low is not more than 0.5 U below the previous low AND the last swing high is above the previous high by more than 0.5 U, or the last swing low is above the previous low by more than 0.5 U; down = mirror; sideways otherwise.
- Background (1h, 4h, daily) from completed bars up to the previous close, threshold = 1 x the mean bar range of that timeframe over its last 20 bars: context and splits only, not used in decisions.

## 3. Levels
- **Floor zone (5m):** tests as in `PREREG_2026-12-05_third-test-floor-ceiling_v1.md` with its Amendments (a candle whose low comes within tol = 0.5 U of a previous test low, does not close below it by more than tol, and is followed within 2 candles by a higher close; usable only after that rebound is confirmed) (R); 2 or more tests at least 3 candles apart make a floor; the zone runs from the lowest to the highest test low (R: the whole zone); every further test adds to the test count; the tolerance is frozen when the floor forms. Ceiling mirrored. Only the level detection is imported from that plan: no "first third visit only", no "one trade per floor", no entry window (R).
- **1m floor / ceiling:** the same rules on 1m candles over the last 120 minutes, tol = 0.5 x the mean 1m range of the last 60 minutes.
- **Swing levels:** the last confirmed 5m swing low and high (case 5's "previous low").
- **The day's high and low so far** (running, complete bars only).
- **Level score** for a side at time t: 1 if the last close is inside a supporting zone (floor-type for a call: floor zone, last swing low, day low; ceiling-type for a put), falling linearly to 0 at 1 x tol beyond the zone edge; multiplied by min(1, 0.5 + 0.25 x (tests - 1)) for floor / ceiling zones (R: "the more the test, the better"; 2 tests 0.75, 3 tests 1.0).

## 4. Candidates and the candle verdict (checked on 1m first, then 5m)
At each decision minute t (09:35 - 15:44), for each of 1m and 5m, the pattern candle is the last complete candle and the confirmation candle is the one completed after it, if any (R: explicit, no look-ahead). A **candidate** exists for a side when its verdict is not undetermined (R: candidates come from the candle story alone; location is only a score, no AND gate):
- **Recovery (call):** the pattern candle's low is the lowest of the last 3 candles of that timeframe, it closes in its upper half, and (the next completed candle closes higher, or the lower wick >= 1 x the body, or it is a bullish engulfing). Undercut-and-reclaim counts (low below the zone, close back inside or above) (R).
- **Rejection (put):** the mirror.
- **Continuation-up (call) / continuation-down (put)** (R: symmetric): a candle closing beyond the last confirmed swing high (low) or beyond a ceiling (floor) zone edge by more than tol, in the direction of the 5m trend or with the 5m trend sideways.
- Undetermined otherwise.

## 5. The seven sign scores (each 0 to 1, computed on the deciding timeframe's own bars, all relative; R: all seven on both 1m and 5m)
1. Level (weight 1.5 in arm A): section 3.
2. Wick: rejection wick against the move (lower wick for a call) relative to the body: 0 at <= 1 x body, 1 at >= 2 x body; with a body under 0.1 x U the wick is scored against 0.1 x U (R: stable ratio).
3. Follow-through: the confirmation candle's close beyond the pattern candle's close in the trade's direction, 0 at none, 1 at >= 1 x the mean candle range of that timeframe (last 20 candles).
4. Engulfing: 0 if the pattern body covers less than the previous body, 0.5 if it covers it, 1 if it covers the previous two bodies.
5. Bollinger: 0 / 0.5 / 1 for 0 / 1 / 2+ consecutive closes back across the middle band in the trade's direction, ending at the pattern candle.
6. Key line: 1 if the pattern candle closes back across the 9 EMA, the 20 EMA (or on 5m the 50 EMA) or VWAP after the previous candle closed on the other side; else 0.
7. Big candle on volume: (body vs the mean body of the previous 20 complete candles, 0 at 1 x, 1 at 2 x) times (volume vs the same-minute-of-day median volume of the previous 20 sessions, 0 at 1.5 x, 1 at 2 x) (R: time-of-day volume baseline).
**Clarity** (arm A) = (1.5 x level + the other six) / 7.5, per timeframe and side.

## 6. Decision and management (same for both arms; only the score differs)
- At t, among candidates take the side and timeframe with the highest score; if a call and a put both exist on different timeframes with scores within 0.05 of each other: wait (his "contradict, wait") (R: tie rule). One position at a time.
- **Arm A** enters when clarity >= c_A. **c_A is fixed on the training period only** (R: his seven cases are inside the judged years and contain no "wait" examples, so they cannot set it): the cut-off at which arm A averages 3 trades a day over 2019-2020 (his good months averaged about 3 SPX / SPY positions a day). Results at 0.3 - 0.7 are shown.
- **Entry:** at the open of the next 1m bar (R: executable, not the signal bar's close).
- **Stop:** a 5m close beyond the level the trade leaned on (zone edge minus tol for a call; for a candidate with level score 0, the pattern candle's low minus tol); out at the next 1m open (R).
- **Exit:** 15 minutes after entry (primary; 10 / 20 shown); earlier at the next 1m open when the opposite side gets a candidate scoring >= the entry cut-off; for a call, when the price reaches a ceiling zone and a 5m candle closes back below it (put mirrored).
- **Re-entry:** allowed after any exit when a new candidate passes. The "no third call after two losers" rule is NOT enforced; the attempt number is logged and analysed (R).
- Last entry 15:44, all positions out by 16:00 (13:00 on half days).

## 7. Arm B: learned weights (approved by the owner: "model learn weight")
- **Rows:** every candidate (side x timeframe x minute) in 2019-2020, before any cut-off (R: common candidate stream).
- **Label:** the realised SPY move in bp for that candidate under the section 6 management (entry next open, stop, 15-minute exit; ignoring the one-position rule), minus 0 cost at the SPY stage (R: continuous, model-free label).
- **Model:** ridge regression; inputs: the seven scores, trend alignment of 1m / 5m / 15m with the side (aligned / sideways / opposed, as two numbers each), deciding timeframe, hour bucket (09:35-10:30, 10:30-11:30, 11:30-14:00, after 14:00), test count, U relative to its 20-day mean. The seven score coefficients are constrained to be non-negative (R). Penalty chosen by forward-chaining, whole-day folds inside 2019-2020 with a 1-day embargo; days weighted equally (R).
- **Trade rule:** enter the candidate with the highest prediction when the prediction is >= 4 bp (the SPY-stage bar), same management as arm A. Fit once on all of 2019-2020, freeze, apply once to 2022 - Nov 2025 (R).

## 8. Judged measures
- Primary for each arm (two primary tests, each at a one-sided 2.5% day-clustered bootstrap bound; R: multiplicity): mean SPY move per trade in bp on 2022 - Nov 2025 under section 6. **Pass** (each arm separately): >= +4 bp a trade, 2.5% bound > 0, >= 100 trading days with trades, positive in at least 3 of 2022, 2023, 2024, 2025, and >= 3 bp better than both controls.
- Controls (R): (a) **side-shuffled**: the same entries and exits with the side drawn at random (50/50, fixed seed, 200 draws, mean); (b) **random minute**: the same number of trades per day at random minutes in the same hour bucket, same management with the pattern-candle fallback stop.
- Shown: calls and puts apart; per-day demeaned results; by year, hour bucket, deciding timeframe, verdict type, attempt number, 5m trend, background trend; trades per day; the cut-off grid; arm A vs arm B paired by day; "just the level" baseline (the third-test result, +0.05 bp).
- After a pass only (amendment written before it runs): the option stage on same-day ATM options with real quotes where held.
- Kept unviewed until after the judged run (R): the comparison with his moomoo entries of 23 Jun - 12 Oct 2025 (inside the judged years).

## 9. Checks before the real run (all must pass; otherwise stop and report)
1. Look-ahead (R: strengthened): for 300 random decision minutes (not only signals), recompute everything with all later OHLCV spoiled; swings, levels, scores, candidates and actions up to that minute must be identical.
2. Mirror test (R): the day reflected in price (p -> 2 x first price - p) must turn every call into a put with the same score.
3. Plant: one planted trade a day (arm A's first entry, +0.3 sd over 15 minutes on o, h, l, c, rerun of the whole chain) must be recovered at >= half its size; a negative plant must come back negative (R).
4. Fidelity print: trend types, levels, verdicts and scores the code gives at the decision minutes of his seven drawn cases, beside his reads (a description for him; not used to set anything).
5. Code audits: Qwen and Kimi (two rounds as needed); Fable for the final audit. No frozen-tree code is sent to Qwen or Kimi (owner, 5 Dec).

## 10. If it fails (written before any result; owner's request)
As in the draft: fidelity to his seven cases; agreement with his real entries (read only after the judged run); the cut-off and number grids shown only; which step loses (entries vs random at the same levels; exits vs fixed 15 minutes; verdict type, timeframe, hour, calm vs volatile). Any change after the result is a new numbered version judged only on untouched data (calendar 2021, or new days from 3 Dec 2026) (R).

## 11. Changes from the draft the owner has not yet seen (for his morning review)
1. The cut-off for arm A is set on 2019-2020 by trade rate (about 3 a day), not from his seven cases (his cases are inside the judged years and have no "wait" examples).
2. Ceiling-break and continuation-up calls added (mirror of his floor-break put).
3. Entry at the next minute's open instead of the signal close.
4. The "no third call after two losers" rule is logged, not enforced.
5. Prior knowledge declared (R): the 3 Dec middle-band statistic (58-73% vs 24-31%), his record's "under 15 minutes made money", and the third-test hint (its real mean likely under 4 bp) were seen before this plan; they are owner priors, not untouched hypotheses.

## Amendment 1 (6 Dec 2026 ~00:30 AEST; from the fidelity print of check 4, before any outcome was computed)
The first fidelity print showed the code missed two stories that are written in his read, and that zones could creep. Fixed to match the written read (not to any result):
1. "A test holds and rebounds on the next candle": a recovery (rejection) also exists when the pattern candle's low (high) sits on a supporting zone (level score >= 0.5) or is the lowest (highest) of the last 3 candles, and the next completed candle closes beyond its close; the close-in-upper-half condition applies only to the single-candle path (wick >= body or engulfing).
2. "Pullback in an uptrend that holds above the previous low" (case 5): with the 5m trend up, a pullback (a red candle among the last 3), the last candle's low at or above the previous candle's low, and all of the last 3 lows above the last confirmed 5m swing low: a call candidate ("pullback-hold"); mirror for puts.
3. A test joins an existing floor only within tol of the floor's anchor (its lowest low at formation), so zones cannot creep (width at most 2 x tol).
4. The level score is measured at the pattern candle's low for a call (high for a put), where the story happened, not at the last close; the stop is then that zone's edge minus tol.
Fidelity after the fixes (at each case's decision minute, the code's highest-scoring candidate): cases 1, 2, 3, 5, 6, 7 agree with his pick (6 of 7); case 4 differs (code: put 0.47 on 5m; his call). No further change is made to fit his cases.

## Amendment 2 (6 Dec 2026 ~00:15 AEST; owner, before any 2022-2025 result: the 4 bp trade cut-off is hard-coded, "I would be judging by move, option selecting unknown, let alone making money")
Training-period facts seen before this amendment (2019-2020 only): c_A = 0.67 gives 2.62 trades a day; arm B's ridge gave all seven sign weights about 0 (largest 0.01 bp per unit), cross-validated error flat across penalties, and no training prediction reached 4 bp.
1. **This test judges the SPY move only (direction skill), not option money.** Pass, for each arm: mean SPY move per trade > 0 with a day-clustered 2.5% bound > 0; at least 100 trading days with trades; positive in at least 3 of 2022, 2023, 2024, 2025; and better than each control with the day-clustered 2.5% bound of the paired per-day difference above 0 (side-shuffled control: its per-trade expectation is computed exactly as the mean over 200 random side draws; random-minute control: per-day means). No fixed bp level. The 4 bp line (what a same-day ATM option roughly needs) is reported for information only.
2. **Arm B's trade rule:** no 4 bp cut-off. Its cut-off is set on 2019-2020 like arm A's: the prediction level at which arm B averages the same number of trades a day as arm A on the training years (2.62), so the two arms trade equally often and differ only in how candidates are ranked.

## Amendment 3 (6 Dec 2026 ~01:30 AEST; after the Qwen and Kimi code audits `qwen_out/fr_audit_qwen.md`, `qwen_out/fr_audit_kimi.md`; before any 2022-2025 result)
The engine was rewritten; every result file of the first version (calibration, arm B fit, checks, plants) was moved to `fr_out/old/` and is regenerated. First-version facts seen (training years and checks only): c_A 0.67 at 2.62 trades a day; arm B weights about 0; look-ahead 0 of 300 (on the narrower comparison); mirror 30 of 1,060 mismatches; positive plant recovered 1.6 of 4.1 bp (fail). Fixes:
1. U before the third complete 5m candle = the previous session's U (same era), never a later candle of the day.
2. Arm B's volatility input: the candidate's own U divided by the mean full-day U of the previous 20 sessions (same era); no same-day average.
3. Level score and stop are both taken at the pattern candle's end (where the story happened), with the zones known then.
4. Bollinger sign = consecutive closes back across the middle band after the last close on the other side.
5. Arm B gets the zone test count as an input; its validation folds skip the first trading day after training (one-day embargo).
6. Trade rate per session uses every eligible session in the denominator.
7. The wait rule ("opposite side on a different timeframe within 0.05 of the best") is applied to the candidate stream before the entry cut-off; for arm B the window is 0.05 x the training prediction sd.
8. Exits on a ceiling (floor) use only real opposing zones, recomputed as they form; continuation references use each zone's own frozen tolerance and no "first close beyond" condition.
9. Random-minute control: same management as the trades (opposite-candidate exits included), invalid minutes redrawn.
10. Look-ahead check: swings, zones, trend types, candidates (all fields) and completed trades up to the minute, on a truncated panel, volume medians not restored. Mirror: symmetric zigzag tie-break.
11. Plant: alternate judged sessions (no planted day seeds another), ramp over 3 minutes then carried, planted trade must be found on >= 80% of sessions and move by >= half the plant (both signs).
12. The real run refuses to start unless the look-ahead and mirror checks show 0 mismatches, both plants pass, and the final audit flag file exists.
13. Background (daily, 4h, 1h) trend per session computed for the splits; 10 / 20-minute holds via FR_HOLD; per-session rates over all judged sessions; per-day demeaned result; arm A vs B paired by day.
Fidelity after the rewrite: 6 of 7 (unchanged; case 4 differs).

## Amendment 4 (6 Dec 2026 ~02:30 AEST; after the second audit round: Fable `fable_out/FABLE_2026-12-06_fr-final-audit.md` "FIX FIRST", Qwen `qwen_out/fr_audit2_qwen.md`, Kimi `qwen_out/fr_audit2_kimi.md`; before any 2022-2025 result)
A run of the Amendment 3 engine finished before these fixes; its training and check outputs (seen: c_A 0.67 at 2.51 a session; arm B sign weights 0-0.06; look-ahead 4 of 300 (false alarms predicted by Fable: trades closed at the truncation minute); mirror 31 of 1,325; plants passed, found 100%, recovered 62-66%) are superseded and regenerated. Fixes:
1. Look-ahead check compares entries before the minute and exits only when they happened before the minute (no false alarms from trades cut at the truncation).
2. Floor / ceiling breaks as continuation use the zones known just before the breaking candle closed (the break used to remove its own zone).
3. The day's high / low as a level excludes the pattern candle itself (bars before its first bar).
4. Zigzag: a doji with both reversals books no swing (exactly mirror-symmetric).
5. Zones: tests counted only when spaced at least 3 candles from each other; every formation and join keeps the zone at most 2 x tol wide.
6. Indicators (EMA, Bollinger) computed over observed bars only (no flat phantom bars after early closes).
7. Fallback stop uses U known at the pattern candle's end.
8. Plant: the entry bar is untouched (ramp on the next 3 bars); the planted first trade must be found on at least 98% of planted sessions.
9. Random-minute control: up to 50 valid minutes per trade (inside the session's decision window), same side and management, averaged per trade; the side-shuffled control is shown only (its expectation is exactly 0, so "bound above 0" already is that test).
10. Arm B's trade-rate cut must land within 10% of arm A's rate or the run stops; arm B is labelled an hour / trend context model if its sign weights stay near 0.
11. The engine's hash is stored in the check and plant files and in the final-audit flag; the real run refuses on any mismatch.
12. Reported beside the primary: the result without the seven case days; background 4h split.
Not adopted, with reasons: Qwen B1 (each cut's own book IS the judged rule at that cut); Qwen B2 (the plan's wait rule is for different timeframes); Qwen B4 (no cross back across the band today = 0 by the plan's wording); Qwen B6 (2021 is not in the data loader; the first sessions of each era start without a seed, stated here).

## Amendment 5 (6 Dec 2026 ~03:15 AEST; after the third audit round: Kimi "RUN"; Fable "RUN if the mirror shows 0 mismatches, else fix ties"; Qwen one blocking claim; before any 2022-2025 result)
Round-3 chain (superseded): look-ahead 0 of 300; mirror 29 of 1,325 (fails the gate); plants pass (found 100%, 3.5 / -3.7 of 4.2 bp); c_A 0.67 at 2.41 a session; cut_B within 6% of the rate.
1. Prices are converted to integer ticks (1/10,000 $) at load, so equal wick and body, mid-range closes and band touches are exact ties in both the real and the mirrored day (Fable: the 2-3% mirror mismatches are float ties); every threshold is relative, so nothing else changes. Reflection uses P0 = 10,000,000 ticks.
2. Qwen's blocking claim (arm B predictions built without `u_rel` in the book path) was checked and is not the case: every book, calibration and judged path takes its rows from `load_cands()`, which adds `u_rel`; a defensive `add_urel` is added in `book_job` anyway.
3. The superseded first `m_real` is renamed; the plant docstring now says 98%.
4. The whole chain is rerun in order from an empty `fr_out/` after this edit (Fable: stale-file risk); if the mirror still shows mismatches, the run stops and they are reported.
Amendment 5 result of the gates (before the judged run): engine 059c7ca342e2c470; look-ahead 0 of 300; mirror 0 of 1,325; plants +3.54 / -3.73 of 4.23 bp, found 100% (379 sessions each); c_A 0.67 at 2.4 a session; cut_B 0.089 at 2.57 (target 2.40). Round-4 audits: Qwen RUN (withdrew its round-3 claim), Kimi RUN, Fable's round-3 condition (mirror 0) met. AUDIT_OK written with that hash; one judged run, hold 15.

## Result of the one judged run (6 Dec 2026 ~04:40 AEST; engine 059c7ca342e2c470, hold 15, 2022-01-10 to 2025-11-19, 970 sessions): FAIL, both arms
- Arm A (his weights, clarity >= 0.67): 1,722 trades on 773 days (1.8 a session); mean SPY move -0.05 bp a trade, day-clustered 2.5% bound -0.78; win 42%; by year 2022 -0.93, 2023 -0.35, 2024 -0.43, 2025 +1.66 (1 of 4 positive). Random minutes on the same days and sides: +0.69 bp; paired bound vs random -1.30. Fails mean, bound, years and random control.
- Arm B (learned weights, cut set by rate): 1,501 trades on only 223 days (clusters of up to 27 a day); mean +0.11 bp, bound -0.18; 3 of 4 years positive; vs random paired bound -0.32. Fails the bound and the random control.
- Arm A cut-off grid (shown only): 0.3 -0.02 bp (96k trades), 0.4 -0.04, 0.5 -0.10, 0.6 -0.16, 0.7 -0.63: the clearer the read, the worse the move.
Failure analysis (section 10; `fr_report_data_v1.py`, outputs only): entries carry no direction (arm A fixed 5 / 15 / 30-minute holds +0.22 / +0.13 / -0.08 bp); arm A enters after a 5-minute move of +10 bp (median +7) already in its direction, and nothing follows; 86% of arm A exits are the opposing-zone exit after a median 5 minutes (-1.8 bp); exits cost about 0.2 bp against a fixed 15-minute hold, so the loss is the entry, not the exit. Any fix is a new numbered version, never judged on 2022-2025.
