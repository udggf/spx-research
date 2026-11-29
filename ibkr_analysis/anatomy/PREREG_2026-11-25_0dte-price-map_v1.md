# PREREG: a price map of same-day (0DTE) options, 2016-2023 (written 25 Nov 2026, 14:25 AEST, BEFORE any result)

Owner, 25 Nov 2026: "how can we then find a 0dte strategy for spx", and on the structures allowed: "Both accepted no margin"
(long options AND defined-risk spreads; nothing borrowed, so no naked short option). Written by the session that ran the crypto
red-team; the dip-buy work of the other SPY session is not touched.

## 0. What is already known (disclosed before running)

- **Direction is used up.** Minute learner 0.53-0.55 (bar 0.60), A100 no finalists, the owner's reversal rule on real 0DTE quotes
  FAIL (25 Nov), MACD + KDJ FAIL, the published intraday trend rule nearly gone. This study does not predict direction.
- **K1 / K2 (24 Nov): selling a same-day $2 iron butterfly at 10:00 and closing at 15:55 FAILED decisively** on one-lot SPY costs:
  +$2.15 a butterfly before costs, $13.07 of costs. The plain straddle sold at 10:00 and bought back at 15:55 at mid prices earned
  +4.5% of its price. The only cell with a visible premium before costs was "uptrend, VIX in its middle third" (+4.3% of the width,
  247 trades), still -1.6% after costs.
- **Published:** option premium decays overnight; during the day session hedged option returns are about zero to slightly positive
  (Muravyev and Ni 2018; Jones and Shemesh 2017). Buyers of 0DTE options lose on average mostly to the spread.
