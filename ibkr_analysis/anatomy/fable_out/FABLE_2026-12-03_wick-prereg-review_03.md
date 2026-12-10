**Not ready to commit as drafted.** Two edits change what gets tested (the first fixes my own error in v1), one repairs a contaminated check, and the rest pin definitions that currently leave a choice. With the edits below it is ready.

## A. Edits that change what is tested

**1. Drop the spacing rule on 1m, 5m and 15m (my error).**
Spacing keeps the first qualifying bar of a push and blocks what follows. Class B needs three with-push bars before the wick bar, and one of those has almost always already qualified, so the wick bar is blocked. Class C is thinned the same way, and H2 would be starved or run on odd cases.
- Set spacing to "none" in every row and add: "Every bar that meets the push definition is a moment; overlap is handled by the day-block bootstrap. Shown only: the same tables keeping the first moment per H minutes."
- Minimum counts become: "≥ 300 moments from ≥ 150 days (SPY) or ≥ 1,500 from ≥ 300 days (pooled), counted on group 1 in the used strata."

**2. Stratified gap: compare the class with all other push moments, not with class A.**
Class B always sits at least 0.4 ATR from the extreme, because its wick is the distance; class A rarely does. Within a distance tercile, B-versus-A has no usable stratum or compares B with untypical A bars, and the 20-per-group rule silently decides which strata count. I would keep your weighting. Replace the D paragraph with:

> "D = Σ over strata of w × (mean of group 1 − mean of group 2). H1, H2, T1, T15: group 1 = the class, group 2 = all other push moments of that timeframe in the stratum; strata = distance terciles. I-tests: flagged vs unflagged; strata = 5m class × distance tercile. w is proportional to the group-1 count. A stratum is used if it has ≥ 20 moments in each group on the full sample; the set of strata is then fixed for every resample and subset, and weights are recomputed inside each. If the used strata hold under 80% of group 1 (known from the dry run), the test becomes report-only. D is the test statistic; the raw class-minus-A gap is shown only."

**3. N6 check: remove the trades the classes were built from, and define it.**
Classes B and C were designed from N6's worst trades, which sit inside the 907. The −$11.95 trade alone moves a 60-entry class mean by about 20 cents. The push sign is also undefined for N6 entries. Replace with:

> "N6 check (H1, H2, I1, I15, I60, ID; H3 exempt): push sign = trade direction; classes and flags come from the last 5m bar closed at or before the entry's decision minute, with no push condition. Statistic: mean after-cost result of the class or flagged entries minus that of all other entries (cents, unstratified); it must be negative. Entries individually reviewed when the classes were designed (at least the worst- and best-trade lists, including 15 Jun 2022 14:36 and 9 Apr 2025 13:36) are excluded and listed here before the run. Entries without filled lookbacks are dropped. Binding only if the group has ≥ 40 entries; otherwise shown."

**4. Split adjustment and the 3-cent floor.**
AAPL, TSLA, NVDA, AMZN and GOOGL all split inside the sample, as far as I recall. Unadjusted bars give fake pushes; adjusted bars make a $0.03 floor meaningless on those names. Add:

> "All symbols use split-adjusted prices (state the moomoo setting). Check before the dry run: no session-to-session close-to-open ratio outside 0.65–1.5. The $0.03 floor applies to SPY only. Replication group for T1 and I1 = the seven stocks; for all other tests = the seven stocks + GLD + TLT."

## B. Definitions to pin (each leaves a choice now)

**5. ATR, bands, and whose ATR sizes the earlier bars.**
> "ATR_t = mean (high − low) over bars t−19..t. z uses closes t−19..t, SD with divisor 20; SD = 0 means no push. Every size at a moment (run, wicks of bars t−3..t, distance, the 0.5 ATR5 margin) is measured against the signal bar's ATR_t. A zone bar's 'big' test uses its own timeframe's ATR as of that bar's close. A zero-range bar has no big wick and cannot be class A. Class B's 'with the push' means body > 0."

**6. Windows that cross the night.**
Unstated, morning "runs" are mostly the overnight gap.
> "On 1m, 5m and 15m the run window (t−6..t−1) and the distance window (t−5..t) use same-session bars only, and a moment needs at least 3 same-session bars before bar t. On 1h and daily they span sessions."

**7. Bootstrap.**
> "Exactly 20,000 resamples, seed written here. Days are resampled with replacement within each era. For I60 and ID, consecutive kept sessions are cut into fixed 5-session blocks from the start of each era and the blocks are resampled. p = (1 + number of resamples with D* ≥ 0) / 20,001 for tests predicting D < 0; H2 counts D* ≤ 0."

**8. Size rule, H3, "same sign".**
"|gap| ≥ 0.10u" cannot apply to a stall rate, and H3 has no statistic.
> "Size: H1, T15, I1, I15, I60, ID: D ≤ −0.10u; T1: D ≤ −0.15u; H1 also D in cents ≤ −15 (cents = s × (close − p0) × 100, clipped at ±4u of that moment); H2: D ≥ +8 points, no u rule. H3 = D (class C vs others) among against-side moments minus D among with-side moments; predicted negative; tested only if H1 meets every condition; p < 0.01, ≤ −0.10u, same sign in both eras; replication and N6 shown only; report-only if either side misses the minimum counts. 'Same sign' in an era, in the replication group or on a shifted grid means D recomputed there with the same cut points and strata (strata with an empty group skipped) is strictly on the predicted side. Daily side = sign(C[d−1] − mean of C[d−20..d−1]) from 1-minute-built daily closes, inside the era; zero = not used."

