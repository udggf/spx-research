#!/usr/bin/env python3
"""PREREG_2026-12-08_short-frame-trend-by-hour_v1.md: 5m / 15m / 1h trend states against the next hour, six decision minutes, screening years. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs8_train2_v1 as H
import hen_train2_v1 as E
RES = os.path.join(HERE, "tt_result_v1.json"); SPAN = dict(check=(20190102, 20201222), build=(20220110, 20231229), early=(20170103, 20181231)); SLOTS = (575,) + tuple(H.SLOTS)
CUT = {int(k): v[1] for k, v in json.load(open(os.path.join(HERE, "hbz_cuts_v1.json"))).items()}


def build(p):
    lo, hi = SPAN[p]; b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[b.di <= hi]; days = np.sort(b.di.unique()); nd = len(days)
    C = pd.DataFrame(b.pivot(index="di", columns="m", values="close").reindex(index=days, columns=range(571, 961)).to_numpy(float)).ffill(axis=1, limit=5).to_numpy(); lr = np.diff(np.log(C), axis=1, prepend=np.nan); lr[:, 0] = np.nan; fr = {}
    for nm, L in (("5m", 5), ("15m", 15), ("1h", 60)):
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
            rows.append(dict(d=int(days[i]), t=t, rem=(x_ / e_ - 1.0) * 68000.0, f5=trend("5m", i, k, p_), f15=trend("15m", i, k, p_), f60=trend("1h", i, k, p_), busy=int(t in CUT and rv > CUT[t])))
    D = pd.DataFrame(rows); HO.refuse(D.d.to_numpy(), "trend by hour"); D["exc"] = D.rem - D.groupby("t").rem.transform("mean"); D["p"] = p; return D


def tries(A):
    a, b, c = A.f5.to_numpy(), A.f15.to_numpy(), A.f60.to_numpy()
    return [("5m UP", a == 1, 1), ("5m DOWN", a == -1, -1), ("15m UP", b == 1, 1), ("15m DOWN", b == -1, -1), ("1h UP", c == 1, 1), ("1h DOWN", c == -1, -1), ("all three UP", (a == 1) & (b == 1) & (c == 1), 1),
            ("all three DOWN", (a == -1) & (b == -1) & (c == -1), -1), ("5m+15m UP, 1h DOWN -> up", (a == 1) & (b == 1) & (c == -1), 1), ("5m+15m DOWN, 1h UP -> down", (a == -1) & (b == -1) & (c == 1), -1),
            ("5m DOWN, 15m+1h UP -> up", (a == -1) & (b == 1) & (c == 1), 1), ("5m UP, 15m+1h DOWN -> down", (a == 1) & (b == -1) & (c == -1), -1)]


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    PER = ("check", "build"); A = pd.concat([build(p) for p in PER], ignore_index=True); d = A.d.to_numpy(); t = A.t.to_numpy(); out = dict(rows={p: int((A.p == p).sum()) for p in PER}, tries=[])
    out["slot_mean_rem_c"] = {p: {int(s): round(float(A.rem[(A.p == p) & (A.t == s)].mean()), 1) for s in SLOTS} for p in PER}; out["slot_abs_move_c"] = {int(s): round(float(A.rem[A.t == s].abs().median()), 1) for s in SLOTS}
    print("mean move by slot", out["slot_mean_rem_c"]); print("typical size by slot", out["slot_abs_move_c"])
    for nm, m, sg in tries(A):
        y = A.exc.to_numpy() * sg; n = [int((m & (A.p == p).to_numpy()).sum()) for p in PER]; means = [round(float(y[m & (A.p == p).to_numpy()].mean()), 1) for p in PER]; sc = H.score(y[m], d[m]); same = (means[0] > 0) == (means[1] > 0)
        slot = {int(s): [int((m & (t == s)).sum())] + [round(float(y[m & (t == s) & (A.p == p).to_numpy()].mean()), 1) if (m & (t == s) & (A.p == p).to_numpy()).any() else None for p in PER] for s in SLOTS}; bz = m & (A.busy == 1).to_numpy()
        o = dict(name=nm, n=n, means=means, score=round(sc, 2), same_sign=bool(same), goes_on=bool(same and abs(sc) >= 2.5), slot=slot, busy=[int(bz.sum()), round(float(y[bz].mean()), 1) if bz.any() else None])
        out["tries"].append(o); print("%-28s n %s means %s score %+5.2f %s | busy %s | slots %s" % (nm, n, means, sc, "GOES ON" if o["goes_on"] else "", o["busy"], slot))
    json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444)