- **What is new here:** (a) every time of day, not only 10:00; (b) both sides (long and short volatility) in structures the owner
  can hold without margin; (c) costs as the owner would pay them on SPX (cash-settled: held to the close, nothing to trade out of;
  commission a tenth of SPY's per dollar of exposure); (d) how much of every result depends on the fill price.
- These years are used (K, L5-O, the reversal test all read them). Nothing here can be more than a lead; a lead goes to forward
  paper. No 2024-25 same-day quotes are on disk.

## 1. Data

- Options: Databento OPRA 1-minute quotes of SPY options expiring the same day, 1,204 days 2016-2023 (`train2:~/mm/in/opra_0dte`),
  every strike within $2 of the price at any minute. Wings are therefore fixed at $2 (and $1); wider wings are not in the data.
- Underlying: SPY 1-minute panel, regular hours. Day labels known at the previous close: above / below the 200-day average and the
  VIX third of the last year (`playbook_K_day_flags_v1.csv`, as K), the previous VIX close, Fed decision days (list of Playbook I).
- **SPX stand-in:** the owner trades SPX. There are no intraday SPX option quotes here. SPY prices and SPY percentage spreads stand
  in for SPX; SPX spreads may be wider or narrower in percent. That is the main untested assumption, and it is why the fill
  sensitivity below is part of the result.

## 2. Trades

- **Decision times (9):** 09:35, 10:00, 10:30, 11:00, 12:00, 13:00, 14:00, 15:00, 15:30 New York. The decision uses the SPY price at that
  time; the order fills at the quotes stamped one minute later (the convention of K and L5-O), or the last valid quote up to 5
  minutes earlier.
- **Strike:** the listed dollar strike nearest the price at the decision.
- **Structures, one of each a day and time:**
  - **LS** long straddle: buy the call and the put.
  - **SF2** short iron butterfly: sell the call and the put, buy the call $2 above and the put $2 below. Risk = $2 less the credit.
  - **LF2** long iron butterfly: the reverse (buy the middle, sell the wings). Risk = the debit.
  - SF1 / LF1: the same with $1 wings (secondary).
  - SS short straddle: a reference line only (the raw premium). It needs margin, so it is NOT a candidate.
- **Held to the close and settled at intrinsic value** from SPY's 16:00 close, as a cash-settled SPX option settles: no closing trade,
  no closing cost. (Secondary line for reconciliation with K2: the 10:00 butterfly valued at 15:55 mid prices.)
- **Fill price, three versions:** f = 1 the full spread is crossed (buy at the ask, sell at the bid); f = 0.5 half-way between the
  middle and the far side; f = 0 the middle. **The reading uses f = 1.**
- **Commission:** $0.13 a leg per SPY-sized unit (about $1.30 an SPX contract, a tenth of the size) for the reading; $0.70 a leg
  (one-lot SPY, as K) reported beside it.
- A day and time is skipped, and counted, if any leg has no usable quote, a credit or debit is under $0.05, or the SPY price is missing.
- Measures: dollars per SPY-sized unit; LS as a share of the premium paid; butterflies as a share of the $2 (or $1) width.

## 3. Reading (fixed now)

**Primary family: 27 cells** = {LS, SF2, LF2} x 9 times, every expiry day, f = 1, SPX commission. A cell is a **LEAD** only if ALL hold:
1. at least 300 days;
2. mean above zero in BOTH 2016-19 and 2020-23;
3. the one-sided 99.8% day bootstrap lower bound (20,000 resamples; 0.05 / 27) is above zero;
4. at least 6 of 8 years positive;
5. the mean stays above zero without each year's 2 best days.

**Fill-dependent lead:** a cell that meets 1-5 at f = 0.5 but not at f = 1. It is not a strategy; it says the next step is to measure
real SPX fills (limit orders near the middle), by the owner's own small orders or a quote recorder.

**Conditional map (descriptive, no verdicts):** SF2, LF2 and LS at each time, split by (a) above / below the 200-day average x VIX
third, (b) previous VIX close under 15 / 15-20 / 20-30 / 30 and over, (c) Fed decision day or not, (d) the move from the 09:30 open
to the decision: under 0.2%, 0.2-0.5%, over 0.5%, (e) weekday, (f) year. A conditional cell may be NOMINATED for forward paper if it
has at least 150 days, is above zero at f = 1 in both halves and in at least 6 of 8 years (or every year it has 20+ days). With
about 400 conditional cells, about 6 would qualify by luck alone; a nomination is a hypothesis, nothing more.

**Reported for every cell:** days, skipped, mean price in, mean result in dollars and as a share (f = 1, 0.5, 0; both commissions),
winners, the two halves, years positive, the bound, the worst day, and the raw premium (SS at the middle price, share of its price).

**Sanity checks before any reading:** the 10:00 SF2 at mid in / 15:55 mid out must be close to K2's +$2.15 a butterfly on about
1,196 days, and the 10:00 short straddle at mid about +4.5% of its price. If not, the script is wrong and nothing is read.

## 4. What happens next, whatever the result

- A LEAD or a nomination goes to forward paper only (SPX quotes needed: a recorder on the owner's data, or a small Databento pull,
  the owner's decision). Share-of-account sizing (the owner's 50% premium ceiling) is reported only for something that survives.
- No lead and no fill-dependent lead: the day-session 0DTE price is fair at every hour for these structures, and the search moves to
  the two places this data cannot reach: the overnight premium (K3) and the last minutes before the close.
- Ledger: 27 primary cells = one family, counted as 27 tries.

## RESULT (25 Nov 2026, 14:28 AEST; `zdte_price_map_v1.py` on train2, output `zdte_map_out_v1\`): two cells pass the rule, and a check made afterwards says NOT to trust them

1,204 expiry days; 47 day-times skipped (41 no quote at the strike, 6 no SPY price). Sanity checks passed: the 10:00 $2 butterfly at
mid in / 15:55 mid out +$2.90 on 1,192 days (K2: +$2.15 on 1,196); the 10:00 straddle sold at mid and bought back at 15:55 mid
+4.90% of its price (K: +4.5%).

**Primary family, f = 1, SPX commission, dollars per SPY-sized unit:**

| Structure | 09:35 | 10:00 | 10:30 | 11:00 | 12:00 | 13:00 | 14:00 | 15:00 | 15:30 |
|---|---|---|---|---|---|---|---|---|---|
| Long straddle | -15.37 | -13.97 | -16.05 | -12.96 | -16.59 | -14.08 | -14.04 | -17.86 | -15.18 |
| Short $2 butterfly | -3.37 | -1.22 | -1.60 | +0.27 | +2.14 | +2.01 | +0.32 | **+6.19** | **+4.09** |
| Long $2 butterfly | -4.40 | -6.66 | -5.67 | -7.18 | -8.69 | -8.74 | -8.45 | -13.26 | -11.22 |

- **Buying volatility loses at every hour.** Long straddle -6.6% to -18.9% of the premium, 0 or 1 of 8 years positive, still -$11 to
  -$16 at the middle price. Long butterfly negative at every hour, 0 or 1 of 8 years.
- **Short $2 butterfly:** about break-even from 11:00 to 14:00 (+$0.3 to +$2.1; 12:00 and 13:00 are 6 of 8 years with the bound below
  zero). **15:00: +$6.19 (+3.09% of the width), 58% winners, halves +3.70 / +7.81, 7 of 8 years, 99.8% bound +1.80, without each
  year's 2 best days +4.89, worst day -$146: LEAD by the rule. 15:30: +$4.09, 6 of 8 years, bound +0.15: LEAD by the rule.** At the
  middle price +9.26 / +7.13; with one-lot SPY commission +3.91 / +1.81. Credit $82 / $71, so risk $118 / $129.
- Conditional map: 23 cells nominated (about 6 expected by luck), all short butterflies, 14 of them 15:00 or 15:30 splits.
  Fed decision days are the exception at 15:00 and 15:30 (+0.8 and -3.6 on 56 days).
- The raw premium (straddle at the middle, held to the close, reference only) grows through the day: +5.3% of its price at 09:35,
  +10.9% at 12:00-14:00, +16.9% at 15:00 (8 of 8 years).

**Check made after seeing the result (`zdte_late_check_v1.py`, `zdte_late_check2_v1.py`, output `zdte_late_checks_v1.txt`). It was
not pre-registered; it is here because it explains the lead.**

| Book time | At-the-money SPY straddle, middle | Worth at the 16:00 close | Difference |
|---|---|---|---|
| 15:00 | $1.074 | $0.915 | +$0.159 |
| 15:30 | $0.884 | $0.752 | +$0.133 |
| 15:55 | $0.624 | $0.430 | +$0.193 |
| 15:59 | $0.545 | $0.330 | +$0.214 |
| 16:00 | $0.587 | $0.256 | +$0.330 |

- **A SPY same-day straddle still holds 33 cents of time value at the 16:00 bell** (8 of 8 years). SPY options trade until 16:15 and
  can be exercised on news until 17:30; SPX same-day options stop at 16:00 and settle on the close. The price map settles SPY-priced
  options at intrinsic value, as an SPX option settles, and so credits the seller with value a SPY option still has at the bell.
- The 15:00 butterfly closed in the market at the 15:59 book instead: **-$3.05 with the spread crossed both ways (2 of 8 years)**,
  +$4.90 at middle prices. The 15:30 one: -$5.88 (0 of 8 years), +$1.86 at the middle.
- So as a SPY trade it fails, as K found. As an SPX trade the measured premium is overstated by an unknown amount of up to about $5
  a unit, which is most of the +$6.19.

**Verdict.** 27 tries. The two cells are recorded as **LEAD by the rule, NOT TRUSTED: a SPY stand-in artefact is the likely cause**.
They do not go to forward paper as they stand. What stands without that doubt: buying same-day volatility loses at every hour.
The same doubt applies in the seller's favour to every intrinsic-settled figure in the map, including the raw premium.

**Next (owner's decision):** SPX's own same-day quotes for the last hour settle it. Databento carries them; a free cost estimate
first, then the owner runs the pull with their own key.
