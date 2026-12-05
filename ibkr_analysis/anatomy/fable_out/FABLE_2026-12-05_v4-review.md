**Verdict:** Carbon's diagnosis points the right way, but several numbers and stories are overstated. Build v4-B first, stripped down: no learner, strike chosen by moneyness, underlying tested before any option work. Do not build A, C or the toolkit yet. My prior is that B more likely fails than passes, but it is the cheapest honest test of the owner's claimed edge.

## 1. Diagnosis

**Right**
- The trigger had no edge (0.00 R on 1,764 setups). No learner, exit or contract choice fixes that.
- 5-20 minute 0DTE ATM scalps do not deserve another test.
- Dropping the 22-input tree is correct.

**Overstated or wrong**
- **Fill cost.** The 10.6% open-to-extreme gap is mostly the option moving inside the minute, not cost. Carbon says so itself, then charges a third of it anyway. The "one-third" and "0.35" are guesses. Real ATM 0DTE spread is about 1-2 cents on $1.45, roughly 1% round trip, worse at the open and on stops.
- **Fees.** If v3's "net" -1.6% already includes fees, the 0.9% is counted twice. An honest cost range is 2-4.5%, not 4.4%.
- **"-1.6% is pure theta."** It is theta, minus gamma gains, plus payoff shape, and maybe fees.
- **Break-even.** The arithmetic checks (0.30/1.45 = 20.7%; 6.0/20.7 = 0.29 R), but the inputs are soft. The honest range is 0.15-0.30 R. The conclusion holds either way: nine systems at -0.04 to +0.02 R clear neither end.
- **Week and 2-day levels.** A t of 1.1-1.9 on the best subgroups of a failed run is what chance gives (the expected best of 8 null t-stats is about 1.4). It is not a "strongest lead". Dropping the wick filter for "10x sample" makes a different, untested event.
- **Hidden overlap.** The 2-day high is the prior-day high about half the time. So v4-A quietly retests a level Carbon blacklists.
- **Gamma-pin and stop-hunt stories.** These are untested. The data only say that levels add nothing.
- **"The learner correctly refused."** A tree fed a negative-mean target abstains whether or not signal exists. It tells us nothing.
- **"Longer holds beat the 11% overpricing."** You pay the overpricing for every hour held. Longer holds only spread the fixed spread over a bigger move.
- **3-6 R winners.** With stops of 0.25-0.8 ATR, 3 R is 0.75-2.4 daily ranges after a midday entry. That contradicts the design's own stops.
- **"No hardcoded cutoffs."** v4-A has about 15 new fixed numbers (0.10, 0.35, 0.05-0.50 ATR, 6 bars, 1.5 R, 0.2 R and so on).

**Missing**
- 2022-2025 has now been used ten times, so it is not clean for choosing designs. The only clean data are 2021 SPY (underlying only) and the reserved chain.
- The strongest number in v3 is the open module: fading lost 0.24 R. That hints at continuation at the open, in the owner's own window. It is not a mirror image (stops are asymmetric) and its N must be checked.
- There is no power calculation anywhere.
- SPY daily bars are not in the inventory I was given. With 2021 closed, ATR(14) and the 200-day SMA have no warm-up for January 2022.

## 2. Which one first: v4-B

**Why B**
- It tests the owner's stated edge directly.
- It is the only design with a measured underlying hint.
- One event per day at a fixed time gives about 245 a year, so about 1,700 on SPY across 2018-2020 and 2022-2025, plus a clean 2021.
- Entries at 09:35 and exits at clock times fall in minutes where near-money contracts almost always print.
- It uses no levels.

**Why not A or C**
- **A:** the evidence is N = 13-35 picked after the fact, and level designs have failed ten times.
- **C:** it is not short-term and gives about 35 overlapping trades a year. In my judgment, the r = 0.31 VIX forecast is mostly mean reversion that option prices already contain.

**What cannot be verified with our data**

