## BLOCKING

**1. Ceiling (put) returns have the wrong sign — L79 + L90/91 (`outcome(cc, …, 1, …)`).**
Mirroring flips prices, not *relative* returns: `(-c_end)/(-c_entry) - 1 == c_end/c_entry - 1`. Passing `side=1` with `cc=-c` therefore records the **long** SPY move for every ceiling trade.
Ex: ceiling 400, entry c=400, exit c=399 → put should be **+25 bp**, code records **−25 bp**. Half the pooled primary sample is sign-inverted (and `rand_30` at L93 uses `side*c`, correctly, so the control gap is fabricated).
Fix: compute on raw `c` with direction `side` and level `side*F` (stop test `side*close < side*F - tol`), or keep mirrored inputs and multiply the result by `side`.

**2. Break trade sign wrong for ceilings — L92.** `-(cc[…]/cc[…]-1)` = −(raw return) for *both* sides. A broken ceiling is a **call**; code scores it as a put. Fix: `-side * (c[end]/c[entry]-1)*1e4` on raw `c`.

**3. Extra, unplanned test filter — L46 (`kl <= min(p[3] for p in prev)`).** The plan's test is level proximity + hold + rebound, "no wick rule". Requiring a low below the previous two candles' lows is a new fitted condition that deletes most tests. Ex: floor 100, tol 0.2; candles lows 100.05, 100.10, 100.08 all hold and rebound — only the first is a candidate, so no floor is ever formed. Fix: make every complete candle a candidate; apply the level/hold tests at match time.

**4. The "it holds" condition is never checked — L39–44.** No `clow >= F - tol` and no `close > F - tol` anywhere; matching is only `abs(low_i - low_j) <= tol`. Ex: F≈100, tol 0.2; candle low 99.9 **close 99.5** (closed below the level), next candle close 99.6 > 99.5 → counted as a holding test and can build a floor. Fix: when confirming, require candidate close > F−tol and low ≥ F−tol (F = min low of the pair), for both tests.

**5. "Third visit" does not require price to come back — L52.** Search starts at `est+1` with no departure condition, so a bar still sitting at the level right after the rebound counts as the third visit. Ex: F=100, tol 0.2, rebound candle closes 100.10 at 10:30; bar 10:31 low 100.15 → entry A at 10:31, same visit. Meanwhile the control is required to wait 15 min (L54). Fix: require a 5-min close above `F+tol` (mirrored for ceilings) after `est` before scanning, identically for third visit and first touch.

**6. First-touch control is contaminated by the primary trades — L44/L48/L52.** The first test of every floor is also pushed to `singles`, and its touch scan runs to 15:00 without stopping at the second test. Ex: test₁ 10:00, test₂ 10:30 (floor), touch 11:00 → the *same* trade appears in `P` and in `F_`, so the "+3 bp vs first touch" gate is measured against itself. Fix: emit a "first" event only for levels never mated, and bound its touch scan by the second test's candle.

**7. `break` kills the break trade — L59–64.** The B loop `break`s as soon as a bullish close appears, so `brk` is non-None only when the break precedes *any* qualifying B candle. `break_trade_30` is thus a selected subsample, not "a 5-min close below F−tol at the third visit". Also the scan window runs to 15:05, not "at the third visit". Fix: separate independent scans; restrict the break scan to the third-visit window.

**8. Planted-effect check is vacuous — L107.** `P["A_30"] += 0.3*std` adds a constant to the *result column*; it cannot detect look-ahead, sign errors, or exit bugs, and is guaranteed to "find" the effect. Plan: plant in prices in a copy. Fix: add +0.3 sd to `c/h/l/o` after each real third visit, re-run `detect`+`outcome`, and compare. (Also L108 writes `T`, which contains no plant, to `tt_trades_plant.parquet`.)

## MINOR

- **L57:** B/B15/B20 may enter at 15:05 (`LAST_ENTRY+5`), violating "entries by 15:00"; and `k[0] == touch` treats the candle *containing* the touch as "after" it. Use `k[0] > touch` and `k[0] <= LAST_ENTRY`.
- **L72:** `end = min(entry+hold, 959)` silently shortens 60-min holds for late entries (15:00 entry → 59 min). Drop or flag those trades instead.
- **L52:** touch is `l <= F+tol` only; a gap to `F−5·tol` counts as a "touch" and buys a call. Plan says "within tol" — add `l >= F−tol` or log these separately.
- **L92–93:** no `isfinite` guard on `brk_30`/`rand_30`; a missing bar at the random minute yields NaN/inf. Reuse `outcome`'s checks.
- **L93:** random control has no stop, so "same exits" isn't met; state this or apply an equivalent time-only exit to A for the comparison.
- **L35/41/43:** `tol` is the value at confirmation time and is frozen for the floor's life; mate matching with a drifting tol allows level chain-drift across tests. Freeze tol at the first test or document.
- **L99–104:** look-ahead check only covers entry A, and matches *any* third event with the same touch/level (a different floor can satisfy it). Extend to B/B15/B20/brk and match on `est_at` too.
- **L114:** bootstrap uses ratio-of-sums (trade-weighted across days) while `mean_bp` is the equal-weight trade mean; the bound and the point estimate aren't the same statistic. Use `sm[i]/cn[i]` mean-of-day-means or report the trade-weighted mean.
- **L44:** `singles` can append the same level repeatedly → several control events per level per day, unequal weighting vs one-trade-per-floor.
- **L30/L65:** dead `ft`, unused `kh`, discarded `end` from `outcome`, `stop_share_A30: None` — either compute the stop share (needed to interpret the stop's effect) or drop the key.