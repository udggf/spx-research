## BLOCKING

**B1. Look‑ahead in the volatility unit before 09:35 — `Day.U()` (`return ... np.nanmean(self.U5[:3]) if q < 0`).**
For m = 571–574 it returns the mean of the day's 5m candles 0–2, which end at 575/580/585. That U feeds `zigzag(1)`/`zigzag(15)` and `trend(1)` for those bars, so the first 1m swings (and therefore `t1`, the 1m continuation reference and the early `U(575)` path) are built from future bars. Check 1 cannot see it: it only spoils bars after m ≥ 575 and only compares candidates from 575 on.
*Example:* day opens flat, then a 0.60 range 5m candle at 575; U(571) becomes 0.20 instead of the prior session's 0.35, so a 0.25 reversal at 09:32 is confirmed as a swing that should not exist.
*Fix:* for q < 0 return `prev_u` (store it on `self`), never `U5[:3]`. Also honour "at least 3 candles": drop the `np.mean(acc) if acc` fallback when `len(acc) < 3`.

**B2. Look‑ahead in the plant check — `plant()`: `Cp["u_rel"] = 1.0` and `WORLD = World(O2,H2,L2,C2,V0)` applied to all days at once.**
(i) The plant ramp is applied from each day's first entry to the end of that day, but `World` is rebuilt over the whole panel, so day i+1's `prev_u`, `ffill`‑seeded EMA/BB and `vmed` are computed from day i's *planted* prices. The rerun of day i+1 is not the same experiment as its baseline.
(ii) `u_rel` is forced to 1.0 in the planted run while the baseline used the real rolling value (arm B / any feature path).
*Fix:* plant one day at a time (spoil only that row, keep other rows real), and recompute `u_rel` from the planted candidate frame with the same `load_cands` formula.

**B3. Amendment 1 #4 is only half implemented — `candidates_at`: `at_lvl = day.level_score(e, side, l ...)` but `lvl, stop = day.level_score(m, side, l ...)`.**
The gate uses zones known at the pattern candle's end `e`; the score/stop use zones known at `m`. On 5m, m can be up to 4 minutes after e, so a floor confirmed in between changes the score and the stop of a story that already happened.
*Example:* pattern 5m candle ends 585 with low 449.20, no floor yet (score 0 → `ext_ok` only via "lowest of 3"); at 587 a 1m rebound confirms a 449.10–449.30 floor. At m = 589 the same candidate now scores level 1.0 and its stop jumps from 449.20 − tol to 449.10 − tol.
*Fix:* compute `lvl, stop` at `e` (same call as `at_lvl`), or drop the `e` call and use `m` for both — but pick one and state it.

**B4. Sign 5 (Bollinger) is not the preregistered statistic — `scores_for`, the `while` loop computing `k_`.**
Plan: "consecutive closes **back across** the middle band". Code counts consecutive closes *on the same side* of the band, with no cross required, and additionally zeroes the score when the streak reaches the start of the day's candle list (`or q < 0`).
*Example:* a call pattern candle at 11:00 that is the 12th consecutive 1m close above the mid band gets s_bb = 1.0; the plan gives 0 (no cross back). Conversely a call at 09:37 with 3 closes above the band since the open gets 0 because q hit −1.
*Fix:* find the last index where `side*(close-bb) <= 0`, count closes after it, require that index to exist within the day (or seed from the previous session per §1), map 0/1/2+ → 0/0.5/1.

**B5. Arm B is missing a preregistered input and the embargo — `feats()` and `fit_B()`.**
(i) §7 lists **test count** among the inputs; `feats()` builds 7 scores + 6 trend + tf5 + 3 hour + u_rel + intercept = 18 columns, no test count. It is not even carried: `level_score` returns only `(best, stop)`, and `candidates_at` never records `n`.
(ii) `va = np.flatnonzero((q == kq) & (Tn["di"] > Tn["di"][q<kq].max() + 0))` — `+ 0` is no embargo, and YYYYMMDD integers cannot be incremented by days anyway (20191231 + 1 = 20191232). The first validation day is the day immediately after the last training day, contradicting "1‑day embargo".
*Fix:* return `n` from `level_score` (of the winning zone, 0 otherwise), add it to the candidate dict/rows and to `feats`; build folds on day *positions* (`np.searchsorted(sorted_days, ...)`) and require `pos > max_train_pos + 1`.

**B6. `MODE=real` never gates on §9, and check 3 is not the preregistered check.**
`real()` reads `calib.json`/`armB.json` and runs; nothing reads `checks.json` or `plant_*.json`, so the plan's "the real run is only made if every check in section 9 passes" is unenforced. Worse, `plant()` only tests `len(M) >= 0.5*len(first)` (match rate) and the mean bp change; it never asserts that the *planted trade itself* was recovered, which is what §9.3 asks ("one planted trade a day … must be recovered at ≥ half its size"). A run where every planted entry disappears but other trades shift by +0.3 sd would pass.
*Fix:* add a guard at the top of `real()` that loads `checks.json` (`lookahead[0]==0`, `mirror[0]==0`) and both plant files (`pass==True`) and raises otherwise; in `plant()`, require the (di, m, side) row to be present in `pl` and its `bp_p - bp_r >= 0.5*amt` per day, and report the recovery fraction.

