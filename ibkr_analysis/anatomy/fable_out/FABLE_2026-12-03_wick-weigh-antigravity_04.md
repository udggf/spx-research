**Bottom line.** AG's design is better than mine on six points, and I adopt them:
- entry at the t+1 close;
- day volatility as a stratifier, added to distance rather than replacing it;
- a with-push ("supporting") wick test;
- a 15-minute horizon for the 5m tests;
- N6 entries as diagnostics, not a pass condition;
- a feed-parity check before any forward test.

Mine stands on the push definition, classes, barrier and unit, replication symbols, minimum counts and the single test statistic. AG's zero-shot idea leaks as written.

## Point by point

### Where I adopt AG's choice

- **Entry price.** AG enters at the close of minute t+1; I used its open. The open assumes zero delay between the bar closing and a fill, and credits the first minute of any continuation to an entry nobody gets. The close is conservative and, per AG, is N6's own convention.
- **Stratifier.** The two guard against different errors, so use both.
  - Distance asks whether a class is just the pullback N6 already sees.
  - Volatility asks whether the gap is just the mix of calm and volatile days, where N6 earns −2 versus +39.
  - For H2, volatility is the control that matters most, because a stall is mostly a volatility outcome.
  - The volatility measure must use only bars up to the decision minute. A whole-day label would condition on the outcome.
- **Supporting-wick test.** With-push wicks were in the owner's original plan and I left them out. It is also the only "take" signal in the family. AG compared it with opposing wicks, which restates H1; I re-pose it against all other push moments. The cost is that the seven secondary tests move from p < 0.005 to p < 0.004.
- **5m horizon.** AG reports that N6 has a 20-minute flat-time stop and reprices options on a 15-minute hold. Stalls therefore cost money over 15–20 minutes, and a short-lived signal is easier to see at a shorter horizon. I adopt 15 minutes and show 30 and 60. This rests on AG's description of N6's exits; if that is wrong, keep 30.
- **N6 entries.** I made the sign on the 907 entries binding; AG treats them as seen-data diagnostics. AG is right, for three reasons:
  - They are the most-inspected data in the project.
  - Groups of 40–100 entries get the sign wrong about one time in five even for a real effect.
  - A false kill costs more than a false pass, since a pass only buys a paper forward test.
- **Feed drift.** Forward days come from Yahoo and history from moomoo. I raised bad prints in v1 but left them out of my review. AG's note that Yahoo has no turnover column also rules out my VWAP-inside-the-bar idea for anything run forward.
- **Blocks and seed.** I adopt 5-session blocks for every test and AG's seed. I keep the percentile bootstrap, because a sign-flip is not defined for two unpaired groups inside strata.
- **N6's own inputs.** AG's design names N6's higher-timeframe side (`s_htf_raw`) and 5-minute RSI (`m_rsi6_5m`) inputs. Use those for H3 and for the shown RSI split. My 14-bar RSI pin was wrong for this model.
- **N6's wick input.** AG shows it is unscaled and cancels two-sided bars. That weakens my v1 argument that wicks are "already in the model with weight 9", and I withdraw it. The overlap with the 1-minute pullback stands, which is why distance stays as a stratifier.

### Where I keep mine

