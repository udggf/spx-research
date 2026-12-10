"""PREREG_2026-12-08_crypto-m3-v2_v1.md: M3 v2 (v1's candle structure + volume, wicks, stall, 60-minute frame, the other coin's structure; mirror
training against the Up lean). Fit BTC + ETH 2025; judged on Mar - Oct 2026 (unseen) and on the trades it adds at the recorded asks 16 Nov - 4 Dec.
train2 ~/mm/crypto1s. Inputs, models and bars fixed in the prereg before this ran."""
import datetime as dt, os
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import log_loss, roc_auc_score

B1S = os.path.expanduser("~/mm/crypto1s")
TFS = {"m1": 1, "m5": 5, "m15": 15}
BASE = ["ll", "lh", "hh", "hl", "turn_up", "turn_dn", "trend", "pos", "ret", "body"]
EXTRA = ["vol_rel", "vol_at_low", "vol_at_high", "vol_slope", "wick_lo", "wick_hi", "wick_lo3", "wick_hi3", "stall", "shrink"]
M60 = ["m60_hh", "m60_ll", "m60_lh", "m60_hl", "m60_trend", "m60_pos"]
XB = ["xb_m1_ret", "xb_m5_trend", "xb_m5_pos", "xb_m15_trend", "xb_m15_pos"]
F1 = [f"{tf}_{n}" for tf in TFS for n in BASE] + ["rv60"]
F2 = F1 + [f"{tf}_{n}" for tf in TFS for n in EXTRA] + M60 + XB


