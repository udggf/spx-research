### BLOCKING

1. **Paired block bootstrap does not pair real and twin on the same dates, and builds 5-*event*-day blocks instead of 5-session blocks**
   - **Where:** `va_test_train2_v1.py`, lines 27–28 (`blocks`) and line 64 (`bF, bG = blocks(F["di"]...), blocks(G["di"]...)`).
   - **Example:** In 2008, if daily `real` breaks happen on 40 days (`2008000..2008007`) and `twin` breaks happen on 80 days (`2008000..2008015`), block `2008007` pairs **Dec 2008** real events with **Jun 2008** twin events, blocks `2008008..2008015` hold twin events with zero real events, and each real block spans ~30 sessions instead of 5. On intraday, a single day present in one set and absent in the other shifts all later blocks out of sync for the rest of the year. This corrupts `p_diff` and `A2`.
   - **Fix:** Build one shared date-to-block map per scale from all session dates in `A["di"]` and map both `F` and `G` through it:
     ```python
     def block_map(di):
         u = np.unique(di)
         return {d: (d // 10000) * 1000 + i // 5 for y in np.unique(u // 10000) for i, d in enumerate(u[u // 10000 == y])}
     ```
     Inside the `scale` loop: `bmap = block_map(A["di"].to_numpy())`, then at line 64:
     ```python
     bF = np.array([bmap[d] for d in F["di"].to_numpy()])
     bG = np.array([bmap[d] for d in G["di"].to_numpy()])
     ```

2. **Weighted AUC gives tied scores 1.0 or 0.0 by chronological row order instead of 0.5**
   - **Where:** `va_test_train2_v1.py`, lines 44–46 (`auc_w`).
   - **Example:** For a constant predictor `s = [0.5, 0.5, 0.5, 0.5]` with `y = [0, 0, 1, 1]`, `auc_w` returns `1.0` (and `0.0` for `y = [1, 1, 0, 0]`) instead of `0.5`. Because `F` is sorted by date, any tied predictions from depth-3 trees systematically bias `auc_real`, `auc_twin`, `diff`, and `p_diff` whenever the base rate drifts over time (and can break `noise`/`planted` rehearsals).
   - **Fix:** Give exact 0.5 credit to ties using `searchsorted` on sorted scores (and return `NaN` if a bootstrap draw has zero positives or negatives):
     ```python
     def auc_w(y, s, W):
         o = np.argsort(s, kind="mergesort")
         so, yo, Wo = s[o], y[o], W[:, o]
         neg, pos = Wo * (1 - yo), Wo * yo
         c0 = np.pad(np.cumsum(neg, 1), ((0, 0), (1, 0)))
         lt = np.searchsorted(so, so, side="left")
         le = np.searchsorted(so, so, side="right")
         num = (pos * 0.5 * (c0[:, lt] + c0[:, le])).sum(1)
         den = pos.sum(1) * neg.sum(1)
         return np.where(den > 0, num / np.where(den > 0, den, 1.0), np.nan)
     ```
     And at line 67, compute `p_diff` over finite draws: `d = d[np.isfinite(d)]`.

3. **Twins inherit the parent's `gs`/`i` in the quiet-window cutoff `q0`, disabling the quiet window on fresh-level twins**
   - **Where:** `va_build_train2_v1.py`, line 115 (`q0 = max(k5 - 6, sc + 1, 0)`) and line 158 (`q0 = max(t_ - 5, i + 1)`).
   - **Example:** On daily, `pd_hi` and `pd_lo` have `i = t_ - 1`, so `q0 = t_` makes `hq` and `cq` empty. For a real `pd_hi`, yesterday set that price. For its twin shifted into the middle of the last 5 days' range (say `494` when SPY traded across `494` every day for 5 days), the twin still fires a touch or break with zero quiet window. Same for intraday `or_hi`/`or_lo` twins at `k5 = 3..8` and recent `d5`/`d20` daily twins. This violates "twins go through the same event rules" and distorts `auc_twin` and `A2`.
   - **Fix:** Apply `sc + 1` / `i + 1` only for `setname == "real"`:
     - Line 115: `q0 = max(k5 - 6, sc + 1, 0) if setname == "real" else max(k5 - 6, 0)`
     - Line 158: `q0 = max(t_ - 5, i + 1) if setname == "real" else t_ - 5`

4. **Exact tie `prev_close == level` sets `s = -1`, turning highs into support levels below price**
   - **Where:** `va_build_train2_v1.py`, line 114 (`s = 1 if C5[k, k5 - 1] < v else -1`) and line 157 (`s = 1 if Dc[t_ - 1] < v else -1`).
   - **Example:** On daily, SPY closes at its high `Dc[t_ - 1] == Dh[t_ - 1] == 500.00` (`pd_hi = 500.00`, `q0 = t_`). Next day `Dc[t_ - 1] < 500.00` is `False`, so `s = -1`. If SPY pulls back to close at `498.00` (`u = 5.0`), `-498.00 >= -500.00 + 0.5` labels a pullback from yesterday's high as a **downside break of `pd_hi`**. Same sign flip happens intraday whenever `C5[k, k5 - 1]` equals `or_hi`, `pd_hi`, `td_hi`, or `pd_c`.
   - **Fix:** Skip levels when the prior close sits exactly on the level (before line 114: `if C5[k, k5 - 1] == v: continue`; before line 157: `if Dc[t_ - 1] == v: continue`).

