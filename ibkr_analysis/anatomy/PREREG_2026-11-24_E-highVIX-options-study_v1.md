# E on high-VIX nights expressed with an OTM option: 2016-23 study + frozen choice (24 Nov 2026, BEFORE any option data is seen)
**Owner's words:**
- Distance: "test a range anywhere from 1% to 3% out again depending on vix intervals and that prob needs optimisation study as
  well".
- Data: "2016-23 only for now".

This companion of `PREREG_2026-11-24_lockbox-candidates-B-E_v1.md` keeps the share version (E_highVIX) as it is.

## 1. Nights and trade
- **Nights:** every E_base v2.1 trade, 2016-23 (`playbook_E_blotter_unit_v1.csv`, config "L1=OFF L2=OFF L3=OFF"), whose
  prior-day VIX close is >= 20. The side is E's side.
- **Instrument:** ONE SPY option in E's direction (call if E is long, put if short).
  - Expiry: the first listed expiry on or after the next session's date.
  - Strike: the listed strike nearest spot x (1 + x) for a call, or x (1 - x) for a put, with spot = the 15:59 SPY price.
- **Fill:** buy at the ASK stamped 15:59 on the signal day; sell at the BID stamped 09:31 on the next session. Commission $0.70 a
  contract a side, as in L5-O.
- **Return:** r = (exit bid - entry ask - $0.014) / entry ask, per $ of premium. $ per contract = 100 x (exit bid - entry ask)
  - $1.40.
- **No usable quote** (missing, zero bid / ask, or ask < $0.05): the night is SKIPPED for that configuration and counted in the
  report.

## 2. Grid (owner: optimisation over distance by VIX interval)
- Distance x: 1.0%, 1.5%, 2.0%, 2.5%, 3.0% (5 values).
- VIX interval of the prior close: 20-25, 25-30, 30-40, 40+ (4).
- 5 x 4 = **20 configurations, all counted: trial ledger +20.**

## 3. Choice rule (fixed now)
1. For each VIX interval, the "plateau score" of each distance = the mean r of that distance and its neighbours in the grid (the
   ends use their one neighbour).
2. Within each interval, take the distance with the highest plateau score, but only if:
   - its own mean r > 0;
   - its plateau score > 0;
   - the interval has >= 8 nights with usable quotes.

   Otherwise the interval gets **no option trade**.
3. The result is a frozen map, VIX interval -> distance or none. That map is scored ONCE on the 2024-25 lockbox when the owner
   opens it. The 2024-25 option quotes are bought only then.

## 4. Reported (2016-23), with the caveat that this is in-sample: the night selection was seen in the share results
- **Per cell:** nights, usable quotes, win rate, mean and median r, $ per contract, best night, mean without the 2 best nights,
  nights by year.
