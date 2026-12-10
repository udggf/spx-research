#!/usr/bin/env python3
"""PREREG_2026-12-08_candidate-votes-pool2-owner-rules_v1.md: the owner's reads coded from 1-minute bars as hourly states. Step 1 (screening years) by default.
`early` as the first argument runs the same states on 2017-18 (step 2; only with its own prereg). ONE run per mode.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore cv2_train2_v1.py [early]"""
import json, os, sys
MODE = sys.argv[1] if (__name__ == "__main__" and len(sys.argv) > 1) else "screen"
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hen_train2_v1 as E
CUT = {int(k): v[1] for k, v in json.load(open(os.path.join(HERE, "hbz_cuts_v1.json"))).items()}
SPAN = dict(check=(20190102, 20201222), build=(20220110, 20231229), early=(20170103, 20181231)); READS = ["R2a", "R2b", "R3", "R5", "R6", "R10", "R11", "R13", "R15", "R16", "R17a", "R17b", "R18", "R19", "R20", "R22"]


def build(p):
    lo, hi = SPAN[p]; b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[b.di <= hi]; days = np.sort(b.di.unique()); nd = len(days)
    piv = lambda c: b.pivot(index="di", columns="m", values=c).reindex(index=days, columns=range(571, 961)).to_numpy(float)   # noqa: E731
    C = pd.DataFrame(piv("close")).ffill(axis=1, limit=5).to_numpy(); O, Hh, Ll = piv("open"), piv("high"), piv("low"); O = np.where(np.isfinite(O), O, C); Hh = np.where(np.isfinite(Hh), Hh, C); Ll = np.where(np.isfinite(Ll), Ll, C)
    M = pd.DataFrame(C).T.rolling(20, min_periods=20).mean().T.to_numpy(); lr = np.diff(np.log(C), axis=1, prepend=np.nan); lr[:, 0] = np.nan
    last = np.array([np.flatnonzero(np.isfinite(C[i]))[-1] if np.isfinite(C[i]).any() else 0 for i in range(nd)]); dC = C[np.arange(nd), last]; dO = O[:, 0]
    with np.errstate(all="ignore"): dH = np.nanmax(Hh, axis=1); dL = np.nanmin(Ll, axis=1)
    fr = {}
    for nm, L in (("5m", 5), ("15m", 15), ("1h", 60), ("4h", 240)):
        nb = -(-390 // L); cl = np.column_stack([C[:, min(L * (j + 1) - 1, 389)] for j in range(nb)]); op = np.column_stack([O[:, L * j] for j in range(nb)])
        with np.errstate(all="ignore"): hh = np.column_stack([np.fmax.reduce(Hh[:, L * j:L * (j + 1)], axis=1) for j in range(nb)]); ll = np.column_stack([np.fmin.reduce(Ll[:, L * j:L * (j + 1)], axis=1) for j in range(nb)])
        ok = np.isfinite(cl); fr[nm] = dict(L=L, ok=ok, start=np.r_[0, np.cumsum(ok.sum(1))[:-1]], cl=cl[ok], op=op[ok], hi=hh[ok], lo=ll[ok])

    def win(nm, i, k, n, f="cl"):
        F = fr[nm]; cnt = min((k + 1) // F["L"], F["ok"].shape[1])
        if cnt and not F["ok"][i, :cnt].all(): return None
        e = F["start"][i] + cnt
        return F[f][e - n:e] if e - n >= 0 else None

    def pb(x):
        s = x.std(); return (x[-1] - (x.mean() - 2 * s)) / (4 * s) if s > 0 else np.nan

    def pctb(nm, i, k, price):
        w = win(nm, i, k, 19); return pb(np.r_[w, price]) if w is not None else np.nan

    rows = []
    for i in range(1, nd):
        if not (lo <= days[i] <= hi): continue
        for t in H.SLOTS:
            k = t - 571; p_, e_, x_ = C[i, k], C[i, k + 1], C[i, k + 61]
            if not (np.isfinite(p_) and np.isfinite(e_) and np.isfinite(x_)): continue
            S = dict.fromkeys(READS, 0); O0 = O[i, 0]; pc = dC[i - 1]; Hs = np.nanmax(Hh[i, :k + 1]); Ls = np.nanmin(Ll[i, :k + 1]); rng = Hs - Ls; sl = slice(k - 14, k + 1); c15, h15, l15, m15 = C[i, sl], Hh[i, sl], Ll[i, sl], M[i, sl]
            b5, b15, b1, b4 = (pctb(nm, i, k, p_) for nm in ("5m", "15m", "1h", "4h")); bD = pb(np.r_[dC[i - 19:i], p_]) if i >= 19 else np.nan
            # R2a / R2b
            if O0 < pc * 0.999 and p_ > O0: S["R2a"] = 1
            elif O0 > pc * 1.001 and p_ < O0: S["R2a"] = -1
            if rng >= 0.003 * p_ and abs(p_ - O0) <= 0.3 * rng:
                if (min(O0, p_) - Ls) >= 0.5 * rng: S["R2b"] = 1
                elif (Hs - max(O0, p_)) >= 0.5 * rng: S["R2b"] = -1
            # R3
            wc, wo, wh, wl = (win("1h", i, k, 14, f) for f in ("cl", "op", "hi", "lo"))
            if wc is not None:
                if wc[-1] > wo[-1] and wc[-2] < wo[-2] and min(wl[-1], wl[-2]) <= wl.min() + 1e-9: S["R3"] = 1
                elif wc[-1] < wo[-1] and wc[-2] > wo[-2] and max(wh[-1], wh[-2]) >= wh.max() - 1e-9: S["R3"] = -1
            # R5
            f5 = [win("5m", i, k, 2, f) for f in ("cl", "op", "hi", "lo")]
            if f5[0] is not None and np.isfinite(b1) and np.isfinite(b4):
                if b1 < 0.1 and b4 < 0.3 and f5[0][-1] > f5[1][-1] and f5[0][-1] > f5[2][-2]: S["R5"] = 1
                elif b1 > 0.9 and b4 > 0.7 and f5[0][-1] < f5[1][-1] and f5[0][-1] < f5[3][-2]: S["R5"] = -1
            # R6
            w1 = win("1h", i, k, 19)
            if i >= 24 and w1 is not None:
                sD = np.r_[dC[i - 19:i], p_].mean(); s5 = dC[i - 24:i - 4].mean(); m1 = np.r_[w1, p_].mean()
                if p_ > sD and sD > s5 and p_ <= Hs * 0.997 and 0 <= (p_ - m1) / p_ <= 0.002: S["R6"] = 1
                elif p_ < sD and sD < s5 and p_ >= Ls * 1.003 and 0 <= (m1 - p_) / p_ <= 0.002: S["R6"] = -1
            # R10
            if np.isfinite(M[i, k - 15:k + 1]).all():
                for j in range(k - 14, k - 2):
                    if C[i, j - 1] >= M[i, j - 1] and C[i, j] < M[i, j]:
                        a = slice(j + 1, k + 1)
                        if ((Hh[i, a] >= M[i, a]) & (C[i, a] < M[i, a])).sum() >= 2 and (C[i, a] < M[i, a] * 1.0001).all() and p_ < M[i, k]: S["R10"] = -1
                        break
                    if C[i, j - 1] <= M[i, j - 1] and C[i, j] > M[i, j]:
                        a = slice(j + 1, k + 1)
                        if ((Ll[i, a] <= M[i, a]) & (C[i, a] > M[i, a])).sum() >= 2 and (C[i, a] > M[i, a] * 0.9999).all() and p_ > M[i, k]: S["R10"] = 1
                        break
                # R11
                a = slice(k - 9, k + 1)
                if (Ll[i, a] <= M[i, a]).any() and (C[i, a] >= M[i, a] * 0.9998).all() and p_ > M[i, k] and p_ > C[i, k - 30]: S["R11"] = 1
                elif (Hh[i, a] >= M[i, a]).any() and (C[i, a] <= M[i, a] * 1.0002).all() and p_ < M[i, k] and p_ < C[i, k - 30]: S["R11"] = -1
            # R13
            bs = np.array([b15, b1, b4, bD])
            if np.isfinite(bs).all():
                if (bs > 1).sum() >= 3: S["R13"] = -1
                elif (bs < 0).sum() >= 3: S["R13"] = 1
            # R15
            if np.isfinite(b1) and b1 < 0.1:
                if np.nanmin(l15) <= Ls + 1e-9: S["R15"] = -1
                elif int(np.nanargmin(Ll[i, :k + 1])) <= k - 30: S["R15"] = 1
            # R16
            pO, pH, pL, pC = dO[i - 1], dH[i - 1], dL[i - 1], dC[i - 1]; pr = pH - pL
            if pr > 0:
                if (min(pO, pC) - pL) >= 0.4 * pr and pL * 0.997 <= Ls <= pL * 1.001 and p_ > pL: S["R16"] = 1
                elif (pH - max(pO, pC)) >= 0.4 * pr and pH * 0.999 <= Hs <= pH * 1.003 and p_ < pH: S["R16"] = -1
            # R17
            if k >= 75:
                EH = np.nanmax(Hh[i, :k - 59]); EL = np.nanmin(Ll[i, :k - 59]); LH = np.nanmax(Hh[i, k - 59:k + 1]); LL = np.nanmin(Ll[i, k - 59:k + 1]); c10 = C[i, k - 9:k + 1]
                if LH > EH and c10.min() > EH: S["R17a"] = 1
                elif LL < EL and c10.max() < EL: S["R17a"] = -1
                if LH > EH and p_ < EH: S["R17b"] = -1
                elif LL < EL and p_ > EL: S["R17b"] = 1
            # R18
            hm, lm = np.nanmax(h15), np.nanmin(l15)
            if ((h15 >= hm * 0.9997) & ((h15 - c15) / c15 >= 0.0004)).sum() >= 2 and p_ < hm * 0.9995: S["R18"] = -1
            elif ((l15 <= lm * 1.0003) & ((c15 - l15) / c15 >= 0.0004)).sum() >= 2 and p_ > lm * 1.0005: S["R18"] = 1
            # R19
            if np.isfinite(b1) and np.isfinite(b4) and 0.2 <= b1 <= 0.8 and 0.2 <= b4 <= 0.8 and rng >= 0.002 * p_:
                pos = (p_ - Ls) / rng; S["R19"] = 1 if pos <= 0.25 else (-1 if pos >= 0.75 else 0)
            # R20
            gap = O0 / pc - 1.0
            if gap >= 0.005 and p_ >= O0: S["R20"] = 1
            elif 0.001 <= gap < 0.005 and p_ < O0: S["R20"] = -1
            # R22
            if np.isfinite(b5) and np.isfinite(bD):
                if b5 > 1 and bD < 0.3: S["R22"] = 1
                elif b5 < 0 and bD > 0.7: S["R22"] = -1
            rv = float(np.sqrt(np.nansum(lr[i, k - 59:k + 1] ** 2))); rows.append(dict(d=int(days[i]), t=t, rem=(x_ / e_ - 1.0) * 68000.0, busy=int(rv > CUT[t]), **S))
    D = pd.DataFrame(rows); HO.refuse(D.d.to_numpy(), "pool 2"); D["exc"] = D.rem - D.groupby("t").rem.transform("mean"); D["p"] = p; return D


def netof(p):
    Dn, F, Vd = H.load(*V.PERIODS[p]); Dn = Dn.copy(); R8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); WU, WD = R8["weights_up"], R8["weights_down"]
    Dn["net"] = sum(np.where(Vd[k] == 1, WU[k], np.where(Vd[k] == -1, -WD[k], 0.0)) for k in H.ALL); return Dn[["d", "t", "net"]]


if __name__ == "__main__":
    PER = ("early",) if MODE == "early" else ("check", "build"); RES = os.path.join(HERE, "cv2_result_%s_v1.json" % ("early" if MODE == "early" else "screen")); assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    A = pd.concat([build(p).merge(netof(p), on=["d", "t"], how="left") for p in PER], ignore_index=True); A.to_csv(os.path.join(HERE, "cv2_rows_%s_v1.csv" % ("early" if MODE == "early" else "screen")), index=False)
    out = dict(rows={p: int((A.p == p).sum()) for p in PER}, reads=[]); d = A.d.to_numpy()
    for r in READS:
        for sg, lab in ((1, "UP"), (-1, "DOWN")):
            m = (A[r] == sg).to_numpy()
            if not m.any(): continue
            y = A.exc.to_numpy() * sg; n = [int((m & (A.p == p).to_numpy()).sum()) for p in PER]; means = [round(float(y[m & (A.p == p).to_numpy()].mean()), 1) if k_ else None for p, k_ in zip(PER, n)]
            sc = H.score(y[m], d[m]) if m.sum() >= 20 else 0.0; ok = [x is not None and x > 0 for x in means]
            word = "TOO RARE" if min(n) < 40 else ("VALID" if sc >= 2.0 else "RIGHT SIGN") if all(ok) else "WRONG" if not any(ok) else "MIXED"
            if MODE == "early": word = "TOO RARE" if n[0] < 30 else "PASS" if (ok[0] and sc >= 2.0) else "LEAN" if (ok[0] and sc >= 1.5) else "FAIL"
            sil = m & ((A.net < 1) if sg == 1 else (A.net > -1)).to_numpy(); bz = m & (A.busy == 1).to_numpy(); yr = d[m] // 10000
            o = dict(read=r, side=lab, n=n, means=means, score=round(sc, 2), word=word, card_silent=dict(n=int(sil.sum()), mean=round(float(y[sil].mean()), 1) if sil.any() else None, score=round(H.score(y[sil], d[sil]), 2) if sil.sum() >= 20 else None),
                     busy=dict(n=int(bz.sum()), mean=round(float(y[bz].mean()), 1) if bz.any() else None), year={int(a): [int((yr == a).sum()), round(float(y[m][yr == a].mean()), 1)] for a in np.unique(yr)})
            out["reads"].append(o); print("%-5s %-4s n %s means %s score %+5.2f %-10s | card silent %s | busy %s | years %s" % (r, lab, n, means, sc, word, o["card_silent"], o["busy"], o["year"]))
    json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444)
