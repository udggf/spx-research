# E tail-option, weekend version (24 Nov 2026, written BEFORE any 2024-26 option quote or any pre-2016 / QQQ / IWM quote is seen)
**Owner:** "I would like to keep exploration of the current idea ... 72 times the premium sounds like what I would do. The idea is how
to identify those opportunities safely."

## Where the idea comes from (2016-23, in-sample; reported in `PREREG_2026-11-24_E-highVIX-options-study_v1.md` RESULT)
The frozen map (VIX 25-30: 3% OTM, sold at 09:31; VIX 30+: 1% OTM, sold at 15:59 the next session) had 59 nights:
- 7 nights paid >= 3x, 14 paid >= 1x, and 18 lost >= 90%; the median was -45%.
- **6 of the 8 best nights were FRIDAY entries held over the weekend:** 2020-11-06 (72x, a $0.06 call into the vaccine-news
  Monday), 2020-03-06, 2020-03-13, 2022-03-04, 2022-09-30, 2022-10-14.
- At 1% of the account in premium per night: +98% with an 8% maximum drawdown, but -1.7% without 2020.

This pattern was FOUND by looking; it is a hypothesis.

## Rule under test: E_WKND (fixed now; no further tuning)
- **Nights:** E_base v2.1 fires (15:50 -> 15:59 move > 1.5 SD), the prior-day VIX close is >= 25, AND the next session is >= 3
  calendar days away (a weekend or holiday gap).
- **Instrument and exit:** the frozen map, unchanged.
  - VIX 25-30: E's-side option 3% out of the money, sold at the bid stamped 09:31 on the next session.
  - VIX >= 30: 1% out of the money, sold at the bid stamped 15:59 on the next session.
  - First expiry on or after the next session; buy at the ask stamped 15:59; $0.70 a contract a side.
- **Size:** 1% of the account in premium per night (the sizing in the "safety" sense: a full loss costs 1%).
- **Comparison:** the frozen map on its NON-weekend nights, same data.

## Tests (each scored once, reported as it falls)
1. **2024-01 .. 2026-07:** both holdouts are already opened for shares; the option prices are new. Only 2 weekend nights qualify
   (2025-04-04, 2025-11-21), so this is a look, not a test.
2. **More episodes, the actual test:**
   - SPY 2013-2015, if Databento OPRA reaches that far and SPY 1-minute data for those years can be obtained; owner's word first.
   - QQQ and IWM options on the SAME qualifying nights 2016-26 (same rule, each fund's own price).
   - Pass: mean return on premium > 0 with a 95% bootstrap interval above zero on the pooled new nights, and >= 2 distinct
     episodes paying >= 3x (not one event).

**Trial ledger:** +1 (E_WKND). The frozen map itself is already counted.

**Owner's safety rule:** this is a tail bet. It loses most nights by design, and any money use stays the owner's decision.

## AMENDMENT 1 (24 Nov 2026, AEST evening; written BEFORE any 2024-26 option quote is read, and before the VIX 15-25 weekend split's returns are looked at)
Owner: "Need more improvement" (after "the idea is how to identify those opportunities safely").

**What was looked at (2016-23, in-sample, E_options_nights_v1.csv, VIX >= 25 only):** the weekend split of every arm.
- Weekend nights (next session >= 3 calendar days away), option 1% out of the money in E's direction, sold at the 15:59 bid on the next session:
  12 nights, mean +1.36 on premium, median +1.26, 6 paid >= 3x, bootstrap 95% interval [+0.20, +2.57]; without 2020: 7 nights, mean +1.35.
  At 1% of the account per night: +17.3%, maximum drawdown 2.0%.
- Same nights at the money: mean +1.03, median +1.22. 2% out: mean +1.08, median +0.29.
- Non-weekend nights, 1% out, held to 15:59: 48 nights, mean -0.04, median -0.60.
- Direction placebo (opposite side) on the weekend nights: mean -0.42 (1% out) and -0.77 (3% out).
- The frozen map's 25-30 cell (3% out, sold 09:31) is driven by one night (72x); its weekend median is -0.75.
Found by looking: a hypothesis, not evidence.

**New rule E_WKND2 (fixed now; trial ledger +1):**
- Nights: as E_WKND (E_base v2.1 fires, prior VIX close >= 25, next session >= 3 calendar days away).
- Instrument: E's-side option, the listed strike nearest 1% out of the money (within $1, entry ask >= $0.05), first expiry on or after
  the next session. Buy at the 15:59 ask; sell at the 15:59 bid on the next session (at or near expiry); $0.70 a contract a side.
- Size: 1% of the account in premium per night.
- E_WKND (the frozen-map version above) stays registered and is reported beside it.

**Tests, each scored once and reported as it falls:**
1. 2024-01 .. 2026-11 SPY option quotes (downloading now; unseen): 2 weekend nights. A look only.
2. The unlooked split of 2016-23: E weekend nights with prior VIX 15-25 (21 nights: 6 at 20-25, 15 at 15-20). Prediction written now:
   mean on premium > 0 at 20-25 and smaller than at >= 25; 15-20 near zero or negative. Weak evidence (seen data, unseen split).
3. QQQ and IWM options on the same 14 SPY nights (same rule, each fund's own strike and price); needs the owner's word (cents).
4. Forward: every qualifying Friday is logged by the tracker (signal only; priced later from OPRA quotes).
Pass for money use (owner's decision either way): tests 1-3 pooled mean > 0 with the 95% bootstrap interval above zero, and >= 2 distinct
episodes paying >= 3x.

### RESULT, test 2 (unlooked split, scored once, 24 Nov 2026)
- VIX 20-25 weekend nights: 6, every one lost about 100% (mean -1.01). **The prediction (positive, smaller than at >= 25) FAILED.**
- VIX 15-20 weekend nights: 15, mean -0.34, median -1.02, 2 paid >= 3x (2017-08-11, 2019-05-10).
- Weekday nights, for reference: 20-25 mean -0.50 (40), 15-20 mean -0.21 (47).
Reading: the weekend pattern does not carry down the VIX scale. At >= 25 it rests on about 5 crisis episodes (Feb-Mar 2020, Feb 2021,
2022) and may be those episodes rather than a weekend rule. E_WKND2 stays registered; tests 1, 3 and 4 decide.

### RESULT, test 1 (2024-26 look, scored once, 24 Nov 2026)
- E_WKND (frozen map): 1 usable night (2025-04-04, -100%).
- E_WKND2 (1% out, held to 15:59): 2 nights: 2025-04-04 -100%, 2025-11-21 +326% (4.3x). Mean +1.13. Two nights: a look, not evidence.
