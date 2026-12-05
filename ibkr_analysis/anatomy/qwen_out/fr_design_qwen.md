# Review of the DRAFT pre-reg (before code)

## 1. Where the plan does not match his read

1. **Calls have no continuation path.** Step 6 allows a put on "rejection **or continuation-down**", but a call only on "recovery". §6 of the read says *"Ceiling broken: call"* and continuation-up is one of his four verdicts. Add continuation-up / ceiling-break to the call branch, symmetrically.
2. **The AND gate is still there.** Owner's change #1 says the level is *one sign among seven*. But Step 4 defines recovery as "…at a floor zone", rejection as "…at a ceiling zone", and Step 6 requires "at a floor zone / previous swing low, or … after a pullback". Location is still a hard gate in two places. Split cleanly: **verdict = candle pattern only**; **location = the level score**; no location requirement anywhere.
3. **0.6 is still hard-coded in Steps 6 and 7** while Owner's changes say the cut-off is not fixed and is chosen from his seven cases. Also Step 7's early-exit uses 0.6. Pick one place for the threshold and reference it everywhere.
4. **0.6 is arithmetically almost unreachable on 5m.** If Bollinger / key-line / big-candle are 1m-only (Step 5 is titled "a clear 1m sign"), the 5m maximum is (1.5+1+1+1)/7.5 = **exactly 0.60**, requiring level + wick + follow-through + engulfing all at 1. His case 6 (big engulfing, near the day high, 1m rolling) scores ≈0.45–0.50. Either compute all seven signs on every timeframe (BB 20/2, EMA 9/20/**50**, body/volume vs 20 bars of *that* timeframe) or normalise by applicable signs.
5. **Mean-of-seven punishes his "one clear sign is enough".** Wick and engulfing are near mutually exclusive; averaging dilutes a single decisive cue. Report a noisy-OR / max-blended alternative as a pre-registered variant, or let arm B settle it. Do not silently keep the mean.
6. **Two different clarity definitions coexist**: Step 4 (five cues, equal weights) vs Owner's changes (seven signs, level 1.5). Delete Step 4's list; keep one definition.
7. **Swing threshold unit is wrong.** Agreed rule (settled #1, "yep perfect" on case 4) = 1× the **day's running mean 5m range**, i.e. twice the floor tolerance. Step 2 applies "mean range of *that* timeframe", so 1m swings get a ~2–3× smaller threshold → many swings from the wiggles he explicitly said are not swings. Use one volatility unit (day mean 5m range) for all timeframes.
8. **Case 5 fails the strict trend rule.** His 5m lows 447.3 → 449.2 → **448.9** are *not* two rising lows, yet he calls it up. "3 of last 4 comparisons" does not fix this. Compare swings **with a tolerance** (near-equal within tol = not a violation) and allow "last swing well above the day's dominant low" as the up condition. Validate against case 5 before the run.
9. **Recovery excludes the undercut-and-reclaim.** Step 4 requires "low inside or above the zone"; §4.1 says "sellers push to a floor **or below the previous low** and fail". Allow low < zone with close back inside/above.
10. **1m tolerance will not reproduce case 7.** Half the mean **1m** range (~3–4c at SPY 582) cannot cluster lows spanning 582.85–582.96 (11c). Either cluster on the 5m-based tolerance and use 1m only for timing, or state the scaling and check it reproduces both case 4 (16c zone) and case 7 (11c zone).
11. **"Exactly the third-test rules" imports rules that contradict the full read**: one trade per floor, first third-visit only, 30-min exit, entries by 15:00. The full read wants re-entry, "the more tests the better", 15-min exit, 09:35–15:30. Import the *level-detection* logic only; list explicitly what is not imported.
12. **Test count is not scored.** "The more the test, the better" appears nowhere; level score is distance-only. Add a saturating term (e.g. min(1, (n_tests−1)/2)) or make it a separate feature for arm B.
13. **Unused pieces of his read**: 15m verdict computed but never used in Step 6; prior-day H/L/C and recent swings (Step 1) recorded but never used as levels; 5m 50-EMA missing. Either use them (as scores/features, not gates) or state the omission.
14. **Unquantified "near miss"**: dark-cloud "lower part", "one candle slightly off", "one swing slightly out of line". Case 3 missed the body midpoint by 5c. Express all of these in fractions of the day's mean range, not adjectives.
15. **Entry timing deviates**: he enters "while the 1m is still moving into the level"; the plan decides only at 1m closes. Fine as a conservative choice, but label it a deviation, not fidelity.

## 2. Look-ahead risk

1. **Follow-through / "next 1 or 2 candles rise"** is the biggest one. At a 1m decision minute the "next 5m candle" is unfinished. Rule: a feature may use only bars with `end ≤ t`; any partial-bar feature must be built from 1m bars up to `t` and named as such. Never let a 5m verdict at 11:17 use the 11:20 close.
2. **Zigzag confirmation time ≠ swing time.** A swing is only known after the retracement exceeds the threshold. Trend type and "previous swing low" must be stamped at **confirmation**, not at the extreme. Write it as a causal state machine.
3. **Test confirmation lag.** A test needs a rebound within 2 candles → the second test (and therefore the floor) exists at `e+2`, not at the touch. Third-visit search must start after the floor's confirmation timestamp.
4. **Repainting levels.** "Half the day's mean range so far" changes every minute; if tolerance is live, past tests reclassify retroactively. Freeze tolerance at formation (as Amendment 2 does) and say so in this file too.
5. **Running vs full-day extremes.** "Day's high", "day's mean range", "lowest low so far" must all be running and exclude the incomplete candle.
6. **Warm-up at 09:35.** BB20, EMA20/50, 20-bar body/volume means have <20 bars. Specify prior-session seeding (causal) vs warm-up delay; the choice changes the open, which is his best hour.
7. **VWAP** anchor (09:30, auction in or out) and price definition (typical vs close) unspecified; must be session-anchored, never full-day.
8. **4h bars from RTH-only 1m data** straddle days (6.5h sessions). Define the anchoring and the stub bar; his 4h chart is not this object. Also state whether background daily bars include overnight.
9. **Execution at the close you just used.** Entry "at the close of the 1m bar" whose close generated the signal is optimistic. Use next-bar open, or add explicit slippage.
10. **Stop uses the containing 5m candle's close** — that close is future at entry. Keep the related plan's convention (immediate stop = 0) and state it.
11. **"Ideal exit inside the hold"** is look-ahead by construction; mark it diagnostic-only, never judged, never used to choose an exit.
12. **Holdout contamination.** His seven drawn cases (2022/2024/2025) and his 23 Jun–12 Oct 2025 record sit **inside** the judged 2022–Nov 2025 window; the plan even calls that window "before the reserved year", which it is not. Choosing the clarity cut-off from those cases is test-period design peeking. Also, the related file already records that a 4bp plant "hints the real primary mean is under about 4bp" — that is partial unblinding. Declare both, and fix the cut-off on training-period analogues or a single pre-registered value with a sensitivity table.
13. **Adjusted vs raw prices**: levels/zones and option strikes need raw; returns need dividend/split consistency. State one convention.

## 3. Still hard-coded, and how to make it relative or learned

| Fixed | Make it |
|---|---|
| clarity 0.6 / grid 0.3–0.7 | learned intercept (arm B); or a **quantile of the training clarity distribution** giving a target trade rate |
| wick 1.5× / 2× body | continuous ratio mapped through the **day's (or trailing 20-day same-time-of-day) wick/body percentile** |
| body 2× 20-bar mean; volume 1.5×/2× 20-bar mean | **time-of-day seasonal baselines** (median body/volume for that minute-of-day over trailing N days). A flat 20-bar mean makes 09:35 and 12:30 incomparable — this is the most consequential hard-code after the cut-off |
| tolerance 0.5× mean range; swing 1× | keep as the volatility unit, but sweep and let arm B learn the *shape* of the distance-decay, not the constant |
| ≥2 tests, "third visit", ≥3 candles apart | test count → saturating score; separation → in mean-range units or in units of typical revisit time |
| rebound within 2 candles; 1m lookback 60–120 min | express as elapsed time / volatility excursion, not bar counts |
| exit 15 min; ceiling grace 1 candle | pre-register 15 as primary (his rule), show vol-scaled and model-flip exits as **shown-only** |
| BB 20/2, EMA 9/20/50, 20-bar windows | keep (his chart settings) — these are fidelity, not tuning; do not learn them |
| +4bp / +3bp / ≥100 trades | derive the bp bar from measured 0DTE spread+theta, not a guess; require ≥100 **days** as well as trades |

Principle: keep his *structure* fixed (2 tests, third visit, mirrored rules, his indicators); make every **magnitude** relative to contemporaneous volatility and time-of-day; learn only weights and the threshold.

## 4. Arm B — recommended design

1. **Event universe (identical for train, test and arm A).** Not every minute. Candidate = any decision minute with a structural trigger (level touch/third visit, level break, pullback to a prior swing, or any non-zero sign score). Defined without labels. Log the generator version.
2. **Mirror symmetry.** Build all features **signed in the candidate trade's direction** and fit **one** model for calls and puts. Halves the parameters and enforces his mirrored read. Include the opposite-direction score as a feature so conflict is learnable.
3. **Features (~15–20).** The seven sign scores (per deciding timeframe, plus 1m/5m agreement and max), trend type dummies for 1m/5m/15m, background trend (1h/4h/daily) as dummies, hour in the four pre-registered buckets, test count, and volatility regime (day mean range / trailing 20-day). Nothing else. No price level, no date.
4. **Label (model-free).** Primary: **volatility-scaled triple barrier** over 15 minutes — y=1 if +0.75×(day running mean 5m range) is touched before −0.75×, else 0 (timeout → sign of the move, or drop and report the count). It is exit-agnostic and avoids the circularity of labelling with a model-dependent exit. Secondary (shown): signed net bp under the **model-free** owner exit (15-min cap + 5m-close level stop). Fix one as primary now.
5. **Model.** **L2-regularised logistic regression on the seven signed scores + dummies.** This *is* "learn the weights": coefficients are the weights, the intercept is the cut-off. Optional monotonicity (non-negative coefficients on the seven scores) to keep it faithful. A depth-≤3 monotone GBM is a **shown-only** challenger, never the judged arm. With ~500 training days, effective N is days, not events — keep parameters ≤ ~20.
6. **Trade rule.** At each decision minute compute p_call, p_put; take the higher if it exceeds τ, where τ is set **on training only** to the smallest threshold whose day-clustered 5% lower bound on training net bp is >0 with ≥100 trades/year. Keep his structural wait rule (contradiction in a sideways market) as a mask so arm B differs from arm A **only in weights** — otherwise you cannot attribute the difference. Same one-position, same exits (early exit when the model flips side above τ), same re-entry rule, same minutes.
7. **Overfitting controls.** Day-blocked, **purged and embargoed** CV inside 2019–2020 only (embargo ≥1 day); sample weight 1/(events that day); regularisation chosen by inner CV only; day-clustered SEs; no test-period data, cases, or P&L used for anything. Freeze feature list, hyperparameters, τ, exits and code hash before opening 2022+. **One** holdout run; no refit afterwards.
8. **Regime transfer.** Vol-normalise features and labels (2019–2020 vs 2022+ differ hugely). Pre-register the frozen fit as judged; an expanding-window annual refit using only past data may be **shown**, not judged. Hour effects are the least likely to transfer — report their coefficient stability across training folds.

## 5. Missing for a fair test

1. **The decisive control is missing**: same events, same minutes, same exits, **sign scores permuted / side randomised**. Random-minute controls only show that levels/timing matter; sign-shuffling shows whether the *read* adds anything. Add it as a primary control alongside random-minute.
2. **Drift/side imbalance.** 2019–2020 and 2023–2025 drift up; a call-heavy rule looks skilled. Report calls and puts separately, per-day demeaned returns, and a side-balanced subsample.
3. **Costs at the SPY stage.** Report gross and net (spread + slippage + next-bar-open execution). And note: **SPY had no daily 0DTE in 2019–2020** — the +4bp "option break-even" bar cannot be validated on the training period at all. Pre-register the option stage now (strike, IV source, fill model, theta over the hold), not as a vague later amendment.
4. **One primary metric, one primary arm.** Two arms × five cut-offs × a five-parameter sensitivity grid is a large search. Declare arm A (his weights) primary and arm B secondary, or vice versa, with a stated multiplicity adjustment; everything else is shown-only.
5. **Matched exposure comparison.** Arms must be compared at equal trade count or equal minutes-in-market, plus per-day bp; otherwise arm B wins by trading less.
6. **Inference.** Day-block bootstrap, report N days and N trades per period, per-day mean distribution, worst day, stop frequency, MAE/MFE. ≥100 trades over 6 years is far too weak — require ≥100 days and a minimum per sub-period.
7. **The wait verdict is untested.** Half his read is "undetermined → wait". Add drawn cases where he said wait, and score false-positive fires on those minutes. Seven cases, all from his winners plus one loss, is not a fidelity set.
8. **Agreement measure needs precision, not just recall.** Report coded signals with no matching entry, the base rate, and SPX-vs-SPY basis/timing handling; his non-entries are constrained by capital and attention.
9. **Null calibration of the pipeline.** Add a **negative plant** (−0.3 sd) and a day-permutation null to check the reported bound has correct coverage, plus a mirrored-path unit test (reflect prices → signals must mirror) and a put-sign unit test (the earlier audit found exactly that bug).
10. **Data QA**: half days (13:00 close breaks the 15:30 window and the 16:00 cap), halts/LULD, missing bars, opening auction volume, DST, END-label verification, consolidated vs exchange volume, and a stated reason for the 2021 gap.
11. **Conflict/cooldown rules unspecified**: both sides fire simultaneously, max trades/day, cooldown after a stop, whether a re-entry needs a fresh level, and whether the "no third call" rule mirrors to puts (he only said calls).
12. **Post-hoc changes burn the holdout.** Item 5 of "if it fails" (replace cut-offs with a learned scorer) is a design change informed by holdout results. State now that any such change is a new numbered version judged on **untouched** data (the 2021 gap and Dec 2025 onward), not re-judged on 2022–Nov 2025.
13. **Prior snooping to declare**: the "58–73% vs 24–31%" 1m-marker statistic and the "under 15 min = +$34.6k" / "third call loses" rules were derived from data already seen. Legitimate as owner priors, but they must be listed as such in the pre-reg, not presented as untouched hypotheses.