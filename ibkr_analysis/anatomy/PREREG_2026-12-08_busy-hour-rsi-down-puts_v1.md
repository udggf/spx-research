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
