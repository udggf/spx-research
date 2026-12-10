# Down side: busy hour with the 1-hour RSI vote down, as single puts at real quotes (written 8 Dec 2026, 15:03 AEST, before any number)

Owner, 8 Dec 2026: "Go all approved jeep working under imrpovement after failure analysis until i am abcj". Free: quotes on train2. One run (`rdp_train2_v1.py`).

## Where it comes from (and its weakness)

The card diagnosis of today (description, seen years): in busy hours the vote "1-hour RSI turns low" was followed by a falling hour in all four periods
(-29 / -108 / -44 / -81c on 441 hours), while the card's whole sell side failed because another down vote (hourly candle turn) flipped sign after 2020.
Weakness: the RSI vote was chosen for the card because it worked on 2019-2025; only 2017-18 is kept back for it (58 hours). Its hours have never been priced as
puts on their own (the calm-market puts of this morning, net <= -3 in a calm uptrend, overlap in part and are marked).

## Rule (one main reading)

At 10:35 ... 14:35: the hour is busy (SPY's filed cut) AND the vote "N2 RSI 1-hour turns low" is down. Buy one same-day put, hold 60 minutes, no stop:
- 2017-18, 2019-20, 10 Jan 2022 - 29 Dec 2023: SPY put 2 strikes in the money, first valid ask in t+1..t+3, first bid in t+61..t+64, commission in
  (`hbp_train2_v1.day`, the filed put pricing, unchanged). Half days out.
- 2 Jan 2024 - 19 Nov 2025: SPX put about 0.5% in the money (`sfo_train2_v1.one`, leg ITM_P, 60-minute exit). An SPX percent was an SPY percent on calls (0.996).
The card's net plays no part. 2021 and 20 Nov 2025 onward are not read.

## Words (fixed now)

**PASS**: 60 or more priced puts, mean above zero in every period with 10 or more puts, pooled day-unit score >= 2.0. **LEAN**: pooled mean above zero, positive in at
least three of the four periods, score >= 1.0. Otherwise **FAIL**. Under 40 priced: **TOO FEW**.
Shown beside, no verdict: only hours with no up vote at all; RSI down together with one of the two other steady down votes (bigger chart stretched low, daily Bollinger
low); by slot, year, trend x VIX; SPY-down against SPY-up hours and the size of win and loss; puts priced before against never priced; the at-the-money put.

My expectation, written first: a LEAN, +2% to +8% a put. Shares say -70c an hour, about the size of the buy side, and falling hours move further than rising ones.
A PASS would be a candidate for a forward paper reading from the stored rows (own rule first); nothing joins Model V1 from this run.

## RESULT (8 Dec 2026, 15:04 AEST, one run, `rdp_result_v1.json`, trades in `rdp_trades_v1.csv` on train2)

**PASS by the written bar. A candidate, not a finding (see the cautions).**
- 335 puts (49 a year): **+5.87% a trade**, 51% winners, median +1.0%, day-unit score 2.13. At-the-money put +8.41%.
- Periods: 2017-18 +2.25% (38, SPY), 2019-20 +4.52% (98), 2022-23 +2.85% (110), 2024-25 +12.65% (89, SPX). All four positive.
- Years: 2018 +3.3, 2019 +5.4, 2020 +4.2, 2022 +10.4, **2023 -6.9 (48)**, 2024 +3.8, 2025 +16.7.
- SPY fell in 59% of the hours; a falling hour paid +37.0%, a rising hour cost -38.0%. Shares sold: +69c a trade after cost.

**Where it won and lost.**
- Slots: 11:35 +10.6% (42), 12:35 +5.1% (79), 14:35 +13.0% (96); 10:35 flat (37) and 13:35 -1.6% (81).
- Regime (2017-2023 only): below the 200-day with VIX over 20: +8.7% (121); above the 200-day with VIX at or under 20: +1.7% (85);
  **above the 200-day with VIX over 20: -8.9% (37)**, the rebound regime. 2024-25: VIX over 20 +24.3% (29), at or under 20 +6.3% (57).
- With no up vote on the card at the same time: +9.04% (212, score 2.59, 61% down-hours). With an up vote also showing: +0.4% (123): when the card is split, no edge.
- RSI down together with another steady down vote +6.7% (161); RSI down alone +5.1% (174): the RSI vote carries it by itself.
- Puts never priced before +5.4% (131); those inside this morning's calm-puts file +6.2% (204).

**Cautions.**
- The RSI vote was chosen for the card because it worked on 2019-2025, and the busy-hour gate was found on the same years. Only 2017-18 is kept back for this
  vote: 38 puts, +2.25%. That is the right sign and thin.
- 51% winners and a median of +1%: the mean is carried by large falls (best +340%). One bad year in seven (2023).
- One reading, one run; the "no up vote" split was seen after the run and is description.
- The code has not had an independent read. Until it has, this is not to be called confirmed.

Next: an independent read of `rdp_train2_v1.py`; a forward paper reading of the same rule on shares from the stored forward rows (no new recorder, no cost);
forward put quotes would need the owner's yes (his US$10 was for calls on part 4 and DIA hours).

**Label after the independent review and its checks (15:18 AEST).** Seen-data candidate, not more. PASS by the letter of a bar that was easy to meet (the share move was already seen; 204 of 246 SPY puts already priced; the 42 new SPY puts lost about 10%).
SPY leg alone: weak lean (+3.4%, score 1.1). The profit sits in sell-off stretches (2020, January - April 2022, April 2025); the 90 puts of May 2022 - Dec 2023 lost about 1%.
The lines "the RSI vote carries it by itself", "one bad year in seven", "puts never priced before +5.4%" and "only 2017-18 is kept back" are withdrawn. Details: `REVIEW_RESPONSE_2026-12-08_rsi-down-puts-and-option-book_v1.md`, `PREREG_2026-12-08_rsi-down-puts-review-checks_v1.md`.
