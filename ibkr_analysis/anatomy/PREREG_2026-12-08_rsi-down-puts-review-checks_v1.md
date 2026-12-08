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
