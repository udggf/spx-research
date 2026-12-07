# PREREG: the calm-uptrend busy-hour sell as single SPY puts at real quotes (written 8 Dec 2026 ~08:29 AEST, before any number)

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