- **Push definition.** AG's rule is built for the 5m grid from N6 inputs. Five timeframes need one generic rule, so I keep band z plus run. Neither design requires a with-push body, so AG's positive-body trap is already avoided. I borrow AG's aim that the moment set should cover N6-like entries, via a dry-run count.
- **Classes.** AG's thresholds are stricter and add a third state (shrinking bodies with growing wicks). Both sets are guesses. Mine are simpler and identical on every timeframe. AG's "no progress" condition may also exclude Worst-3 itself, which was still making lows. I add shown-only dose-response tables so a missed threshold is visible.
- **Barrier and unit.** AG's 0.65-sigma barrier gives about 7% stalls under a random walk. Its square-root-of-time scaling ignores the intraday volatility shape, so the stall rate becomes a time-of-day proxy. Keep ±1.0u with the same-minute u.
- **Replication symbols.** QQQ, IWM and DIA are near-copies of SPY in the same minutes, so their agreement is almost automatic. AG excludes single stocks from the map but pretrains on them; if they are too different for one, they are too different for the other. The single-stock sign check is the cheap test of that. I change one thing: GLD and TLT become shown-only, which is AG's judgement and is simpler.
- **Minimum counts.** 100 moments from 30 days is too thin for a block bootstrap at these thresholds. Keep 300 from 150 days.
- **Test statistic.** AG compares each state with clean thrust and names two outcomes per test. The raw contrast is partly mechanical, and two outcomes leave a choice. Keep one statistic, D, against all other moments.
- **Eras.** No block is unseen, so pooling both eras with the same sign in each has more power than testing 2022–2024 alone. I add D by calendar year as shown-only.

### Not part of this preregistration

- **Zero-shot non-SPY pretraining.** As written it trains on QQQ, DIA, IWM and megacaps on the same days SPY is tested, which contradicts AG's own trap 5. In date-blocked form it is a fair screen that the weights were not tuned on SPY. It still creates no unseen time.
- **Gated score.** Removing RSI's main effect hard-codes the answer the brief asked not to hard-code, and could delete N6's existing edge. Use it as one candidate in the nested block comparison.
- **Option-like utility target and concurrency weights.** Both are better than my symmetric target for the learning stage. The 0.35 hurdle and the clip should be measured from the option quotes by time to expiry, not assumed.
- **Sub-bar high/low order and wick volume share.** These match my own ideas and belong in the learning stage as features.
- **Small points.** AG writes the reserved block as starting 2 Dec 2025; it starts 20 Nov 2025. AG also keeps HYG in pretraining; I would not.

## Consolidated edit list

"Unchanged" means the text in my review stands.

**1. Spacing.** Unchanged: none, with minimums of 300 moments from 150 days (SPY) or 1,500 from 300 days (pooled). AG also scores every grid moment.

**2. Stratified gap (updated).**
> "D = Σ over strata of w × (mean of group 1 − mean of group 2). H1, H2, S5, T1, T15: group 1 = the class or flag, group 2 = all other push moments of that timeframe in the stratum; strata = volatility regime × distance tercile. I-tests: flagged vs unflagged; strata = 5m class × volatility regime × distance half (below or above the median). w is proportional to the group-1 count. A stratum is used if it has ≥ 20 moments in each group on the full sample; the set is then fixed for every resample and subset, weights recomputed inside each. If used strata hold under 80% of group 1, the test becomes report-only. D is the test statistic; the raw class-minus-A gap and D within each volatility regime are shown only."

**3. N6 entries (replaced).**
> "N6 diagnostic, shown only: on N6's gate entries, push sign = trade direction; classes and flags from the last 5m bar closed at or before the decision minute, no push condition; mean after-cost result of class or flagged entries minus all others, with and without the individually reviewed entries (listed here before the run)."

**4. Splits, floor, replication (updated).** The split check and the SPY-only $0.03 floor are unchanged. The replication group becomes the seven stocks for every test; GLD and TLT are shown only.

**5. ATR and bands.** Unchanged.

**6. Same-session windows.** Unchanged.

**7. Bootstrap (updated).**
> "Exactly 20,000 resamples, seed 20261203. For every test, consecutive kept sessions are cut into fixed 5-session blocks from the start of each era; blocks are resampled with replacement within each era, all symbols together. p = (1 + number of resamples with D* zero or on the wrong side) / 20,001."

**8. Thresholds, size, H3 (updated).**
> "Thresholds: H1, H2 p < 0.01; S5, T1, T15, I1, I15, I60, ID p < 0.004 (0.02 + 7 × 0.004 = 0.048); H3 p < 0.01, tested only if H1 meets every condition. Size: H1, T15, I-tests D ≤ −0.10u; T1 D ≤ −0.15u; S5 D ≥ +0.10u; H1 also D in cents ≤ −12; H2 D ≥ +8 points. H3 side = sign of N6's `s_htf_raw` at the decision minute; zero = not used. The wick line closes only if all nine fail."

