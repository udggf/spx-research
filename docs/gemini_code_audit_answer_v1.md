**(a) Look-ahead:** no bug found.

**(b) Mirror/flip errors:** no bug found.

**(c) Simulator errors (`iw15_imp3_grid_v1.py`):**

1. **`iw15_imp3_grid_v1.py`, line 40** — `sig = c & np.r_[np.zeros(5, bool), c[:-5]]` only checks the endpoints `s` and `s - 5`, ignoring `s - 4, s - 3, s - 2, s - 1`. A condition that fails during those 4 seconds and turns true again at `s` falsely triggers as "held 5 s".
   **Fix:** require all 6 consecutive 1 s samples spanning `[s - 5, s]` to be true (see combined fix below).

2. **`iw15_imp3_grid_v1.py`, lines 39–40** — applying `(S >= sa) & (S <= sb)` (and `(a >= lo) & (a <= hi)`) before the 5 s hold check zeroes out `c` for `S < sa`, making `sig` always `False` on `[sa, sa + 4]` and silently truncating every decision window `[s_lo, s_hi]` to `[s_lo + 5, s_hi]` even when `base` already held for 5 s prior to `s_lo`. It also forces the ask band itself to hold for 5 s rather than the stated edge rule (`side ahead, model >= ask+fee+0.03 held 5 s`).
   **Fix:** compute the 5 s hold on `base` before the `CELLS` loop, then apply the cell's time and ask bands:
   ```python
   # before the `for ci, ... in enumerate(CELLS):` loop (after line 36):
   hold = np.convolve(base.astype(np.int8), np.ones(6, np.int8))[:len(base)] == 6
   # inside the loop (replacing lines 39-40):
   sig = hold & (S >= sa) & (S <= sb) & (a >= lo) & (a <= hi)
   ```
   *(If the ask band `[lo, hi]` is also intended to hold for 5 s, run the same 6-sample convolution on `base & (a >= lo) & (a <= hi)` and apply `(S >= sa) & (S <= sb)` afterward.)*

**(d) `iw15_build_v5.py`:** no bug found.

---
Claude note (12 Dec): (c) is not changed. "Held 5 s" = condition true at s and s-5, with the ask band inside the condition, is the FROZEN cell-P rule of the step-3 simulator (and the judge); iw15_imp3_grid_v1.py reproduces it exactly (parity 1,139/1,494 fills). A strict 6-sample hold is a candidate variant for a later PREREG, not a fix.