| Item | Problem | Fix |
|---|---|---|
| Delta (0.60/0.65) | No quotes; IV from prints is too noisy | Pick strike by moneyness |
| IV cheapness (X7) | Option print and SPY price are not synchronous; errors of several vol points | Drop it; at most log ATM straddle price / SPY |
| Spread and slippage | Invisible in trade bars | Fixed spread floor plus a stress case; calibrate on the owner's real fills |
| Carbon's fill formula | A one-print bar has H = L = O, so cost is zero where the spread is widest | Add the spread floor |
| Stop exits | Thin contract may not print in the stop minute | Fallback: intrinsic minus $0.03 |
| Liquidity filter | "Prior 15 minutes" does not exist at 09:35 | Print-coverage check instead |
| Overnight runner | Far too few cases | Drop |
| ATR(14), 200-day SMA | 2021 gap; daily SPY not confirmed held | Scale by the opening range itself |
| "1DTE" in 2022 | I believe SPY had only Mon/Wed/Fri expiries until about Nov 2022; check the data | "Nearest expiry at least 1 trading day out" |

## 3. Exact changes before it is written down

**Events**
- **Opening bar:** the 09:30-09:34 minutes. R5 is its high minus low. M is the median R5 of the prior 20 sessions.
- **Drive (D):** at 09:35:00, trade in the direction of close minus open. Every day, with no range band.
- **Risk unit:** R = R5 clamped to [0.5 M, 2 M].
- **Re-entry (T):** first read the owner's record to see whether his re-entries are same-side or flipped, and code that one. My default: if D is stopped before 10:15, flip at that 5-minute close, once per day.
- Drop the $0.10 breakout rule. It is not scale-aware across SPY at 250 and 680.

**Sample size**
- Run a counts-only pass first, with no returns.
- D needs at least 230 a year.
- T needs at least 50 a year. If it has fewer, T is reported but is not part of the pass.

**Option**
- Expiry: nearest one at least 1 trading day out. Report 0DTE as a secondary line, not as a second way to pass.
- Strike: ITM by 0.4 × (prior-close VIX / 16)% of SPY, nearest $1 strike. That is about $2.40 ITM at VIX 16 and SPY 600.
- Size: one contract. If premium is above $500, step one strike toward ATM. If it is still above, skip and count the skip.

**Fills**
- Buy at the open of the first bar with a print between 09:35 and 09:37, plus h, plus $0.65.
- h = max($0.02, 0.75% of price).
- Sell the same way, minus h and fee.
- If there is no print within 3 minutes, sell at intrinsic minus $0.03, and log how often.
- Stress case: 2h, and price moved 50% toward the bar extreme.

**Exits**
- Stop on a 5-minute close beyond entry ∓ R.
- Otherwise one time exit: 11:30 or 15:55 (12:55 on half days), chosen on 2018-2020 SPY only.
- Drop the stagnation exit, the trail, the ratchet and the overnight hold.

**Controls**
- **Option drag:** buy both the ITM call and the ITM put every day. This measures drag with no direction.
- **Drift:** random direction (1,000 draws) and always-call.
- **Placebo clock:** the same rule on the 12:00-12:05 bar.
- **Plan vs fixed hold:** the same entries with no stop.
- **Fake line for T:** the trigger shifted by ±0.5 R.
- **Every event:** already true for D, since it has no filter.

**Learner**
- None in this run. With 245 events a year, a two-stage learner with rival models and a 0.08 threshold is not identifiable.
- Log gap size, R5/M and VIX for reporting only.

**Regime reporting (no gating)**
- Year.
- Prior-close VIX: below 15, 15-22, above 22.
- Gap size tercile.
- CPI, payrolls and Fed days.
- Expiry weekday.

