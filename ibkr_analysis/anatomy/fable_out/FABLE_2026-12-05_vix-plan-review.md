**Verdict:** Carbon's framework is mostly sound, but its "measured" numbers are not measured. Build Design 1 first, stripped down, and expect our option sample to be too small to prove it alone.

## 1. Factual claims

**Right:**
- VIX extremes and the 16:15 ET close.
- T+1 settlement, SPY physical settlement and ex-dividend dates.
- Judging forecasts on changes rather than levels, and de-clustering spikes.
- The power formula and the Kelly arithmetic.

**Wrong, overstated or unverifiable:**
- **Table 1.8 is not measured.** No paper reports it. The R² column is roughly what a plain AR(1) with φ≈0.98 gives in-sample, (1−φ^h)/2: 5%, 9% and 17% at 5, 10 and 20 days. Label it (c).
- **Every hit rate is unsourced.** This covers the 55–82% column, "70–78% lower after VIX/VIX3M > 1.05, drop of 2.5–5 points", and "SPY wins 62–68%, mean +1.2% to +2.4%". They also lack a baseline. When VIX is well above its median, "lower in 10 days" is already likely, and SPY is up over 10 days about 60% of the time anyway.
- **Pass Gate (i) is too easy.** R² ≥ 4% at 5 days or ≥ 8% at 10 is cleared by simple mean reversion. A 65% hit rate with no matched baseline tests nothing.
- **Several counts were never run:** the two-clock half-lives (4–10 and 60–130 days), β10 of −0.35 to −0.45, the spike counts (16–19, 80–95, per regime), and the year-by-year regime path.
- **Citations look decorative.** From memory, so verify:
  - Fernandes et al. 2014 is in Journal of Banking & Finance.
  - Huang et al. 2019 and Johnson 2017 are in JFQA.
  - Johnson is about risk premia, not "the slope predicts spot VIX far better".
  - Bollerslev-Tauchen-Zhou find predictability mainly at quarterly horizons, not 10 days.
  - "83% of days" is not from Carr & Wu.
  - Bryzgalova et al. is about retail option flow, not 0DTE pricing.
- **The 0DTE "8–15%" range is not independent confirmation.** It looks fitted to our own figure.
- **The growth claim is fantasy.** "2.8x–5.5x a year" stacks assumed edges on assumed trade counts.
- **Check its quoted study figures.** I cannot confirm +51%/+24%, +53%/−11% or "hold to expiry beat 10-day" from what I was given.

## 2. Worked example and contract rule

I recomputed the first and last rows ($7.23 → about $6.6, and $13.89 → $18.73). The arithmetic is right. The conclusion is oversold.

- **One winning scenario.** The "optimal" call is simply the most leveraged in the scenario where SPY rises 2.5%. By my arithmetic the same call loses about 35% if SPY is flat, and about 67% if SPY falls 2.5% with IV unchanged. It needs a table across SPY outcomes.
- **Flat smile.** The example moves every strike by the same 6 points. Real fixed-strike IV falls less than VIX on a rally, and OTM calls start at lower IV. The −10% for the OTM call is not reliable.
- **Vanna is oversold.** On the ITM call the vanna gain is about $0.19 against a vega loss of about $2.28. An ITM call is still hurt by falling IV. Design 1's "positive-Vanna, crush helps" is wrong and contradicts Carbon's own sign.
- **Expiry too short.** Eight trading days is 10–12 calendar days. A 14-day call would have 2–4 days left, not "6–13". Use 21–30 days at entry.
- **Priced at the wrong SPY level.** At today's SPY the same contract likely costs well above its $1,100–$1,800. Verify this. One contract may be 40% or more of the account and may not fit the cap after one loss. "35% sizing" is not possible with one contract.

"Avoid OTM for a 5-day hold into falling IV" is a reasonable default. It is a derivation, not evidence.

## 3. The "+5 IV exit"

Carbon is partly right. Skew roll and trade-print noise are both real mechanisms. Its third ("genuine re-pricing") is speculation. It missed three things:

- **The most common cause.** Fixed-strike IV usually rises 5 points because SPY fell further. The exit would then be a stop, not a profit target.
- **Selection on prints.** The rule fires on the highest prints and the backtest sells at that same print.
- **Model error.** European Black-Scholes on an American ITM call misprices near ex-dividend dates and at short expiry.

Checks with our data, per trade at the trigger minute:
1. Record SPY move since entry, moneyness, delta, vega, days left, bar volume, and synchronised ATM IV for the same expiry. Split triggers into SPY up versus SPY down.
2. Compute IV of the same-strike put. It is out of the money, liquid, and should match by parity. If the call says +5 and the put does not, it is an artefact.
3. Require the trigger on three consecutive traded minutes with volume. Fill 1–5 minutes later at the bar close minus cost. If the edge vanishes, it was print noise.
4. Compare with a plain "SPY up X%" or "option up Y%" exit. If that does as well, IV adds nothing.

