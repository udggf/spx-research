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
