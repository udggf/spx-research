"""Gamma-exposure inputs from the per-strike open-interest file (Kaggle, CC0) + the SqueezeMetrics daily index. 2018-2023 only.
TIMING (measured, oi_timing.py): open_interest on row D is the figure known BEFORE the open of D (new contracts that trade on
their first day show 0; the change lines up with the previous day's volume). Every other column on row D (prices, IV, greeks) is
end-of-day D, so implied volatility is taken from row D-1. Dealer sign convention (assumed, as usual): long calls, short puts."""
from math import pi
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = Path(__file__).parent
P = r"D:\0dte\market_data\hf_gemini\batch4\spy_oi_by_strike_kaggle.parquet"
key = pd.read_parquet(HERE / "ml_2018_2023.parquet", columns=["night", "T", "spot"]).drop_duplicates(["night", "T"]).sort_values(["night", "T"])
assert key.night.max() <= "2023-12-31"
s = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet", columns=["ts", "open", "high", "low", "close"])
s["et"] = s.ts.dt.tz_convert("America/New_York"); s = s[(s.et >= "2018-01-01") & (s.et < "2024-01-01")]
s["night"] = s.et.dt.strftime("%Y-%m-%d"); s["m"] = s.et.dt.hour * 60 + s.et.dt.minute; s = s[(s.m >= 570) & (s.m < 960)]
stock = {d: g.set_index("m") for d, g in s.groupby("night")}


def gamma(S, K, tau, iv):
    iv = np.clip(iv, 0.03, 3.0); tau = np.maximum(tau, 5 / (60 * 24 * 365)); sq = iv * np.sqrt(tau)
    d1 = (np.log(S / K) + 0.5 * iv * iv * tau) / sq
    return np.exp(-0.5 * d1 * d1) / (np.sqrt(2 * pi) * S * sq)