If N6's own daily-side input is a single sign known at the decision minute, use that instead and say so.

**9. Outcome window, u, barriers, clip.**
> "The outcome window is the H one-minute bars labelled t+1..t+H; p0 = open of bar t+1; end price = close of bar t+H; barriers are checked on those bars' highs and lows in time order. u = root-mean-square, over the previous 20 kept sessions of the era, of (close of bar t+H − open of bar t+1) at the same clock minute; daily u = root-mean-square of the previous 20 sessions' (close − open). If both barriers are touched in one minute the label is 'both': not a stall, kept in the denominator, counted in the report. The ±4u clip stays; report the number clipped per group and the unclipped means."

**10. I1, I15 and zones.**
> "I1: K ≥ 2 on the four 1-minute bars ending at the signal minute, wicks taken against the 5m push sign, 1m ATR at that minute; no 1m push condition. I15: defined only for 5m moments with signal close at or after 10:30; earlier moments are left out of I15. Zones: for an up push, a zone is [max(open, close), high] of a closed bar whose upper wick is big (mirrored for down). The flag is on if zone low − 0.5 ATR5 ≤ signal close ≤ zone high for any live zone among the last 6 closed 1h bars (ID: the last 3 daily bars dated before the moment's day). A zone is live if no later 1-minute bar has traded beyond its extreme and, for I60, its extreme was set more than 30 minutes before the signal close."

The 30-minute rule keeps I60 from restating the distance stratifier. The invalidation rule is my pick; write the opposite if you prefer, but do not leave it unstated.

**11. Half bar and shifted grids.**
> "The 15:30–16:00 half bar, and the stub bars a shifted grid creates, count as ordinary bars in every lookback, sequence and zone; they are never signal bars. Shifted grids use the signal closes that fall in the same clock window."

**12. One moment set for the seven 5m tests; terciles.**
> "5m moments start on the 23rd kept session of each era (longest lookback: three daily zone bars, each with its own 20-day ATR). Tercile cut points are computed per timeframe on all push moments of the test's own population (SPY; pooled for T15), both eras together, and written here before step 3."

**13. Missing minutes.**
> "Days are filtered per symbol. Bars are built from the minutes present. A moment is dropped if the minute supplying p0 or bar t+H is missing, or if more than 2 one-minute bars are missing from bars t−3..t."

The 380-bar rule probably drops the March 2020 circuit-breaker days; note that in the draft.

**14. Daily file.**
The 5% rule is too loose: big wicks occur on perhaps 15% of days, so 5% of all days is a third of the flagged ones. The check also validates only the current file, since the 1993–2014 file has no overlap with the 1-minute data.
> "The daily file is filtered with the same keep(day); a daily moment counts only if its outcome session is the next trading day and is kept. Check, per side (upper, lower): flag wick ≥ 0.4 daily ATR and ≥ 40% of range in both sources from Nov 2018. Disagreement = days where the sources differ ÷ days where either flags. Above 10% on either side: the daily map uses 1-minute-built bars only. No lookback crosses the join between the two files unless they agree on overlapping dates; for the 1993–2014 file report the share of days with open equal to the previous close and with inconsistent high or low."

## C. Small additions

**15. Dry run.** Replace the bracket with: "(u, the daily side and all flags may be computed; no move from any moment's p0 is computed or joined to a class or flag). The dry run also reports group counts per stratum and the share of group 1 in used strata."

**16. Audit must include:**
- recomputing features for 200 random moments with all bars after the decision minute deleted, with identical results;
- confirming that the 09:35 5m bar is minutes 09:31–09:35 and p0 is the 09:36 open;
- confirming that zone and daily-side bars are dated before the moment's day;
- confirming that no reserved-window row enters any lookback or outcome, including the daily file.

**17. Shown-only list.**
- Add: the confluence table (outcome by number of I-flags on: 0, 1, 2, 3+).
- Add: the 1h map with and without sequences that cross the night.
- Add: the path split on all bars, blind to class (the barrier stays 1.0u whatever it shows).
- Add: first hour vs rest.
- Pin: RSI as 14-bar Wilder on that timeframe's closes.
- Pin: mark the volatile/calm label "ex-post" if it uses the whole day.
- Pin: list the FOMC dates before the run.

## Your five fill-ins

- **Daily side:** fine; pinned in edit 8.
- **Weighting by group-1 count:** keep; the comparator and strata rules change in edit 2.
- **5% data check:** change as in edit 14.
- **Both barriers in one minute = stall:** change; a whipsaw minute is not a stall (edit 9).
- **±4u clip:** keep, with the same clip on cents and the clipped counts reported.

## Other departures from my spec

- **Pooling GLD/TLT with the stocks:** I accept this.
- **Omitting the all-bars calibration step:** I accept this.
- **Look-ahead:** I found none in the bar, p0 or zone definitions as written, provided the end-minute labels are verified in the audit.

## Ready?

Yes, after edits 1–14. Commit, run the dry run, write in any threshold change or demotion, recommit, then audit and run.