- **Concentration:** the share of the total from 2020.
- **Comparison:** the same nights held as SPY shares (E's own return).

## 5. Data
- Databento OPRA.PILLAR cbbo-1m, ONLY the planned contracts, 15:50-16:00 on the signal day and 09:30-09:40 on the next session,
  NY dates <= 2023-12-31.
- Hard spending cap $3 (the owner's existing credit).
- The owner runs the paid step; the key is set by the owner in the shell and never stored.
- Script: `databento_opra_e_overnight_v1.py`.

## AMENDMENT 1 (24 Nov 2026, owner, BEFORE any option quote is downloaded or seen)
Owner's answers:
- Exit times: "Sure 1", the recommended pair.
- VIX bands: "we can try lower vix interval but keep testing", i.e. keep the 6-of-8-years gate and widen the VIX range instead.

1. **Nights:** prior-day VIX >= **15** (it was 20). That gives 169 E nights with every year covered: 2016: 9, 2017: 5, 2018: 24,
   2019: 15, 2020: 37, 2021: 31, 2022: 31, 2023: 17.
2. **VIX bands:** 15-20, 20-25, 25-30, 30-40, 40+ (5).
3. **Exit times (2):**
   - 09:31 on the next session (bid stamped 09:31);
   - 15:59 on the next session (bid stamped 15:59). An option expiring that day is sold at its last quote.
4. **Grid and trials:** 5 distances x 5 bands x 2 exits = **50 configurations, trial ledger +50** (replaces the +20).
5. **Choice rule as in section 3, with the exit added.** Within each band, the (distance, exit) pair with the highest plateau
   score; neighbours are along the distance axis at the same exit. It needs:
   - its own mean r > 0;
   - a plateau score > 0;
   - >= 8 nights with usable quotes.

   Otherwise the band gets no trade.
6. **Gate for the frozen map on 2016-23** (the owner's option money gate, 24 Nov morning), descriptive because it is in-sample:
   - mean r after costs > 0 with a 95% day-block interval above zero;
   - >= 6 of 8 calendar years positive.

   The map is still tested once on the lockbox, and the lockbox decides.
7. **Download:** the plan is rebuilt for VIX >= 15. The $3 cap is unchanged; if the estimate is above $1, the owner is asked
   first.

## AMENDMENT 2 (24 Nov 2026 ~11:35 AEST, BEFORE any option quote is read)
Applies the owner's standing findings (SPEC "Standing findings from the optimisation study", 24 Nov 11:26 AEST: "should be applied
where possible as it's a finding").

**Where this design departs, kept on purpose:**
1. **Out-of-the-money strikes (1-3%).** The follow-up tests found "at the money or 1-2 dollars in the money, not out of the money"
   (same-day holds). The owner chose 1-3% OTM explicitly for this overnight crisis idea, so the grid stays.
2. **Puts are kept.** "Calls only, puts fail" came from same-day holds. E trades both sides overnight, so puts stay, and the report
   shows calls and puts separately.

**Where the findings are applied:**
3. **Hold length** (finding 7): the overnight holds to 09:31 or 15:59 the next day are long holds. No 15-60 minute option trade
   is designed here.
4. **Money check, best-days check and a placebo beside every score** (finding 8). For every reported cell:
   - the result after costs at the real quoted spread + $1.40 commission;
   - the total without each year's 2 best nights;
   - a **direction placebo**: the same nights, distance and exit, but the OPPOSITE side (call <-> put). If E's direction is what
     pays, the placebo should lose. If both win, the result is volatility, not E.
5. **Reference arms, reported but NOT part of the choice (no trials added):** at the money and about $2 in the money, in E's
   direction, at the same two exits. These are what the findings favour, shown beside the owner's OTM grid.
6. **Inputs** (finding 1): none. This is a fixed rule (E + VIX band), not a model.

**Data:** the quotes for items 4-5 (the opposite side 0.5-3.5% out of the money, and E's side from about $2.5 in the money to
at the money) are downloaded after the current pull, as a separate folder, within the owner's $10 total.

## RESULT (24 Nov 2026; run once; `E_options_study_v1.py`, output `E_options_study_out_v1\`)
**Data:** 169 of 169 nights with quotes. Spent $0.14 + $0.19 = $0.33 of the owner's $10.

**Frozen map (choice rule, 2016-23):**
- VIX 15-20: no trade.
- VIX 20-25: no trade.
- VIX 25-30: 3% OTM, sell at 09:31.
- VIX 30-40: 1% OTM, sell at 15:59 the next day.
- VIX 40+: 1% OTM, sell at 15:59 the next day.

**The map on 2016-23 (in-sample):**
- 59 trades, 44% winners.
- Mean return on premium +148%, but the MEDIAN is -45%, and the best night was +7,243% (72x).
- 98% of the dollars came from 2020.
- 95% interval -4.6% .. +416%; 4 of the 6 years with trades positive.
- **FAILS the owner's money gate** (interval above zero AND >= 6 of 8 years).

**Other findings:**
- Below VIX 25, every out-of-the-money cell lost: -8% to -110% a trade.
- The direction placebo lost in almost every high-VIX cell, so E's direction matters when VIX is high. But the payoff is a lottery:
  a few crash nights.
- The reference arms (at the money / $2 in the money) were about zero on average and negative without each year's 2 best.
- The share version (E_highVIX) already failed both holdouts.

**Verdict:** not found. The frozen map is not taken further (no 2024-26 option quotes bought) unless the owner asks.

## RESULT 2: frozen map on 2024-26 (unseen option quotes, scored once 24 Nov 2026; E_options_holdout_score_v1.py, E_options_holdout_out_v1\)
10 E nights with prior VIX >= 25; 7 had a usable quote for their map cell.
- Frozen map: mean -0.73 on premium, median -1.00, 0 of 7 paid >= 3x; at 1% of the account a night: -5.0%.
- Placebo (opposite side): mean -0.06, one 6.6x night (2025-04-08, puts->calls: the 9 Apr tariff-pause rally went against E).
- Same nights, 1% out held to 15:59 (all 8 usable): mean -0.03, 2 paid >= 3x (2024-08-07, 2025-11-21).
**Verdict: the frozen E option map FAILS on unseen data.** Not to be used.
