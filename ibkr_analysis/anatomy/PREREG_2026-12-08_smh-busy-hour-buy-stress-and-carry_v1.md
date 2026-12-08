# Chips (SMH) busy-hour buy: stress checks, clean day count, and whether SPY carries it (written 8 Dec 2026, 21:20 AEST, before any run)

Owner, 8 Dec 2026 evening: "keep trying smh". Seen-data lead from tonight (SMH CARRIES in shares: +70c on 253; its new days +65.5c on 57). FITTED: SMH was one of six funds looked at. Each check can fail.
Shares, 2019-20 and 2022 - 19 Nov 2025, 9c. Nothing frozen is edited.

## Checks (`xs_train2_v1.py`, one run)
0. **Units.** SMH's move column against the move recomputed from SMH's own minute bars (close of t+61 minus close of t+1, in cents). Reported: ratio and correlation. If the ratio is not 1 the cents in tonight's fund file
   are restated in SMH's own cents and as % of SMH's price; the 9c cost is then also shown as 0.02% of price (SPY's cost in proportion).
1. **Clean count.** Days a year with a buy, no day twice: SPY part 4, + DIA, + SMH (no QQQ / IWM in between). SMH-ONLY trades = SMH buys on days with no SPY buy and no DIA buy.
2. **Chance.** All SMH card buys, and the SMH-only trades, each against random draws of the same number of SMH busy hours within each year (10,000 draws): p = share of draws with a mean at least as high.
3. **Years.** SMH-only trades by year (8 or more to count): positive in all counted years but at most one, with 3 or more counted.
4. **Carry.** In SMH-only hours, what SPY itself did over the same next hour (mean in SPY cents, % of hours up). This says whether a SPY call could carry the trade (SPY quotes are on hand; SMH option quotes are not).
Reading, written first: SMH-ONLY HOLDS if its mean is above zero in both periods, check 2's p for SMH-only is at or under 0.05, and check 3 passes. WORTH PRICING AS SPY CALLS if also SPY rose in 55% or more of those hours with a mean above +20c.
Otherwise the SMH lead is lowered to "re-trades SPY's days" and no quote pull is proposed.

## RESULT (8 Dec 2026, 21:21 AEST, one run, `xs_result_v1.json`): LOWERED. SMH re-trades SPY's days; its own days do not hold.

1. **Clean count (2019-2025):** SPY part 4 31.2 days a year, + DIA 12.8 new, + SMH 12.6 new = 56.7 days a year with a buy somewhere. That is a count of signals, not of days that pay.
2. **Chance.** All SMH buys against random SMH busy hours: p = 0.003 (the card does carry in SMH). **SMH-only trades: p = 0.22.**
3. **SMH-only (no SPY or DIA buy that day): 92 trades, +30.9c, 55% right, score 0.66.** 2019-20 -45.4c (22), 2022-25 +54.8c (70). By year +13 / -86 / +134 / -126 / -146 / +288c: 3 of 6. FAILS.
   The days SMH shares with SPY or DIA: 161 trades, +92.3c, both periods positive. All of SMH's result sits there.
4. **Carry.** In the 92 SMH-only hours SPY's own next hour was +23c with 55% up: at the bar's edge, and moot since check 3 failed.
- Mechanism: when chips, the Dow and SPY all turn up in the same busy hour it is one market-wide event, and it pays whichever fund you read it on. When only chips signals, it is a chip-sector wiggle and the card's
  index logic does not apply. Same finding as QQQ and Russell 2000 earlier tonight, and as the DIA-only hours priced as SPY calls this afternoon (+4.9%, score 0.85).
- **Standing conclusion on "more funds": they do not add paying days.** The signal is a market-wide event that SPY already catches. No quote pull is proposed for SMH.

**0. Units: a fault found in tonight's and this morning's fund figures.** SMH's move column is 3.13 times SMH's own cents (correlation 0.96, not 1). The fund files carry prices re-scaled to a common level, so every
"cents" figure quoted for DIA, QQQ, IWM, SMH, GLD and the rest is in scaled cents, not the fund's own. Signs, win rates, scores, p-values and year counts are unaffected (a scale does not change them), but:
the 9c cost was charged in scaled cents (lighter than intended on a cheaper fund), and "DIA +82c" in this morning's files and in the DIA paper record's description is not DIA's own cents.
In SMH's own cents the SMH-only trades made +7c after 9c. To do: measure DIA's scale and restate the DIA record's headline in DIA cents and % (the recorder's rule and parity are not affected; it is frozen).
The correlation of 0.96 (not 1) also needs explaining before any fund figure is quoted again.

**Next:** (1) DIA unit check and restatement; (2) more days from the down side instead of more funds: a put rule from the two steadiest down votes (1-hour RSI and daily Bollinger turning low together), stress checks in the bar; (3) 09:00 hand-check.
