"""PREREG_2026-12-08_crypto-chainlink-fed-model_v1.md: the frozen S1-base and M2 models fed Binance prices (as live) against Chainlink prices, on the
windows 16 Nov - 4 Dec with Chainlink seconds. train2 ~/mm/crypto1s; models and input code copied from the VPS (vps_models/)."""
import gzip, glob, json, os, sys
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import log_loss, roc_auc_score
sys.path.insert(0, "vps_models/pkg_nr1")
from newrule_feats import features, FEATS   # noqa: E402  the live input code
from newrule_m2 import M2   # noqa: E402

MD = __import__("pathlib").Path("vps_models/model_newrule")
b2 = xgb.Booster(); b2.load_model(str(MD / "frozen_newrule_s1base_fwd_v1.xgb")); m2 = M2(MD, FEATS)
COINS = ("BTC", "ETH", "SOL", "XRP")

# Chainlink seconds: VPS rtds extract (16 - 30 Nov) and AG-1 ticks (1 Dec on)
CL = {c: {} for c in COINS}
for line in gzip.open("cl_sec_rtds_v1.csv.gz", "rt"):
    t, c, v = line.rstrip().split(","); CL[c][int(t)] = float(v)
for f in sorted(glob.glob(os.path.expanduser("~/ctouch/ag1_forward/raw/ticks/ticks_2026120[1-5].csv.gz"))):
    for line in gzip.open(f, "rt"):
        p = line.split(",")
        if len(p) >= 4 and p[1] == "px":
            t = int(p[0])
            if t % 900 >= 800 or t % 60 == 59: CL[p[2][:-3].upper()][t] = float(p[3])
M1 = {c: pd.read_parquet(f"m1/klines_{c}USDT_1m_to20261206.parquet") for c in COINS}
for c in COINS:
    if "ts" not in M1[c].columns: M1[c] = M1[c].reset_index()
bn_day = {}


def bn_secs(coin, t0):
    out = {}
    for t in range(t0 - 90, t0 - 5):
        day = pd.to_datetime(t, unit="s").strftime("%Y-%m-%d"); k = (coin, day)
        if k not in bn_day:
            f = f"{coin}/{day}.parquet"; d = pd.read_parquet(f) if os.path.exists(f) else None
            bn_day[k] = {} if d is None else {int(a): (np.log((h + l) / 2), np.log(h), np.log(l)) for a, h, l in zip(d.ts, d.high, d.low)}
        if t in bn_day[k]: out[t] = bn_day[k][t]
    return out


def cl_secs(coin, t0):
    return {t: (np.log(CL[coin][t]),) * 3 for t in range(t0 - 90, t0 - 5) if t in CL[coin]}


def m1_slice(coin, t0, chainlink):
    m = M1[coin]; m = m[(m.ts >= t0 - 120 - 420 * 60) & (m.ts <= t0 - 120)][["ts", "close", "volume", "taker_base"]].copy()
    if chainlink:
        m["close"] = [CL[coin].get(int(t) + 59, np.nan) for t in m.ts]
    return m


rows = []
t_list = sorted({t for t in range(1795219200, 1796428800, 900)})
for t0 in t_list:
    have = [c for c in COINS if (t0 - 6) in CL[c] and (t0 - 60) in CL[c]]
    if "BTC" not in have: continue
    try:
        Fb = features({c: bn_secs(c, t0) for c in have}, {c: m1_slice(c, t0, False) for c in have}, t0)
        Fc = features({c: cl_secs(c, t0) for c in have}, {c: m1_slice(c, t0, True) for c in have}, t0)
    except Exception:  # noqa: BLE001
        continue
    for c in have:
        for feed, F in (("binance", Fb), ("chainlink", Fc)):
            f = F[c]
            if not np.isfinite(f.get("H60", np.nan)) or not np.isfinite(f.get("rv60", np.nan)): continue
            df = pd.DataFrame([{k: f[k] for k in FEATS}])
            rows.append(dict(coin=c, t0=t0, feed=feed, p2=float(b2.predict(xgb.DMatrix(df))[0]), p3=float(m2.p(df)[0])))
