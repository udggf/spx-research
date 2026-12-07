# Stronger votes for the scorecard: a screen of the TA / trend measures already built (7 Dec 2026, written before any number)

Owner, 7 Dec 2026, after the 2017-2018 read: "we will have to look for stronger votes. we tested so many ta trend, time to use them".

**What is screened.** The 46 context measures and 12 one-minute measures the feature builder (`ag_a12_prep_train2_v1.py`, unchanged) already computes
at every 5-minute decision (09:45-15:40): Bollinger position on 15m / 30m / 1h / 4h / daily and the count of bigger charts stretched low / high;
slopes 1 / 5 / 15 / 30 min; RSI 15m / 1h / daily; MACD 15m / 1h; speed and acceleration; reversal-candle scores 1m / 15m / 1h; failed pushes;
mid-band holds; daily EMA stack 8/20/60/120/250; hourly average slope and price against it; the day's and the 4-hour push and tails; hourly turn;
NEW0 1h / 4h; distance to support / resistance; band width; VIX and its 5-day change; gap; and per 1-minute bar: body, wicks, body size, volume,
1-min and 100-min Bollinger position, RSI(6), MACD, price against VWAP and the 20-min average, range. Time of day is not a candidate. The eight
votes of the 2 Dec scorecard and its first 2+ signal are put through the same measure for comparison.

**States (no tuning).** A measure with more than 6 distinct values gets two states: HIGH = top third, LOW = bottom third, the cut-offs taken from
the 2022-2025 rows and used unchanged on the other periods. A measure with 6 or fewer values: HIGH = above zero, LOW = below zero.

**How a state is judged: as it would be traded.** One trade a day: the FIRST decision of the day at which the state holds; in at the close of the next
minute; out at the 15:55 close; SPY shares, in cents per $680 (the units of every earlier test). The figure is the EXCESS: the move minus the average
move from that same minute over all days of that period, so a state gets no credit for the market's own drift or for the time of day.

**Periods, each judged alone:** 10 Jan 2022 - 19 Nov 2025; 2 Jan 2019 - 22 Dec 2020; 3 Jan 2017 - 31 Dec 2018 (inputs rebuilt from the other
vendor's bars, `sfz/`). All three are seen years for the present scorecard; none has been looked at for these candidate states.

**Pass rule (fixed now).** A state PASSES as an up vote if its mean excess is above zero in each of the three periods, it has at least 40 trades in
each, and the pooled t is 3.3 or more (about 105 states are tried; 3.3 keeps the expected number of chance passes near 0.1). As a down vote: the
mirror. Pooled t between 2.5 and 3.3 with the same sign in all three periods is written LEAN: recorded, not used.

**What a pass is and is not.** A pass is a candidate vote that showed the same thing in three separate periods. It is still chosen on the past: a
new card built from passes is judged only on new days (paper recorder), and its option result is costed on real quotes before anyone calls it a
trade. No reserved day is read (`holdout_2021` guards). Expected: 0 to 3 passes; most single measures have failed before in this project.

Script `svs_train2_v1.py` (not reviewed: a screen; a card built from it is reviewed before it is frozen). Result `svs_result_v1.json`.
