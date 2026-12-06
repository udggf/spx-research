## Audit — fair read v1 vs PREREG + Amendment 1

**Timing / look-ahead: clean.** `j = m-571` with END labels, entry `je = j+1` in the frozen exit; `at()` gives `q=(m-575)//5` / `(m-585)//15`, i.e. only candles whose end ≤ m; `five_close` correctly identifies p5 as the candle ending at m; `last_valid` carries across sessions without leaking; S3 reads `snaps[p5-1]` (pre-break state) — correct. Sides mirror correctly in S1–S4 and in all five vetoes (stretch `z>=1`, band-hold `t5==-side` + lower-band/mid, gap `gap==-side`, unclear15 symmetric). Skill `pct-(pct+alt)/2 = (pct-alt)/2` ✓; day-clustered bootstrap (ratio of day sums, 2.5th pct) ✓; pass gate matches prereg ✓.

Real problems:

1. **Trend veto has an unregistered exemption** — `if any(s in ("S1","S4") ...) and not any(s in ("S2","S3") ...) and (t5==-side or t15==-side)`. An S1+S2 signal (t5==side by construction) escapes the **15m**-against veto entirely. Prereg gives no such carve-out. *Fix:* delete the `not any(s in ("S2","S3") ...)` clause.

2. **Prior-day level arming key omits side** — `key=("r", float(r))` in `relevant()`, while side is re-assigned each minute by `side=1 if r<=price else -1`. A prior-day level armed as a ceiling (price U5 below it) stays armed after price crosses above and it flips to a floor, so S1/S4 fire on a level never armed on that side. *Fix:* `key=("r", side, float(r))` (zone keys already include side).

3. **`used` is reset every day** (`armed, used = {}, set()` inside `day_job`), but 5m swings carry across sessions. The same confirmed swing low/high can fire S2 again on a later day, violating "once per pullback". *Fix:* key `used` by the swing's flat candle index and persist it across days (or make `used` global to the run), not by float value per day.

4. **Decision window off by one** — `M_FIRST, M_LAST = 577, 931` is 09:37–15:31 (bar m ends at clock m; 570=09:30). Prereg says 09:36–15:30. *Fix:* `576, 930`.

Minor, non-blocking: `stat()` returns no `mean_bp` when n<20, so `s["mean_bp"]` would KeyError if the skill split were thin (can't happen at n≥150, but guard it); `MID.reshape(C0.shape)` rebuilt inside the band-hold loop (speed only).

**FIX FIRST** (items 1–4, then run).