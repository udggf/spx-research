"""Overnight ES features per SPY trading day (PREREG_2026-11-26_overnight-es_v1.md). Only bars before 09:30 New York are read.
train2: ~/mm/venv/bin/python -I overnight_es_features_v1.py <es_futures_1m parquet> ~/mm/in/lockbox_build <out parquet>"""
import os, sys
import numpy as np, pandas as pd

ESF, BD, OUTP = sys.argv[1:4]
es = pd.read_parquet(ESF, columns=["ts", "high", "low", "close", "volume"]).sort_values("ts").reset_index(drop=True)
ts = pd.to_datetime(es.ts, utc=True).dt.tz_convert("America/New_York"); t64 = ts.dt.tz_localize(None).values.astype("datetime64[m]").astype(np.int64)
cl, hi, lo, vo = es.close.values, es.high.values, es.low.values, es.volume.fillna(0).values
start = np.r_[True, np.diff(t64) >= 45]                                   # first bar after the daily halt / weekend
YEARS = [str(y) for y in range(2016, 2026)]
b = pd.concat([pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_close"]) for y in YEARS], ignore_index=True)
b["date"] = b.date.astype(str).str[:10]; b["minute"] = b.minute.astype(int)
days = sorted(b.date.unique()); px = b.set_index(["date", "minute"]).B_close


def at(T):                                        # last ES close at or before minute T (int minutes since epoch)
    k = np.searchsorted(t64, T, side="right") - 1; return k


rows = []
for i in range(1, len(days)):
    d, pdv = days[i], days[i - 1]
    D0 = np.datetime64(d, "m").astype(np.int64); P0 = np.datetime64(pdv, "m").astype(np.int64)
    k0929, k0829, k0300, kprev = at(D0 + 9 * 60 + 29), at(D0 + 8 * 60 + 29), at(D0 + 3 * 60), at(P0 + 15 * 60 + 59)
    if min(k0929, k0829, k0300, kprev) < 0 or t64[k0929] < D0 + 9 * 60 or t64[kprev] < P0 + 15 * 60:
        continue
    ss = np.where(start[:k0929 + 1])[0]; ks = ss[-1]                       # session start before today's 09:29
    if t64[ks] < P0 + 16 * 60 or ks > k0300:
        continue
    w = slice(ks, k0929 + 1); H, L = hi[w].max(), lo[w].min()
    try:
        spy_gap = px[(d, 570)] / px[(pdv, 959)] - 1
    except KeyError:
        spy_gap = np.nan
    rows.append(dict(date=d, ON=(cl[k0929] / cl[kprev] - 1) * 1e4, ASIA=(cl[k0300] / cl[ks] - 1) * 1e4, EUROPE=(cl[k0829] / cl[k0300] - 1) * 1e4,
                     PRE=(cl[k0929] / cl[k0829] - 1) * 1e4, rng=(H - L) / cl[k0929], vol=vo[w].sum(), ONPOS=(cl[k0929] - L) / (H - L) if H > L else 0.5,
                     spy_gap_bp=spy_gap * 1e4))
F = pd.DataFrame(rows)
F["ONRANGE"] = F.rng / F.rng.rolling(20).mean().shift(1); F["ONVOL"] = F.vol / F.vol.rolling(20).mean().shift(1)
F["roll_drop"] = (F.ON - F.spy_gap_bp).abs() > 40
print("days", len(F), "roll-guard drops", int(F.roll_drop.sum()), "corr(ON, SPY gap)", round(float(F.loc[~F.roll_drop, ["ON", "spy_gap_bp"]].corr().iloc[0, 1]), 3))
F = F[~F.roll_drop].drop(columns=["rng", "vol", "roll_drop"])
F.to_parquet(OUTP); print(F.describe().T.round(2))
