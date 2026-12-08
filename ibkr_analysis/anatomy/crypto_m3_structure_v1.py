"""PREREG_2026-12-08_crypto-m3-chart-structure_v1.md: M3, chart structure on 1m / 5m / 15m candles; fit BTC + ETH 2025, check Jan - Oct 2026, then the
live rule with / without M3 on the 16 Nov - 4 Dec windows at the recorded asks. train2 ~/mm/crypto1s."""
import datetime as dt, os
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import log_loss, roc_auc_score

B1S = os.path.expanduser("~/mm/crypto1s")   # (not B: the backtest loader below defines its own B)
TFS = {"m1": 1, "m5": 5, "m15": 15}
NAMES = ["ll", "lh", "hh", "hl", "turn_up", "turn_dn", "trend", "pos", "ret", "body"]
FEATS = [f"{tf}_{n}" for tf in TFS for n in NAMES] + ["rv60"]


def day_parts(coin, day):
    f = f"{B1S}/{coin}/{day}.parquet"
    if not os.path.exists(f): return None
    d = pd.read_parquet(f); ts = d.ts.values; mid = ((d.high + d.low) / 2).values
    g = ts // 900; sec = ts % 900
    last = pd.Series(mid[sec >= 840]).groupby(g[sec >= 840]).mean()
    one = pd.DataFrame({"id": (ts + 5) // 60, "ts": ts, "mid": mid}).groupby("id").agg(t_first=("ts", "min"), o=("mid", "first"), c=("mid", "last"),
                                                                                       h=("mid", "max"), l=("mid", "min"))
    return last, one


def build(coin, d0, d1):
    days = [d0 - dt.timedelta(days=1) + dt.timedelta(days=i) for i in range((d1 - d0).days + 2)]
    parts = [p for d in days if (p := day_parts(coin, d.isoformat())) is not None]
    if not parts: return None
    last = pd.concat([p[0] for p in parts]); last = last.groupby(level=0).mean()
    one = pd.concat([p[1] for p in parts]).sort_values("t_first").groupby(level=0).agg(o=("o", "first"), c=("c", "last"), h=("h", "max"), l=("l", "min"))
    one = one.reindex(np.arange(one.index.min(), one.index.max() + 1))
    t0s = np.arange(int(dt.datetime.combine(d0, dt.time(), dt.timezone.utc).timestamp()), int(dt.datetime.combine(d1 + dt.timedelta(days=1), dt.time(), dt.timezone.utc).timestamp()), 900)
    W = pd.DataFrame({"coin": coin, "t0": t0s})
    r1 = np.log(one.c).diff() * 1e4; rv = r1.rolling(60).std(); W["rv60"] = rv.reindex(t0s // 60 - 1).values; rvn = np.maximum(W.rv60.values, 0.5)
    x = np.arange(8) - 3.5; wts = x / (x ** 2).sum()
    for tf, k in TFS.items():
        cd = one if k == 1 else one.groupby(one.index // k).agg(o=("o", "first"), c=("c", "last"), h=("h", "max"), l=("l", "min"))
        cd = cd.reindex(np.arange(cd.index.min(), cd.index.max() + 1)); i = t0s // (60 * k) - 1
        L = {j: cd.l.reindex(i - j).values for j in range(8)}; H = {j: cd.h.reindex(i - j).values for j in range(8)}; C = {j: cd.c.reindex(i - j).values for j in range(8)}
        O0 = cd.o.reindex(i).values
        W[f"{tf}_ll"] = sum((L[j] < L[j + 1]).astype(float) for j in range(3)); W[f"{tf}_lh"] = sum((H[j] < H[j + 1]).astype(float) for j in range(3))
        W[f"{tf}_hh"] = sum((H[j] > H[j + 1]).astype(float) for j in range(3)); W[f"{tf}_hl"] = sum((L[j] > L[j + 1]).astype(float) for j in range(3))
        W[f"{tf}_turn_up"] = ((L[0] > L[1]) & (L[1] < L[2])).astype(float); W[f"{tf}_turn_dn"] = ((H[0] < H[1]) & (H[1] > H[2])).astype(float)
        slope = sum(wts[7 - j] * C[j] for j in range(8)); W[f"{tf}_trend"] = slope / C[0] * 1e4 / rvn
        lo8 = np.minimum.reduce([L[j] for j in range(8)]); hi8 = np.maximum.reduce([H[j] for j in range(8)])
        W[f"{tf}_pos"] = np.where(hi8 > lo8, (C[0] - lo8) / np.where(hi8 > lo8, hi8 - lo8, 1), 0.5)
        W[f"{tf}_ret"] = (C[0] / O0 - 1) * 1e4 / rvn; W[f"{tf}_body"] = np.where(H[0] > L[0], (C[0] - O0) / np.where(H[0] > L[0], H[0] - L[0], 1), 0.0)
        bad = ~np.isfinite(C[7]) | ~np.isfinite(L[3])
        for n in NAMES: W.loc[bad, f"{tf}_{n}"] = np.nan
    k = t0s // 900; a, b = last.reindex(k - 1).values, last.reindex(k).values
    W["y"] = np.where(np.isfinite(a) & np.isfinite(b), (b >= a).astype(float), np.nan)
    return W


def months(a, b):
    out = []; d = a
    while d <= b:
        e = (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1); out.append((d, min(e, b))); d = e + dt.timedelta(days=1)
    return out


def span(coins, a, b):
    return pd.concat([w for c in coins for x, y in months(a, b) if (w := build(c, x, y)) is not None], ignore_index=True)


cache = f"{B1S}/m3_windows_v1.parquet"
if os.path.exists(cache): ALL = pd.read_parquet(cache)
else:
    ALL = pd.concat([span(["BTC", "ETH"], dt.date(2025, 1, 1), dt.date(2025, 12, 31)).assign(part="fit"),
                     span(["BTC", "ETH"], dt.date(2026, 1, 1), dt.date(2026, 10, 31)).assign(part="check")], ignore_index=True); ALL.to_parquet(cache)
D = ALL.dropna(subset=FEATS + ["y"]); Fi, Ch = D[D.part == "fit"], D[D.part == "check"]
m3 = xgb.XGBClassifier(max_depth=3, n_estimators=300, learning_rate=0.05, subsample=0.8, eval_metric="logloss").fit(Fi[FEATS], Fi.y)
m3.save_model(f"{B1S}/m3_structure_v1.json")
p = m3.predict_proba(Ch[FEATS])[:, 1]; base = np.full(len(Ch), Fi.y.mean()); ps = np.maximum(p, 1 - p); right = (p >= .5) == (Ch.y.values == 1)
ll_m, ll_b, auc = log_loss(Ch.y, p), log_loss(Ch.y, base), roc_auc_score(Ch.y, p)
print(f"(1) M3 check months: fit {len(Fi)}, check {len(Ch)}; log loss {ll_m:.5f} vs base {ll_b:.5f}; AUC {auc:.4f}; side chance >= 0.55: {(ps >= .55).sum()} "
      f"windows ({(ps >= .55).mean():.1%}), right {right[ps >= .55].mean():.1%}")
imp = pd.Series(m3.feature_importances_, index=FEATS).sort_values(ascending=False); print("   strongest inputs: " + ", ".join(f"{k} {v:.3f}" for k, v in imp.head(8).items()))
part1 = ll_m < ll_b and auc >= 0.53

# (2) the backtest windows
exec(open("crypto_cap_real_fee_v1.py").read().split("chk = trades")[0])   # noqa: S102  J, f07, fpub, stats(), days
NOW = span(["BTC", "ETH", "SOL", "XRP"], dt.date(2026, 11, 16), dt.date(2026, 12, 4))
NOW["p3"] = np.where(NOW[FEATS].notna().all(axis=1), m3.predict_proba(NOW[FEATS].fillna(0))[:, 1], np.nan)
JJ = J.merge(NOW[["coin", "t0", "p3"]], on=["coin", "t0"], how="left")  # noqa: F821
print(f"(2) backtest coin-windows {len(JJ)}, with M3 {JJ.p3.notna().sum()}")


def rule(models, veto=False):
    cl, s, a = {}, {}, {}
    for k in models:
        p = JJ[k].values; s[k] = p >= .5; a[k] = np.where(s[k], JJ.ask_up, JJ.ask_dn).astype(float); q = np.maximum(p, 1 - p)
        cap = np.minimum(np.floor((q - 0.0175 - 0.03) * 100 + 1e-9) / 100, 0.60); cl[k] = np.nan_to_num(a[k], nan=9) <= cap + 1e-9; cl[k] &= np.isfinite(p)
    anyc = np.zeros(len(JJ), bool); side = np.zeros(len(JJ), bool); ask = np.full(len(JJ), np.nan); opp = np.zeros(len(JJ), bool)
    for k in models:
        new = cl[k] & ~anyc; side = np.where(new, s[k], side); ask = np.where(new, a[k], ask); opp |= cl[k] & anyc & (s[k] != side); anyc |= cl[k]
    take = anyc & ~opp & (ask > 0)
    if veto: take &= ~(np.isfinite(JJ.p3.values) & (np.where(side, 1 - JJ.p3.values, JJ.p3.values) >= 0.53))   # M3 leans the other way by 3 points or more
    won = ((JJ.up_actual.values == 1) == side).astype(float); ret = won / (ask + fpub(ask)) - 1  # noqa: F821
    return pd.DataFrame({"coin": JJ.coin, "t0": JJ.t0, "ret": ret, "won": won, "ask": ask})[take & np.isfinite(ret)]


S = {}
for nm, args in (("A now (S1-base + M2)", (["p1", "p2"],)), ("B + M3", (["p1", "p2", "p3"],)), ("C M3 alone", (["p3"],)), ("F A without M3's strong objections", (["p1", "p2"], True))):
    x = rule(*args); S[nm] = stats(x); s_ = S[nm]  # noqa: F821
    print(f"   {nm}: trades {s_['n']}, won {s_['won']:.1%}, {s_['mean']:+.1%} a trade, total {s_['total']:+.1f}, Sharpe {s_['sharpe']:.1f}, worst day {s_['worst']:+.1f}, "
          f"drop {s_['drop']:.1f}, weeks {s_['wk']}")
A = S["A now (S1-base + M2)"]; Bq = S["B + M3"]; Fq = S["F A without M3's strong objections"]
okB = Bq["sharpe"] >= A["sharpe"] + 1.0 and Bq["total"] >= 0.9 * A["total"]
okF = Fq["sharpe"] >= A["sharpe"] + 1.0 and Fq["total"] >= 0.9 * A["total"] and Fq["drop"] <= A["drop"] + 1e-9 and sum(a_ > b_ for a_, b_ in zip(Fq["wk"], A["wk"])) >= 2
print(f"(3) part 1 (check months) {'met' if part1 else 'not met'}; B {'met' if okB else 'not met'}; F {'met' if okF else 'not met'} -> "
      f"{'M3 ASSISTS' if part1 and (okB or okF) else 'M3 does not assist'}")