**Pass rule (all parts must hold)**
- **SPY 2018-2020:** D mean at least +0.10 R with t ≥ 2. It beats the placebo clock and random direction. It is positive in 2 of 3 years. If not, stop with no option work.
- **SPY 2021, one shot:** mean above 0. This is a veto only; my estimated standard error is about 0.10 R, so 2021 cannot prove anything.
- **Options, 2022 to 19 Nov 2025 (about 950 trades):**
  - The day-bootstrap 95% lower bound of mean net return is above 0 at base fills. By my estimate that needs a mean near +2.5-3%.
  - The mean is above 0 at stress fills.
  - It beats random direction by at least 3 points.
  - It is positive in 3 of 4 years, with no year above 60% of the profit.
- **On failure:** no rescue variants.

The underlying hurdle of about +0.10-0.15 R is my estimate. It assumes about 3% option drag on a $4.20 contract. The both-sides control replaces it with a measured number.

## 4. Toolkit and reserved-year plan

**Sound**
- Sealing the year and running it once.
- Standalone gates per sleeve.
- The T+1 and good-faith-violation rules.

**Wrong**
- **The 8.7x figure.** The Kelly arithmetic checks, but the inputs are invented: nothing measured supports +20.8% per trade over 60 trades. With a +5% edge and 55% per-trade SD, best-case growth is about 0.4% per trade, or about 1.3x a year.
- **Dip-buy sizing.** "Proven" rests on about 33 trades, which is a t near 2. A 45% outlay held to expiry can lose 45% of the account in one trade. That is the owner's bet-size leak coming back. Cap outlay at 10-15%.
- **Gates with no power.** With N ≥ 15 and mean ≥ 5%, the standard error is about 14 points, so a zero-edge sleeve passes roughly one time in three. Step 10 (N ≥ 80, ≥ 8%) is also weak, and it is applied to three designs and two learners.
- **Forks that guarantee adoption.** These are the A→B→C priority pick, the 50/50 split, "adopt the 2-rule matrix", and "scale risk until the bootstrap passes".
- **Sleeve 3.** It is designed inside a validation step and has never been reviewed.
- **Reserved-year details.**
  - Development ends 19 Nov 2025, so the reserve must start 20 Nov.
  - The chain's format is unknown. Someone should check the schema only, with no prices.
  - If it has quotes and development used trade bars, the thresholds do not transfer. Use the same fill type in both.
  - It also needs SPY 1-minute and VIX for that year.
  - About 245 trades can confirm a +5% edge but not a +2% one.
- **Scope.** Ask one primary question of the reserved year: does B beat zero. The portfolio and Calmar gates on one year are noise.

## 5. Build plan

1. **Data audit.** Check the trading calendar, half days, minute gaps and the expiry list by date. Fix the reserve boundary at 20 Nov 2025.
2. **Owner's record.** Pull his opening trades and re-entries. Decide T (same-side or flip). Compare his fills with the minute bars to set h.
3. **Event code.** Code D and T with look-ahead unit tests.
4. **Counts-only pass.** Run on 2018-2020 and 2022-2025 and apply the sample gates.
5. **Controls code.** Build the placebo clock, random direction, always-call, fixed hold and fake line.
6. **SPY 2018-2020 run.** Choose the exit time here only, and apply the underlying gate. Stop if it fails.
7. **Freeze, then 2021.** Run 2021 once as a veto.
8. **Option mapping.** Code the expiry and moneyness strike. Report print coverage for 2022-2025 with no returns. The gate is prints within 3 minutes on at least 95% of entries and 90% of exits.
9. **Fill model.** Build base and stress fills, with tests on one-print bars.
10. **Drag baseline.** Run the both-sides control on 2022-2025. Convert the drag to an R hurdle. Stop if it exceeds the step-6 edge.
11. **Preregistration.** Compute power from the measured SD. Write the file with code hash, definitions, pass rule and fail action. The reviewer signs it.
12. **Single run.** Run once on 2022 to 19 Nov 2025. On a pass, run the reserved year once with the same code and one contract. On a fail, B is closed as a mechanical rule.