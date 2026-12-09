# PREREG: the pasted ORB post's morning method, SPY underlying, R-multiples (v1)

Written 9 Dec 2026 ~23:30 AEST, before any number. Source: the social-media post saved at the end of
`RESEARCH_2026-12-09_deep-research_small-edge-option-buyer_v1.md` ("早盘突破ORB策略"); its own suggested check: after the first close
outside the range, is +1R or the stop reached first. Method of judging per the audit (`AUDIT_2026-12-09_methodology_v1.md`): money
(R per trade) as primary, a power line written first, a rehearsal on made-up data before the one run. US$0. [fill] = my choice where
the post is open.

## Data
SPY 1-minute regular-session bars (`lockbox_build/base`), 2016-2020, 2022, 2023 via `holdout_2021.keep` / `refuse`; half days out.
Train 2016/18/20/23 shown; **judged 2017/19/22**. The post also marks the overnight high / low; our bars are regular-session only, so
that step is left out (noted, not fillable for free here).

## Rules (one trade a day at most)
1. Opening range (OR) = high / low of 09:30-09:44 (the first three 5-minute bars).
2. From the 09:45 bar to the 11:00 bar [fill], the FIRST 1-minute bar that closes above the OR high with a real body (close > open and
   body >= 50% of its high-low range [fill: "实体比较大"]) is a long breakout bar; mirror for a short (close below the OR low, close <
   open, body >= 50%).
3. Entry: the first of the next 5 bars [fill] whose high exceeds the breakout bar's high (long) fills at that high + 0.01 (or at the
   bar's open if it opens above). No trigger in 5 bars: no trade that day. Mirror for shorts.
4. Stops, two forms (both judged): **TIGHT** = breakout bar's low - 0.01; **WIDE** = OR low - 0.01 (mirror for shorts). R = entry - stop.
5. Trail [fill for "每到一档往上挪"]: when a bar's high reaches entry + 1R the stop moves to entry; at +1.5R to +0.5R; then every further
   +0.5R the stop moves to (that level - 1R). A new level takes effect from the next bar. If a bar touches the stop, exit at the stop
   (or at the bar's open if it opened through it). Within one bar, the stop is checked before a new level [fill: conservative].
   Otherwise exit at the 15:55 close.
6. Shown, not judged: the post's overlap check (sum of the three 5-minute ranges / OR range, top vs bottom half), longs vs shorts,
   1 cent a share of extra cost.

## Reading
**Primary (each stop form):** mean R per trade on the judged years; **PASS** if above 0 with a one-sided day-clustered p <= 0.025
(two forms). **FAIL** if the whole 95% range is below +0.05R (the smallest edge named worth having). **NOT RESOLVED** otherwise.
Shown: share of trades reaching +1R before the stop (the post's check), mean cents per share, hit rate, by year, train numbers.
**Power line (written first):** about 0.7 trades a day gives about 500 judged trades; with a spread of about 1.2R per trade, a true
+0.15R passes about 80% of the time, +0.10R about 45%.

## Expectation, written first
FAIL or NOT RESOLVED: opening-range breakouts failed in SPY in earlier tests here (index lines on ORB) and in the deep research's
sources; the 15-minute and 5-minute pushes stepped back slightly in `rb1`. A trailing stop on a near-random walk loses a little to the
gap and the conservative bar order.

## Files
`orb_train2_v1.py` (rehearsal mode on made-up data, then one run; refuses if `orb_result_v1.json` exists; result read-only).

## Rehearsal (before the run; made-up data only)
First rehearsal: random-walk days (no edge) gave TIGHT +0.20R, p 0.003 ("PASS") on 600 days; on 2,000-day seeds +0.02 to +0.11R,
about +1 cent a share, partly from the trailing exit on synthetic wicks. A no-edge series must not pass, so before any real data:
**every trade now pays 1 cent of slippage on entry and 1 on exit (2 cents a share round trip) inside R and cents; this is the judged
number.** Rerun: no-edge seeds 7, 11, 12, 13, 14 give TIGHT +0.07 / -0.11 / -0.02 / -0.07 / -0.07R and WIDE -0.05 / -0.06 / +0.03 /
-0.01 / 0.00R, none PASS; a planted continuation PASSes both forms. The "1 cent extra" shown line now means 3 cents in total.

## RESULT (9 Dec 2026 ~23:55 AEST, one run, `orb_result_v1.json`): TIGHT FAIL; WIDE NOT RESOLVED (about zero); neither makes money
Judged 2017 / 2019 / 2022, after 2 cents a share slippage:
- **TIGHT** (stop under the breakout bar): 588 trades, **-0.17R a trade** (se 0.05; 95% range -0.28 to -0.07), 31% winners, -6.8 cents a
  share. **+1R before the stop: 46%.** Years -0.24 / -0.08 / -0.21R. Train -0.14R. FAIL.
- **WIDE** (stop at the far side of the range): 588 trades, **-0.005R** (95% range -0.10 to +0.09), 39% winners, -5.2 cents a share.
  +1R before the stop: 45%. Years +0.01 / +0.02 / -0.05R. Train +0.04R (not significant). NOT RESOLVED, centred on zero.
- Longs did a little better than shorts in both forms (WIDE +0.06R vs -0.07R): the market's rise, not the breakout. The post's overlap
  check made no consistent difference (TIGHT high-overlap -0.19R vs low -0.16R; WIDE -0.04 vs +0.03).
**Reading (not tested).** The post's own check answers itself: after a real-bodied 1-minute close outside the first 15 minutes' range,
SPY reaches +1R before the stop less than half the time (45-46%). With a tight stop the breakout bar's own range is too small against
SPY's one-minute noise, so the stop is hit first more often and the trail does not make it up. With a wide stop the trade is close to a
coin. This matches the earlier ORB lines here and the deep research's sources (raw ORB in an index does not hold up). Not tested: the
overnight high / low step (our bars are regular-session only) and option P&L (no point at about zero in the underlying).
**Next.** Fold the small-edge research's levers into the forward record (record 1-3 day expiries too, about 0.70 delta, mid-price fills).