5. **Permission gate in `real` mode checks rehearsal hashes but never checks that rehearsals passed**
   - **Where:** `va_test_train2_v1.py`, lines 11–13.
   - **Example:** If `noise` has a leak (`auc_real = 0.70`, `A1 = True`) or `planted` fails (`A1 = False` on `intra_touch` or `daily_touch`), `va_test_train2_v1.py real` still runs and burns the one-shot real run as long as the SHA matches.
   - **Fix:** After verifying `sha`, assert rehearsal outcomes:
     ```python
     jn = json.load(open(os.path.join(OUT, "va_noise.json")))
     jp = json.load(open(os.path.join(OUT, "va_planted.json")))
     assert jn["sha"] == SHA and jp["sha"] == SHA, "rehearsal is from other code or data"
     assert all(not jn[m]["A1"] and not jn[m]["A2"] for m in ("intra_touch", "intra_break", "daily_touch", "daily_break")), "noise rehearsal passed"
     assert jp["intra_touch"]["A1"] and jp["daily_touch"]["A1"], "planted rehearsal failed A1"
     ```

---

### MINOR

1. **Rehearsal shuffle mixes `touch` and `break` labels together and shuffles rows instead of days**
   - **Where:** `va_test_train2_v1.py`, line 22 (`F.groupby(["set", "yr"])`).
   - **Example:** `F` contains both `kind == "touch"` and `kind == "break"`; shuffling them together replaces each kind's base rate with their pooled average (also changing the starting base rate before `planted` applies to `touch`). Row-level shuffling also breaks within-day outcome correlation on intraday, contrary to "outcomes shuffled between days of the same year".
   - **Fix:** Group by `["set", "kind", "yr"]` and permute whole-day chunks within each group:
     ```python
     for (_, _, _), ix in F.groupby(["set", "kind", "yr"]).groups.items():
         ix = np.asarray(ix)
         by_day = [np.asarray(g) for _, g in F.loc[ix].groupby("di").groups.items()]
         perm = np.concatenate([by_day[j] for j in rng.permutation(len(by_day))])
         F.loc[ix, "y"] = F.loc[perm, "y"].to_numpy()
     ```

2. **Asymmetry in `break` outcome: `LV + 1.0 * u` is automatically hit on bar 1 whenever a breakout candle closes `>= 1.0 u` beyond the level**
   - **Where:** `va_build_train2_v1.py`, line 77 (intraday) and line 171 (daily): `hh >= LV + 1.0 * u`.
   - **Example:** For `touch`, the win barrier is measured from the close (`c5 - 0.5 * u`) so big rejection bars aren't pre-won. For `break`, if SPY breaks `LV = 500` (`u = 5`) and closes at `506` (`dist = 1.2`), the next day opens around `506` and can fall all day to `500.5`, yet `hh[0] >= 505` still scores `y = 1` ("break holds"), giving `dist >= 1.0` near-deterministic `y = 1` on both real and twin.
   - **Fix:** If the prereg's "1.0 u further beyond" (from the candle's close) was meant symmetrically to `touch`, change `LV + 1.0 * u` to `c5 + 1.0 * u` (line 77) and `cc[t_] + 1.0 * u` (line 171); otherwise keep as-is to match the prereg's daily parenthetical ("high / low reaches 1 u beyond").

3. **Intraday twin shift uses 09:50 `U15[k, 19]` instead of `u` (shifts midday twins ~2–6 u instead of 1–3 u, and drops twins if `U15[k, 19]` is NaN)**
   - **Where:** `va_build_train2_v1.py`, line 109 (`tv = v + twin_shift(t, v) * U15[k, 19]`).
   - **Example:** Midday `U15` is roughly half of 09:50 `U15[k, 19]`, so midday twins sit 2–6 midday `u` away from their parent rather than 1–3 `u`. If `U15[k, 19]` is `NaN` on a day when midday `U15` is finite, `tv` is `NaN` and all twins that day are silently dropped.
   - **Fix:** Use a day-fixed `u_day = np.nanmedian(U15[k, 19:330])` (still strictly prior-session data, non-NaN if any bar is finite, and much closer to typical intraday `u` while keeping each twin price static through the day).

4. **Crash in `ev_intra` if `W5` has zero finite rows**
   - **Where:** `va_build_train2_v1.py`, line 85 (`touches = int((tc & ~np.r_[False, tc[:-1]]).sum())`).
   - **Example:** On the first day of an era (`rows = [k]`), if the candles before `k5` all contain a `NaN`, `W5` is empty (`len(tc) == 0`), and `tc & ~np.r_[False, tc[:-1]]` broadcasts shape `(0,)` against `(1,)`, raising `ValueError`.
   - **Fix:** `touches = int((tc & ~np.r_[False, tc[:-1]]).sum()) if len(tc) else 0`.