rows = []; prev = None; prev_date = None
for y in range(2017, 2024):
    lo = f"{y}-12-01" if y == 2017 else f"{y}-01-01"
    t = pq.read_table(P, columns=["date", "expiry", "strike", "right", "open_interest", "implied_volatility"], filters=[("date", ">=", lo), ("date", "<", f"{y + 1}-01-01")]).to_pandas()
    t["date"] = t.date.astype(str).str[:10]; t["expiry"] = t.expiry.astype(str).str[:10]; t["cp"] = np.where(t.right.astype(str).str[0].str.lower() == "c", 1.0, -1.0)
    assert t.date.max() < "2024-01-01"
    for d, g in t.groupby("date"):
        if prev is not None and d in stock and d in set(key.night):
            k = key[key.night == d]; b = stock[d]; op = float(b.open.iloc[0])
            j = g.merge(prev[["expiry", "strike", "cp", "implied_volatility"]], on=["expiry", "strike", "cp"], how="left", suffixes=("", "_prev"))
            j = j[(j.expiry >= d) & (j.open_interest > 0) & j.implied_volatility_prev.notna() & (j.strike > op * 0.90) & (j.strike < op * 1.10)]
            dte = (pd.to_datetime(j.expiry) - pd.Timestamp(d)).dt.days.to_numpy(); j = j[dte <= 60]; dte = dte[dte <= 60]
            if len(j) >= 50:
                K = j.strike.to_numpy(); oi = j.open_interest.to_numpy(float); cp = j.cp.to_numpy(); iv = j.implied_volatility_prev.to_numpy(float); is0 = dte == 0

                def gex(S, T):
                    tau = (dte + (960 - T) / 1440) / 365
                    return gamma(S, K, tau, iv) * oi * 100 * S * S * 0.01 / 1e9          # $bn per 1% move, per contract line

                # daily levels, computed at the open with what was known then
                g0 = gex(op, 570); byk = pd.DataFrame({"K": K, "c": np.where(cp > 0, g0, 0), "p": np.where(cp < 0, g0, 0)}).groupby("K").sum()
                near = byk[(byk.index > op * 0.94) & (byk.index < op * 1.06)]
                cw = float(near.c.idxmax()); pw = float(near.p.idxmax())
                grid = op * (1 + np.arange(-0.04, 0.0401, 0.0025)); net = np.array([float((gex(x, 570) * cp).sum()) for x in grid])
                sgn = np.sign(net); cross = np.where(sgn[1:] * sgn[:-1] < 0)[0]
                flip = np.nan
                if len(cross):
                    i = cross[np.argmin(np.abs(grid[cross] - op))]; flip = float(grid[i] - net[i] * (grid[i + 1] - grid[i]) / (net[i + 1] - net[i]))
                oi0 = pd.DataFrame({"K": K[is0], "oi": oi[is0]}).groupby("K").oi.sum() if is0.any() else pd.Series(dtype=float)
                pin = float(oi0.idxmax()) if len(oi0) else np.nan
                wk = dte <= 7; pc_oi = float(oi[wk & (cp < 0)].sum() / max(1.0, oi[wk & (cp > 0)].sum()))
                hi_so_far = b.high.cummax(); lo_so_far = b.low.cummin()
                for T, S in zip(k["T"].to_numpy(), k.spot.to_numpy()):
                    gl = gex(S, T); n = float((gl * cp).sum()); a = float(gl.sum()); n0 = float((gl[is0] * cp[is0]).sum()) if is0.any() else 0.0; a0 = float(gl[is0].sum()) if is0.any() else 0.0
                    h = float(hi_so_far.get(T - 1, np.nan)); l_ = float(lo_so_far.get(T - 1, np.nan))
                    rows.append(dict(night=d, T=T, gx_net=n, gx_abs=a, gx_net_norm=n / a if a > 0 else np.nan, gx_0dte_net=n0, gx_0dte_share=a0 / a if a > 0 else np.nan,
                                     gx_callwall_dist=(cw - S) / S * 100, gx_putwall_dist=(S - pw) / S * 100, gx_pos_in_walls=(S - pw) / (cw - pw) if cw > pw else np.nan,
                                     gx_flip_dist=(S - flip) / S * 100 if flip == flip else np.nan, gx_pin_dist=(S - pin) / S * 100 if pin == pin else np.nan,
                                     gx_broke_callwall=float(h > cw and op <= cw), gx_broke_putwall=float(l_ < pw and op >= pw),
                                     gx_crossed_flip=float(flip == flip and ((op - flip) * (S - flip) < 0)), gx_touched_flip=float(flip == flip and l_ <= flip <= h),
                                     gx_net_open=float(net[len(net) // 2]), gx_pc_oi_7d=pc_oi, gx_oi0_near=float(np.log1p(oi[is0 & (np.abs(K - S) < S * 0.01)].sum())) if is0.any() else np.nan))
        prev = g; prev_date = d
    print(y, "rows", len(rows), flush=True)
G = pd.DataFrame(rows)
sq = pd.read_csv(r"D:\0dte\market_data\hf_gemini\batch4\squeezemetrics_dix_gex.csv"); sq["date"] = sq.date.astype(str).str[:10]; sq = sq[sq.date < "2024-01-01"].sort_values("date")
sq["sq_dix"] = sq.dix.shift(1); sq["sq_gex"] = sq.gex.shift(1) / 1e9; sq["sq_gex_chg"] = (sq.gex.shift(1) - sq.gex.shift(2)) / 1e9; sq["sq_dix_chg5"] = sq.dix.shift(1) - sq.dix.shift(6)   # yesterday's published values only
ex = pd.read_parquet(HERE / "ev" / "extra_2018_2023.parquet")
out = ex.merge(G, on=["night", "T"], how="left").merge(sq[["date", "sq_dix", "sq_gex", "sq_gex_chg", "sq_dix_chg5"]].rename(columns={"date": "night"}), on="night", how="left")
new = [c for c in out.columns if c.startswith(("gx_", "sq_"))]; out[new] = out[new].astype("float32")
(HERE / "gx").mkdir(exist_ok=True); out.to_parquet(HERE / "gx" / "extra_2018_2023.parquet", index=False)
print("saved", out.shape, "| gamma inputs:", len(new), "| coverage:", round(float(out.gx_net.notna().mean()), 3), "| NaN share flip:", round(float(out.gx_flip_dist.isna().mean()), 3))
print(out[new].describe().T[["mean", "std", "min", "max"]].round(3).to_string())
print("correlation of my net gamma (at the open) with the SqueezeMetrics index (yesterday's):", round(float(out.drop_duplicates('night')[["gx_net_open", "sq_gex"]].corr().iloc[0, 1]), 3))
