**FIX FIRST**

---

### BLOCKING

**1. Look-ahead in `om_ap_train2_v1.py` via full-day histogram anchor `lo0`**
- **Location:** `om_ap_train2_v1.py`, lines 13, 19, 25 (`al = np.concatenate(prev + [BY[d]]); lo0 = np.nanmin(al[:, 1]) - 30`, `int((x - lo0) / W)`).
- **Issue:** `al` includes all of `BY[d]` (minutes after `m`). Because SPY trades in `$0.01` ticks while `W = 0.05`, the bin phase `lo0 % 0.05` depends on the full-day low of day `d`. Any afternoon new low shifts every 5-cent bin boundary retroactively for all morning rows, changing `b0`, bin counts, `nz[-1] - nz[0] + 1`, `avg`, `thin_up`, and `thin_dn`.
- **Concrete example:** Previous 2 days' low is `501.00`. At `m = 590` (09:50), `s0 = 502.06` and a morning bar sits at `low = high = 502.04`.
  - If the afternoon stays above `501.00`, `lo0 = 471.00`: `502.04` lands in bin `620`, `b0 = 621`, so that volume is included in `dn` (`H[b0 - w : b0]`).
  - If SPY drops to `500.03` at 15:30 (`m = 930`), `lo0 = 470.03`: both `502.04` and `502.06` land in bin `640` (`b0`), excluding that volume from `dn`.
- **Exact fix:** Anchor bins to canonical integer 5-cent ticks so `lo0` only translates indices by an integer:
  ```python
  # line 19:
  lo0_t = int(np.floor(np.nanmin(al[:, 1]) * 20)) - 600
  n = int(np.floor(np.nanmax(al[:, 2]) * 20)) + 600 - lo0_t + 2
  H = np.zeros(n)
  ```
  and replace every `int((x - lo0) / W)` (lines 13 and 25) with `int(np.floor(x * 20 + 1e-9)) - lo0_t`.

**2. `MODE=real` burns `*_RUN_ALLOWED` before computation and crashes on missing `om_real.json` when `OM_AP=1`**
- **Location:** `om_test_train2_v1.py`, lines 18 (`os.remove(...)`) and 100 (`json.load(open(os.path.join(OUT, "om_real.json")))["mean"]`).
- **Issue:** Line 18 deletes `OM_RUN_ALLOWED` / `OMAP_RUN_ALLOWED` immediately after reading the parquet, before loading SPY, building grids/features, training LightGBM, or checking that `om_real.json` exists. Any crash or interruption during the run permanently burns the permission file without revealing a result. In particular, under `OM_AP=1` + `MODE=real`, `om_real.json` is not checked until line 100.
- **Concrete example:** Run `OM_AP=1 python om_test_train2_v1.py real` before `om_out/om_real.json` exists (with `OMAP_RUN_ALLOWED` and `omap_{noise,planted}.json` present). Line 18 deletes `OMAP_RUN_ALLOWED`, LightGBM runs for minutes, then line 100 crashes with `FileNotFoundError: .../om_out/om_real.json`.
- **Exact fix:**
  1. In the pre-check block (lines 13–16), preload the baseline mean when `AP`:
     ```python
     if AP: base_mean = json.load(open(os.path.join(OUT, "om_real.json")))["mean"]
     ```
     and replace the `json.load(...)["mean"]` on line 100 with `base_mean`.
  2. Move `if MODE == "real": os.remove(os.path.join(OUT, TAG.upper() + "_RUN_ALLOWED"))` from line 18 to immediately before line 101 (`print(json.dumps(o, indent=1), flush=True)`).

**3. Put sign flip on `rsi6` (and unverified `new0`, `wick` from `F[d]`) lacks centering**
- **Location:** `om_test_train2_v1.py`, lines 23 (`SG`), 44 (`[z * G[c][d] for c in SG]`), and 97 (`f = G["rsi6"] * (1 if PLANS[k][0] == "C" else -1)`).
- **Issue:** `feats()` flips every feature in `SG` by multiplying by `-1` for puts without subtracting a midpoint. `rsi6` is copied straight from `F[d]` in `om_build_train2_v1.py` (whose definition is outside the diff; Amendment 4 notably had to specify "centred" for its added RSI(14) while keeping `rsi6` "as before"). If `rsi6` in `om_v1.parquet` is standard `[0, 100]` RSI rather than pre-centered at 0, `-rsi6` maps calls to `[0, 100]` and puts to `[-100, 0]`—non-overlapping ranges that prevent shared splits and expose option side via `rsi6 < 0`. (The same applies if `new0` is in `[0, 1]` or `wick` is unsigned `>= 0` in `F[d]`.)
- **Concrete example:** With standard `[0, 100]` RSI, a bullish call setup at `rsi6 = 80` gets `+80`, while the exact mirror-image bearish put setup at `rsi6 = 20` gets `-20` (instead of `+30` for both when centered at 50).
- **Exact fix:** Verify `R[["rsi6", "new0", "wick"]].describe()`. If `rsi6` is in `[0, 100]`, center it before flipping in line 29:
  ```python
  G["rsi6"] = grid(R["rsi6"].to_numpy(float) - 50.0)
  ```
  (and center `new0` / `wick` analogously if either is not already centered at 0).

