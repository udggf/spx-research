# PREREG: the public "price action indicator" zones, each idea assessed on its own (v1)

Written 8 Dec 2026 23:01 AEST, before any number. Owner sent github.com/manthenamahendravarma-IO/pine-price-action-indicator and said:
"No dont map those just to busy hour these are ideas assessed individually". So: no busy-hour condition, no 60-minute clock, no tie to the
put candidate. Each zone type is traded the way the indicator's own "level accuracy analyzer" scores it: first tap of the zone, fixed
target and stop at 3 to 1. Source read: price_action_indicator.pine (2,230 lines). Rules re-coded, code not copied.
Label: IDEA / SCREEN on seen years. A PASS is a lead for a separately filed second step.

## What is re-coded (default settings, ISS scenario 1)
Trend / phase machine, change of character (CHOCH), break of structure (BOS), the ISS machine, and the zones they create: TJL1, TJL2 (after a
BOS), SBR / RBS, DT / DB, QML (after a CHOCH), ISS 4, and the "D-CHOCH" promoted zones. Zone = wick-to-body of the source candle. A zone is
tapped when a later bar's range touches it; only the first tap counts; zones deleted by the indicator before a tap never trade.
Declared changes: (1) TJL2 direction follows its label (BUY TJL2 buys; the source's analyzer scores it the other way round, which reads as
a slip). (2) The analyzer's 150 / 50 "pips" are a forex size; here target = 3 x ATR(14) of the bar size from entry, stop = 1 x ATR(14) beyond
the tap bar's extreme. (3) Bars are regular-session only, continuous across days within each period.

## Trade, fixed
SPY 2017-18, 2019-20, 10 Jan 2022 - 19 Nov 2025 (holdout guard on). Bar sizes 5 and 15 minutes. Entry at the close of the 1-minute bar after
the tap bar closes. Exits read on 1-minute bars; target and stop in the same minute counts as the stop; a gap through the stop fills at the open.
Form A "as designed": target or stop, no clock, closed after 5 sessions if neither. Form B "same day": entries 09:35-15:00, flat at 15:55.
Cents per US$680 share (68c = 0.1%), 9c cost.

## Reading: 18 zone-and-side ideas x 2 bar sizes x 2 forms = 72 tries
PASS: 60+ trades, after cost above zero in each period, day-unit score 2.5+. LEAN: above zero in each period, score 1.5+. TOO FEW: under 60.
Also reported: win rate against the 25% a 3-to-1 coin flip gives, all zones pooled, and the same entries with the side flipped (control:
flipped must not also pass). Expectation written first: win rates near 25%, no PASS.

## Files
`paz_train2_v1.py` (one run; refuses if `paz_result_v1.json` exists; result read-only).

## RESULT (8 Dec 23:03 AEST, one run): 0 PASS, 0 LEAN, 64 NO, 8 TOO FEW (of 72). No flipped idea passes either.
All zones pooled, as coded: 5-minute bars -18.2c a trade as designed (10,580 trades, target 34% / stop 66%) and -11.1c same-day;
15-minute bars -45.5c as designed (3,768 trades, target 32% / stop 68%) and -18.5c same-day. Every period negative in all four.
Best single ideas are noise-sized: BUY QML 5-minute same-day +11.7c (362 trades, score 0.79, 2022-25 -4.6c); D-CHOCH QML sell 5-minute
+17.6c (125, score 0.68, 2019-20 -43c). Worst: SELL TJL1 5-minute -38.2c (1,311, score -4.69), DT sell 15-minute -69.1c, DB buy 15-minute -91.5c.
Mechanism: the stop sits one ATR beyond the tap bar, the target three ATR from entry, so a zone must hold clearly more than a third of the
time to pay; zones hold 28-36% of the time, which is what a random entry with that target and stop gives. On 15-minute bars the same
entries FLIPPED make +11.8c same-day (score 1.54; RBS flipped +58.9c, DB flipped +67.1c, DT flipped +39.5c): price goes through these zones a
little more often than it turns at them. That is not a pass (2017-18 -1.8c, and it is a control row), but it is the same direction as every
other result today: on SPY inside the day, going with the move beats fading it.
