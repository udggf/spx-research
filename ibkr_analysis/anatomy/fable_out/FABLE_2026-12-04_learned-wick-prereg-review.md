[fable] thread learnwick | input 78096 tokens | this call up to about $3.18 | spent $16.93 of $199.00 cap
EDIT FIRST: planted effect; C-net baseline sign; mirror score; Gate 1 cut; Gate 2 threshold and entry scoring; daily-EMA history; B1/B2 boundary and loose inputs; rehearsals; open model settings; network compute; forward section; PX details.

**1. §8.4 planted effect.** Three faults, the second of them mine:
- It does not say the plant goes on rehearsal outcomes; on real outcomes it would read the real result early.
- At push moments the close is far from EMA20, so the condition almost never occurs in Gate 1's population.
- G only sees effects that lower the push-direction outcome.

Replace with:
> 4. Planted-effect rehearsal, on the rehearsal outcomes only, never on real ones: y −= 0.15 where the last closed 5m bar's upper wick ≥ c × ATR5 and exceeds its lower wick; y += 0.15 on the mirror condition. c is the value in 0.20, 0.25, …, 0.60 whose against-push share on SPY's registered push moments is closest to 17% (count-only; written here first). C-tree and W-tree must meet Gate 1 conditions (1) and (2). With every B2-only column swapped for the same columns from another day of the same symbol and era (seeded, same clock times), both must fail (2). C-net likewise, 1 seed. Otherwise fix or do not run. This checks plumbing, mirror signs and power, not the ability to learn interactions.

**2. §5 C-net.** Good G is negative, so "better = larger G" picks the weaker baseline. Replace with:
> (better = the lower, more negative G on the main run; that pair is then fixed for condition 3)

**3. §1 mirror.** As drafted (and as I wrote it), the score keeps a part that is the same for a row and its mirror. That part is fitting noise and ranks up pushes against down pushes. One-sided couplings also hide the other side. Replace the bullet with:
> Features are in raw up/down orientation, and every one-sided feature is stored in both versions (upper and lower, up and down, above and below) in every row. Mirroring is a fixed column permutation plus sign changes (RSI → 100 − RSI; close location → 1 − close location; volatility, volume, clock, flags and VIX unchanged), listed per column in `lw_mirror_map.json` before any outcome. Check: mirror(mirror(x)) = x on 1,000 random rows. Each training row is added as is and mirrored with the label negated. Score f(x) = [pred(x) − pred(mirror(x))] / 2; a push or trade in direction d scores d × f(x).

**4. §5 the cut.** Fold models are on different scales. A full-sample cut lets a louder fold fill the bucket and turns between-year differences in push outcomes into G. Replace "the 15% cut is fixed on the full sample" with:
> the lowest-scoring 15% is taken within each test fold (within each scored year for the walk-forward), ties broken by a seeded random key; bucket membership is fixed in every resample and subset. The run asserts that all 27,070 registered moments have a score. In the rebuilt-highs-and-lows check the population, s and outcomes are unchanged; only features are rebuilt.

**5. §6 threshold and entries.** Scores on training-fold entries are in-sample and more extreme, so that threshold skips well under 15%, differently per fold. Off-grid entries have no defined score. Replace the skip sentence with:
> An entry's score is the model's score at the last 5m close at or before its decision minute, same session, in the trade direction. Entries with no scored row are never skipped and are counted. Skip the lowest-scoring 15% of scored entries within each test fold (ties by seeded key); 10% and 25% shown. The dry run reports the share of the 907 scored and the share exactly on the grid; under 90% scored, Gate 2 is report-only.
> N6's own threshold = the field ___ (named here before the run; if N6 has no single entry score, this comparison is dropped and that is said here). Bootstrap = the registered 5-session blocks, skipped set fixed. "Same sign" = skipped mean below kept mean in E1 entries, in E2 entries, and without the 52. "Smaller model" = the smaller model of the passed pair.

**6. §0 daily EMAs.** Three problems:
- The wick map says the opposite ("no reserved-window row enters any lookback"), so cite the standing rule or record a ruling.
- The eras sit on different split scales, and NVDA split 4:1 on 20 Jul 2021 inside the reserved year. A plain join corrupts daily EMAs for months.
- The free daily files may be dividend-adjusted.

Replace the bullet with:
> Owner ruling, 4 Dec 2026 (replaces the wick map's rule for this one use): 2021 daily closes may be used as price history for daily EMAs; nothing else from a reserved window is used. They come from a close-only file (date, close) built once; LW code never opens a reserved 1-minute bar and asserts that no moment, outcome, intraday lookback or daily ATR uses a reserved date. The daily close series is split-adjusted continuously across E1, 2021 and E2; the registered 0.65–1.5 ratio check runs on the whole series and the script stops on any failure. The free daily files (unadjusted close) are used for SPY / QQQ / DIA only if they match the 1-minute-built close within 0.2% on at least 99% of overlapping days; otherwise not at all. Every EMA on every timeframe is seeded with the mean of its first k bars and is NaN before bar k. Intraday EMAs, z, RSI and ATR are built inside the era. On 15m, 1h and daily they use closed bars only (daily: days before the moment's day); the numerator is the 5m close at m. The dry run reports NaN share by feature, fold and symbol.

Also check how LightGBM scores a NaN it never saw in training (I believe as zero) and state it; fold 1 has this for the stocks.