---

### MINOR

**4. Unchecked `NaN` / inverted `hi < lo` / `q == 0` in `om_ap_train2_v1.py`**
- **Location:** `om_ap_train2_v1.py`, lines 12–13 and 23.
- **Issue:** `spread()` checks `np.isfinite(lo) and np.isfinite(v)` but not `np.isfinite(hi)` or `hi >= lo`. Line 23 indexes `T[q - 1, 4]` without checking `q == 0`.
- **Concrete example:** Any minute bar with `low = 500.0`, `volume = 1000`, `high = NaN` raises `ValueError: cannot convert float NaN to integer` on line 13; `hi < lo` with `j == i - 1` raises `ZeroDivisionError`.
- **Exact fix:** Change line 12 to:
  ```python
  if not (np.isfinite(lo) and np.isfinite(hi) and np.isfinite(v) and hi >= lo): continue
  ```
  and guard line 23 with `if q == 0: continue` before reading `T[q - 1]`.

**5. Half-day early closes drop filled trades as `no_fill`**
- **Location:** `om_test_train2_v1.py`, lines 31, 35–36, and 81.
- **Issue:** On 13:00 early-close sessions (`m = 780`), `CM[:, 210:]` is `NaN`. A trade entered at e.g. `m = 600` (`PIN > 0`) on a `240` or `eod` plan (`EXIT = 841` or `955`) has `NaN` for both `pout` and `CM[:, ex - 571]`, leaving `Y[d, j, k] = NaN`. Line 81 then counts it as `no_fill` (`miss += 1`) instead of booking its 13:00 settlement.
- **Concrete example:** On `20240703` (13:00 close), an `eod` call at `m = 600` fills at `PIN > 0`, gets `CM[d, 955 - 571] = NaN`, `iv = NaN`, `Y = NaN`, and is dropped at line 81.
- **Exact fix:** When computing `S` for the intrinsic-value fill (line 35), cap `ex - 571` per day `d` at the day's last finite minute index in `CM[d]` (and cap `free` at that minute + 1).

**6. `om_ap_train2_v1.py` not included in `SHA` when `OM_AP=1`**
- **Location:** `om_test_train2_v1.py`, line 12.
- **Issue:** `SHA` hashes `om_test_train2_v1.py`, `om_build_train2_v1.py`, `om_add_train2_v1.py`, and `om_out/{DF}`, omitting `om_ap_train2_v1.py` when `AP` is True.
- **Concrete example:** Edit `om_ap_train2_v1.py`, forget to rerun it to regenerate `om_v3.parquet`, then run `OM_AP=1 python om_test_train2_v1.py real`; the `SHA` guard passes against stale data/rehearsals.
- **Exact fix:** Add `+ (("om_ap_train2_v1.py",) if AP else ())` to the file tuple in `SHA` on line 12.

**7. Empty-slice and non-NaN-safe reductions in `om_add_train2_v1.py`**
- **Location:** `om_add_train2_v1.py`, lines 51, 54, 55.
- **Issue:** Line 51 calls `np.nanmax(b[:, 2])` without checking `len(b) > 0`; lines 54–55 call `P[:, 2].max()` / `PW[:, 2].max()` instead of `np.nanmax` / `np.nanmin`.
- **Concrete example:** On a delayed-open session whose first bar is at `m = 588`, evaluating `m = 590` yields empty `b = a[a[:, 0] <= 585]` and raises `ValueError: zero-size array to reduction operation fmax`.
- **Exact fix:** Add `if not len(b): continue` before `hi, lo = ...` on line 51, and use `np.nanmax` / `np.nanmin` on lines 54–55.