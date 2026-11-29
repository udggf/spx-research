"""Quality check (free; PREREG to come for the multi-year GEX test): does SPY GEX built from 1-minute TRADE prices (owner's
hf_spy_options bars) agree with GEX built from quote mids (owner's chain, as in spy_gex_intraday_v1.py), on the days where both exist
(2025-11-03 .. 2025-12-31) with the open interest already bought (~/mm/gex/oi)? Same decision grid, same OI, same band.
train2: cd ~/mm/gex && nice -n 10 ~/mm/venv/bin/python -I -W ignore gex_trade_vs_quote_check_v1.py"""
import json
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

sys.argv = [sys.argv[0], os.path.expanduser("~/mm/gex/oi"), "unused", os.path.expanduser("~/mm/gex/out")]
sys.path.insert(0, os.path.expanduser("~/mm/gex"))
import spy_gex_intraday_v1 as G  # noqa: E402

HF = os.path.expanduser("~/mm/in/hf_spy_options")
hf = ds.dataset([os.path.join(HF, f) for f in sorted(os.listdir(HF)) if f.endswith(".parquet")], format="parquet")
Q = pd.read_parquet(os.path.expanduser("~/mm/gex/out/gex_rows.parquet"))
days = sorted(d for d in Q.date.unique() if d <= "2025-12-31")


def trade_day(day):
    f = os.path.join(G.OI_DIR, f"{day}.parquet")
    st = pd.read_parquet(f); st = st[st.stat_type == 9].copy()
    mn, _, _ = G.nymin(pd.to_datetime(st.ts_recv, utc=True))
    dloc = pd.to_datetime(st.ts_recv, utc=True).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d").values
    st = st[(dloc < day) | ((dloc == day) & (mn < 570))]
    oi = st.sort_values("ts_recv").groupby("symbol").quantity.last(); oi = oi[oi > 0]
    spy = G.spy_minutes(day)
    d0 = pd.Timestamp(day, tz="America/New_York")
    t = hf.to_table(columns=["ts", "expiry", "right", "strike", "close"],
                    filter=(ds.field("expiry") >= d0.date()) & (ds.field("expiry") <= (d0 + pd.Timedelta(days=7)).date())
                    & (ds.field("ts") >= d0.tz_convert("UTC")) & (ds.field("ts") < (d0 + pd.Timedelta(days=1)).tz_convert("UTC"))).to_pandas()
    t["symbol"] = [f"SPY   {pd.Timestamp(e):%y%m%d}{r}{int(round(k * 1000)):08d}" for e, r, k in zip(t.expiry, t.right, t.strike)]
    t = t[t.symbol.isin(oi.index)]
    m, _, _ = G.nymin(t.ts); t["m"] = m + 1                      # a bar's close is known at its end
    W = t.pivot_table(index="m", columns="symbol", values="close", aggfunc="last").reindex(range(G.M0, G.M1 + 1)).ffill(limit=15)
    sy = W.columns.values; cp = np.array([s[12] == "C" for s in sy]); K = np.array([int(s[13:21]) / 1000 for s in sy])
    ex = pd.to_datetime(["20" + s[6:12] for s in sy], format="%Y%m%d"); dd = (ex - pd.Timestamp(day)).days.values
    OI = oi.reindex(sy).values.astype(float); sgn = np.where(cp, 1.0, -1.0); out = []
    for T in G.DEC:
        S = spy[T - G.M0]; px = W.loc[T].values
        if not np.isfinite(S):
            continue
        tau = (dd * 1440 + (960 - T)) / (365 * 1440.0); ok = np.isfinite(px) & (tau > 0) & np.isfinite(OI)
        if ok.sum() < 20:
            continue
        iv = G.implied_vol(S, K[ok], tau[ok], px[ok], cp[ok]); g = np.isfinite(iv)
        Kg, tg, ivg, OIg, sg = K[ok][g], tau[ok][g], iv[g], OI[ok][g], sgn[ok][g]
        gx = lambda Sx: float(np.sum(sg * G.gamma(Sx, Kg, tg, ivg) * OIg * 100 * Sx * Sx * 0.01))  # noqa: E731
        G0 = gx(S); curve = np.array([gx(S * (1 + k)) for k in G.KGRID]); ch = np.where(np.sign(curve) != np.sign(G0))[0]
        flip = (G.KGRID[ch[np.argmin(np.abs(G.KGRID[ch]))]] * 1e4) if len(ch) else (-400.0 if G0 > 0 else 400.0)
        out.append(dict(date=day, minute=T, GEX_t=G0, FLIP_t=flip, n_t=int(g.sum())))
    return out


rows = []
for d in days:
    try:
        rows += trade_day(d)
    except Exception as e:  # noqa: BLE001
        print(d, "error", repr(e)[:120], flush=True)
T = pd.DataFrame(rows)
M = Q.merge(T, on=["date", "minute"])
both = M[(M.FLIP.abs() < 400) & (M.FLIP_t.abs() < 400)]
res = dict(days=int(M.date.nunique()), decisions=int(len(M)),
           corr_gex=round(float(np.corrcoef(M.GEX, M.GEX_t)[0, 1]), 3),
           corr_gex_rank=round(float(M[["GEX", "GEX_t"]].rank().corr().iloc[0, 1]), 3),
           sign_agree=round(float((np.sign(M.GEX) == np.sign(M.GEX_t)).mean()), 3),
           ratio_median=round(float((M.GEX_t / M.GEX).median()), 3),
           flip_diff_bp_median_abs=round(float((both.FLIP - both.FLIP_t).abs().median()), 1) if len(both) else None,
           flip_both_near=int(len(both)), contracts_quote_median=int(M.n.median()), contracts_trade_median=int(M.n_t.median()),
           by_minute_corr={int(k): round(float(np.corrcoef(g.GEX, g.GEX_t)[0, 1]), 3) for k, g in M.groupby("minute") if k in (600, 720, 840, 900)})
print(json.dumps(res, indent=1), flush=True)
json.dump(res, open(os.path.expanduser("~/mm/gex/gex_trade_vs_quote_check_v1.json"), "w"), indent=1)
