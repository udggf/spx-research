#!/usr/bin/env python3
"""PREREG_2026-12-08_candidate-votes-pool4-a100-features_v1.md. Mode screen (default): step 1 on the screening years. Mode early: survivors on 2017-18.
ONE run per mode. train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore cv4_train2_v1.py [early]"""
import json, os, sys, tempfile
MODE = sys.argv[1] if (__name__ == "__main__" and len(sys.argv) > 1) else "screen"
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs8_train2_v1 as H
import hen_train2_v1 as E
import context_lib as CL
import a100_features_v2 as A
A._kontoyiannis = lambda codes, w=50: np.nan                       # a_entropy is left out (prereg); skip its cost
SPAN = dict(check=(20190102, 20201222), build=(20220110, 20231229), early=(20170103, 20181231)); SLOTS = tuple(H.SLOTS)
DROP = ("a_ffd", "a_entropy"); CONST = ("s_minute", "g_dir", "g_tf", "cf_n")
VIX = os.path.join(os.path.expanduser("~"), "mm", "in", "VIX_History_to2023.csv")


def build(p):
    lo, hi = SPAN[p]; b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[b.di <= hi]; HO.refuse(b.di.to_numpy(), "pool 4 bars")
    s = b.di.astype(str); A_ = pd.DataFrame(dict(d=s.str[:4] + "-" + s.str[4:6] + "-" + s.str[6:], m=(b.m - 1).astype("int32"), open=b.open.values, high=b.high.values, low=b.low.values, close=b.close.values, volume=b.volume.values))
    A_ = A_[(A_.m >= 570) & (A_.m <= 959)]; f = os.path.join(tempfile.mkdtemp(), "panel.parquet"); A_.to_parquet(f, index=False); P = CL.Panel(f); os.remove(f)
    vix = pd.read_csv(VIX); vix["d"] = pd.to_datetime(vix.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); vix = vix.set_index("d")
    B = P.bars("5m"); di = np.array([int(x.replace("-", "")) for x in P.DAYS]); Cm = P.G["close"]; ev = []
    for i in range(P.D):
        if not (lo <= di[i] <= hi): continue
        for t in SLOTS:
            k = t - 571; ev.append((i, k, i * B["nb"] + (k - 4) // 5, di[i], t, (Cm[i, k + 61] / Cm[i, k + 1] - 1.0) * 68000.0))
    ev = np.array(ev); Ev = pd.DataFrame(dict(setup="hour", tf="5m", bar=ev[:, 2].astype(np.int64), dir=1)); assert (B["day"][Ev.bar.values] == ev[:, 0]).all() and (B["endm"][Ev.bar.values] == ev[:, 1]).all()
    X = A.build_features(P, vix, Ev); X = X[[c for c in X.columns if not c.endswith(DROP) and c not in CONST]]
    D = pd.DataFrame(dict(d=ev[:, 3].astype(np.int64), t=ev[:, 4].astype(np.int64), rem=ev[:, 5])); D["exc"] = D.rem - D.groupby("t").rem.transform("mean"); D["p"] = p
    return pd.concat([D, X.reset_index(drop=True).astype(float)], axis=1)


def states(col, cuts):
    kind, lo, hi = cuts
    return {"HIGH": (col == hi) if kind == "few" else (col > hi), "LOW": (col == lo) if kind == "few" else (col < lo)}


if __name__ == "__main__":
    RES = os.path.join(HERE, "cv4_result_%s_v1.json" % MODE); assert not os.path.exists(RES), "run already"
    if MODE == "screen":
        PER = ("check", "build"); A2 = pd.concat([build(p) for p in PER], ignore_index=True); feats = [c for c in A2.columns if c not in ("d", "t", "rem", "exc", "p")]; d = A2.d.to_numpy(); y = A2.exc.to_numpy(); pm = {p: (A2.p == p).to_numpy() for p in PER}; rows = []
        for c in feats:
            col = A2[c].to_numpy(float); fin = np.isfinite(col)
            if fin.sum() < 300: continue
            u = np.unique(col[fin]); cuts = ("few", float(u.min()), float(u.max())) if len(u) <= 5 else ("thirds",) + tuple(float(q) for q in np.quantile(col[fin], [1 / 3, 2 / 3]))
            for st, m in states(col, cuts).items():
                m = m & fin; n = [int((m & pm[p]).sum()) for p in PER]
                if min(n) < 100: rows.append(dict(feature=c, state=st, word="too few", n=n)); continue
                means = [float(y[m & pm[p]].mean()) for p in PER]; sc = H.score(y[m], d[m]); same = (means[0] > 0) == (means[1] > 0)
                rows.append(dict(feature=c, state=st, cuts=list(cuts), n=n, means=[round(x, 1) for x in means], score=round(sc, 2), same=bool(same), sign=1 if sc > 0 else -1))
        tried = [r for r in rows if "score" in r]; ok = sorted([r for r in tried if r["same"] and abs(r["score"]) >= 2.5], key=lambda r: -abs(r["score"])); on = ok[:10]
        out = dict(rows=int(len(A2)), days={p: int(A2.d[pm[p]].nunique()) for p in PER}, features=len(feats), tries=len(tried), too_few=len(rows) - len(tried), qualified=len(ok), goes_on=on, all=rows)
        print("rows", out["rows"], "days", out["days"], "features", out["features"], "tries", out["tries"], "too few", out["too_few"], "qualified", out["qualified"])
        for r in sorted(tried, key=lambda r: -abs(r["score"]))[:25]: print("  %-22s %-4s score %+5.2f means %s n %s %s" % (r["feature"], r["state"], r["score"], r["means"], r["n"], "same" if r["same"] else ""))
    else:
        S = json.load(open(os.path.join(HERE, "cv4_result_screen_v1.json"))); assert S["goes_on"], "nothing went on: 2017-18 is not read"
        A2 = build("early"); assert A2.d.min() >= 20170103 and A2.d.max() <= 20181231; d = A2.d.to_numpy(); out = dict(rows=int(len(A2)), days=int(A2.d.nunique()), cells=[])
        for r in S["goes_on"]:
            col = A2[r["feature"]].to_numpy(float); m = states(col, tuple(r["cuts"]))[r["state"]] & np.isfinite(col); y = A2.exc.to_numpy() * r["sign"]; n = int(m.sum()); sc = H.score(y[m], d[m]) if n >= 20 else 0.0; mean = float(y[m].mean()) if n else None
            word = "TOO FEW" if n < 30 else "PASS" if (mean > 0 and sc >= 2.0) else "LEAN" if (mean > 0 and sc >= 1.5) else "FAIL"; yr = d[m] // 10000
            o = dict(feature=r["feature"], state=r["state"], sign=r["sign"], screen_score=r["score"], n=n, mean=round(mean, 1) if n else None, score=round(sc, 2), word=word, year={int(a): [int((yr == a).sum()), round(float(y[m][yr == a].mean()), 1)] for a in np.unique(yr)})
            out["cells"].append(o); print(json.dumps(o))
    json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444)
