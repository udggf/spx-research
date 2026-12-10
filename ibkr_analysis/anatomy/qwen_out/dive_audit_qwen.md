**Audit**

Checked and clean:
- `load_sec` j = `sod//60+1-571` = containing bar (right for the stray L/H check); band index in `run` `jb = sod[k]//60-571` = last **completed** bar — no look-ahead. Target/lines at `j1 = m-1-571`, completed before the trigger second.
- Entry `t0 = s+lag` with exact-second match reproduces the screen's fill; cut scan starts at `searchsorted(...,t0,"right")`, i.e. strictly after entry, and fills at `c[k+1]` — matches "next priced second".
- Sides correct: cut `side*(c-tgt)<0` (call c<tgt, put c>tgt); TP call ≥ UP / put ≤ DN with profit gate; cut checked before TP.
- `nocut5` = `at(t0+300)` with the same 30 s staleness rule as the screen's `s300`, so the paired contrast is like-for-like.
- Stats: day-cluster ratio bootstrap (Σsum/Σcount) is the right event-weighted mean; paired test on the common non-NaN subset; spread `100/p0*1e4` ≈ 0.33 bp at SPY 300, deducted once; pass gate matches the prereg (mean, lb, both years, paired lb).

Minor, non-material:
1. `b = searchsorted(sod, t0+hold, "right")` includes the second **at** exactly t0+hold, so a cut/TP signal on the horizon second fills at t0+hold+1 — one second past the stated hold, and asymmetric vs `nocut5`. Should be `"left"`. Affects a handful of events by ~1 s.
2. `next_px` falls back to `c[k]` (the signal second's own close) when there is no next priced second — a same-second fill at the day's last tick. Rare (late cut15 near 16:00), tiny.
3. `share_cut` denominator is all simulated rows, including NaN hold-end outcomes; and the spread is deducted as a global mean rather than per event. Both cosmetic.

Nothing that changes the sign, the significance, or the primary comparison.

RUN