# Busy-hour buy on more funds: gold, bonds, sectors; and the day count with QQQ / IWM / DIA (written 8 Dec 2026, 21:07 AEST, before any run)

Owner, 8 Dec 2026 evening: "keep trying to find more days DIA is good if we can add. qqq? russell 2000 gold?"
Already read this morning at 1 point (`PREREG_2026-12-08_busy-hour-buy-other-funds_v1.md`): DIA CARRIES (+82c, 278 trades), QQQ LEANS (+57c, 241, score 1.64), IWM (Russell 2000) LEANS (+40c, 276, 1.16).
Not yet read: gold and the other funds whose minute bars are on hand. IDEA, seen years (2019-20, 2022 - 19 Nov 2025), shares, 9c. Nothing frozen is edited; Model V1 is not changed.

## Rule (`xg_train2_v1.py`, one run; the method of `xf_train2_v1.py`, imported)
- New funds: GLD (gold), TLT (long bonds), XLK (technology), SMH (chips), XLE (energy), XLF (banks). Feature files built first by the A16 prep, as for DIA (market bars only).
- The frozen card read on each fund's own chart, SPY's points fitted without the tested period, no refit; busy = the fund's own top third of last-hour swing per slot; buy at 1 point or more (the bar part 4 trades now);
  close of t+1 to t+61, less 9c. Cost note: 9c is SPY's share cost; for a lower-priced fund it is harsh, so each result is also shown as % of price.
- Words (this morning's, plus tonight's year rule): CARRIES = both periods positive, 60+ trades, day-unit score 2.0+, AND positive in all years with 10+ trades but at most one.
  LEANS = both periods positive and score 1.0+. NO otherwise. Baseline printed: every busy hour, no card.
- Six new readings; chance gives about 0.1 CARRIES and 0.6 LEANS if the card says nothing there.
- **Day count (counts only):** days a year with a buy, no day twice, added in this order: SPY (part 4), DIA, then each fund worded CARRIES or LEANS (QQQ, IWM and any new one), with each step's NEW days and what the new days alone made.
- Not decided here: which fund's options would carry the trade. Same-day expiries exist every day for SPY, QQQ and IWM; for the others the nearest expiry may be days away, and this morning a longer expiry halved wins and losses alike.