P = pd.DataFrame(rows); print(f"coin-windows scored: binance {(P.feed == 'binance').sum()}, chainlink {(P.feed == 'chainlink').sum()}")

exec(open("crypto_cap_real_fee_v1.py").read().split("chk = trades")[0])   # noqa: S102  J (asks, results), f07, fpub, stats()
W = P.pivot_table(index=["coin", "t0"], columns="feed", values=["p2", "p3"]).dropna().reset_index()
W.columns = ["coin", "t0"] + [f"{a}_{b}" for a, b in W.columns[2:]]
W = W.merge(J[["coin", "t0", "up_actual", "ask_up", "ask_dn"]], on=["coin", "t0"], how="inner").dropna(subset=["up_actual"])  # noqa: F821
print(f"windows with both feeds, asks and a result: {len(W)}")
ref = pd.read_parquet("wf_s1base_preds.parquet", columns=["coin", "t0", "p"]).merge(W[["coin", "t0", "p2_binance"]], on=["coin", "t0"])
if len(ref): print(f"check: Binance-fed S1-base against the walk-forward file, BTC / ETH: correlation {np.corrcoef(ref.p, ref.p2_binance)[0, 1]:.3f} ({len(ref)} windows)")
y = W.up_actual.values
for m in ("p2", "p3"):
    for feed in ("binance", "chainlink"):
        p = np.clip(W[f"{m}_{feed}"].values, 1e-4, 1 - 1e-4)
        print(f"  {'S1-base' if m == 'p2' else 'M2'} {feed}-fed: log loss {log_loss(y, p):.5f}, AUC {roc_auc_score(y, p):.4f}")


def rule(feed):
    cl, s, a = {}, {}, {}
    for m in ("p2", "p3"):
        p = W[f"{m}_{feed}"].values; s[m] = p >= 0.5; a[m] = np.where(s[m], W.ask_up, W.ask_dn).astype(float); ps = np.maximum(p, 1 - p)
        cap = np.minimum(np.floor((ps - 0.0175 - 0.03) * 100 + 1e-9) / 100, 0.60); cl[m] = np.nan_to_num(a[m], nan=9) <= cap + 1e-9
    take = (cl["p2"] | cl["p3"]) & ~(cl["p2"] & cl["p3"] & (s["p2"] != s["p3"]))
    su = np.where(cl["p2"], s["p2"], s["p3"]); ask = np.where(cl["p2"], a["p2"], a["p3"])
    won = ((y == 1) == su).astype(float); ret = won / (ask + np.where(W.coin == "BTC", 0.05, 0.01) * ask * (1 - ask)) - 1
    x = pd.DataFrame({"coin": W.coin, "t0": W.t0, "ret": ret, "won": won, "ask": ask})[take & (ask > 0)]
    return x


days = np.arange(W.t0.min() // 86400, W.t0.max() // 86400 + 1)
S = {}
for feed in ("binance", "chainlink"):
    x = rule(feed); S[feed] = stats(x)  # noqa: F821
    s_ = S[feed]; print(f"live rule, {feed}-fed: trades {s_['n']}, won {s_['won']:.1%}, {s_['mean']:+.1%} a trade, total {s_['total']:+.1f}, Sharpe {s_['sharpe']:.1f}, "
                        f"worst day {s_['worst']:+.1f}, drop {s_['drop']:.1f}")
ll_better = any(log_loss(y, np.clip(W[f"{m}_chainlink"], 1e-4, 1 - 1e-4)) < log_loss(y, np.clip(W[f"{m}_binance"], 1e-4, 1 - 1e-4)) for m in ("p2", "p3"))
worth = ll_better and S["chainlink"]["sharpe"] >= S["binance"]["sharpe"] + 1.0 and S["chainlink"]["total"] >= 0.9 * S["binance"]["total"]
print("CHAINLINK-FED WORTH THE FORWARD READ" if worth else "Chainlink-fed: not worth the forward read")
