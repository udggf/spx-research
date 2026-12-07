"""PREREG_2026-12-07_crypto-newrule-model-v2-twostage_v1.md: extra inputs for an existing panel (train2 ~/mm/crypto1s). All from candles closed by t0-60.
  python crypto_newrule_extra_v2.py candle PANEL   -> PANEL with _candle.parquet   (1, 5, 15-min candle shape; 5-min engulfing; dojis)
  python crypto_newrule_extra_v2.py flow   PANEL   -> PANEL with _flow.parquet     (perp premium, funding, Coinbase minus Binance)"""
import sys
import numpy as np
import pandas as pd

D = "/home/replay/mm/crypto1s"
CANDLE = [f"{k}_{n}" for n in (1, 5, 15) for k in ("body", "uwick", "lwick", "rngbp")] + ["engulf5", "doji1", "doji5"]
FLOW = ["prem", "prem15", "prem_chg15", "funding", "cb_gap", "cb_gap_chg5", "cb_r5_diff"]


def grid(coin, t0min, t0max):
    m = pd.read_parquet(f"{D}/m1/klines_{coin}USDT_1m_to20261206.parquet", columns=["ts", "open", "high", "low", "close"])
    g = np.arange(t0min - 600 * 60, t0max + 60, 60); m = m.set_index("ts").reindex(g)
    c = m.close.ffill(); o = m.open.fillna(c); return g, np.log(o.values), np.log(m.high.fillna(c).values), np.log(m.low.fillna(c).values), np.log(c.values)


def candle(P):
    out = []
    for coin, S in P.groupby("coin"):
        g, o, h, l, c = grid(coin, S.t0.min(), S.t0.max()); j = ((S.t0.values - 120 - g[0]) // 60).astype(int); f = pd.DataFrame(index=S.index)
        def agg(a, b):  # candles a .. b (inclusive index arrays)
            k = np.arange(0, b[0] - a[0] + 1); hh = np.max(h[a[:, None] + k], 1); ll = np.min(l[a[:, None] + k], 1); return o[a], hh, ll, c[b]
        for n in (1, 5, 15):
            oo, hh, ll, cc = agg(j - n + 1, j); rg = hh - ll; safe = np.where(rg > 0, rg, np.nan)
            f[f"body_{n}"] = np.nan_to_num((cc - oo) / safe); f[f"uwick_{n}"] = np.nan_to_num((hh - np.maximum(oo, cc)) / safe)
            f[f"lwick_{n}"] = np.nan_to_num((np.minimum(oo, cc) - ll) / safe); f[f"rngbp_{n}"] = rg * 1e4
            if n in (1, 5): f[f"doji{n}"] = ((np.abs(cc - oo) < 0.1 * rg) & (rg > 0)).astype(int)
        o1, _, _, c1 = agg(j - 9, j - 5); o2, _, _, c2 = agg(j - 4, j)
        bull = (c2 > o2) & (c1 < o1) & (o2 <= c1) & (c2 >= o1); bear = (c2 < o2) & (c1 > o1) & (o2 >= c1) & (c2 <= o1)
        f["engulf5"] = bull.astype(int) - bear.astype(int); out.append(f)
    return P.join(pd.concat(out))


def flow(P):
    out = []
    for coin, S in P.groupby("coin"):
        g, _, _, _, bc = grid(coin, S.t0.min(), S.t0.max()); j = ((S.t0.values - 120 - g[0]) // 60).astype(int); f = pd.DataFrame(index=S.index)
        pr = pd.read_parquet(f"{D}/flow/premium_{coin}.parquet").set_index("ts").close.reindex(g).ffill(limit=5).values * 1e4
        f["prem"] = pr[j]; f["prem15"] = np.nanmean(pr[j[:, None] - np.arange(15)], 1); f["prem_chg15"] = pr[j] - pr[j - 15]
        fu = pd.read_parquet(f"{D}/flow/funding_{coin}.parquet").sort_values("ts")
        k = np.searchsorted(fu.ts.values, S.t0.values - 60, side="right") - 1; f["funding"] = np.where(k >= 0, fu.rate.values[np.maximum(k, 0)] * 1e4, np.nan)
        cb = pd.read_parquet(f"{D}/flow/cb_{coin}.parquet").set_index("ts").close.reindex(g).ffill(limit=5)
        lc = np.log(cb.values); gap = (lc - bc) * 1e4
        f["cb_gap"] = gap[j]; f["cb_gap_chg5"] = gap[j] - gap[j - 5]; f["cb_r5_diff"] = ((lc[j] - lc[j - 5]) - (bc[j] - bc[j - 5])) * 1e4
        out.append(f)
    return P.join(pd.concat(out))


if __name__ == "__main__":
    what, pf = sys.argv[1], sys.argv[2]
    P = pd.read_parquet(f"{D}/{pf}"); X = {"candle": candle, "flow": flow}[what](P)
    X.to_parquet(f"{D}/{pf.replace('.parquet', f'_{what}.parquet')}")
    cols = CANDLE if what == "candle" else FLOW
    print(pf, what, len(X), "missing share:", {k: round(float(X[k].isna().mean()), 4) for k in cols if X[k].isna().any()} or "none")