**B7. Check 1 does not test what §9.1 requires.**
It compares only candidate tuples `(m, side, tf, verdict, scores, stop)` — not swings, levels, trend types or **actions**, and it rebuilds `World` 300× over the full panel (each build is an O(nd·390) EMA/rolling/median pass), so it is likely to be skipped in practice. It also patches `W2.vmed1/vmed5` back from `WORLD`, deliberately hiding the volume‑baseline path from the test.
*Fix:* compare `day.swings`, `day.lv1/lv5` state lists, `trend(tf,m)` for tf 1/5/15, and `run_book` output up to m; spoil only rows ≥ i and bars > j (already done) but build the spoiled `World` from a truncated panel copy so cost is bounded; do not restore `vmed` (it is causal by construction — if it differs, that is a real finding).

**B8. Preregistered outputs that cannot be produced.**
§2 background 1h/4h/daily trend is never computed anywhere, so the §8 "by background trend" split is impossible; also missing: 10/20‑minute exit variants (§6), the cut‑off grid on the judged period, per‑day demeaned results, arm A vs B paired by day, "just the level" baseline, splits by attempt number and 5m trend (attempt/t5 are stored but never aggregated).
*Fix:* add a `background()` using completed 1h/4h/d bars up to the previous close with the 20‑bar mean‑range threshold; add `HOLD` variants to `manage`/`real`, and the listed groupbys/paired‑day diff to `stats`/`real`.

## MINOR

- **`levels()` break rule:** `cl_ < f["states"][-1][1] - f["tol"]` breaks a floor on a close below the *highest* test low − tol, i.e. often while price is still inside the zone [lo, hi]. Example: lo 449.00, hi 449.30, tol 0.20 → a close of 449.05 (inside the zone) kills it. Use `lo` (the near edge) or state the choice.
- **`levels()` tf=1 tolerance:** `K[max(0,qi-60):qi+1]` is 61 candles and includes the current one; plan says the last 60 minutes. Use `K[max(0,qi-60):qi]`.
- **`candidates_at` continuation:** (a) the extra `side*(pc-ref) <= 0.5*u` "first close beyond" condition is not in §4 and silently removes candidates; (b) the breakout buffer is hard‑coded `0.5*u` instead of the zone's own frozen `tol` (wrong for 1m zones and for swing/day‑high references); (c) `ceilings_for` also returns the 5m swing high and the day high, so "beyond a ceiling zone" includes the day high — not a §4 reference; (d) the swing reference uses `day.swings[tf]` while §3's swing levels are 5m only.
- **`scores_for` engulfing:** requires `side*(c-o) > 0`, which §5.4 does not state (it is a body‑coverage measure). Either document or drop.
- **`run_book` tie rule:** the 0.05 window is applied to arm B's *bp* predictions (0.05 bp ≈ never triggers) and to same‑timeframe call/put pairs, while §6 says "on different timeframes". Scale the window per arm or restrict to cross‑tf pairs.
- **`calib()`:** `ndays = len(jobs)` counts only days that produced candidates, inflating trades/day and pushing `c_A` up; use the number of training sessions. Grid is 0.20–0.80 while §6 shows 0.30–0.70.
- **`checks()` mirror:** uses `P0 = 1000.0` instead of the day's first price (§9.2). Also `zigzag` `dirn == 0` is not mirror‑symmetric: the H branch carries an extra `ext_h > ext_l` guard and is tested first, so a bar spanning ≥ U in both directions picks H in the real world and the reflected L in the mirrored world. Make the two branches symmetric (same guard, deterministic tie‑break on the bar's own direction).
- **`World` 5m/15m construction:** `v5` is not masked by `comp` (incomplete candles leak volume into `vmed5`); `candles(15)` accepts a 15m candle if only its last close is finite (no all‑bars completeness test, unlike `comp5`), and sets volume 0.
- **`load_cands` `u_rel`:** the 20‑day rolling window crosses the era boundary, so Jan‑2022 days are normalised by 2020 days. Restrict to the same era as `prev_med` does.
- **`real()` random‑minute control:** silently drops draws with non‑finite close/U, so the control has fewer trades than the arm; re‑draw instead. Also `Day(WORLD, ...)` is rebuilt per trade — cache per day.
- **`stats()`:** `np.random.default_rng(7)` is re‑seeded inside every call, so all sub‑group bootstraps use the same draw pattern (harmless but not independent); `lb5` is computed but unused.
- **`manage()`:** `ceil` is frozen at entry, so ceilings confirmed after entry are never used for the §6 exit; `px_out = c[j]` at the last bar deviates from "out at the next 1m open" (acceptable, but log it).
- **`MODE` docstring** lists `fidelity|checks|calib|plant|real` but the code also requires `cands` and `fitB`; add them so the run order is reproducible.