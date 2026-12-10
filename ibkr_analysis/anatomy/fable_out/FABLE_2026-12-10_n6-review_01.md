**Short answer: stop building on N6.** Over all 1,126 unseen trades it made +14.3 cents before cost and +5.3 after (se about 5.5). Allowing for how the gate years were used, my estimate is about +10 before and zero after. As a same-day at-the-money option it broke even in both samples. None of the five enhancements has a judge; the quickest would need about eight years of forward trades. One closure read on 2016–2018 is defensible under strict conditions (section 4).

Figures not in your files are my arithmetic from your tables or my estimates.

## 1. Diagnosis

**What the read can bear.** It had 21% power at the gate's +9 (your table). Its result, −1.2 before cost ± 10.4, is 0.1 se from "no skill" and 1.3 se below the +13 that the gate's own day-type averages predict for 2026's mix. That shifts the odds about 2.5 to 1 towards no skill. It is a non-confirmation, not a refutation.

**Where the drop came from.** Before cost the drop is 19 cents (18.0 to −1.2). The calmer mix explains about 5. The other 14 is a shortfall inside the same day types: calm −1.4 against +7.1, normal +4.1 against +19.6.

Ranked:

1. **A small effect inflated by selection, then an under-powered read.** This is most of the 14 cents.
   - The gate was t 1.5 after cost and NO PASS. Ten days carry 102% of its after-cost total.
   - 2022 supplied 61% of that total (4,961 of 8,160 cents). Fold 2022 is fitted on the same 2019–2020 block as step 1 and scored on a year step 1 had already used to pick the arm.
   - 2025, the only new year, supplied 43%, and 97% of that is 29 volatile-day trades at +126.5. Its other 153 trades made +0.6 after cost. 2023 and 2024 together made −283 cents.
   - "p < 0.001" overstates. The trades' real se is 6.0 cents but the permutation's spread is 4.6 (2026: 10.4 against 7.6), because entry days swing more than random days. The honest before-cost figure is about 3 se, not 4. This is also why the after-cost permutation said 0.02 while the bootstrap said 0.084. Permute within volatility bands in future.
   - Three se is more than selection alone usually produces, so some before-cost skill in 2022–2025 is probably real. The +9 after cost was the optimistic end of it.

2. **Regime.** As a description it is true: after cost, volatile days gave 81% of gate profit, normal 31%, calm −12%, and 2026 had 6 volatile-day trades. As an excuse it is weak: 2026's 93 non-calm trades made −1.1 before cost, and on its biggest days N6's side was a coin flip (ten best +3,485, ten worst −4,441). "Skill only in turbulent markets" stays possible.

3. **Unstable surfaces; what was frozen is not what step 1 confirmed.**
   - The interaction penalty sits at the grid ceiling with held-out error still falling, so the fit wanted even less of the surfaces. At that penalty the score is close to a sum of in-sample covariances over about 800 columns. The 38% and 37% "shares" then mostly measure how many columns a block has, not where signal is.
   - The step-1 model had both penalties at 100×N and an additive share of 4%. The frozen model has the main penalty at 1×N, so its additive share must be far higher, plausibly most of the score. The additive arm's top was −2.8 ± 2.7 in step 1. One variance split on stored scores settles this.
   - Direction is set by a level offset between two separately fitted models. Null-run call shares were 91%, 1%, 81%, 98.5% and 53%; 2026 was 83% calls. This is step 0's "action choice" fault at size two.

4. **Cost.** It is not the cause in 2026 (negative before cost). It is why even the gate was not tradable. At a delta of 0.47, +18.0 cents of SPY should be worth about $8.5 a contract. It delivered $3.1 at trade prices and $2.1 at estimated bid and ask. The all-in hurdle was near 13 cents of SPY, not 9: "9 cents was fair" covers spread and fees (about 5) but not time decay.

5. **Defect, 5–10%.** Parity was exact, so not a gross one. Still open:
   - Antigravity did not audit the read harness, and the same-model review route missed the permutation bug earlier.
   - Amendment 2 changed inputs on 47 sessions relative to how training half days were built.
   - Three single trades on 19, 20 and 23 Nov 2026 lost 1,525 cents, 68% of the year's loss. Check those bars.
   - Check price continuity across file boundaries and ex-dividend dates.

