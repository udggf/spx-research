# PREREG: the calm-uptrend busy-hour sell as single SPY puts at real quotes (written 8 Dec 2026 ~08:25 AEST, before any number)

Owner, 8 Dec 2026: "Tge regime filter" (go on with it). Follows `PREREG_2026-12-08_hourly-busy-sell-by-regime_v1.md`.

## Rule, fixed now
- Signal: busy hour (rv60 above the frozen cutoff) AND card net <= -3 AND SPY's previous close above its 200-day average AND the previous
  VIX close at or under 20. Beside it, no bar: the same sell in the other regime (everything else), to show what the filter removes.
- Option: single SPY put expiring the same day, priced as the reviewed call test mirrored: level by parity at the decision minute; strike =
  nearest to the level, PLUS $2 (in the money); first valid ask in t+1..t+3; first bid in t+61..t+64 (missing or zero = $0, reported
  beside); commission `C.COMM`. At-the-money put beside.
- Days: quote days on file, 2017-18, 2019-20, 10 Jan 2022 - 29 Dec 2023, half days dropped. 2021 closed. 2024-25 not priced (no quotes).

## Bars (in-the-money put, % of price paid, the filtered form)
- HOLDS: mean > 0 in each of the three periods and pooled day-unit score >= 2.0.
- WEAK: mean > 0 in each period, score >= 1.0. DOES NOT PAY: anything else.
This is NOT a clean pass even if it holds: the regime rule was chosen after seeing these periods in shares. It decides only whether the
form is worth a forward record.

## What follows
- HOLDS or WEAK: recorded forward beside U2 in the new record's own files.
- DOES NOT PAY: the sell side is dropped from the forward record; where it lost is written here.

## RESULT (8 Dec 2026 ~08:25 AEST, one run, `hbp_result_v1.json`, trades in train2 `hbp_trades_v1.csv`): DOES NOT PAY (by the written bar)
In-the-money SPY put held one hour, real ask in / real bid out, commission included:
- Calm uptrend (the filtered form): 86 puts on 45 days, +4.25% a trade, 52% winners, median +2.0%, score 0.92 (WEAK needed 1.0).
  Periods +2.43% (18) / +1.66% (35) / +7.98% (33): positive in all three, but small in two. Shares on the same trades +38.7c.
  Slots: 10:35 +25.9% (7), 11:35 -1.7% (12), 12:35 +4.8% (20), 13:35 -8.4% (24, only 29% winners), 14:35 +13.4% (23).
  SPY down in the hour +30.0% (52); SPY up -35.2% (34).
- The rest (fear / below the 200-day): 152 puts, +5.08%, score 1.26; 2018 -1.3% (23), 2020 +3.9% (60), 2022 +11.5% (61), 2023 -16.2% (8).
- Why it does not pay enough: the direction is right only 52-57% of the time on the sell side (the buy side is 66%), and a put costs about
  2.3% in spread plus an hour of decay. A +38c share edge is about +4% on a $222 put before those costs bite on the 48% of losers. The
  13:35 slot loses in both regimes.
- By the rule written above, the sell side is NOT added to the forward record. It stays a described lead (positive in every period, in
  shares and in puts, never strong enough).
- Next: the forward paper record for U2 (buy at 2 points after a busy hour, in-the-money call), own files.
