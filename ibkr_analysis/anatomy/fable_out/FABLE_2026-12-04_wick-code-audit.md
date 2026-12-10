**FIX BEFORE RUN:** `boot()` crashes on the first test; SPY 1m $0.03 wick floor missing (T1, I1); missing-minute drop rule missing; no asserts on date range, block calendar or the N6 merge; results saved only at the very end; H3 has an unregistered size gate and re-picked strata; zero-ATR 1m moments unexplained; section 2 clip reporting and the N6 diagnostic not as registered. Then repeat the count-only dry run and rehearse on fake outcomes.

I read the code; I did not execute it.

**Look-ahead (item 1): none found by reading.** Bars, ATR, z, run, distance, K, classes, S5, the regime, I1 / I15, I60 / ID zones and liveness all stop at the signal minute. u uses `shift(1)` inside the era, and the outcome window starts after the t+1 close. Three things cannot be verified from these files:
- `holdout_2021.keep`;
- how N6 builds `s_htf_raw` (H3 only);
- the registered 200-moment truncation test, which is not in the attached code and still has to be run.

## Must fix

**1. BLOCKER: `boot()`.** `D0 = float(Dvec(S, N))` passes a blocks x cells matrix, so `Dvec` returns one D per block and `float()` raises TypeError on H1. Fix:
```python
D0 = float(Dvec(S.sum(0), N.sum(0)))
# in test(): assert abs(D - D_of(df, val, g1, strata, used)) < 1e-9
```
This means the script has never run past this line, so everything below it is unexecuted (see "Before step 3").

**2. HIGH: $0.03 floor (T1, I1).** The floor is absent from `wm_lib.features` and from I1 in `flags`, so the dry-run counts for T1 and I1 were made without it. It binds when 1m ATR is under 7.5 cents, likely mostly quiet stretches of E1. Fix:
```python
# wm_lib
def features(a, same_session, floor=0.0, s_force=None):
    a["s"] = np.sign(a["z"]) if s_force is None else float(s_force)
    big = (rg > 0) & (aw >= WK * atr) & (aw >= WSH * rg) & (aw >= floor - 1e-9)
# moments(): W.features(..., floor=0.03 if (sym == SPY and tf == "1m") else 0.0)
# aux(): add "fl": 0.03 if sym == SPY else 0.0;  I1 line: ... & (aw >= A["fl"] - 1e-9)
```
Alternatively, strike the floor by a dated amendment before the run.

**3. HIGH: missing asserts (cheap).**
- **Date range, `load()`.** Files are filtered by month, so 20-28 Nov 2025 enter E2 unless `keep()` cuts them.
```python
assert 20181101 <= r["di"].min() and r["di"].max() <= 20251119, sym
assert not ((r["di"] > 20201222) & (r["di"] < 20220110)).any(), sym
```
- **Block calendar.** `BLK` is built from SPY days only. If an R symbol has a kept day SPY lacks, T15's `boot` raises KeyError after eight verdicts have printed. Build it from the union, which is identical when R days are a subset of SPY days:
```python
ALLD = np.unique(np.concatenate([data[s]["di"].unique() for s in [SPY] + R]))
# then build ERA and BLK from ALLD instead of SPYD
```
- **N6 merge.** It runs before all SPY 5m tests, so a duplicate (di, m) key would duplicate moments in seven tests.
```python
assert len(Zi["X1"]) == len(Dn["dec_dt"])
ss = side[side["sym"] == 0].drop(columns="sym"); assert not ss.duplicated(["di", "m"]).any()
spy = spy.merge(ss, on=["di", "m"], how="left", validate="m:1"); RES["htf_match"] = float(spy["htf"].notna().mean())
```
- **By-name checks.** Assert that X1 column 19 is `s_htf_raw`, that `action == 1` means long, and that `key.csv` exists with 40 rows (it is silently optional now).

**4. HIGH (process): results saved only at the end.** The JSON is written after the shown-only and N6 code, which reads an unvalidated CSV. A crash there leaves verdicts on screen with no file and forces a second outcome run. Fix:
- call a `dump()` at the end of every `test()`;
- load `n6_gate_trades_v1.csv` and `key.csv` at the top;
- wrap the shown-only and N6 blocks in try/except that records the error in `RES`.

**5. MEDIUM: missing-minute rule.** "More than 2 one-minute bars missing from bars t-3..t" is not implemented; `n` from `bars()` is never used. In `moments()`, for 1m / 5m / 15m:
```python
cs = np.isfinite(PX[sym].CM).cumsum(1); E = np.minimum(960, 570 + off + k * (m["b"].to_numpy() + 1)); lo = np.maximum(570, E - 4 * k)
dr = m["di"].map(PX[sym].row).to_numpy(); got = cs[dr, E - 571] - np.where(lo > 570, cs[dr, np.maximum(lo, 571) - 571], 0)
m = m[(E - lo) - got <= 2]
```

