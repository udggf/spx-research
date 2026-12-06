## Audit

**1. "Early" exits include ties with OWN — real, and it corrupts two prereg statistics.**
`manage_x` tests `"B"`/`"E"` *before* `time`/`opposite`/`close`. When the band/engulfing condition fires on the very bar where OWN would exit anyway (typically `m == entry_m + HOLD`, or `last_bar`), the exit bar and price are identical to OWN, but `why` is labelled `band`/`engulf`. Then

```
early = T[f"{v}_why"].isin(["band", "engulf"])
```

counts those as early exits: `early_share` is overstated, and `early_trades_variant_bp` / `early_trades_own_bp` are diluted toward each other by construction (diff = 0 rows). The paired XB−OWN test is unaffected (those rows are correctly 0), so only the shown early-exit block is wrong.
Fix: define early by strict earliness, keeping `why` for description only:
`early = T[f"{v}_hold"] < T["OWN_hold"]` (equivalently, have `manage_x` return `xm` and compare to `OWN_xm`).

**2. Off-by-one in the engulfing warm-up (minor).**
`if j < 21 ...: return False` — at `j == 20` the window `c[j-20:j]` is already the full 20 prior bars and `j-1 = 19` is valid, so one legitimate bar per day is discarded. Fix: `if j < 20`.

**3. The book self-check is narrower than the prereg claim (verification gap, not a bug).**
`own_matches_book_max_abs` only proves `manage_x(mode='')` ≡ `manage` — which it is, line for line. It does not prove the trade set is arm A of the full read: `run_book(day, cs, clarity, CA, 0.05)` hardcodes the tie, and `DAYS` adds `TRAIN(d)` on top of the date window. Fix: assert `DAYS == [d for d in ALLD if 20190101 <= d <= 20201231]` and check the trade count/`bp` against the stored full-read arm A book (or read `tie` from the same config the engine uses) before trusting the comparison.

Checked and clean: entry fill `o[entry_m-571+1]`, exit fill `o[j+1]` with the engine's `c[j]` fallback, `m%5==0` ↔ `c5[(m-575)//5]`, `zones_at(m-1)`, band rolling is trailing (`min_periods=20`, `ddof=0`) and uses closes only up to bar `j` — cross-session window is what a 1m chart shows and is causal, no 2021+ leakage; profit measured against the entry open; call→`h>=UP`, put→`l<=DN`; engulfing colour/coverage/`1.5×` mean of `j-20:j` all use bar `j` and earlier; XBE = earlier of the two; day-clustered ratio bootstrap (`sum(sum)/sum(count)`, 2.5th percentile) is the right estimator for the trade-weighted mean, and the carry-forward flag matches the prereg exactly.

FIX FIRST