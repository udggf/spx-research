#!/usr/bin/env python3
"""PREREG_2026-12-08_dip-against-rising-hour_v1.md Part A. Mode screen (default): step 1 + the 1-minute descriptions on the screening years.
Mode early: the single form F1 on 2017-18, only if step 1 went on. ONE run per mode."""
import json, os, sys
MODE = sys.argv[1] if (__name__ == "__main__" and len(sys.argv) > 1) else "screen"
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs8_train2_v1 as H
import hen_train2_v1 as E
import tt_train2_v1 as T1
SLOTS, CUT, SPAN = T1.SLOTS, T1.CUT, T1.SPAN


def build(p):
    lo, hi = SPAN[p]; b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[b.di <= hi]; days = np.sort(b.di.unique()); nd = len(days)
    C = pd.DataFrame(b.pivot(index="di", columns="m", values="close").reindex(index=days, columns=range(571, 961)).to_numpy(float)).ffill(axis=1, limit=5).to_numpy(); lr = np.diff(np.log(C), axis=1, prepend=np.nan); lr[:, 0] = np.nan; fr = {}
    for nm, L in (("1m", 1), ("5m", 5), ("15m", 15), ("1h", 60)):
        nb = -(-390 // L); cl = np.column_stack([C[:, min(L * (j + 1) - 1, 389)] for j in range(nb)]); ok = np.isfinite(cl); fr[nm] = dict(L=L, ok=ok, start=np.r_[0, np.cumsum(ok.sum(1))[:-1]], cl=cl[ok])

    def trend(nm, i, k, price):
        F = fr[nm]; cnt = min((k + 1) // F["L"], F["ok"].shape[1])
        if cnt and not F["ok"][i, :cnt].all(): return 0
        e = F["start"][i] + cnt
        if e - 22 < 0: return 0
        w = F["cl"][e - 22:e]; now = (w[-19:].sum() + price) / 20.0; was = w[:20].mean()
        return 1 if (price > now and now > was) else (-1 if (price < now and now < was) else 0)

    rows = []
    for i in range(1, nd):
        if not (lo <= days[i] <= hi): continue
        for t in SLOTS:
            k = t - 571; p_, e_, x_ = C[i, k], C[i, k + 1], C[i, k + 61]
            if not (np.isfinite(p_) and np.isfinite(e_) and np.isfinite(x_)): continue
            rv = float(np.sqrt(np.nansum(lr[i, k - 59:k + 1] ** 2))) if k >= 60 else np.nan
            # the 1-minute frame uses the bar that ended one minute before the decision bar as its newest finished bar ("the minute before")
            rows.append(dict(d=int(days[i]), t=t, rem=(x_ / e_ - 1.0) * 68000.0, f1=trend("1m", i, k - 1, p_), f5=trend("5m", i, k, p_), f15=trend("15m", i, k, p_), f60=trend("1h", i, k, p_), busy=int(t in CUT and rv > CUT[t])))
    D = pd.DataFrame(rows); HO.refuse(D.d.to_numpy(), "dip against the hour"); D["exc"] = D.rem - D.groupby("t").rem.transform("mean"); D["p"] = p; return D


def cellof(A, m, sg, PER):
    d = A.d.to_numpy(); t = A.t.to_numpy(); y = A.exc.to_numpy() * sg; n = [int((m & (A.p == p).to_numpy()).sum()) for p in PER]; means = [round(float(y[m & (A.p == p).to_numpy()].mean()), 1) if k else None for p, k in zip(PER, n)]
    sc = H.score(y[m], d[m]) if m.sum() >= 20 else 0.0; bz = m & (A.busy == 1).to_numpy(); yr = d[m] // 10000
    return dict(n=n, means=means, score=round(sc, 2), busy=[int(bz.sum()), round(float(y[bz].mean()), 1) if bz.any() else None], slot={int(s): [int((m & (t == s)).sum()), round(float(y[m & (t == s)].mean()), 1) if (m & (t == s)).any() else None] for s in SLOTS},
                year={int(a): [int((yr == a).sum()), round(float(y[m][yr == a].mean()), 1)] for a in np.unique(yr)})


if __name__ == "__main__":
    RES = os.path.join(HERE, "tt2_result_%s_v1.json" % MODE); assert not os.path.exists(RES), "run already"
    if MODE == "screen":
        PER = ("check", "build"); A = pd.concat([build(p) for p in PER], ignore_index=True); a1, a5, a15, a60 = (A[c].to_numpy() for c in ("f1", "f5", "f15", "f60")); out = {}
        F = [("F1 5m DOWN, 1h UP -> up", (a5 == -1) & (a60 == 1), 1), ("1m UP", a1 == 1, 1), ("1m DOWN", a1 == -1, -1), ("1m DOWN, 1h UP -> up", (a1 == -1) & (a60 == 1), 1), ("1m+5m DOWN, 1h UP -> up", (a1 == -1) & (a5 == -1) & (a60 == 1), 1),
             ("15m DOWN, 1h UP -> up", (a15 == -1) & (a60 == 1), 1), ("mirror 5m UP, 1h DOWN -> down", (a5 == 1) & (a60 == -1), -1), ("1h UP, 5m not down -> up", (a5 != -1) & (a60 == 1), 1)]
        for nm, m, sg in F:
            o = cellof(A, m, sg, PER); o["goes_on"] = bool(nm.startswith("F1") and all(x is not None and x > 0 for x in o["means"]) and o["score"] >= 2.5); out[nm] = o; print(nm, json.dumps(o))
    else:
        S = json.load(open(os.path.join(HERE, "tt2_result_screen_v1.json"))); assert S["F1 5m DOWN, 1h UP -> up"]["goes_on"], "step 1 did not go on: 2017-18 is not read"
        PER = ("early",); A = build("early"); m = ((A.f5 == -1) & (A.f60 == 1)).to_numpy(); o = cellof(A, m, 1, PER); n = o["n"][0]
        o["word"] = "TOO RARE" if n < 30 else "PASS" if (o["means"][0] > 0 and o["score"] >= 2.0) else "LEAN" if (o["means"][0] > 0 and o["score"] >= 1.5) else "FAIL"; out = {"F1 5m DOWN, 1h UP -> up": o}; print(json.dumps(o))
    json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444)
