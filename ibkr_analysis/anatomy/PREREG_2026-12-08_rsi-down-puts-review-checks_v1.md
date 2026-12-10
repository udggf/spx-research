# PREREG: the reviewer's three checks on the busy-hour RSI-down puts (v1)

Written 8 Dec 2026 15:17 AEST, before any number. Script `rdpc_train2_v1.py`, ONE run, result `rdpc_result_v1.json`. Description on seen data: it can lower the label, it cannot raise it.
Source: `fable_out/review_rsi_puts_1208_01.md` (item 1, findings 3, 4, 5 and "three checks before trusting it"). The 335 puts are the filed `rdp_trades_v1.csv`; nothing is re-selected.
2021 and 20 Nov 2025 onward are refused as always. No new data, no cost.

## Check 1: does the vote add anything over the regime? (shares)
- All busy hours 2017-18, 2019-20, 2022 - 19 Nov 2025 (the diagnosis frame; the vote hours must number 441).
- For each vote hour: its next-hour fall minus the average next-hour fall of the busy hours WITHOUT the vote in the same period, trend x VIX cell and slot. Mean, day-unit score, and by period.
- Tag: ADDS if that mean is above zero with score 2.0+ and positive in at least 3 of 4 periods; otherwise DOES NOT ADD (the regime explains it).
- Put returns for the no-vote hours are not priced (about 2,000 more puts); this check is shares only and says so.

## Check 2: fragility (the filed 335 puts)
- Number of days. Score leaving out each day in turn (the lowest, and which day). Score without April 2025, without 2025, SPY puts only, SPX puts only.
- Day-block bootstrap (10,000 draws of days, seed 1): chance the mean is zero or less; 5%-95% range of the mean.
- Return per underlying notional (dollars made per $100 of index held, in bp), mean and score, so a cheap put does not count more than a dear one.
- Tag: FRAGILE if the pooled mean without 2025 is zero or less, or its score is under 1.0, or the lowest leave-one-day-out score is under 1.5. Otherwise STURDY ENOUGH for a candidate.

## Check 3: pricing audit (the same signals repriced)
- Parity first: my re-implementation must reproduce every filed put return to 1e-6, or the run stops.
- (a) Exit sold only on a quote that passes the same validity test as the entry (ask above zero, bid not above ask), first such row in the four exit stamps; none = sold at zero.
- (b) Entry at stamp t+2 only. (c) Both. Reported for SPY puts and SPX puts apart, with the count of trades whose first exit row was not a valid quote.
- (d) The signals of 2 May 2022 - 29 Dec 2023 priced on BOTH SPY and SPX puts, trade by trade: SPY 2 strikes in, SPY 0.5% in, SPX 0.5% in. Means, correlation, mean difference.
- (e) Alignment per source: the parity level at stamp t against the bar close at t-1, t, t+1 (SPY: mean gap in cents; SPX: steadiness of level / close between entry and exit, in bp). The smallest gap names the true alignment.
- (f) Coverage: every vote hour by period: priced, on a quote day but not priced, not on a quote day, with the share move of each; SPY quote files by weekday and year.
- Tag: SURVIVES if under (c) the pooled mean stays above zero with score 1.5+ and the SPX mean under (a) is at least half its filed mean. Otherwise the result is marked PRICING-DEPENDENT.

## What happens after
Whatever the tags, the label stays at most "seen-data candidate" and the forward readings R1 / R3 decide. If FRAGILE, DOES NOT ADD or PRICING-DEPENDENT, that word is added to the label
in `PREREG_2026-12-08_busy-hour-rsi-down-puts_v1.md`, the review answer and the memory note, and the next test named is the one the failure points to.

## RESULT (15:18 AEST, `rdpc_result_v1.json`): tags ADDS / STURDY ENOUGH / SURVIVES. The label stays "seen-data candidate", with one new caution: it pays only in sell-off stretches.
Parity: my re-pricing reproduced all 335 filed puts exactly.

**Check 1, ADDS (shares).** Vote hours fell 72c more than busy hours without the vote in the same period, trend x VIX cell and slot (438 hours, score 4.04).
By period: 2017-18 -6c (nothing), 2019-20 +121c, 2022-23 +60c, 2024-25 +68c. Busy hours without the vote did not fall at all (-28c to +8c). So the vote is not just a label for a falling regime, except in 2017-18.

**Check 2, STURDY ENOUGH by the written tag, but thin.** 152 days. Lowest score with one day left out 1.88 (2 Nov 2022). Without April 2025: +5.02%, score 1.84. Without 2025: +3.46%, score 1.19.
SPY puts only +3.42%, score 1.10; SPX puts only +12.65%, score 2.20. Bootstrap over days: 1.6% chance the mean is zero or less; range +1.4% to +10.4%.
Per $100 of index held: +5.2 bp a trade, score 2.65 (2017-18 +2.0, 2019-20 +6.8, 2022-23 +2.2, 2024-25 +8.4 bp).

