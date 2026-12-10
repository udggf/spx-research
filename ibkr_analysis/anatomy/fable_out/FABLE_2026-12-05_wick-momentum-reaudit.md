[fable] thread wxaudit | input 100742 tokens | this call up to about $3.41 | spent $39.09 of $199.00 cap
`FIX BEFORE RUN: (1) the controls are not wired into the real verdict; (2) the stored hashes do not tie scores to what Modal trained on; (3) planted_v and planted can stay silent for the wrong reason`

I traced the four scripts by reading; nothing was run. I could not see the column lists, so points about them say "check". Amendment 1 answers my B1, B2, B4 and N1–N5; B3 is only partly answered (findings 1 and 2).

## Blocking

**1. Controls never reach the verdict.** (wx_gates `real_avg` block; guards in pack, `main`, gates)
- **Wrong:** `pass` and `unusable` never read the control results. The only gate is the hand-made flag file. The prereg says a misbehaving control makes X1 unusable.
- **Case:** planted_x misses, or the noise SD is 0.0005. `wxgates_real_avg.json` still prints `"pass": false, "unusable": false` and is read as a clean fail.
- **Fix:** write `o["sha"]` into every gates JSON, then in the `real_avg` block:
```python
need = {"noise": ("silent_ok", "noise_sd_ok"), "planted": ("silent_ok",), "planted_v": ("silent_ok",),
        "planted_b0": ("silent_ok",), "planted_x": ("power_ok",)}
ctl = {l: json.load(open(os.path.join(OUT, f"wxgates_{l}.json"))) for l in need}
assert all(c["sha"] == o["sha"] for c in ctl.values())          # code, X, meta parts
o["controls_ok"] = all(ctl[l][k] for l in need for k in need[l])
o["unusable"] = bool(not o["controls_ok"] or (mr["C"] < 0 and mr["p_low"] < 0.05))
```
- Put the same `controls_ok` assert in `main` before any `real*` job.

**2. The hash check cannot fire.** (collector `sha = meta.json["sha"]`; gates "arms from different code")
- **Wrong:** the collector stamps every arm with the local `meta.json` hash at collection time. That hash covers lw_train, lw_common and wx_pack only. It does not cover wx_modal, X, XPL, the y files, or what the volume actually held. Arms collected in one call are equal by construction.
- **Case:** wxpack is re-made after this audit and only some files are re-uploaded, or old `wxres/planted_v__J__*` files remain. Old scores are paired with the new y under one hash.
- **Fix:**
  - Pack writes `manifest.json` with the sha256 of X.npy, XPL.npy, meta.json, meta.npz and every y file.
  - The `real` branch of pack asserts the lw_train and lw_common hashes equal those in meta.json, and that sym, di, m of its `D` equal meta.npz row for row.
  - `fit` hashes each file it loads and returns the hashes, plus the sha256 of wx_modal passed in from `main`.
  - The collector asserts the six folds agree with each other and with the local manifest, and that `len(te) == (z["fold"] == f).sum()`.
  - Gates assert all arms agree, and that real and controls agree on code, X, XPL and meta.
  - Free end-to-end check: `real_avg:R` has LW's B1 columns, seeds and labels. Its scores must equal LW's `oof_real_folds_B1.parquet` exactly; assert this before anything is printed.

**3. Silent plants can be silent for the wrong reason.** (pack `planted_v` lines; gates `silent_ok`)
- **Wrong:** silence of C(J, M) means "M can do it too" only if the models learned the plant. There are two ways it fails:
  - If `b0_v` is coarse or often NaN, `v >= t_` can be true for nearly all wick rows. planted_v then collapses into planted. Pack only prints the share.
  - Mirroring makes the volatility main effect exactly zero, and with an even split the wick main effect is near zero too. Greedy trees may miss the plant in both arms. planted_x does not have this problem, because RSI gives it a foothold.
- **Fix:**
  - In pack: `sp = np.mean(v[pk & (dr_ != 0)] >= t_); assert 0.4 <= sp <= 0.6 and np.isfinite(v[dr_ != 0]).mean() > 0.95`. If it fails, key the plant on a continuous non-momentum volatility column.
  - Train R on `planted` and `planted_v` (12 fits). For these two labels `silent_ok` also needs C(M, R) >= 0.0009 with p < 0.005.
  - On SPY push rows the split is even, so an additive wick fit earns nothing there. C(M, R) on planted_v can therefore only come from the wick × volatility interaction.

## Not blocking

**4. MOM means "has a direction", not "momentum".**
- A pass reads "wicks combined with a directional column". That includes wick × the same candle's body and wick × a level.
- Change the Reading line, and save a count of which MOM columns sit in J's mixed branches (same walk).
- Check the saved NON list once. Unsigned strength columns (ADX-like, |return|) count as non-momentum, so M may combine wicks with "how strong" but not "which way".

**5. The placebo rule is loose.**
- `p > 0.05` alone lets C(JP, MP) = 0.0007 at p = 0.06 stand beside C(J, M) = 0.0010.
- Report C(J, M) − C(JP, MP) with its bootstrap p (LW's `xd` method). Making it binding needs an amendment before the run.
- If JP vs MP has `p_low` < 0.05, note beside a fail that J was handicapped.

**6. Output flags.**
- Every JSON carries `power_ok`, `silent_ok` and `noise_sd_ok` whatever the label, and `real_path` prints `core`.
- Emit only the flag that applies. Give `real_path` `"report_only": true` and no `core`.

**7. Checks that are thinner than they look.**
- The tree walk runs for J and M only. Add MP (assert 0) and JP (count).
- The parity run was B0 only, so it did not exercise the wick block, the constraint or the placebo. If the first script left a server `oof_wx_noise_avg_J.parquet`, compare Modal's `noise:J` with it.

**8. The $22 cap is not enforced.**
- There are about 102 fits, or 114 with finding 3. At the script's own rate $22 buys about 41 container-hours, which is 21–24 minutes per fit.
- The 90-minute timeout with three attempts allows far more. Check `secs` from the parity fit and read the printed cost after the controls.

**9. Reading.**
- LW failed, J's columns are a subset of B2's, and R is B1. So C(J, R) > 0 at p < 0.05 is unlikely and a fail is the expected result.
- Print LW's real C(B2, B1) next to C(J, R).
- Write these fixes up as Amendment 2, stating that LW's real result was known and no bar changed.

## What holds

- **Arms:** J has all columns and is free. M has the same columns with groups `[REST]` and `[NON + wicks]`. R is REST only. JP and MP swap the wick block for XPL. Indexes follow CS order.
- **Constraint check:** with these two groups a branch breaks the rule only if it holds a wick and a MOM column. The leaf walk counts exactly that and asserts 0 for M, so the check is complete.
- **Mirroring:** partners stay inside WICK, MOM or NON (asserted), so mirrored rows respect the groups.
- **Fit:** it matches LW's `fit_predict` on rows, purge, inner split, seeds, tree floor and averaging.
- **Pass rule:** it matches Amendment 1 item by item. NaN cannot pass, the trip-wire holds a pass, and all asserts fire before anything real is printed.
- **X2:** the path label has the missing-minute fix and has no pass field.

[fable] claude-fable-5-2 | stop end_turn | in 4 (+100738 cache write, 0 cache read) out 57967 | $3.3261 | total $42.41 of $199.00 | saved /home/replay/fable/out/wxaudit_02.md
