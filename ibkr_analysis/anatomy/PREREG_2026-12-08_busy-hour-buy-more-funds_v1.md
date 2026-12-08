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

## RESULT (8 Dec 2026, 21:18 AEST, one run, `xg_result_v1.json`). Seen years 2019-20 and 2022 - 19 Nov 2025, shares, after 9c, 1 point, own busy cut.

**New funds.**
- **Gold (GLD): NO.** 418 trades, -7.0c, 49% right; negative in both periods; 2 of 6 years positive. No better than buying every busy hour (-5.0c).
- **Long bonds (TLT): NO.** 327, -4.1c, both periods negative.
- **Technology (XLK): NO.** +27.6c (258) but score 0.81 and 2 of 6 years positive (2025 +310c carries it; 2024 -124c).
- **Energy (XLE): NO.** 2019-20 -17c, 2022-25 +62c. **Banks (XLF): NO.** 2019-20 +54c, 2022-25 -31c.
- **Chips (SMH): CARRIES by the written words.** 253 trades, +70.0c, 60% right, score 2.05; periods +61c / +77c; 5 of 6 years positive (2024 -27c). Every slot positive. One CARRIES in six readings where chance gives 0.1.
- Mechanism: the card reads stock-index behaviour (a dip bought in an index that is being accumulated). It carries to funds that ARE the stock index or its engine (DIA, chips) and says nothing
  in assets that move on other things (gold, bonds), nor in narrow sectors where one period's regime dominates (energy, banks).

**Day count, no day twice (2019-2025 window, 5.86 years; counts and what the NEW days alone made).**
- SPY part 4: 31.2 days a year (this window includes 2020; the 2022-25 count filed earlier is 21.8).
- + DIA: 12.8 new days a year; the new days alone: 92 trades, **+40.0c, score 0.72**. Running total 44.0.
- + QQQ: 8.0 new days; new days alone **-4.7c** (60 trades). + IWM (Russell 2000): 11.9 new days; new days alone **-21.2c** (102).
- + SMH: 8.7 new days after all of the above; new days alone **+65.5c** (57 trades, score 1.05).
- **Reading: QQQ and IWM add no days.** Their lean is the days SPY also signals; on days only they signal, the buy makes nothing or loses. DIA's own new days are weak (+40c, score 0.72), in line with this
  afternoon's priced result (DIA-only hours as SPY calls: +4.9%, score 0.85, FAIL). SMH's new days are the best of the four but only 57 trades.
- So the honest count of days that pay is still SPY's own, plus a thin maybe from DIA and chips. More funds mostly re-trade SPY's days.

**Fault in my printout:** the "% of price" column is not usable (it averages a ratio against a price series whose unit I did not verify against the move column: banks shows +1.4% an hour, which cannot be).
No statement above uses it. The cents column is the same one this morning's fund test used.

**Next:** SMH and DIA new days counted without QQQ / IWM in between; then an ESTIMATE of the call result for SMH-only hours from the SPY move-to-option relation (labelled estimate), before any amount is asked for real quotes.