This is diagnosis only. Thirty-three in-sample trades cannot confirm anything. Carbon's Exit B adds two new parameters on the same trades, which is another fit.

## 4. Which design

**Build Design 1, with these changes:**
- **Trigger.** Remove the VIX9D branch (we do not hold it), the M3 forecast condition and the IV-minus-HAR veto. Stress is VIX/VIX3M ≥ 1.00 and VIX ≥ 20 on any close in the prior 10 days. The turn is a VIX close at least 7% below its 10-day high close, with SPY close above its 5-day average.
- **Overlap rule.** Keep RSI sum ≥ 35 and "no v2.0 call open". This will block many triggers. Design 1 is also not "orthogonal" to v2.0, because it is the same episodes.
- **Contract.** One call, 21–30 days, delta nearest 0.60. Skip if it costs more than half the account.
- **Entry.** Next day, first bar between 09:45 and 10:00 with at least 10 contracts.
- **Cost.** $0.10 a share each way, $0.20 when VIX ≥ 30. We have no quotes, so $0.04 is a guess.
- **Exit.** Fixed 5 trading days, plus one stop: VIX closes above the spike's high close, exit next morning. Drop the +45% intraday target (fill-on-touch bias) and the forecast exit. Carbon's "10-day high" stop is defined two different ways.
- **Controls.** Use the same hold and contract. Carbon compares a stop-and-target strategy with fixed-hold controls, which is not like for like.
- **Sample size.** My guess is 15–25 option trades in 2022–2025, not 30–42. At that size only an edge above roughly 35% of premium is detectable. So the main evidence must be daily SPY from Sep 2009 to 2020, with options as a consistency check.
- **Synthetic backtest.** Drop the "synthetic Black-Scholes, p < 0.01" requirement. Without skew data it only tests SPY direction.

**The others:**
- **Drop Design 4.** It has 8–14 trades by its own count.
- **Drop Design 3.** Triggers are rare, and synthetic puts without skew data are meaningless.
- **Park Design 5.** Trade prints cannot measure IV to 1.5 points.
- **Do not build Design 2 as a rule change.** v2.0 is frozen, and its hypotheses came from the same 33 trades. Keep only the section 3 diagnostics.

## 5. Regimes and 2021

- **Formulas.** They use trailing data only. But the thresholds (22, −10%, −12%) were picked knowing how 2022–2025 turned out, and the year-by-year path is asserted, not run.
- **Regime use.** Bear cells will hold only a handful of trades. Use regimes for reporting, not as gates.
- **The "sealed preprocessor" breaks the 2021 rule.** SMA200, the 252-day drawdown and the 63-day median for early 2022 are functions of 2021 prices. The same applies to 22-day HAR lags in January 2022.
- **Fix.** The stripped Design 1 needs only 10-day lookbacks. Start signals on 18 Jan 2022. Label regimes only once their warm-up lies inside 2022, and mark the rest "unclassified".
- **Data it assumes but we lack:**
  - VIX9D, VVIX and SKEW.
  - VIX3M before Sep 2009, so M3 never sees 2008.
  - Option quotes.
  - An event calendar.
  - VIX after 2 Nov 2025, so the last signal must fall about 6 trading days earlier.
- **Final-year dates.** Carbon's dates (to 2 Dec 2026) do not match our reserved chain.

## 6. Ten-step build

1. **Preregister.** Write the event, contract, fills, costs, controls and pass rules from section 4 and step 9.
2. **Loader.** Hard-block 2021, daily data after 2 Nov 2025 and options after 19 Nov 2025. Start 2022 features on 18 Jan.
3. **Data audit, no outcomes.** Align dates for VIX, VIX3M and SPY. Count the share of days with a qualifying call print in the entry window.
4. **Signal code and look-ahead test.** Recompute each day's signal on data cut at that day. It must match the full-sample value.
5. **Count triggers only.** Count per year for 2009–2020 and 2022–2025. Stop if there are fewer than 25 daily or 12 option-era triggers.
6. **Daily leg.** Measure SPY from next open to the close five days later. Compare signal days with matched non-signal days (VIX within 2 points), using an episode-level bootstrap. Add a 1993–2009 replication using VIX ≥ 1.2 × its 63-day median in place of VIX3M.
7. **Option leg.** Build synchronised IV, the contract selector, and the fill and cost rules. Log "no fill" cases rather than skipping them. Unit-test against known prices.
8. **Controls.** Run matched-VIX non-signal days and circularly shifted signals through the same engine.
9. **Rehearsals, then freeze.** Shuffled dates must show no edge. A planted +1.5% drift must be recovered. Hash the code. Pass rules:
   - Daily leg: signal mean ≥ +1.0%, and beats matched days by ≥ +0.6% at p < 0.05. The replication must not be negative.
   - Option leg: net mean > 0 at stress cost, above matched controls, and still > 0 without the best trade.
   - Report per year and per regime, with no per-regime gates.
10. **One run of both legs.** If both pass, paper-trade one contract beside v2.0 until the final year. If either fails, stop. There are no reruns, and any change needs a new preregistration.