The H3 statistic and the "same sign" definition are unchanged.

**9. Entry, window, horizons (updated).**
> "p0 = close of the 1-minute bar labelled t+1 (daily: next session's open). The outcome window is the bars labelled t+2..t+1+H; end price = close of bar t+1+H. Horizons: 1m 10 min; 5m 15 min (30 and 60 shown); 15m 90 min, signal closes 10:30–14:15; 1h 2 h. u = root-mean-square over the previous 20 kept sessions of (close of bar t+1+H − close of bar t+1) at the same clock minute."

The "both" label and the clip are unchanged.

**10. Flags (updated).** I1, I15 and the zone rules are unchanged; the I-test outcome is now the 15-minute move. Add:
> "S5 (5m, SPY): the signal bar has a big with-push wick (up push: min(open, close) − low ≥ 0.4 ATR and ≥ 40% of range; mirrored for down). Predicted to RAISE the mean."

**11. Half bar and shifted grids.** Unchanged.

**12. Moment set, cut points, volatility regime (updated).** The 23rd-session start is unchanged. Cut points now include the distance median. Add:
> "Volatility regime: v = mean (high − low) of the session's 5m bars through the last one closed at or before the decision minute ÷ the mean of the same quantity to the same clock time over the previous 20 kept sessions; high if v ≥ 1.0. Per symbol, all intraday timeframes."

If N6's `u` reads only bars up to the decision minute and is computed for the replication stocks, you may use `u ≥ 1.0` instead. Write which before commit.

**13. Missing minutes.** Unchanged.

**14. Daily file.** Unchanged.

**15. Dry run (updated).** Add two counts:
- the share of moments in each volatility regime;
- the share of N6 entries that are push moments under §1. If it is under 60%, lower the z threshold in steps of 0.25 until it is not (the one permitted change).

**16. Audit.** Unchanged.

**17. Shown-only list (updated).**
- Add outcome by K (0, 1, 2, 3+) and by signal-bar against-wick size (0.4–0.8, ≥ 0.8 ATR).
- Add AG's state 3 as AG defines it.
- Add D by calendar year.
- Add N6 target-style cents on SPY 5m moments.
- Show context flags one at a time as 2×2 tables, suppressed under 75 per cell.
- Include AG's 10:00 data slot and 15m-band flags.
- Use N6's own 5-minute RSI input for the RSI split.

**18. Closes-only check and feed parity (new).**
> "Closes-only check (H1, H2, S5, T15, I15, I60, ID): D recomputed with each bar's high and low replaced by the max and min of the opens and closes of its 1-minute bars must have the same sign. Before any forward test of a passed item, its classes or flags from Yahoo bars must match those from moomoo bars on at least 90% of class or flag moments over days both feeds cover; otherwise the forward test uses the closes-only definition."

**Ready to commit** after these, in the same order as before: commit, dry run, recommit, audit, run.

## Separate later tests

- **Key-level piercing** (prior-day high/low, opening range; round strikes later still). It needs its own preregistration. My zone rule excludes the bar that pierces a level, so the two do not overlap.
- **In-trade stall exit.** Run it only if H2 or an I-test passes, since it rests on the same premise and quick exits have already failed. It needs real option quotes along the path, and is judged on the affected trades only.
- **ES confirmation and ES volume.** These need a timestamp-alignment audit and a confirmed forward source for ES first.
- **Rebuilt N6 wick input.** Replace the unscaled input with ATR-scaled against- and with-push wicks. That is a new model with no history, so it needs a forward test.
- **Learning stage.** Only if the map passes: date-blocked non-SPY pretraining, the calibrated utility target, and the gated score as a candidate.
- **Forward statistic for a skip filter on N6.** Use the mean after-cost result of the skipped trades, which must be negative. It is tighter than comparing kept with skipped.