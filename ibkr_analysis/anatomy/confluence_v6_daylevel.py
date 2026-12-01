"""Cycle 6: a DAY-level confluence model for one all-day 0DTE call (buy the ATM call at 10:00 at the ask, sell at 15:55 or 12:00 at the bid).
Why: every minute-scale edge is smaller than the spread; the all-day hold is where the move is largest against the spread, and OPT-1 found the
close the most forecastable target. Find on the real SPY 0DTE results 2017-2023 (optB_out_v1/zdte_v1/z6_trades.csv, 1,100+ expiry days), then
confirm ONCE on SPX quotes 2024-01..2025-10 (stage "confirm1"); the SPY year stays for a second read only if confirm1 passes.
Inputs at 10:00 = the full confluence set (trend / TA / pattern / levels / Nison / MA-EMA / Crabel, 212 inputs). No forced trades: forecast bars.
  py -3.14 -X utf8 confluence_v6_daylevel.py find        |       py -3.14 -X utf8 confluence_v6_daylevel.py confirm1 <set> <target> <bar>"""
import os, sys, json, numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AN)
G = {"np": np, "pd": pd, "math": __import__("math")}
exec("class NumpyGBDT:" + open(os.path.join(AN, "ag_m13_gbdt_exit_v1.py"), encoding="utf8").read().split("class NumpyGBDT:")[1].split("def main():")[0], G); GB = G["NumpyGBDT"]
F1 = pd.read_parquet(os.path.join(AN, "confluence_v1_feats.parquet")); F1 = F1[F1.e == 600].drop(columns=["y_call", "y_put"])
F2 = pd.read_parquet(os.path.join(AN, "confluence_v2_bookfeats.parquet")); F2 = F2[F2.e == 600]
F = F1.merge(F2, on=["date", "e"]); blk = json.load(open(os.path.join(AN, "confluence_v1_blocks.json"))); blk.update(json.load(open(os.path.join(AN, "confluence_v2_bookblocks.json"))))
feats = [f for f in blk if f in F.columns]; daily = [f for f in feats if f.startswith(("T_D_", "T_4h_", "N_D_", "M_D_", "C_D_", "L_gap", "L_rsi2sum", "L_adr_rank", "L_prev"))]
SETS = {"ALL": feats, "daily": daily, "trend": [f for f in feats if blk[f] == "T"], "books": [f for f in feats if blk[f] in ("N", "M", "C")], "noBooks": [f for f in feats if blk[f] in ("T", "A", "P", "L")]}
Z = pd.read_csv(os.path.join(AN, "optB_out_v1", "zdte_v1", "z6_trades.csv")); Z = Z[["date", "1000_1555_r", "1000_1200_r"]].rename(columns={"1000_1555_r": "close", "1000_1200_r": "noon"})
Z[["close", "noon"]] *= 100; Z = Z.dropna(subset=["close", "noon"]); D = Z.merge(F, on="date").sort_values("date").reset_index(drop=True); D["yr"] = D.date.str[:4]
mk = lambda: GB("reg", n_trees=80, max_depth=2, lr=0.05, lam=20.0, min_child_weight=10.0, seed=7)
X = lambda df, fs: np.nan_to_num(df[fs].to_numpy(float), nan=0.0, posinf=0.0, neginf=0.0)


def line(r, yrs=None):
    if len(r) < 5: return f"n {len(r)}"
    s = np.sort(r.values); t = r.mean() / (r.std(ddof=1) / np.sqrt(len(r)))
    out = f"n {len(r):4d} win {(r > 0).mean() * 100:3.0f}% mean {r.mean():+6.1f}% (t {t:+.2f}) median {np.median(s):+6.1f}% | w/o best 3 {s[:-3].mean():+6.1f}%"
    if yrs is not None:
        g = r.groupby(yrs).mean(); out += " | years + " + f"{int((g > 0).sum())}/{len(g)}"
    return out


if sys.argv[1] == "find":
    print(f"FIND: {len(D)} expiry days {D.date.min()}..{D.date.max()} | base call 10:00->15:55 {line(D.close, D.yr)}\n      base call 10:00->12:00 {line(D.noon, D.yr)}")
    res = []
    for name, fs in SETS.items():
        for tgt in ("close", "noon"):
            oof = np.full(len(D), np.nan)
            for y in sorted(D.yr.unique()):
                te = (D.yr == y).values; m = mk().fit(X(D[~te], fs), np.clip(D.loc[~te, tgt].values, -100, 300)); oof[te] = m.predict(X(D[te], fs))
            D[f"oof_{name}_{tgt}"] = oof
            for bar in (-5, 0, 5, 10):
                sel = oof >= bar; r = D.loc[sel, tgt]
                if sel.sum() >= 5:
                    s = np.sort(r.values); g = r.groupby(D.loc[sel, "yr"]).mean()
                    res.append(dict(set=name, tgt=tgt, bar=bar, n=int(sel.sum()), mean=r.mean(), wo3=s[:-3].mean() if len(s) > 3 else np.nan, yrs_pos=int((g > 0).sum()), yrs=len(g)))
                print(f"  {name:8s} {tgt:5s} forecast >= {bar:+3d}: {line(r, D.loc[sel, 'yr'])}", flush=True)
    R = pd.DataFrame(res, columns=["set", "tgt", "bar", "n", "mean", "wo3", "yrs_pos", "yrs"]); R.to_csv(os.path.join(AN, "confluence_v6_find.csv"), index=False)
    ok = R[(R.n >= 60) & (R["mean"] > 0) & (R.wo3 > 0) & (R.yrs_pos >= R.yrs - 2)].sort_values("mean", ascending=False)
    print("\nconfigs meeting the FIND bar (n >= 60, mean > 0, > 0 without the best 3, positive in all but 2 years):", len(ok)); print(ok.head(6).round(2).to_string(index=False))
else:
    name, tgt, bar = sys.argv[2], sys.argv[3], float(sys.argv[4]); fs = SETS[name]; import confluence_bench_v1 as B
    m = mk().fit(X(D, fs), np.clip(D[tgt].values, -100, 300)); C = F[(F.date >= "2024-01-02") & (F.date <= "2025-10-31")].copy(); C["fc"] = m.predict(X(C, fs))
    hold = 355 if tgt == "close" else 120; rows = []
    for d, fc in zip(C.date, C.fc):
        QQ = B.day_quotes(d, "spx")
        if QQ is None: continue
        t = B.price(QQ, 600, 1, (None, -1.01, hold), 1)
        if t: rows.append((d, fc, t["ret"], t["ret_mid"]))
    T = pd.DataFrame(rows, columns=["date", "fc", "ret", "mid"]); T["yr"] = T.date.str[:4]; S = T[T.fc >= bar]
    print(f"CONFIRM1 (SPX 2024-01..2025-10), {name} / {tgt} / forecast >= {bar:+.0f}\n  all days : {line(T.ret, T.yr)}\n  picked   : {line(S.ret, S.yr)} | mid {S.mid.mean():+.1f}% | 2024 {S[S.yr == '2024'].ret.mean():+.1f}% 2025 {S[S.yr == '2025'].ret.mean():+.1f}% | $ per SPX contract not shown (percent of premium)")
    T.to_csv(os.path.join(AN, "confluence_v6_confirm1.csv"), index=False)
