"""L3g inputs (PREREG_STAGE3_L3G_crossasset_v1.md) at every C2 decision row: inputs only, no outcomes. Every read is cut at New York
date 2023-12-31. Writes stage3_L3F_out_v1/L3G_C2_rows_inputs_v1.parquet and prints the stamp-convention and coverage checks.
python -I build_C2fx_inputs_v1.py
"""
import os

import numpy as np
import pandas as pd

AN = os.path.dirname(os.path.abspath(__file__))
HF = r"D:\0dte\market_data\hf_gemini"
MMB = os.path.join(AN, "..", "minute_matrix", "v1", "base")
CUT = "2023-12-31"
ROWS = pd.read_parquet(os.path.join(AN, "stage3_L3F_out_v1", "L3F_C2_rows_inputs_v1.parquet"))[["date", "minute"]]
DATES = sorted(ROWS.date.unique())
YEARS = [str(y) for y in range(2016, 2024)]


def minute_frame(sym):
    d = pd.read_parquet(os.path.join(HF, f"{sym}_stock_1m_pre20251103.parquet"), columns=["ts", "open", "close"])
    ny = d.ts.dt.tz_convert("America/New_York")
    d["date"] = ny.dt.strftime("%Y-%m-%d"); d["minute"] = ny.dt.hour * 60 + ny.dt.minute
    d = d[(d.date >= "2016-01-01") & (d.date <= CUT) & (d.minute >= 570) & (d.minute <= 959)]
    return d[["date", "minute", "open", "close"]]


def grids(df):
    """date x minute (570..959) close grid, forward-filled within the session; 09:30 open per date."""
    piv = df.pivot_table(index="date", columns="minute", values="close").reindex(columns=range(570, 960))
    piv = piv.ffill(axis=1)
    o930 = df[df.minute == 570].set_index("date").open
    first = df.sort_values("minute").groupby("date").open.first()  # if the 09:30 bar is missing, the first open of the session
    return piv, o930.reindex(piv.index).fillna(first)


spy_b = pd.concat([pd.read_parquet(os.path.join(MMB, f"{y}.parquet"), columns=["date", "minute", "B_open", "B_close"]) for y in YEARS])
spy_b["date"] = spy_b["date"].astype(str)
spy = spy_b[(spy_b.minute >= 570)].rename(columns={"B_open": "open", "B_close": "close"})
G = {"SPY": grids(spy)}
for s in ("qqq", "tlt", "hyg", "vixy"):
    G[s.upper()] = grids(minute_frame(s))
    print(f"{s}: {G[s.upper()][0].shape[0]} days; missing C2 days {len(set(DATES) - set(G[s.upper()][0].index))}")

# stamp convention: correlation of QQQ and SPY 1-minute returns at lag 0 vs +-1 (sample of days)
rng = np.random.default_rng(5); sample = rng.choice(sorted(set(G["QQQ"][0].index) & set(G["SPY"][0].index)), 300, replace=False)
rq = G["QQQ"][0].loc[sample].diff(axis=1).values[:, 1:].ravel(); rs = G["SPY"][0].loc[sample].diff(axis=1).values[:, 1:].ravel()
ok = np.isfinite(rq) & np.isfinite(rs)


def lagcorr(k):
    a, b = rq.reshape(300, -1), rs.reshape(300, -1)
    if k > 0:
        a, b = a[:, k:], b[:, :-k]
    elif k < 0:
        a, b = a[:, :k], b[:, -k:]
    m = np.isfinite(a) & np.isfinite(b)
    return float(np.corrcoef(a[m], b[m])[0, 1])


print(f"stamp check (QQQ vs SPY minute returns): lag0 {lagcorr(0):.3f}, QQQ leads 1 {lagcorr(-1):.3f}, QQQ lags 1 {lagcorr(1):.3f}")


def ret(sym, dates, mins, w):
    piv, o930 = G[sym]
    p = piv.reindex(dates)
    c_now = p.values[np.arange(len(dates)), np.asarray(mins) - 570]
    if w == "sess":
        ref = o930.reindex(dates).values
    else:
        refm = np.asarray(mins) - w
        ref = np.where(refm >= 570, p.values[np.arange(len(dates)), np.clip(refm - 570, 0, 389)], o930.reindex(dates).values)
    return c_now / ref - 1.0


out = ROWS.copy()
d, m = out.date.values, out.minute.values
for w, nm in ((15, "15m"), (60, "60m"), ("sess", "sess")):
    out[f"X_qqq_rel_{nm}"] = ret("QQQ", d, m, w) - ret("SPY", d, m, w)
for s in ("TLT", "HYG", "VIXY"):
    for w, nm in ((15, "15m"), (60, "60m"), ("sess", "sess")):
        out[f"X_{s.lower()}_{nm}"] = ret(s, d, m, w)


def daily(fn, col):
    x = pd.read_csv(os.path.join(HF, fn)); x["DATE"] = pd.to_datetime(x.DATE).dt.strftime("%Y-%m-%d")
    x = x[x.DATE <= CUT].set_index("DATE")[col].astype(float).sort_index()
    return x


vix, v3m, v9d = daily("cboe_vix_daily_pre20251103.csv", "CLOSE"), daily("cboe_vix3m_daily_pre20251103.csv", "CLOSE"), daily("cboe_vix9d_daily_pre20251103.csv", "CLOSE")
vvix, skew = daily("cboe_vvix_daily_pre20251103.csv", "VVIX"), daily("cboe_skew_daily_pre20251103.csv", "SKEW")


def prev(series, dates):
    """value at the last index date strictly before each date (previous close)."""
    idx = series.index.values
    pos = np.searchsorted(idx, np.asarray(dates), side="left") - 1
    return np.where(pos >= 0, series.values[np.clip(pos, 0, None)], np.nan)


out["X_vix_vix3m_prev"] = np.log(prev(vix, d) / prev(v3m, d))
out["X_vix9d_vix_prev"] = np.log(prev(v9d, d) / prev(vix, d))
out["X_vvix_prev"] = prev(vvix, d)
out["X_skew_prev"] = prev(skew, d)
cols = [c for c in out.columns if c.startswith("X_")]
assert len(cols) == 16 and len(out) == 7996
print("missing share per input:", out[cols].isna().mean().round(4).to_dict())
print("value ranges (1%..99%):", {c: [round(float(out[c].quantile(.01)), 4), round(float(out[c].quantile(.99)), 4)] for c in cols})
fn = os.path.join(AN, "stage3_L3F_out_v1", "L3G_C2_rows_inputs_v1.parquet")
out.to_parquet(fn, index=False)
print("wrote", fn)
