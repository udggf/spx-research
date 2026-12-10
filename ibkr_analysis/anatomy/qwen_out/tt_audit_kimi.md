Do **not** read `pass` yet.

## BLOCKING

1. **Ceiling P&L is sign-flipped — `outcome` return and its calls, plus `brk_30` (around L77–79, L90–93).**  
   Detection/stops use mirrored prices, but returns are also calculated from those negative prices with `side=1`. Example: a ceiling put with SPY falling 100→99 should earn about +100 bp; mirrored closes -100→-99 make the code report about **-100 bp**. Ceiling break trades are likewise reversed, while the random control uses original prices and is not reversed.  
   **Fix:** keep stop detection on mirrored candles, but calculate P&L from original closes: `side * (c[end]/c[entry]-1)*1e4`; for breaks use `-side * (...)`.

2. **Unregistered local-low requirement for tests — `prev = ...` / `if all(...)` (L45–46).**  
   The plan does not require a test candle’s low to undercut both previous lows. Example: with tol=$0.20, an earlier test at $100, a later qualifying retest at $100.05, and an intervening low of $100.00 form a valid floor test under the plan; the code rejects it because `100.05 > 100.00`. This changes floors and primary trades.  
   **Fix:** remove the previous-two-lows condition and apply only the preregistered level, hold, rebound, and spacing rules.

3. **A “touch” need not touch the tolerance band — `touch = next(...)` (L52).**  
   `low <= F + tol` accepts every bar below the floor. Example: F=$100, tol=$0.20, and a post-floor bar entirely at $99 has `high < F-tol`, yet becomes an entry despite never trading within $0.20 of F.  
   **Fix:** implement the preregistered low-within-tol predicate; at minimum require band intersection, e.g. `low <= F+tol and high >= F-tol`.

4. **The first-touch control is not the planned control — `elif not mates` and the 15-minute filter (L44, L54).**  
   A single established at 10:00 whose first return is 10:05 is valid under the plan but is discarded by the unregistered 15-minute embargo. Also, two same-level tests one candle apart can make the second test another “single”: failing the floor-spacing condition does not mean the level was tested only once.  
   **Fix:** remove the 15-minute filter; determine “tested only once” from prior same-level tests independently of the floor’s three-candle spacing rule.

5. **Random entries do not have the same exits — `rec["rand_30"]` (L93).**  
   It always holds for 30 minutes without the stop. Example: after a random floor-call entry, a five-minute close below `F-tol` followed by a recovery is stopped under the primary rule but held to the recovery by this control. The pass/fail control comparison is therefore not like-for-like.  
   **Fix:** run random entries through the same stop/time-exit function, using the associated event’s level and tolerance.

6. **A stop occurring on the entry five-minute close is ignored — `k[0] <= entry` in `outcome` (L75–76).**  
   Example: A enters exactly at a five-minute boundary, and that candle closes at $99.70 with `F-tol=$99.80`. The code skips the stop and may later report a profit; the plan requires exiting at that close.  
   **Fix:** include the candle ending at `entry` and handle the simultaneous entry/stop as an immediate zero-return exit, rather than silently continuing.

7. **The required validation checks are narrower than written — look-ahead block and `TT_PLANT` (L98–108).**  
   Look-ahead checking covers only third-visit Entry A, not B/B15/B20/break or control entries; a future-dependent B entry could pass unchanged. Planting merely adds a constant to `A_30`, rather than planting an SPY path—e.g. a planted rally cannot alter an originally triggered stop.  
   **Fix:** truncate and recompute at every entry type, and plant prices on a copy after the stored real third visits, then recompute stops/exits/statistics.

## MINOR — shown outputs, not primary A30

- **B and break scanning are coupled (L56–64).** A B entry at 10:10 followed by a break at 10:15 leaves `brk=None` because scanning stops at B. **Fix:** scan for the separate break trade independently.
- **Entries can occur at 15:05 (`LAST_ENTRY + 5`, L57).** A 15:00 touch can produce a 15:05 B/break entry despite the 15:00 cutoff. **Fix:** require entry candle `e <= LAST_ENTRY`.
- **Session-end off-by-one (`959` caps, e.g. L72).** Bar 960 is the 16:00 close; a 60-minute exit from 15:00 is currently 15:59. **Fix:** use 960 consistently in entry guards and exit caps.