**7. §2 boundaries and loose inputs.** Body, the overnight part of daily bars and thrust efficiency carry no wick split. Left in B2 they can pass W-tree without wicks. Replace or add:
> B1: per closed bar: close-to-close return (a session's first bar: close − open), open-to-close body, range, volume …; thrust efficiency (sum of bodies / sum of ranges, last 3 closed 5m bars).
> B2: upper and lower wick for every bar and forming bar listed in B1.
> B0 run and distance: up-run = (close_t − min low of 5m bars t−6..t−1) / ATR5; down-run = (max high of t−6..t−1 − close_t) / ATR5; distance from the high = (max high of t−5..t − close_t) / ATR5; from the low = (close_t − min low of t−5..t) / ATR5; same-session bars, NaN with fewer than 3 before t.
> B0 levels: L_up = the lowest level above close_t and L_dn = the highest at or below it, among prior-day high, low, close, today's open, opening-range high and low. Features: (close_{t−j} − L_up) / ATR5 and (close_{t−j} − L_dn) / ATR5 for j = 0..3; NaN if none.
> Couplings: 5m bars, each in an upper and a lower version, denominators floored at 0.25 ATR5, written as formulas here before the dry run.
> Path efficiency is signed. Prior day = the previous trading day in the 1-minute data, kept or not. When m is a scheduled end the forming bar is empty (zeros). The rolling 60-minute window is same-session and shorter before 10:30. The 10:00 slot = minutes ___.

The level edit replaces "minimum distance", which hides a close through the level. The VIX file name suggests it stops before 3 Nov 2025; check, and make later rows NaN, not carried forward.

**8. §8.2 and §8.3 rehearsals.** VIX and daily EMAs join by date; an off-by-one there is look-ahead the 1-minute truncation cannot see. Seeded independent noise has no overlap, tails or cross-symbol dependence, so its null SD is too small. Replace with:
> 2. Truncation test: 500 rows (300 random over all symbols; 200 targeted: 09:50 rows, scheduled 15m / 1h ends, the first scored sessions of each era, days after a split, N6 entry rows). All features and network sequences recomputed with every 1-minute bar after m deleted and with the daily-close, VIX and FOMC inputs cut to dates before the moment's day; identical.
> 3. Noise rehearsal: each kept day's outcomes are replaced by those of another kept day of the same era (one seeded permutation of days, applied to all symbols together, same clock minutes). Whole pipeline. Null SD = the bootstrap SD of G(B2) − G(B0) in this run. If 0.05u is under 2.5 null SDs, write here before the run that the test is under-powered.

This uses real outcome values, never on their own day. If you will not allow that, keep seeded noise and call the null SD a lower bound.

**9. §3 settings left open.** Add:
> Huber alpha 2.0 (label units), trees and networks. Early stopping: patience 100 trees on the inner validation days (the last 15% of training days by date, the 20 sessions before them purged); at least 100 trees; the model fitted on the inner 85% is used, no refit. Seeds 20261204 + 0..4; LightGBM deterministic.
> N2: per timeframe three Conv1d layers (16 channels, kernel 3, same padding, ReLU); mean over time concatenated with the last step; context = B0 z-scored on the training fold, NaN → 0 plus a missing flag, one 32-unit layer; head 192 → 32 → 1; about 21k parameters. Inputs clipped at ±6. AdamW 1e-3, weight decay 1e-4, batch 4,096, at most 12 epochs, patience 2. Sequences cross sessions, with a session-start flag as a seventh channel.

**10. Compute.** These are my arithmetic, not measurements.
- **Trees:** fine. About 350 columns × 2.8M rows is 4 GB. About 450 fits in all (main, walk-forward, rebuilt, rehearsals) at up to roughly 5 minutes each, so one to two days.
- **Networks:** feasible but slow. I estimate 20–40 minutes per N2 fit, and the draft implies about 140 of them plus FiLM and the two-stage model, so 3–5 days of the whole box.

Add this to bring networks under a day:
> Networks: the mirrored copy is made in the batch, not stored. They train on 5m closes at minutes ending in 0 and score all rows. 3 seeds. Walk-forward and rebuilt retrains run only if C-net meets (1) and (2). FiLM runs only if C-net passes; the two-stage veto is not run. The dry run times one N2 epoch and writes the projected hours here; above 24 hours for the main C-net run, C-net is report-only with 1 seed.

**11. New §10.** Without it the forward test can be chosen after the result. Add:
> 10. If something passes. The model, mirror map and cut are frozen. The forward verdict is Gate 1's G on SPY and the seven stocks' push moments in reserved data, one look, length fixed before any forward outcome is read. N6 makes about 150 entries a year, so 15% is about 23 skips a year and N6 alone cannot confirm the filter for years. Skip flags are logged in shadow; after 30 forward skips, if skipped trades out-earned kept ones, the filter is dropped. Scores from Yahoo and moomoo bars must rank-correlate at least 0.9 on shared days; otherwise the rebuilt-highs-and-lows model is used.

**12. §7 PX.** "Exactly as in the wick map" leaves the tercile cut points open (the old ones came from push moments). Add:
> Distance terciles are recomputed on all breakout bars of the timeframe (SPY, both eras) in the dry run and written here before any outcome. A bar breaking both the 20-bar high and low is excluded and counted. The reverse-first condition is the stratified D of the reverse-first rate > 0. If used strata hold under 80% of events, the test is report-only.

**Checked and fine as written:**
- Folds and the inner split are by calendar day for all symbols together.
- Long EMAs across a fold edge carry prices, not labels.
- Opening range is missing before 10:00; VWAP runs through m.
- The closed / forming rule.
- VIX in B0, prior day only (once edit 8 tests it).
- The rolling 60-minute candle and the gated S-tree.

[fable] claude-fable-5-2 | stop end_turn | in 4 (+78092 cache write, 0 cache read) out 61753 | $3.2511 | total $20.18 of $199.00 | saved /home/replay/fable/out/learnwick_02.md
