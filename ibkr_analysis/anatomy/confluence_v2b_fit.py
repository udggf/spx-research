"""Cycle 2 (train2): fit on REAL option outcomes (SPX 2024-01..2025-10, 5-min grid) with purged leave-2-months-out CV, score the out-of-fold picks
with the book rules (2 a day, none after a loss, no overlap), then fit on all TUNE rows and write CONFIRM predictions (features only; not scored here).
  nice ~/mm/venv/bin/python confluence_v2_fit.py"""
import json, itertools, numpy as np, pandas as pd, lightgbm as lgb
T = pd.read_parquet("confluence_v2_tune.parquet").sort_values(["date", "e"]).reset_index(drop=True); blk = json.load(open("confluence_v2_allblocks.json"))
try:
    C = pd.read_parquet("confluence_v2_confirm.parquet").sort_values(["date", "e"]).reset_index(drop=True)
except Exception:
    C = None
feats = [f for f in blk if f in T.columns]; B = lambda *bs: [f for f in feats if blk[f] in bs]
SETS = {"ALL": feats, "noOpt": B("T", "A", "P", "L", "N", "M", "C"), "v1": B("T", "A", "P", "L"), "books": B("N", "M", "C"), "T": B("T"), "A": B("A"), "P": B("P"),
        "N": B("N"), "M": B("M"), "O+L": B("O", "L"), "T+N+M": B("T", "N", "M")}
EXITS = ("his", "mid", "run"); mon = T.date.str[:7]; months = sorted(mon.unique()); folds = [months[i:i + 2] for i in range(0, len(months), 2)]
par = dict(objective="huber", alpha=15.0, learning_rate=0.03, num_leaves=7, min_data_in_leaf=300, feature_fraction=0.5, bagging_fraction=0.7, bagging_freq=1,
           lambda_l2=20.0, num_threads=6, verbose=-1, seed=7)
NR = 250


def book(df, score, side, x, thr):
    out = []   # owner 1 Dec: no trade cap, no stop after a loss, no forced trades (absolute forecast bar); one position at a time
    for d, g in df.assign(s=score, sd=side).groupby("date", sort=False):
        busy = -1
        for e, s, sd, rc, rp, xc, xp in zip(g.e.values, g.s.values, g.sd.values, g[f"ret_c_{x}"].values, g[f"ret_p_{x}"].values, g[f"xm_c_{x}"].values, g[f"xm_p_{x}"].values):
            if s < thr or e <= busy: continue
            r, xm = (rc, xc) if sd > 0 else (rp, xp)
            if not np.isfinite(r): continue
            busy = xm; out.append((d, sd, r))
    return pd.DataFrame(out, columns=["date", "side", "ret"])


def line(Bk):
    if len(Bk) < 10: return f"n {len(Bk)}"
    r = np.sort(Bk.ret.values); h1, h2 = Bk[Bk.date < "2025-01-01"].ret, Bk[Bk.date >= "2025-01-01"].ret
    return (f"n {len(Bk):4d} win {(Bk.ret > 0).mean() * 100:3.0f}% mean {Bk.ret.mean():+5.2f}% | 2024 {h1.mean():+5.2f}% 2025 {h2.mean():+5.2f}% | w/o best3 {r[:-3].mean():+5.2f}% "
            f"| calls {Bk[Bk.side > 0].ret.mean():+5.2f}% (n {int((Bk.side > 0).sum())}) puts {Bk[Bk.side < 0].ret.mean():+5.2f}% (n {int((Bk.side < 0).sum())})")


print(f"TUNE rows {len(T):,} days {T.date.nunique()} | features {len(feats)} | folds {len(folds)}", flush=True)
for x in EXITS:
    print(f"base (all grid points) exit {x}: calls {T[f'ret_c_{x}'].mean():+.2f}%  puts {T[f'ret_p_{x}'].mean():+.2f}%  (mid: {T[f'mid_c_{x}'].mean():+.2f} / {T[f'mid_p_{x}'].mean():+.2f})", flush=True)
rg = np.random.default_rng(1); rnd_score = rg.random(len(T)); rnd_side = np.where(rg.random(len(T)) < 0.5, 1, -1)
for x in EXITS: print(f"random book exit {x}: {line(book(T, rnd_score, rnd_side, x, 0.95))}", flush=True)
OOF = {}; results = []
for name, fs in SETS.items():
    for x in EXITS:
        pc = np.full(len(T), np.nan); pp = np.full(len(T), np.nan)
        for fo in folds:
            te = mon.isin(fo).values; tr = ~te
            for tag, arr in (("c", pc), ("p", pp)):
                y = T[f"ret_{tag}_{x}"].values; ok = tr & np.isfinite(y)
                m = lgb.train(par, lgb.Dataset(T.loc[ok, fs], np.clip(y[ok], -60, 150)), NR); arr[te] = m.predict(T.loc[te, fs])
        OOF[(name, x)] = (pc, pp); side = np.where(pc >= pp, 1, -1); score = np.maximum(pc, pp)
        T[f"oof_c_{name}_{x}"] = pc.astype(np.float32); T[f"oof_p_{name}_{x}"] = pp.astype(np.float32)
        for q in (0.0, 1.0, 2.0, 3.0, 5.0):
            Bk = book(T, score, side, x, q); r = np.sort(Bk.ret.values) if len(Bk) else np.array([])
            results.append(dict(set=name, exit=x, q=q, n=len(Bk), mean=Bk.ret.mean() if len(Bk) else np.nan, h1=Bk[Bk.date < "2025-01-01"].ret.mean() if len(Bk) else np.nan,
                                h2=Bk[Bk.date >= "2025-01-01"].ret.mean() if len(Bk) else np.nan, wo3=r[:-3].mean() if len(r) > 3 else np.nan))
            print(f"{name:6s} exit {x:3s} forecast >= {q:+.0f}%: {line(Bk)}", flush=True)
R = pd.DataFrame(results); R.to_csv("confluence_v2b_oof_results.csv", index=False)
T[["date", "e"] + [c for c in T.columns if c.startswith("oof_")]].to_parquet("confluence_v2b_oof_preds.parquet", index=False)
ok = R[(R.n >= 100) & (R.h1 > 0) & (R.h2 > 0) & (R.wo3 > 0)].sort_values("mean", ascending=False)
print("\nconfigs meeting the pre-set bar (n>=100, both years > 0, w/o best 3 > 0):", len(ok)); print(ok.head(8).to_string(index=False), flush=True)
# final fit on all TUNE rows, predictions for TUNE (in-sample, for thresholds) and CONFIRM (not scored here)
if C is not None:
    P = C[["date", "e", "K"]].copy(); thr = {}
    for name, fs in SETS.items():
        for x in EXITS:
            pc, pp = OOF[(name, x)]; sc = np.maximum(pc, pp)
            for tag in ("c", "p"):
                y = T[f"ret_{tag}_{x}"].values; okk = np.isfinite(y)
                m = lgb.train(par, lgb.Dataset(T.loc[okk, fs], np.clip(y[okk], -60, 150)), NR); P[f"p_{tag}_{name}_{x}"] = m.predict(C[fs]).astype(np.float32)
            if name == "ALL" and x == "run":
                imp = pd.Series(m.feature_importance("gain"), index=fs).sort_values(ascending=False); print("top inputs (ALL, run, puts):", ", ".join(imp.index[:15]))
    P.to_parquet("confluence_v2b_confirm_preds.parquet", index=False); print("saved confirm preds", len(P))