**Check 3, SURVIVES.** 
- Exit quotes: not one of the 335 exits used a crossed or empty quote. The reviewer's worry (finding 3) does not apply to these trades.
- Entry at t+2 only: SPY +2.37% (from +3.42%), SPX +12.93% (from +12.65%), pooled +5.18%, score 2.00.
- Alignment: the option-implied level at stamp t matches the bar close at t to about 1c on SPY in all three sources (11-23c one bar either side) and 0.45 bp on SPX. The stamps line up.
- SPY against SPX on the same 90 signals (May 2022 - Dec 2023): SPY 2 strikes in -1.24%, SPY 0.5% in -1.29%, SPX 0.5% in -0.83%, correlation 0.998. The two instruments are the same trade (finding 4 answered).
- Coverage (finding 5, confirmed): in 2017-18 the 38 priced hours fell 67c and the 20 hours on days with no same-day expiry ROSE 44c; in 2019-20 priced fell 122c, unpriced 75c; 2022-23 about equal.
  The quote days are the expiry calendar (Wed / Fri in 2017, Mon / Wed / Fri 2018-20, every day by 2023), so not outcome-picked, but the 2017-18 put figure sits on the lucky two-thirds.

**Where it wins and loses (the mechanism, new).** Those same 90 signals of May 2022 - Dec 2023 LOST about 1% a put on either instrument, although shares fell. The 2022-23 total of +2.85% therefore came from the 20 puts of January - April 2022.
So the put money is made in three sell-off stretches: 2020, early 2022, April 2025 (downtrend or VIX above 20). In ordinary months the hour does fall on average, but not by enough to pay for the put.
That is why two regime cells carry about 89% of the result. It is a put that pays when the fall is large, and roughly a coin toss after cost otherwise.

**Label.** Seen-data candidate; passes its bar and the three checks on data already seen; SPY leg alone a weak lean; pays in sell-off stretches only; no held-out evidence. Forward readings R1 / R3 decide.
**Next test (written before any forward trade exists):** forward readings R1 / R3 are also read split by the prior session's VIX close (above 20 / 20 or below), filed as addition 2 in `PREREG_2026-12-08_card-v3-simple-and-forward-reads_v1.md`.
Still owed to the reviewer: the feature builder behind the 1-hour RSI, the bar writers, the years behind the busy cut (finding 7).

**Addition 1 (15:29 AEST, written before the numbers; asked by the second review, item 2 finding 3 and 7).** Description from the filed `rdp_trades_v1.csv`, script `rdpf_train2_v1.py`, one run:
the 14:35 slot split by Fed-decision days (the calendar in `s3_scorecard_train2_v1.py`; years it does not cover are said) and other days; and the filed puts by stretch
(2019, 2020, Jan-Apr 2022, May-Dec 2022, 2023, 2024, 2025 to April, 2025 after April) and by prior-day VIX above / at-or-below 20, so the "sell-off" sentence is replaced by figures.

**Addition 1, result (15:31 AEST, `rdpf_result_v1.json`). The "pays only in sell-off stretches" sentence is WITHDRAWN and replaced by these figures.**
- Fed-decision days (calendar covers 2022-25 only): 5 puts, +74% each, 19% of the whole summed result. Without them: 330 puts, +4.84%, score 1.87, under the 2.0 bar.
  At 14:35: 4 Fed-day puts +95%; the other 92 puts +9.4%, score 1.60.
- By stretch: 2017-18 +2.3% (38) | 2019 +5.4% (28) | 2020 +4.2% (70) | Jan-Apr 2022 +21.3% (20) | May-Dec 2022 +5.2% (42) | 2023 -6.9% (48) | 2024 +3.8% (28) | 2025 to April +16.9% (42) | 2025 after April +16.4% (19).
  So one losing year (2023), several small positive stretches, and three large ones, one of which (2025 after April) was not a sell-off. My "-1% on May 2022 - Dec 2023" averaged a small winner and the losing year.
- Prior-day VIX above 20: 187 puts, +7.6%, score 1.96, 72% of the sum. 20 or below: 145 puts, +3.3%, score 0.84. A tilt toward high fear, not "only".
- Median SPY put price US$2.38. The commission in the code (US$1.30 a contract for the round trip, US$0.65 each way) is the rate in `TRADING_MODEL_V1.md`; my review prompt misquoted it as "each way". At US$1.30 each way the SPY leg would lose about 0.5 points more.

**Tags after the second review (`fable_out/review_rsi_puts_1208b_01.md`): each was correct by the letter and too kind.** ADDS rests on the years the vote was chosen on (2017-18: -6c) and on shares.
STURDY ENOUGH used thresholds set under numbers I already had; against the original 2.0 bar every removal fails (1.88, 1.84, 1.19, 1.10, and 1.87 without Fed days).
SURVIVES hides that the SPY leg filled one minute later scores 0.86, not even a lean. The put keeps about half of what a short in shares made on the same hours (5 bp against about 10 bp of the index).
**Label, final for today: seen-data candidate; fails its own 2.0 bar once any one support is removed; 2017-18 shows nothing; higher-fear days and a handful of Fed days carry most of it; no held-out evidence.**