6. **0DTE growth.** Least likely. It happened in 2022–2023, inside the gate years, and the gate shows no decline (29.5, 5.9, 11.6, 28.2).

**What can still be tested honestly:**
- Skill that scales with volatility: the 2016–2018 read.
- Item 3: free, no outcomes needed. Compute the additive share and penalties by fold, and the overlap of top-2% rows between the five fitted models.
- Item 5: an audit.
- Two more free looks on seen trades: gate trades by action and day type, and the same action at other minutes of the same day (this separates minute timing from being in the market on a trending day).

**What cannot:** turbulence-only skill (about 100 unseen turbulent sessions exist, all in 2016–2018) and the 0DTE story.

## 2. Honest tests left

**2016–2018** is honest for one question only: does the frozen score time entries before cost, in volatility units? It is a backward test, and it says nothing about money. SPY was $190–290, 2017 had the lowest average VIX on record, there were no daily expiries, and 9 cents was about twice as heavy relative to price.

What would invalidate it, each checked before any outcome exists:
- **Vendor bars** (single venue or consolidated, auction prints, stamp at start or end of minute, padded half days, adjusted prices). Get at least 40 overlapping sessions from that vendor after Nov 2018, inputs and scores only. As a bar I would require each input's correlation at 0.98 or more (volume input 0.90), score rank correlation 0.95, and 80% overlap of top-2% rows. If no overlap can be had, don't run: a fail would be unreadable.
- **Coarse ticks.** At $240 with one-minute ranges of a few cents, body and wick ratios take few values. Compare each input's distribution with training. If more than 3 of 20 are badly shifted (mean off by half a training sd, or spread off by 25%), don't run.
- **Warm-up.** About 40 sessions for multi-day inputs (check the N1 builder) plus 20 unscored. Counting starts about April 2016, so volatile January–February 2016 is lost unless late-2015 bars exist.
- **`u` in dollars** would label the whole period calm. Use volatility ÷ price, with terciles fixed before outcomes.
- **Earlier use** of these bars by anyone on the project: declare it.

Other tests:
- **Forward record:** honest, free, slow. 250 trades give about 35% power for the full gate effect before cost. Fix its reading rule now.
- **Calendar 2021:** honest, about 230 trades, about 30% power. Keep it sealed for the next line.
- **QQQ, IWM, DIA on the reserved year:** the same days as the failed read, so not independent. Skip.
- **More slices of the reserved year:** not tests.

## 3. Enhancements

No version is worth building now, because none has a judge. The gate years are read. The reserved year has been read at least twice (S3, N6) and is a check block from here. 2019–2020 is fit data, 2021 is about 230 trades, and forward is about 230 a year.

The research report's own table says about 3,100 trades at the current edge, or 775 if the edge per trade doubles. Three of its premises fail against your files:
- "Ranking works out of sample" is the gate years; the clean year gave p 0.48.
- Its "12 untouched months" are spent.
- "96% interactions" describes the step-1 model, not the frozen one.

| Idea | Designed on | Judged on | Overfitting risk | Do it? |
|---|---|---|---|---|
| (a) Dollar-volatility cost gate | Gate trades (seen) | Forward: ~100 non-calm trades a year, ~800 needed, 8 years | Low in parameters; band picked after seeing | Shadow column only |
| (b) Trailing exits | 2019–2020 only | Nothing available | High | No |
| (c) Block shrinkage | Training years | Nothing available | Medium to high | No |
| (d) 11:00–12:59 only | Reserved year (seen) | Forward: 54 trades a year, ~1,100 needed, 20 years | It is the overfit | No |
| (e) Big-day flag as gate | Gate trades (seen) | Forward: ~60 trades a year, ~600 needed, 10 years | Medium | Not as an N6 gate |

