**Audit — PREREG_2026-12-06_owner-context-vetoes_v1 vs script**

Checked and OK: `last_q` floors for 5m/15m and the `E60<=m` count for 60m (q=-1 → previous day's last via `i*n-1`); `C60 = C0[:, E60-571]` (630..930, 960); V1 side/trend logic (`t5 == -side`), lower-band touch + close-above for puts, upper-band mirror for calls, strictly later bar up to j; V2 |z15|≥0.8 with t15==0; V3 sign `side*(c15-mid15)<0`; bands rolling on observed closes only (backward-only, cross-day allowed); entry `je=j+1` and `o[je+k]` with the `<390` guard; day-clustered bootstrap `sum(sm)/sum(cn)` and per-day paired diff; pass gate matches the four primary conditions.

**Problems**

1. `zs.append(side * (c[j] - mid_) / (2 * sd_) ...)` (V4 loop) — uses the **1-minute** close against the 5m/15m/60m bands. V4 is a per-timeframe stretch: z must be that timeframe's own last completed close (as V2 defines z15). As written the 15m leg does not even equal `z15`, and the 60m leg is a 1m close on hourly bands — wrong veto set in both directions.
   Fix: `c_, mid_, sd_ = band_at(tf, i, m); zs.append(side * (c_ - mid_) / (2 * sd_) if np.isfinite(mid_) else np.nan)`.

2. `assert T["di"].max() <= 20201231 and len(T) == 1200` — only the upper end of the prereg window is enforced; a pre-2019 row would pass silently.
   Fix: add `and T["di"].min() >= 20190101`.

**FIX FIRST**