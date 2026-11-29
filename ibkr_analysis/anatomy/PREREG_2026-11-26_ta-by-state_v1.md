# Does classic TA work better in some market states? (plan fixed before results)

Filed 2026-11-26 16:48 AEST (clock-read: 06:47 UTC), BEFORE any result. Owner, 26 Nov 2026: "Keep trying!". Research, not advice.
Follows `PREREG_2026-11-26_ta-by-time_v1.md` (clock / weekday / VIX / month timing: 23.1% held vs luck 11.1% / 95th 18.8%). Same 49
indicators, same select-on-2016-19 / hold-in-2020-23-AND-2024-25 rule, same placebo (30 draws), same pass rule; only the conditions change.
This is one more look at 2024-25.

## Market states (fixed; all known at the decision minute)
- daily trend: previous close above / below its 200-day EMA; above / below its 50-day EMA;
- yesterday's range vs its 20-day average range: narrow (< 0.7x), normal, wide (> 1.3x);
- opening gap vs yesterday's close: up > +0.3%, down < -0.3%, flat;
- today's range so far vs the 20-day average daily range: small (< 0.5x), medium, large (> 1.0x);
- VIX over the last 5 closes: rising (> +10%), falling (< -10%), flat;
- yesterday's SPY close-to-close: up > +0.5%, down < -0.5%, flat;
- and "all moments". 20 conditions x 49 indicators x 3 horizons.

---

## RESULT (26 Nov 2026 16:52 AEST, clock-read 06:51 UTC; train2 `~/mm/route4`, `ta_by_state_v1.py` -> `optB_out_v1\ta_by_state_v1.json`): PASSES THE FAMILY RULE
Conditioned cells: 743 checkable, **167 held = 22.5%; placebo mean 10.5%, 95th 19.8%.** All moments: 7 checkable, 1 held.
Where it held (checkable / held): **below 200-day EMA 78 / 42**, **below 50-day EMA 91 / 38**, gap up 32 / 15, gap down 109 / 18,
range so far large 21 / 9, VIX falling 5d 54 / 12, yesterday flat 16 / 7. Nothing: above 200 / 50-day EMA (9 / 1, 12 / 1),
yesterday narrow range 30 / 0, flat open 39 / 0, VIX flat 11 / 0, yesterday down 64 / 2.
- **Below the 200-day (or 50-day) EMA, to 15:55:** price strong on 5m-1h bars (EMA stack, RSI, %B, CCI) -> SPY more often keeps going
  up to the close, weak -> keeps going down: EMA stack 5m 0.562 / 0.557 / 0.543 (108 / 291 / 38 days below the 200-day);
  RSI14 15m 0.554 / 0.582 / 0.540.
- **Large range so far, to 15:55:** the daily %B / RSI / 10-day change point the same way as the close (0.535-0.573, 323 / 330 / 170 days).
**Reading, with the TA-by-time result:** one theme. In stressed markets (VIX 20-25, below the long averages, wide days) the intraday
trend carries into the close; in calm, up-trending markets TA says nothing. Below-200-day days are the 18% of days no playbook covered.
