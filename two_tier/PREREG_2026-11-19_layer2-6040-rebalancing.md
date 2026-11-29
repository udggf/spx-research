# Pre-registration: layer 2 (option trade) for 60/40 rebalancing (19 Nov 2026, before any option number)

Owner, 19 Nov 2026: "Work on 60/40 rebalancing", taken as choosing option (a): accept the signal into layer 2 on the
published evidence (Harvey, Mazzoleni & Melone, NBER w33554, Table 3: about 16-17 bp per SD next day, t 3.1 / 3.5 over
1997-2023, numbers checked in the paper) plus our consistent but underpowered layer-1 result (batch 3: Threshold
+10.1 bp / SD, t 2.19; Calendar x last week +14.3 bp / SD, t 1.72, dividends added back). Layer 1 did NOT pass our own
bar; this exception is the owner's.

**Signal (one combined score, known at 15:55 on day t).** Threshold and Calendar signals exactly as in batch 3
(`ml/l1_batch3_divfix.py`: 60/40 SPY / TLT, dividends added back, today's leg to 15:55). Standardise each with its SD over
2016-2017 only (before the option years, so no look-ahead): zT = Threshold / SD_T; zC = Calendar / SD_C (SD_C over the
last-5-trading-day days of 2016-2017). Score s = zT + zC x week4 (week4 = last 5 trading days of the month), equal
weights as in the paper's similar per-SD effects. **Trade when |s| >= 1**: s >= 1 (stocks over-weight) -> buy a put;
s <= -1 -> buy a call.

**Option trade (one contract).** Entry 15:55 on day t: K = SPY price at 15:55 rounded to the dollar (at the money),
expiry = the nearest one at least 1 business day out (1 or 2 days), price = last trade of that contract in bars
15:50-15:54, + $0.01, + $0.65. Exit 15:55 on the next trading day: last trade in bars 15:50-15:54, floored at intrinsic
(SPY at 15:55), intrinsic if no trade; - $0.01, - $0.65, no sale below $0.05. Days t and t+1 must both be full sessions
and the entry contract must have a trade. Data: `hf_dte15_2018..2023` (entry, and exit when the option still has days
left) and `hf_0dte_2018..2023` (exit on its expiry day). 2018-2023 only; 2024 locked.

**Power check.** Edge per trade at |s| >= 1 (average |s| about 1.5): about 15 bp (our b) to 24 bp (paper) of SPY in the
trade's direction; with delta 0.5 against an at-the-money leg costing about 50 bp of SPY, that is about +15% to +24% of
premium, less 4-6% decay and costs = about +10% to +19% a trade; per-trade return SD about 120% of premium; about 450-500
trades -> expected t about 1.8 (our effect) to 3.5 (paper's). Marginal at our own effect size; stated before the run.

**PASS (all six):** the agreed five (`ml/l2common.score`): mean $ a trade > 0 with t >= 2 (week-clustered); deflated
Sharpe >= 0.95 with N = 3 trials (all layer-2 trials so far); mean > 0 in at least 4 of 5 equal windows; both halves
(2018-2020, 2021-2023) > 0; 2022-2023 > 0. Plus 6: the signal trade's mean beats buying the CALL on the same days (the
"always buy calls" baseline, which gains from 2018-2023's rising market).

FAIL otherwise; no variants afterwards (no other thresholds, expiries, strikes, exits or holds). Reported beside, not
second chances: the opposite-direction trade on the same days; puts and calls separately; Friday entries (weekend hold);
short-gamma days only (our GEX layer-1 pass); worst day, losing run and drawdown at one contract against ~$1,000.

## Results (run 19 Nov 2026, `ml/l2_6040.py`, `ml/l2_6040.log`, trades `ml/l2_6040_trades.parquet`)

**VERDICT: FAIL.** 836 trades (648 puts, 188 calls): -$0.29 a trade (t -0.03), deflated Sharpe 0.19, windows 2 of 5,
halves -$9.4 / +$9.3, 2022-2023 +$22.1; win 34%; largest drawdown -$7,746 at one contract. Check 6 passed (always-buy-call
on the same days -$8.31).
What it shows: the direction information is real but only about as large as the option buyer's costs. The same days
traded the OPPOSITE way lose -$21.70 (t -3.0); the gap between the two directions (about $21 a trade) is the signal,
and the average of the two (about -$11) is what decay plus costs take. The pre-registered threshold used 2016-2017's SD,
a calm period, so |s| >= 1 fired on more than half of all days (weaker average signal per trade than planned).
Beside, not second chances: short-gamma days +$29.1 (t +1.5, n 267); calls +$14.6, puts -$4.6; Friday entries -$19.8.
No variants. The family can now only be judged on new data (forward record or the locked 2024 year, owner's word).