def day_parts(coin, day):
    f = f"{B1S}/{coin}/{day}.parquet"
    if not os.path.exists(f): return None
    d = pd.read_parquet(f); ts = d.ts.values; mid = ((d.high + d.low) / 2).values
    g = ts // 900; sec = ts % 900
    last = pd.Series(mid[sec >= 840]).groupby(g[sec >= 840]).mean()
    one = pd.DataFrame({"id": (ts + 5) // 60, "ts": ts, "mid": mid, "vol": d.volume.values}).groupby("id").agg(
        t_first=("ts", "min"), o=("mid", "first"), c=("mid", "last"), h=("mid", "max"), l=("mid", "min"), v=("vol", "sum"))
    return last, one


def build(coin, d0, d1):
    days = [d0 - dt.timedelta(days=1) + dt.timedelta(days=i) for i in range((d1 - d0).days + 2)]
    parts = [p for d in days if (p := day_parts(coin, d.isoformat())) is not None]
    if not parts: return None
    last = pd.concat([p[0] for p in parts]); last = last.groupby(level=0).mean()
    one = pd.concat([p[1] for p in parts]).sort_values("t_first").groupby(level=0).agg(o=("o", "first"), c=("c", "last"), h=("h", "max"), l=("l", "min"), v=("v", "sum"))
    one = one.reindex(np.arange(one.index.min(), one.index.max() + 1))
    t0s = np.arange(int(dt.datetime.combine(d0, dt.time(), dt.timezone.utc).timestamp()), int(dt.datetime.combine(d1 + dt.timedelta(days=1), dt.time(), dt.timezone.utc).timestamp()), 900)
    W = pd.DataFrame({"coin": coin, "t0": t0s}); n = len(t0s); ar = np.arange(n)
    r1 = np.log(one.c).diff() * 1e4; rv = r1.rolling(60).std(); W["rv60"] = rv.reindex(t0s // 60 - 1).values; rvn = np.maximum(W.rv60.values, 0.5)
    x8 = np.arange(8) - 3.5; w8 = x8 / (x8 ** 2).sum(); x4 = np.arange(4) - 1.5; w4 = x4 / (x4 ** 2).sum()
    for tf, k in TFS.items():
        cd = one if k == 1 else one.groupby(one.index // k).agg(o=("o", "first"), c=("c", "last"), h=("h", "max"), l=("l", "min"), v=("v", "sum"))
        cd = cd.reindex(np.arange(cd.index.min(), cd.index.max() + 1)); i = t0s // (60 * k) - 1
        L = {j: cd.l.reindex(i - j).values for j in range(9)}; H = {j: cd.h.reindex(i - j).values for j in range(9)}; C = {j: cd.c.reindex(i - j).values for j in range(9)}
        O = {j: cd.o.reindex(i - j).values for j in range(4)}; V = {j: cd.v.reindex(i - j).values for j in range(9)}
        W[f"{tf}_ll"] = sum((L[j] < L[j + 1]).astype(float) for j in range(3)); W[f"{tf}_lh"] = sum((H[j] < H[j + 1]).astype(float) for j in range(3))
        W[f"{tf}_hh"] = sum((H[j] > H[j + 1]).astype(float) for j in range(3)); W[f"{tf}_hl"] = sum((L[j] > L[j + 1]).astype(float) for j in range(3))
        W[f"{tf}_turn_up"] = ((L[0] > L[1]) & (L[1] < L[2])).astype(float); W[f"{tf}_turn_dn"] = ((H[0] < H[1]) & (H[1] > H[2])).astype(float)
        W[f"{tf}_trend"] = sum(w8[7 - j] * C[j] for j in range(8)) / C[0] * 1e4 / rvn
        lo8 = np.minimum.reduce([L[j] for j in range(8)]); hi8 = np.maximum.reduce([H[j] for j in range(8)])
        W[f"{tf}_pos"] = np.where(hi8 > lo8, (C[0] - lo8) / np.where(hi8 > lo8, hi8 - lo8, 1), 0.5)
        W[f"{tf}_ret"] = (C[0] / O[0] - 1) * 1e4 / rvn; W[f"{tf}_body"] = np.where(H[0] > L[0], (C[0] - O[0]) / np.where(H[0] > L[0], H[0] - L[0], 1), 0.0)
        # ---- v2 additions
        eps = 1e-9; mv8 = np.mean([V[j] for j in range(1, 9)], axis=0); mv07 = np.mean([V[j] for j in range(8)], axis=0)
        W[f"{tf}_vol_rel"] = np.log((V[0] + eps) / (mv8 + eps))
        Ls = np.vstack([L[j] for j in range(8)]); Hs = np.vstack([H[j] for j in range(8)]); Vs = np.vstack([V[j] for j in range(8)])
        jl = np.argmin(np.where(np.isfinite(Ls), Ls, np.inf), axis=0); jh = np.argmax(np.where(np.isfinite(Hs), Hs, -np.inf), axis=0)
        W[f"{tf}_vol_at_low"] = np.log((Vs[jl, ar] + eps) / (mv07 + eps)); W[f"{tf}_vol_at_high"] = np.log((Vs[jh, ar] + eps) / (mv07 + eps))
        W[f"{tf}_vol_slope"] = sum(w4[3 - j] * V[j] for j in range(4)) / (np.mean([V[j] for j in range(4)], axis=0) + eps)
        rng = {j: H[j] - L[j] for j in range(4)}
        wl = {j: np.where(rng[j] > 0, (np.minimum(O[j], C[j]) - L[j]) / np.where(rng[j] > 0, rng[j], 1), 0.0) for j in range(3)}
        wh = {j: np.where(rng[j] > 0, (H[j] - np.maximum(O[j], C[j])) / np.where(rng[j] > 0, rng[j], 1), 0.0) for j in range(3)}
        W[f"{tf}_wick_lo"] = wl[0]; W[f"{tf}_wick_hi"] = wh[0]
        W[f"{tf}_wick_lo3"] = np.maximum.reduce([wl[j] for j in range(3)]); W[f"{tf}_wick_hi3"] = np.maximum.reduce([wh[j] for j in range(3)])
        er = C[0] * 1e-7
        W[f"{tf}_stall"] = np.log((rng[0] + er) / (np.mean([rng[j] for j in range(1, 4)], axis=0) + er)); W[f"{tf}_shrink"] = sum((rng[j] < rng[j + 1]).astype(float) for j in range(3))
        bad = ~np.isfinite(C[8]) | ~np.isfinite(L[3]) | ~np.isfinite(V[8])
        for nm in BASE + EXTRA: W.loc[bad, f"{tf}_{nm}"] = np.nan
    # 60-minute frame: rolling 60-minute blocks ending at the decision
    h60 = one.h.rolling(60).max(); l60 = one.l.rolling(60).min(); i1 = t0s // 60 - 1
    H6 = {j: h60.reindex(i1 - 60 * j).values for j in range(4)}; L6 = {j: l60.reindex(i1 - 60 * j).values for j in range(4)}; C6 = {j: one.c.reindex(i1 - 60 * j).values for j in range(4)}
    W["m60_hh"] = sum((H6[j] > H6[j + 1]).astype(float) for j in range(3)); W["m60_ll"] = sum((L6[j] < L6[j + 1]).astype(float) for j in range(3))
    W["m60_lh"] = sum((H6[j] < H6[j + 1]).astype(float) for j in range(3)); W["m60_hl"] = sum((L6[j] > L6[j + 1]).astype(float) for j in range(3))
    W["m60_trend"] = sum(w4[3 - j] * C6[j] for j in range(4)) / C6[0] * 1e4 / (rvn * np.sqrt(60))
    lo4 = np.minimum.reduce([L6[j] for j in range(4)]); hi4 = np.maximum.reduce([H6[j] for j in range(4)])
    W["m60_pos"] = np.where(hi4 > lo4, (C6[0] - lo4) / np.where(hi4 > lo4, hi4 - lo4, 1), 0.5)
    bad = ~np.isfinite(H6[3]) | ~np.isfinite(L6[3]) | ~np.isfinite(C6[3])
    for nm in M60: W.loc[bad, nm] = np.nan
    k = t0s // 900; a, b = last.reindex(k - 1).values, last.reindex(k).values
    W["y"] = np.where(np.isfinite(a) & np.isfinite(b), (b >= a).astype(float), np.nan)
    return W


def months(a, b):
    out = []; d = a
    while d <= b:
        e = (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1); out.append((d, min(e, b))); d = e + dt.timedelta(days=1)
    return out


def span(coins, a, b):
    """Windows of every coin, with the other coin's structure (BTC for every other coin, ETH for BTC; ETH must be in coins when BTC is)."""
    parts = []
    for c in coins:
        got = [w for x, y in months(a, b) if (w := build(c, x, y)) is not None]
        assert len(got) == len(months(a, b)), f"{c}: a month has no 1-second files ({a} - {b})"      # the review's point: never skip a month silently
        parts.append(pd.concat(got, ignore_index=True))
    A = pd.concat(parts, ignore_index=True); src = {c: A[A.coin == c].set_index("t0") for c in coins}
    out = []
    for c in coins:
        o = src["ETH" if c == "BTC" else "BTC"]; d = A[A.coin == c].copy()
        for nm in XB: d[nm] = o[nm[3:]].reindex(d.t0.values).values
        out.append(d)
    return pd.concat(out, ignore_index=True)


SWAP = [("_ll", "_hh"), ("_lh", "_hl"), ("_turn_up", "_turn_dn"), ("_vol_at_low", "_vol_at_high"), ("_wick_lo", "_wick_hi"), ("_wick_lo3", "_wick_hi3")]
NEG = ("_trend", "_ret", "_body"); ONE_MINUS = ("_pos",)


def mirror(df, feats):
    m = df.copy()
    for a, b in SWAP:
        for col in feats:
            if col.endswith(a):
                other = col[: -len(a)] + b
                if other in feats: m[col], m[other] = df[other].values, df[col].values
    for col in feats:
        if col.endswith(NEG): m[col] = -df[col].values
        if col.endswith(ONE_MINUS): m[col] = 1 - df[col].values
    m["y"] = 1 - df.y.values
    return m


if __name__ == "__main__":
    cache = f"{B1S}/m3v2_windows_v1.parquet"
    if os.path.exists(cache): ALL = pd.read_parquet(cache)
    else:
        ALL = pd.concat([span(["BTC", "ETH"], dt.date(2025, 1, 1), dt.date(2025, 12, 31)).assign(part="fit"),
                         span(["BTC", "ETH"], dt.date(2026, 3, 1), dt.date(2026, 10, 31)).assign(part="check")], ignore_index=True); ALL.to_parquet(cache)
    D = ALL.dropna(subset=F2 + ["y"]); Fi, Ch = D[D.part == "fit"], D[D.part == "check"]
    print(f"fit {len(Fi)} windows, check (Mar - Oct 2026) {len(Ch)} windows on {Ch.t0.floordiv(86400).nunique()} days")
    kw = dict(max_depth=3, n_estimators=300, learning_rate=0.05, subsample=0.8, eval_metric="logloss")
    v1 = xgb.XGBClassifier(); v1.load_model("m3_structure_v1.json")
    Fm1 = pd.concat([Fi, mirror(Fi, F1)], ignore_index=True); v1s = xgb.XGBClassifier(**kw).fit(Fm1[F1], Fm1.y)
    Fm2 = pd.concat([Fi, mirror(Fi, F2)], ignore_index=True); v2 = xgb.XGBClassifier(**kw).fit(Fm2[F2], Fm2.y)
    v1s.save_model(f"{B1S}/m3_v1s_v1.json"); v2.save_model(f"{B1S}/m3_v2_v1.json")
    MODELS = {"v1 (frozen)": (v1, F1), "v1s (v1 inputs + mirror)": (v1s, F1), "v2 (all inputs + mirror)": (v2, F2)}
    res = {}; yb = Ch.y.mean()
    print(f"== 1. unseen months Mar - Oct 2026 (Up settled in {yb:.1%}; base log loss {log_loss(Ch.y, np.full(len(Ch), yb)):.5f})")
    for nm, (m, F) in MODELS.items():
        p = m.predict_proba(Ch[F])[:, 1]; ps = np.maximum(p, 1 - p); right = (p >= .5) == (Ch.y.values == 1)
        res[nm] = dict(ll=log_loss(Ch.y, p), auc=roc_auc_score(Ch.y, p), up=float(np.mean(p >= .5)))
        by = "; ".join(f"{k} {roc_auc_score(g.y, m.predict_proba(g[F])[:, 1]):.3f}" for k, g in Ch.groupby(pd.to_datetime(Ch.t0, unit='s').dt.strftime('%m')))
        print(f"  {nm}: log loss {res[nm]['ll']:.5f}, AUC {res[nm]['auc']:.4f}, >= 0.55: {(ps >= .55).mean():.1%} of windows right {right[ps >= .55].mean():.1%}, "
              f">= 0.58: {(ps >= .58).sum()} right {right[ps >= .58].mean():.1%}, says Up {res[nm]['up']:.1%} | AUC by month: {by}")
    r1 = res["v1 (frozen)"]; bar1 = {}
    for nm in ("v1s (v1 inputs + mirror)", "v2 (all inputs + mirror)"):
        r = res[nm]; bar1[nm] = r["ll"] < r1["ll"] and r["auc"] >= r1["auc"] + 0.003 and abs(r["up"] - yb) <= 0.02
        print(f"  bar 1, {nm}: {'BETTER THAN v1' if bar1[nm] else 'not better than v1'}")
    imp = pd.Series(v2.feature_importances_, index=F2).sort_values(ascending=False); print("  v2 strongest inputs: " + ", ".join(f"{k} {v:.3f}" for k, v in imp.head(10).items()))

    # ---- 2. the trades each model adds at the recorded asks, 16 Nov - 4 Dec, four coins, new-rule results
    ld = {}; exec(open("crypto_cap_real_fee_v1.py").read().split("chk = trades")[0], ld)   # noqa: S102  J (asks, p1, p2), stats()
    NOW = span(["BTC", "ETH", "SOL", "XRP"], dt.date(2026, 11, 15), dt.date(2026, 12, 4))
    JJ = ld["J"].merge(NOW[["coin", "t0", "y"] + F2], on=["coin", "t0"], how="inner").dropna(subset=["y"]).reset_index(drop=True)
    print(f"== 2. recorded asks 16 Nov - 4 Dec: {len(JJ)} coin-windows, new-rule results")

    def rule(models):
        cl, s, a = {}, {}, {}
        for k in models:
            p = JJ[k].values; s[k] = p >= .5; a[k] = np.where(s[k], JJ.ask_up, JJ.ask_dn).astype(float); q = np.maximum(p, 1 - p)
            cap = np.minimum(np.floor((q - 0.0175 - 0.03) * 100 + 1e-9) / 100, 0.60); cl[k] = (np.nan_to_num(a[k], nan=9) <= cap + 1e-9) & np.isfinite(p)
        anyc = np.zeros(len(JJ), bool); side = np.zeros(len(JJ), bool); ask = np.full(len(JJ), np.nan); opp = np.zeros(len(JJ), bool)
        for k in models:
            new = cl[k] & ~anyc; side = np.where(new, s[k], side); ask = np.where(new, a[k], ask); opp |= cl[k] & anyc & (s[k] != side); anyc |= cl[k]
        take = anyc & ~opp & (ask > 0)
        won = ((JJ.y.values == 1) == side).astype(float); ret = won / (ask + np.where(JJ.coin == "BTC", 0.05, 0.01) * ask * (1 - ask)) - 1
        return pd.DataFrame({"coin": JJ.coin, "t0": JJ.t0, "ret": ret, "won": won, "ask": ask})[take & np.isfinite(ret)]

    A = rule(["p1", "p2"]); sA = ld["stats"](A)
    print(f"  A now: trades {sA['n']}, won {sA['won']:.1%}, {sA['mean']:+.1%} a trade, total {sA['total']:+.1f}, Sharpe {sA['sharpe']:.1f}")
    add = {}
    for nm, (m, F) in MODELS.items():
        ok = JJ[F].notna().all(axis=1); JJ["p3"] = np.where(ok, m.predict_proba(JJ[F].fillna(0))[:, 1], np.nan)
        Bq = rule(["p1", "p2", "p3"]); sB = ld["stats"](Bq)
        x = Bq.merge(A[["coin", "t0"]], on=["coin", "t0"], how="left", indicator=True); x = x[x._merge == "left_only"]
        pw = x.groupby("t0").ret.sum(); t = pw.mean() / pw.std() * np.sqrt(len(pw)) if len(pw) > 1 else np.nan; add[nm] = (len(x), x.ret.mean(), t)
        print(f"  + {nm}: all trades {sB['n']}, total {sB['total']:+.1f}, Sharpe {sB['sharpe']:.1f}, drop {sB['drop']:.1f} | ADDED trades {len(x)}, won {x.won.mean():.1%}, "
              f"{x.ret.mean():+.1%} a trade, t by window {t:.2f}")
    for nm in ("v1s (v1 inputs + mirror)", "v2 (all inputs + mirror)"):
        b2 = bar1[nm] and add[nm][1] >= 0.05 and add[nm][1] > add["v1 (frozen)"][1]
        print(f"  {nm}: bar 1 {'met' if bar1[nm] else 'not met'}, bar 2 {'met' if add[nm][1] >= 0.05 and add[nm][1] > add['v1 (frozen)'][1] else 'not met'} -> "
              f"{'VOTE CANDIDATE (forward read, then the owner)' if b2 else 'replaces v1 as the recorded model' if bar1[nm] else 'no change'}")