**6. MEDIUM: H3.**
- The pass condition includes `(da - dw) <= -0.10`, but no size rule is registered for H3. Use `bool(p3 < 0.01 and e_ok)`, or amend in writing first.
- Strata are re-picked inside each subset; the prereg fixes the full-sample set. Use `ua = uw = used_strata(spy, "C", ST)`.

**7. MEDIUM: zero ATR.** The dry-run fix "finite distances only" means some 1m push moments have ATR = 0, i.e. 20 straight zero-range minutes. That looks like filled or stale bars rather than real trading. In the run they land in tercile 2, because `np.digitize` puts inf and NaN in the top bin.
- List them by symbol, day and minute.
- Add `& (a["atr"] > 0) & np.isfinite(a["dist"])` to the moment filter.
- Decide in writing whether zero-volume flat bars count as missing; the 380-bar rule and fix 5 are blind to them.

**8. MEDIUM: section 2 reporting.** Clipped counts per group and unclipped means are required but absent. In `test()`:
```python
if val == "mv":
    gb = df[g1].astype(bool); o["n_clipped"] = {str(k): int((df.loc[gb == k, "mv_raw"].abs() > 4).sum()) for k in (True, False)}
    o["D_unclipped"] = round(D_of(df, "mv_raw", g1, strata, used), 4)
```
Also report the "both" count for H2.

**9. N6 diagnostic and omitted shown-only items (item 4).** Neither can change a verdict.
- **Why the diagnostic still matters:** it is not the registered table. Trades against the bar's own z sign are lumped as "opp" and never classified. No flags are computed and there is no "minus all others" contrast. It is also the only output aimed at the stated use (N6 skip/keep filter).
- **Fix:** use `s_force` from fix 2, then report class or flag minus all others:
```python
a5 = {sg: W.features(W.bars(data[SPY], 5), True, s_force=sg).set_index(["di", "m"]) for sg in (1, -1)}
# per entry: sg = 1 if ac == 1 else -1; cls = a5[sg].loc[(d, tm), "cls"]; flags() accepts these rows (needs di, m, s, atr, era, c)
```
- **Omitted items:** with one run allowed, anything added later is post hoc. Add the cheap ones now (30 / 60 min horizons, first moment per horizon, 2 x 2 tables). Write a dated "deferred, post hoc" line for the rest.
- **Missing from the script's own list:** outcome by against-wick size, per-year D for tests other than H1, and the raw class-minus-A gap.

## Low
- **`test()`:** the R sign is tested on the rounded value. Use `r_ = D_of(...); o["rep"] = round(r_, 4); ok = ok and side(r_)`.
- **Silent drops:** u and v go NaN for 20 sessions after one missing minute at that clock time. Log drops by reason and group.
- **Daily shown map:** it takes the next kept session, not the next trading day, and has no ±4 clip and no stall share.
- **Closes-only variants:** they keep the real-bar volatility regime. This is defensible; state it.
- **ID liveness:** it cannot see dropped half-days between the zone day and the moment.
- **Day filter (prereg, not code):** the 380-bar rule uses end-of-day information. It is negligible for SPY but should not carry into the forward test.

## Checked, matches the prereg
- **Bars and entry:** grid and end labels (09:35 bar = 09:31-09:35, p0 = 09:36 close), signal windows, horizons.
- **Outcomes:** u alignment, path including "both", clip, cents.
- **Features:** push, run, distance, K, Shrink, classes A / B / C, S5, I15, I60 (including the 30-minute rule), ID, cut points, regime.
- **Statistic:** D, used strata, weights.
- **Bootstrap:** 5-session blocks within era, seed, 20,000 resamples, p formula.
- **Pass rule:** thresholds, sizes, and the era, R, grid and closes-only wiring.
- **H3:** the gate and the joint draw.

## Before step 3
1. Apply the fixes and repeat the count-only dry run. Correct the prereg counts with a dated note and keep the written cut points.
2. Assert that the run's pre-outcome counts equal that JSON. `moments`, `aux` and `flags` live in the run script, not in `wm_lib`, so this is the only proof they match the dry run.
3. Run the truncation test.
4. Run the whole script once with outcomes replaced by seeded noise (an env switch in `outcome()`, separate output file). It must finish and write the JSON before the real run.