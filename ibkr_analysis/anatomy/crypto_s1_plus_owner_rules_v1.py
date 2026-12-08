"""PREREG_2026-12-08_crypto-s1-plus-owner-rules_v1.md: the live S1-base recipe with extra inputs - the owner's NEW0 (5m / 15m / 60m) and M3 v2's candle
structure - walk-forward by month; scored on Mar - Oct 2026 and alone at the recorded asks 16 Nov - 4 Dec. train2 ~/mm/crypto1s.
  python crypto_s1_plus_owner_rules_v1.py feats   (build and cache the inputs, 2023 - 2026)      python crypto_s1_plus_owner_rules_v1.py test"""
import datetime as dt, os, sys
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import log_loss, roc_auc_score
import crypto_m3_v2_v1 as V

NF = [f"{tf}_{n}" for tf in ("n5", "n15", "n60") for n in ("r8", "r21", "r55", "pit", "peak", "pit_end", "peak_end", "d21")]
TF = ["t_" + f for f in V.F2]                                   # structure inputs, renamed (S1 has its own rv60)
CACHE = "s1plus_feats_v1.parquet"


def calc_new0(hi, lo, cl):                                      # as ag_a10_market_prep_train2_v1.calc_new0 (the owner's NEW0), returning all parts
    s_hi, s_lo = pd.Series(hi), pd.Series(lo)

    def rsv(k):
        hh = s_hi.rolling(k, min_periods=max(2, k // 3)).max().to_numpy(); ll = s_lo.rolling(k, min_periods=max(2, k // 3)).min().to_numpy()
        den = np.where(hh > ll, hh - ll, 1.0); return np.where(hh > ll, (cl - ll) / den * 100.0, 50.0)
    r8 = pd.Series(rsv(8)).ewm(alpha=1 / 3, adjust=False).mean().ewm(alpha=1 / 3, adjust=False).mean().to_numpy()
    r21 = pd.Series(rsv(21)).ewm(alpha=1 / 5, adjust=False).mean().to_numpy(); r55 = pd.Series(rsv(55)).ewm(alpha=1 / 5, adjust=False).mean().to_numpy()
    pit = ((r8 < 20.0) & (r21 < 20.0) & (r55 < 25.0)).astype(float); peak = ((r8 > 80.0) & (r21 > 80.0) & (r55 > 75.0)).astype(float)
    return r8, r21, r55, pit, peak


def build_new0(coin, d0, d1):
    days = [d0 - dt.timedelta(days=6) + dt.timedelta(days=i) for i in range((d1 - d0).days + 7)]
    parts = [p for d in days if (p := V.day_parts(coin, d.isoformat())) is not None]
    if not parts: return None
    one = pd.concat([p[1] for p in parts]).sort_values("t_first").groupby(level=0).agg(c=("c", "last"), h=("h", "max"), l=("l", "min"))
    one = one.reindex(np.arange(one.index.min(), one.index.max() + 1))
    t0s = np.arange(int(dt.datetime.combine(d0, dt.time(), dt.timezone.utc).timestamp()), int(dt.datetime.combine(d1 + dt.timedelta(days=1), dt.time(), dt.timezone.utc).timestamp()), 900)
    W = pd.DataFrame({"coin": coin, "t0": t0s}); m0 = t0s // 60
    for tf, k in (("n5", 5), ("n15", 15), ("n60", 60)):
        for nm in ("r8", "r21", "r55", "pit", "peak", "pit_end", "peak_end", "d21"): W[f"{tf}_{nm}"] = np.nan
        for ph in ((0,) if k < 60 else (0, 15, 30, 45)):                                # 60-minute candles end at the decision: one series per quarter-hour phase
            cd = one.groupby((one.index - ph) // k).agg(c=("c", "last"), h=("h", "max"), l=("l", "min"))
            cd = cd.reindex(np.arange(cd.index.min(), cd.index.max() + 1))
            r8, r21, r55, pit, peak = (pd.Series(x, index=cd.index) for x in calc_new0(cd.h.values, cd.l.values, cd.c.values))
            sel = np.ones(len(t0s), bool) if k < 60 else (m0 % 60 == ph); i = (m0[sel] - ph) // k - 1
            g = lambda s, j: s.reindex(j).values  # noqa: E731
            W.loc[sel, f"{tf}_r8"] = g(r8, i); W.loc[sel, f"{tf}_r21"] = g(r21, i); W.loc[sel, f"{tf}_r55"] = g(r55, i)
            W.loc[sel, f"{tf}_pit"] = g(pit, i); W.loc[sel, f"{tf}_peak"] = g(peak, i)
            W.loc[sel, f"{tf}_pit_end"] = ((g(pit, i - 1) == 1) & (g(pit, i) == 0)).astype(float); W.loc[sel, f"{tf}_peak_end"] = ((g(peak, i - 1) == 1) & (g(peak, i) == 0)).astype(float)
            W.loc[sel, f"{tf}_d21"] = g(r21, i) - g(r21, i - 1)
    return W


def feats():
    out = []
    for a, b, coins in ((dt.date(2023, 1, 1), dt.date(2026, 12, 5), ["BTC", "ETH"]), (dt.date(2026, 11, 15), dt.date(2026, 12, 4), ["SOL", "XRP"])):
        for x, y in V.months(a, b):
            st = V.span(coins if coins[0] == "BTC" else ["BTC", "ETH", "SOL", "XRP"], x, y); st = st[st.coin.isin(coins)]
            st = st[["coin", "t0"] + V.F2].rename(columns={f: "t_" + f for f in V.F2})
            nw = pd.concat([build_new0(c, x, y) for c in coins], ignore_index=True)
            out.append(st.merge(nw, on=["coin", "t0"], how="outer")); print(coins, x, len(out[-1]), flush=True)
    pd.concat(out, ignore_index=True).to_parquet(CACHE)


def test():
    from crypto_newrule_wf2_v1 import load, MON
    PARAMS = dict(objective="binary:logistic", eta=0.05, max_depth=4, min_child_weight=500, subsample=0.7, colsample_bytree=0.7, nthread=4, seed=0, eval_metric="logloss")
    BASE, H, P = load("s1base"); FE = pd.read_parquet(CACHE)
    H = H.merge(FE, on=["coin", "t0"], how="left"); P = P.merge(FE, on=["coin", "t0"], how="left")
    X = pd.read_parquet("realask_solxrp_rows_v2.parquet").merge(FE, on=["coin", "t0"], how="left"); X["month"] = pd.to_datetime(X.t0, unit="s").dt.strftime("%Y-%m")
    print(f"NEW0 present on {P[NF[0]].notna().mean():.1%} of development rows, {H[NF[0]].notna().mean():.1%} of 2023 - 2024 rows; structure {P[TF[0]].notna().mean():.1%} / {H[TF[0]].notna().mean():.1%}")
    VAR = {"S": BASE, "S+N": BASE + NF, "S+T": BASE + TF, "S+N+T": BASE + NF + TF}
    months = sorted(P.month.unique()); preds = {k: [] for k in VAR}
    for m in [m for m in months if "2026-03" <= m <= "2026-12"]:
        te = P[P.month == m]; tr = pd.concat([H, P[P.month < m]]); tm = te.t0.min(); w = 0.5 ** (((tm - tr.t0.values) / MON) / 12)
        for k, F in VAR.items():
            b = xgb.train(PARAMS, xgb.DMatrix(tr[F], label=tr.up, weight=w), 300)
            for d in (te, X[X.month == m]):
                if len(d): preds[k].append(d[["coin", "t0"]].assign(p=b.predict(xgb.DMatrix(d[F]))))
        print(m, len(tr), flush=True)
    PR = None
    for k, v in preds.items():
        d = pd.concat(v, ignore_index=True).rename(columns={"p": k}); PR = d if PR is None else PR.merge(d, on=["coin", "t0"], how="outer")
    PR.to_parquet("s1plus_preds_v1.parquet")
    filed = pd.read_parquet("wf_s1base_preds.parquet", columns=["coin", "t0", "p"])
    C = P[(P.month >= "2026-03") & (P.month <= "2026-10")][["coin", "t0", "up"]].merge(PR, on=["coin", "t0"]).merge(filed, on=["coin", "t0"]); y = C.up.values; day = (C.t0 // 86400).values
    print(f"== 1. Mar - Oct 2026: {len(C)} windows; S against the filed S1-base: largest difference {np.abs(C.S - C.p).max():.2e}, filed AUC {roc_auc_score(y, C.p):.4f}")
    rng = np.random.default_rng(0); ud = np.unique(day); idx = {d: np.where(day == d)[0] for d in ud}
    draws = [np.concatenate([idx[d] for d in rng.choice(ud, len(ud))]) for _ in range(2000)]; b0 = [roc_auc_score(y[ix], C.S.values[ix]) for ix in draws]; res = {}
    for k in VAR:
        p = C[k].values; a = roc_auc_score(y, p); diff = [roc_auc_score(y[ix], p[ix]) - b for ix, b in zip(draws, b0)] if k != "S" else [0.0]
        lo, hi = np.percentile(diff, [2.5, 97.5]); res[k] = (a, lo, hi)
        print(f"  {k}: log loss {log_loss(y, np.clip(p, 1e-4, 1 - 1e-4)):.5f}, AUC {a:.4f}" + ("" if k == "S" else f", AUC - S {a - res['S'][0]:+.4f} [{lo:+.4f}, {hi:+.4f}]"))
    ld = {}; exec(open("crypto_cap_real_fee_v1.py").read().split("chk = trades")[0], ld)   # noqa: S102
    J = ld["J"].merge(PR, on=["coin", "t0"], how="left").dropna(subset=["up_actual"]).reset_index(drop=True); f07 = lambda a: 0.07 * a * (1 - a)  # noqa: E731
    print(f"== 2. alone at the recorded asks, 16 Nov - 4 Dec, {len(J)} coin-windows"); out = {}
    for k in ["p1"] + list(VAR):
        p = J[k].values; up = p >= .5; ps = np.maximum(p, 1 - p); ask = np.where(up, J.ask_up, J.ask_dn).astype(float)
        take = np.isfinite(p) & np.isfinite(ask) & (ask > 0) & (ps >= ask + f07(ask) + 0.03 - 1e-9)
        won = ((J.up_actual.values == 1) == up).astype(float); r = won / (ask + f07(ask)) - 1; alt = take & J.coin.isin(["SOL", "XRP"]).values
        out[k] = (won[take].mean(), r[take].mean(), won[alt].mean(), r[alt].mean())
        print(f"  {k}: trades {take.sum()}, won {won[take].mean():.1%}, {r[take].mean():+.1%} a trade, t {r[take].mean() / r[take].std() * np.sqrt(take.sum()):.2f} | "
              f"SOL + XRP: {alt.sum()} trades, won {won[alt].mean():.1%}, {r[alt].mean():+.1%}")
    for k in VAR:
        if k == "S": continue
        ok = res[k][1] > 0 and all(out[k][j] >= out["S"][j] for j in range(4))
        print(f"  {k}: {'A BETTER S1 (review, snapshot, dry run, forward read, owner)' if ok else 'not a better S1'}")
    imp_m = months[-1]; print("  (inputs' weight is not printed for the walk-forward fits; see the prereg for what was added)")


if __name__ == "__main__":
    {"feats": feats, "test": test}[sys.argv[1]]()