- **(a)** Every entry's predicted size is about 1 unit (the cents hurdle blocked every trade in the scrambled run), so this reduces to "trade when u ≥ k". You have read that once: NON-CALM, 93 trades, −10.1 after cost. It also assumes skill scales with volatility, which the closure read tests.
- **(b)** New exits change the target, so this is a new model needing a new gate. Single trades already run from −632 to +291 cents, so nothing shows the exits cap winners. No exit makes money from entries that timed no better than chance.
- **(c)** This is a refit. Cross-validation is already asking for more shrinkage on the surfaces, not less.
- **(d)** +13.8 ± 25.6 is the best of about a dozen shown cells. It is also the quietest part of the day against a fixed cost.
- **(e)** The flag predicts range, not side. Its numerator is the option's own implied volatility, so flagged days are dear-option days, and your 5 Dec filter found dear options lost (−$2.89 against +$4.65). The trade count assumes it marks one day in five. It deserves its own test (below).

The only free step: declare (a), (d) and (e) today as fixed shadow columns of the forward ledger, with one reading at 500 trades and a threshold of 0.05 ÷ 3.

## 4. Bottom line

Stop working on N6 as a strategy. Three reasons hold whichever diagnosis is right:
- After cost the best estimate is 0 to +5 cents on a per-trade swing of about 180.
- As options it broke even: gate −0.3% to +0.7% of premium (± 1.6), reserved +0.1% and −1.1% (± 3.9).
- At a 2-cent share cost the pooled figure is +12.3 ± 5.5, but the clean year alone is −3.2 ± 10.4. Shares are outside your scope, and on $5,000 it is under $1 a trade. Your own plan (§18) said a pass would not reach the goal.

If you need one more test before letting it go, run this one, and only with the closure clause.

**PREREG (draft): frozen N6 on SPY, Jan 2016 – Oct 2018, one read**
- **Model and rule:** frozen_v1 (sha 357a0660…) with the forward rule unchanged. Inputs go through `stage1_new` and the N1 builder unchanged; only the loader is new. Half days follow Amendment 2.
- **Before any outcome exists:**
  - The overlap and shift checks of section 2 pass.
  - There are at least 600 counted sessions.
  - Antigravity audits the loader and harness.
  - The builder computes power by resampling gate weeks and stops if it is below 60% at the gate's effect.
- **Outcome per trade:** the result before cost in volatility units, minus the mean result of the same action at the same minute on the other counted sessions of the same half-year and volatility tercile.
- **Test:** 10,000 sign flips of weekly sums, one-sided.
- **Words:** SKILL CONFIRMED if the mean is above 0 and p ≤ 0.025. NOT CONFIRMED otherwise.
- **If NOT CONFIRMED:** N6 and the chart-read score are closed, with no refit, slice, gate or exit variant. The forward ledger runs unattended with one reading at 500 trades.
- **If CONFIRMED:** the score is kept as a candidate input for later designs. There is still no same-day at-the-money trading. Any share, futures or deep-in-the-money form is a separate plan.
- **Shown, not gated:** cents before cost and after a price-scaled cost (about 1.9 basis points); ranking on all scored rows; by year, tercile and action; the same-day other-minute placebo.
- **Power** (my estimate for about 620 trades; the builder recomputes):
  - 70% if the gate's before-cost effect is fully real and scales with volatility.
  - About 25% if it is half real.
  - About 10% if skill lives only in turbulent sessions.
  - 2.5% if there is none.
  - I expect NOT CONFIRMED, about 85%.
- **If the frozen score turns out mostly additive:** add a second word for the 2019–2020 surfaces fit (both penalties at the ceiling), each word at 0.0125.

**Then X: day-level tests on new information.** Your gamma-state plan is the right kind. Put a one-day test in front of it:
- **Data:** every day with same-day SPY quotes at 10:30 (OPRA 2022–2023, owner chain Nov 2025 – Oct 2026).
- **Trade:** buy the at-the-money straddle at the ask at 10:30 and sell at the bid at 15:55.
- **Split:** days with the big-day flag in the top fifth of its previous 60 sessions, against the rest.
- **Pass:** flagged-day mean return above 0 with weekly bootstrap p ≤ 0.025, and above the unflagged days.
- **Power:** about 120 flagged days and a straddle swing of roughly 75% of premium give an se near 7 points. It can only see +15% or more, which is the size an option buyer needs.
- **Reading:** these years are seen, so a pass is a lead to confirm forward. If flagged straddles do not pay, the market already prices the flag and it cannot carry a long-option strategy. I expect that outcome.

Carry one number from N6 into every intraday idea: a 23-minute at-the-money hold needed about 13 cents of SPY to break even. Do not build unless the before-cost move is at least twice that.