"""Extra inputs from Gemini's verified files, 2018-2023 only (2024 locked): SPY/QQQ option order flow (5-minute, buyer- vs
seller-initiated), intraday cross-asset moves (VIXY, QQQ, IWM, TLT, HYG, GLD), and prior-day Cboe volatility indices.
Everything is cut at the decision time T: 1-minute bars labelled before T; 5-minute flow bars that START at or before T-5."""
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = Path(__file__).parent
R = r"D:\0dte\market_data\hf_gemini"
LO, HI = "2017-12-01", "2024-01-01"
key = pd.read_parquet(HERE / "ml_2018_2023.parquet", columns=["night", "T"]).drop_duplicates().sort_values(["night", "T"]).reset_index(drop=True)
assert key.night.max() < HI
out = key.copy()


def et(df):
    df["et"] = df.ts.dt.tz_convert("America/New_York"); df = df[(df.et >= LO) & (df.et < HI)].copy()
    df["night"] = df.et.dt.strftime("%Y-%m-%d"); df["m"] = df.et.dt.hour * 60 + df.et.dt.minute
    return df


# ---- intraday cross-asset: return since the open and over the last 30 minutes, at T ----
spy = et(pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet", columns=["ts", "close", "open"]))
spy = spy[(spy.m >= 570) & (spy.m < 960)]


def asof_cols(px, tag):
    px = px[(px.m >= 570) & (px.m < 960)].sort_values(["night", "m"])
    op = px.groupby("night").open.first().rename("op")
    rows = []
    for night, g in px.groupby("night"):
        m = g.m.to_numpy(); c = g.close.to_numpy(); o = op[night]
        ks = key[key.night == night]["T"].to_numpy()
        if len(ks) == 0:
            continue
        i_now = np.searchsorted(m, ks - 1, side="right") - 1          # last bar labelled <= T-1
        i_30 = np.searchsorted(m, ks - 31, side="right") - 1
        now = np.where(i_now >= 0, c[np.clip(i_now, 0, None)], np.nan); b30 = np.where(i_30 >= 0, c[np.clip(i_30, 0, None)], np.nan)
        stale = np.where(i_now >= 0, (ks - 1) - m[np.clip(i_now, 0, None)], 999)
        now = np.where(stale <= 10, now, np.nan)
        rows.append(pd.DataFrame({"night": night, "T": ks, f"x_{tag}_open": (now / o - 1) * 100, f"x_{tag}_30": (now / b30 - 1) * 100}))
    return pd.concat(rows, ignore_index=True)


sp = asof_cols(spy, "spy")
out = out.merge(sp, on=["night", "T"], how="left")
for tag in ("vixy", "qqq", "iwm", "tlt", "hyg", "gld"):
    px = et(pq.read_table(R + rf"\{tag}_stock_1m_pre20251103.parquet", columns=["ts", "open", "close"]).to_pandas())
    out = out.merge(asof_cols(px, tag), on=["night", "T"], how="left")
    if tag in ("qqq", "iwm"):
        out[f"x_{tag}_rel_open"] = out[f"x_{tag}_open"] - out.x_spy_open
    print(tag, "coverage", round(float(out[f"x_{tag}_open"].notna().mean()), 3), flush=True)
out = out.drop(columns=["x_spy_open", "x_spy_30"])

# ---- option order flow, 5-minute bars (bar START stamps): windows that end at or before T ----
fl = pq.read_table(R + r"\options_flow_5m_universe_pre20251103.parquet", filters=[("symbol", "in", ["SPY", "QQQ"])]).to_pandas()
fl = et(fl); fl = fl[(fl.m >= 570) & (fl.m < 960)]
num = [c for c in fl.columns if c.endswith(("volume", "premium"))]
for sym in ("SPY", "QQQ"):
    f = fl[fl.symbol == sym].sort_values(["night", "m"]); rows = []
    hist = {}                                                            # total premium by minute for the relative-activity input
    for night, g in f.groupby("night"):
        ks = key[key.night == night]["T"].to_numpy()
        if len(ks) == 0:
            continue
        m = g.m.to_numpy(); A = g[num].to_numpy(float); cs = np.vstack([np.zeros(len(num)), np.cumsum(A, axis=0)])
        ix = {c: i for i, c in enumerate(num)}
        rec = {"night": night, "T": ks}
        for win, lab in ((15, "15"), (30, "30"), (400, "day")):
            hi_i = np.searchsorted(m, ks - 5, side="right"); lo_i = np.searchsorted(m, ks - 5 - win, side="right")
            S = cs[hi_i] - cs[lo_i]
            cp, pp = S[:, ix["call_premium"]], S[:, ix["put_premium"]]
            ca, cb, pa, pb = S[:, ix["call_ask_premium"]], S[:, ix["call_bid_premium"]], S[:, ix["put_ask_premium"]], S[:, ix["put_bid_premium"]]
            with np.errstate(divide="ignore", invalid="ignore"):
                rec[f"fl_{sym}_pc_prem_{lab}"] = pp / (cp + pp)
                rec[f"fl_{sym}_call_buy_{lab}"] = (ca - cb) / cp
                rec[f"fl_{sym}_put_buy_{lab}"] = (pa - pb) / pp
                rec[f"fl_{sym}_net_{lab}"] = ((ca - cb) - (pa - pb)) / (cp + pp)
                rec[f"fl_{sym}_pc_vol_{lab}"] = S[:, ix["put_volume"]] / (S[:, ix["call_volume"]] + S[:, ix["put_volume"]])
            if lab == "day":
                tot = cp + pp; prior = [hist[d] for d in list(hist)[-10:]]
                base = np.array([np.nanmean([h.get(int(k), np.nan) for h in prior]) if len(prior) >= 5 and any(int(k) in h for h in prior) else np.nan for k in ks])
                rec[f"fl_{sym}_activity"] = tot / base
                hist[night] = dict(zip(ks.astype(int), tot))
        rows.append(pd.DataFrame(rec))
    out = out.merge(pd.concat(rows, ignore_index=True), on=["night", "T"], how="left")
    print(sym, "flow coverage", round(float(out[f"fl_{sym}_net_30"].notna().mean()), 3), flush=True)

# ---- prior-day Cboe volatility indices (yesterday's close; today's open where the file has one) ----
def daily(name, col="CLOSE"):
    c = pd.read_csv(R + rf"\cboe_{name}_daily_pre20251103.csv"); c.columns = [x.upper() for x in c.columns]
    c["night"] = pd.to_datetime(c.DATE).dt.strftime("%Y-%m-%d"); c = c[c.night < HI].sort_values("night")
    return c.set_index("night")


vix, v9, v3, v1d = daily("vix"), daily("vix9d"), daily("vix3m"), daily("vix1d")
vv = daily("vvix").VVIX; sk = daily("skew").SKEW
days = sorted(key.night.unique()); d = pd.DataFrame(index=days)
prev = lambda s: s.shift(1).reindex(days)                                      # noqa: E731  yesterday's value, by that file's own calendar
d["vi_9d_over_vix"] = prev(v9.CLOSE) / prev(vix.CLOSE); d["vi_vix_over_3m"] = prev(vix.CLOSE) / prev(v3.CLOSE)
d["vi_vvix"] = prev(vv); d["vi_skew"] = prev(sk); d["vi_1d"] = prev(v1d.CLOSE); d["vi_1d_over_vix"] = prev(v1d.CLOSE) / prev(vix.CLOSE)
d["vi_9d_open_gap"] = v9.OPEN.reindex(days) / prev(v9.CLOSE) - 1; d["vi_1d_open_gap"] = v1d.OPEN.reindex(days) / prev(v1d.CLOSE) - 1
out = out.merge(d.reset_index().rename(columns={"index": "night"}), on="night", how="left")
X = [c for c in out.columns if c not in ("night", "T")]
out[X] = out[X].replace([np.inf, -np.inf], np.nan).astype("float32")
out.to_parquet(HERE / "extra_2018_2023.parquet", index=False)
print("saved", out.shape, "| NaN share of the worst columns:", out[X].isna().mean().sort_values(ascending=False).head(6).round(3).to_dict())
