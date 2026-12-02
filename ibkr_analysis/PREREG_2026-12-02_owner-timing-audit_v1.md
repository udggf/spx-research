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
