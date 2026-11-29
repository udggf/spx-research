"""Technical / candlestick / chart-pattern panel (the crypto_touch lab indicators, clock-aligned version) on HF SPY bars,
plus daily VIX features. Train + validation period only (to 2023-12-31); 2024 locked. Includes a no-lookahead truncation test."""
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, r"C:\Users\ZheZheng Xin\polymarket-weather-bot\crypto_touch\lab")
from updown_ta import _roll, candles, ema, htf, rsi, ta2, tdx_sma, v1  # noqa: E402
from updown_t4 import _atr, _fvg, _psar, _supertrend  # noqa: E402
from updown_pat import patterns as chart_patterns  # noqa: E402

HERE = Path(__file__).parent
END = "2024-01-01"


def panel(one: pd.DataFrame) -> pd.DataFrame:
    """Same computation as D:/0dte/market_data/test_crypto_ta_on_spy_opra.py::compute_crypto_ta_panel (clock-aligned 5m/15m/1h)."""
    idx = one.index; x1 = one[["o", "h", "l", "c"]].reset_index(drop=True)
    mfo = one["min_from_open"].to_numpy(dtype=int); open_ep = idx.to_numpy(dtype=np.int64) - 60 - mfo * 60
    lr = np.log(x1.c).diff(); vol60 = lr.rolling(60).std().replace(0, np.nan)
    f = pd.DataFrame(index=idx)
    for n in (1, 3, 5, 15, 30, 60, 240):
        f[f"ta_r{n}_z"] = (np.log(x1.c / x1.c.shift(n)) / (vol60 * np.sqrt(n))).to_numpy()
    f["ta_volratio"] = (lr.rolling(15).std() / vol60).to_numpy()
    f["ta_rsi6_1m"] = rsi(x1.c, 6).to_numpy()
    macd = ema(x1.c, 12) - ema(x1.c, 26)
    f["ta_macdh_1m"] = ((macd - ema(macd, 9)) / (x1.c * vol60)).to_numpy()
    l9, h9 = x1.l.rolling(9).min(), x1.h.rolling(9).max()
    kk = tdx_sma((100 * (x1.c - l9) / (h9 - l9).replace(0, np.nan)).fillna(50), 3); dd = tdx_sma(kk, 3)
    f["ta_kdj_k"] = kk.to_numpy(); f["ta_kdj_j"] = (3 * kk - 2 * dd).to_numpy()
    tp = (x1.h + x1.l + x1.c) / 3
    f["ta_cci20"] = ((tp - tp.rolling(20).mean()) / (0.015 * _roll(tp, 20, lambda w: np.abs(w - w.mean(axis=1, keepdims=True)).mean(axis=1))).replace(0, np.nan)).to_numpy()
    f["ta_wr14"] = (-100 * (x1.h.rolling(14).max() - x1.c) / (x1.h.rolling(14).max() - x1.l.rolling(14).min()).replace(0, np.nan)).to_numpy()
    g1 = v1(x1, "1m").join(candles(x1, "1m")).join(ta2(x1, "1m")); g1.index = idx; f = f.join(g1)
    for m, tag in ((5, "5m"), (15, "15m"), (60, "1h")):
        bend = open_ep + np.minimum(390, (mfo // m + 1) * m) * 60
        xm = pd.DataFrame({"b": bend, "o": x1.o.to_numpy(), "h": x1.h.to_numpy(), "l": x1.l.to_numpy(), "c": x1.c.to_numpy()}).groupby("b", sort=True).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"))
        xi = xm.index; xr = xm.reset_index(drop=True)
        gm = v1(xr, tag)
        if m <= 15:
            gm = gm.join(candles(xr, tag))
            if m == 5:
                gm = gm.join(ta2(xr, tag))
            pat = chart_patterns(xr.o.to_numpy(), xr.h.to_numpy(), xr.l.to_numpy(), xr.c.to_numpy())
            for i, nm in enumerate(["hs", "hsn", "dbl", "flag", "flags", "tri", "sym"]):
                gm[f"pat_{nm}_{tag}"] = pat[:, i]
        if m >= 15:
            gm = gm.join(htf(xr, tag))
        gm.index = xi
        # a bucket is visible only once it has ENDED: its values are stamped at the bucket's end time
        f = f.join(gm.reindex(idx, method="ffill"))
        if m == 5:
            atr5 = _atr(xr, 14).to_numpy(); sar5, sard5 = _psar(xr.h.to_numpy(), xr.l.to_numpy())
            st5, std5 = _supertrend(xr.h.to_numpy(), xr.l.to_numpy(), xr.c.to_numpy(), atr5); db5, ds5, nb5, ns5 = _fvg(xr.h.to_numpy(), xr.l.to_numpy(), xr.c.to_numpy(), atr5)
            g4 = pd.DataFrame({"t4_psar_dir_5m": sard5, "t4_psar_dist_5m": (xr.c.to_numpy() - sar5) / np.where(atr5 > 0, atr5, np.nan), "t4_supertrend_dir_5m": std5,
                               "t4_fvg_bull_dist_5m": db5, "t4_fvg_bear_dist_5m": ds5, "t4_fvg_net_cnt_5m": nb5 - ns5}, index=xi)
            f = f.join(g4.reindex(idx, method="ffill"))
    return f


s = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet")
s["et"] = s.ts.dt.tz_convert("America/New_York"); s = s[(s.et >= "2017-10-01") & (s.et < END)]
s["hm"] = s.et.dt.hour * 60 + s.et.dt.minute; s = s[(s.hm >= 570) & (s.hm < 960)].sort_values("ts")
one = pd.DataFrame({"o": s.open.to_numpy(), "h": s.high.to_numpy(), "l": s.low.to_numpy(), "c": s.close.to_numpy(),
                    "min_from_open": (s.hm - 570).to_numpy(), "d": s.et.dt.strftime("%Y-%m-%d").to_numpy(), "T": (s.hm + 1).to_numpy()},
                   index=(s.ts.astype("int64") // 1_000_000 + 60).to_numpy())
assert one.d.max() < END
t0 = time.time(); f = panel(one); print("panel", f.shape, round(time.time() - t0), "s", flush=True)
# no-lookahead check: recompute on a prefix cut mid-bucket; every earlier row must be identical
cut = len(one) - 12347; f2 = panel(one.iloc[:cut])
a, b = f.iloc[:cut].to_numpy(float), f2.to_numpy(float)
diff = ~((a == b) | (np.isnan(a) & np.isnan(b)))
print("truncation test: columns that differ before the cut:", int(diff.any(axis=0).sum()), "of", f.shape[1], [c for c, x in zip(f.columns, diff.any(axis=0)) if x][:10], flush=True)
f.insert(0, "night", one.d.to_numpy()); f.insert(1, "T", one["T"].to_numpy())
f = f[(f["T"] % 5 == 0) & (f["T"] >= 600) & (f["T"] <= 900) & (f.night >= "2018-01-01")]
f.astype({c: "float32" for c in f.columns if c not in ("night", "T")}).to_parquet(HERE / "ta_2018_2023.parquet", index=False)
print("saved TA rows", len(f), "cols", f.shape[1] - 2)

# ---- daily VIX: only values known before today's open (yesterday's bar) plus today's opening print ----
raw = HERE / "vix_daily_raw.parquet"
if raw.exists():
    sch = pq.read_schema(raw); print("VIX schema:", sch.names)
    tcol = [n for n in sch.names if pa.types.is_timestamp(sch.field(n).type) or pa.types.is_date(sch.field(n).type)][0]
    v = pq.read_table(raw).to_pandas(); v["date"] = pd.to_datetime(v[tcol], utc=True).dt.strftime("%Y-%m-%d") if pa.types.is_timestamp(sch.field(tcol).type) else v[tcol].astype(str)
    v = v[v.date < "2025-11-03"].sort_values("date").reset_index(drop=True); os.remove(raw)
    v.to_parquet(HERE / "vix_daily_pre20251103.parquet", index=False)
v = pd.read_parquet(HERE / "vix_daily_pre20251103.parquet")
print("VIX rows", len(v), v.date.min(), v.date.max(), "| sample:", v.tail(2).to_dict("records"))
v = v[v.date < END].copy()
pc = v.close.shift(1)
out = pd.DataFrame({"night": v.date, "v_prev_close": pc, "v_chg1": pc / v.close.shift(2) - 1, "v_chg5": pc / v.close.shift(6) - 1,
                    "v_vs_ma20": pc / v.close.shift(1).rolling(20).mean(), "v_prev_range": (v.high.shift(1) - v.low.shift(1)) / pc,
                    "v_open_gap": v.open / pc - 1})
out[out.night >= "2018-01-01"].to_parquet(HERE / "vix_feat_2018_2023.parquet", index=False)
print("VIX features saved", len(out[out.night >= '2022-01-01']), "days; NaN open gap", int(out.v_open_gap.isna().sum()))
