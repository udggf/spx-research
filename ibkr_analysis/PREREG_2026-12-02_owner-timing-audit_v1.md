# PREREG: the owner's entry timing, exit timing and side, measured separately on real SPX option quotes

**Written 19:45 AEST, 2 Dec 2026, by Claude (0DTE session), BEFORE the run. LOCAL ONLY: the trade record never leaves the laptop; the output holds aggregates only.** Owner: "I mean, sure" to running this audit, which is step 1 of the research document he pasted the same evening (`anatomy\RESEARCH_owner_2026-12-02_sceptical-assessment-representations_v1.md`).

## 1. Question and why
Every attempt to copy the owner's trading assumes some part of it is worth copying. The document's first step is to measure three parts apart: when he enters, when he exits, and which side he takes. If the timing does not beat costs on the trades already recorded, copying work stops.

## 2. Nearest earlier work, and what differs
- `PREREG_2026-11-27_owner-entry-edge_v1.md`: his entries against random minutes, on the SPY move (not options): no direction edge after the fill; the apparent edge was the part of the entry minute before his fill.
- `PREREG_2026-11-27_owner-exit-style_v1.md`: fixed exits on a SPY option stand-in for 75 trades; the stand-in failed its validity check; every rule lost.
- The A-line's step zero and A10 (his rules as code; his exits): moment about +5 cents against random minutes, side about -4.
- **Different here:** his real SPXW round trips (the fill-cost study matched 581), real SPXW one-minute quotes (`exit_style_data\spx01dte_atm2pct_v1`), and all three measurements in one paired design on option prices.

## 3. Method
- Round trips: long SPXW options from `moomoo_records\moomoo_deals_v2.csv`, split by `moomoo_trips.split_trips`, closed, as in the fill-cost study. Calm / emotional markers unchanged from that plan.
- One pricing for everything: buy at the ask at the END of the entry minute (so the part of the minute before his fill does not count for him), sell at the bid at the END of the exit minute, $2.60 commission, an empty bid is $0. Results in % of the entry premium.
- **Entry timing lift** = his minutes minus the mean of the same contract entered 5, 10 and 15 minutes earlier and later with the same holding time (at least three of the six must be priced).
- **Exit timing lift** = his exit minus a fixed exit 5, 15 and 30 minutes after the entry, and minus holding to 15:55. The 15-minute exit is the reference.
- **Side lift** = his contract minus the opposite side at the strike mirrored through the level implied by put-call parity, same minutes.
- Statistics: mean and day-clustered t. Shown for all trips, calm, emotional, held under 5 minutes, held 5 minutes or more. His real result from his own fills is shown beside the quote-priced base, with a validity line (rank correlation and same-sign share for trips held 2 minutes or more).

## 4. Reading rule (fixed now, on all priced round trips)
- A part shows value if its lift is above zero with t of at least 2.0.
- **GATE: PASS** only if the quote-priced net result at his own minutes is above zero AND entry timing or exit timing shows value. Otherwise **STOP: no further work on copying his trades from this record.**

## 5. Limits, stated first
- Quotes are one a minute, and his quickest trades open and close inside a minute or two. Pricing at the end of the minute removes whatever he gains inside the minute, which the 27 Nov study said is where his winning trades come from. So the quote-priced base will sit below his real result; the gate is about what a rule that acts on completed minutes could copy, not about his own hands.
- Trips whose contract is outside the quote band (further than 2% from the 09:30 level) are dropped and counted.
- No independent review of the script (it follows the fill-cost script's loaders); the validity line is the check.

## 6. Expected, written first
Entry timing: not shown. Exit timing: positive against the fixed exits, perhaps shown. Side: not shown. Quote-priced base: below zero. GATE: STOP, about 4 in 5.

## RESULT (19:46 AEST, 2 Dec 2026, one local run; `owner_timing_audit_v1.out`, not in git): GATE = STOP. Every part is a little better than the alternative, none is shown, and the whole is about zero
- **Priced:** 494 of 546 SPXW long round trips on 87 days, 3 Apr 2025 to 18 Nov 2025 (47 contracts outside the quote band, 5 with no quote at his minutes). **Validity is good:** for trips held 2 minutes or more the quote-priced result ranks his real result at 0.91 and has the same sign on 87%.
- **All priced round trips, % of the entry premium a trade (day-clustered t):**
  | Measure | Mean | t |
  |---|---|---|
  | His real result from his own fills, before commission | +0.65% | 0.59 |
  | The same trades priced on end-of-minute quotes | -0.07% | -0.06 |
  | Entry timing lift (against 5 to 15 minutes earlier or later) | +1.34% | 1.43 |
  | Exit timing lift against a 5-minute exit | +1.77% | 1.89 |
  | Exit timing lift against a 15-minute exit (the reference) | +1.29% | 0.91 |
  | Exit timing lift against a 30-minute exit | +3.38% | 1.46 |
  | Exit timing lift against holding to 15:55 | -3.81% | -0.31 |
  | Side lift (against the opposite side) | +4.19% | 1.96 |
- **By the rule:** entry timing NOT SHOWN, exit timing NOT SHOWN, side NOT SHOWN (1.96 against a bar of 2.0), quote-priced net result not above zero. **GATE: STOP.**
- **Plain reading:** his entries, his exits and his side are each 1% to 4% of premium better than the alternative, which is about the size of what a round trip costs (the fill-cost study put the full spread at 1.8% of premium). What is left is zero: +0.65% a trade on his own fills before commission, on 494 trades. A perfect copy of these trades would earn about nothing, and no copy is perfect.
- **Not what the research document assumed:** it took "timing has value, side does not" as given. Here the side has the largest lift (+4.2%) and the timing lifts are smaller. None is firm.
- **Groups:** calm trades (204) are not better than emotional ones (290) on the base (-0.68% against +0.36%). Trades held 5 minutes or more show his exit beating a 5-minute exit (+4.67%, t 2.32), one of 25 group readings, so not a finding.
- **Consequence:** no further work on copying his trades from this record: neither the screener of the first document nor the recipe of the second is built.
