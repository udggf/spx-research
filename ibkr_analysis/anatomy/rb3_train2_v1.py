#!/usr/bin/env python3
"""PREREG_2026-12-09_research-batch3-eight-free-reads_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore rb3_train2_v1.py"""
import json, os, sys
from collections import deque
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import rb1_train2_v1 as R1                                       # load(), close_at(), score(), YEARS
RES = os.path.join(HERE, "rb3_result_v1.json"); BD = os.path.expanduser("~/mm/in/lockbox_build")
ca = R1.close_at


def daystate(D):
    vix = {}
    for y in R1.YEARS:
        b = pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date"]); v = pd.read_parquet(os.path.join(BD, "L4", f"{y}.parquet"), columns=["L4_vix_prev"])
        b["date"] = b.date.astype(str).str[:10]; b["v"] = v.L4_vix_prev.values; b = b[HO.keep(b.date.str.replace("-", "").astype(np.int64).to_numpy())]
        vix.update(b.dropna().groupby("date").v.first().to_dict())
    G = pd.read_csv(os.path.expanduser("~/mm/in/squeezemetrics_dix_gex.csv"), usecols=["date", "gex"]); G["di"] = G.date.str.replace("-", "").astype(np.int64)
    G = G[HO.keep(G.di.to_numpy())].sort_values("date").reset_index(drop=True); HO.refuse(G.di.to_numpy(), "rb3 gex"); gd = G.date.to_numpy(); gv = G.gex.to_numpy(float)
    n = len(D); dv = np.array([np.nansum(x["a"][4] * x["a"][3]) for x in D])
    lr = np.array([np.log(x["a"][3][np.isfinite(x["a"][3])][-1] / x["pc"]) if np.isfinite(x["pc"]) else np.nan for x in D])
    tr = np.array([max(np.nanmax(x["a"][1]), x["pc"]) - min(np.nanmin(x["a"][2]), x["pc"]) if np.isfinite(x["pc"]) else np.nan for x in D])
    S = []; gh = []
    for j, day in enumerate(D):
        prev = list(range(max(0, j - 20), j)); adv = float(np.mean(dv[prev])) if len(prev) == 20 else np.nan
        k = np.searchsorted(gd, day["date"]) - 1; gn = gv[k] / adv if k >= 0 and np.isfinite(adv) and adv > 0 else np.nan
        med = float(np.median(gh[-126:])) if len(gh) >= 126 else np.nan
        r = lr[prev][np.isfinite(lr[prev])]; rv = float(np.std(r, ddof=1) * np.sqrt(252)) if len(r) == 20 else np.nan
        v = vix.get(day["date"], np.nan); sh = min(v / 100, 1.15 * rv) / np.sqrt(252) if np.isfinite(v) and np.isfinite(rv) else np.nan
        t14 = tr[max(0, j - 14):j]; atr = float(np.mean(t14)) if len(t14) == 14 and np.isfinite(t14).all() else np.nan
        S.append(dict(sh=sh, low=(bool(gn <= med) if np.isfinite(gn) and np.isfinite(med) else None), atr=atr))
        if np.isfinite(gn): gh.append(gn)
    return S


def row(rows, day, s, r1, r4):
    if np.isfinite(r1) and np.isfinite(r4): rows.append(dict(y=day["date"][:4], date=day["date"], s=int(s), R1=float(r1), R4=float(r4)))


def kthr(sh, T):
    return 0.75 * np.sqrt(0.5 + 0.5 * (T - 570) / 390) * sh


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    D = R1.load(); ST = daystate(D); X = {k: [] for k in ("1_LETF_ROD", "2_LAST_HALF_HOUR_LOW", "2s_LAST_HALF_HOUR_HIGH", "3_1M_OPEN_RUN", "4_IB_C_CONFIRM",
                                                       "4s_IB_C_CONFIRM_NARROW", "5_SMALL_GAP_FADE", "6_DAILY_IBS", "7_MONDAY_MORNING", "8_15M_GEX_VOL_EXP")}
    hTR, hV, hRV, hV15 = deque(maxlen=20), deque(maxlen=20), deque(maxlen=20), deque(maxlen=20)
    for j, day in enumerate(D):
        a = day["a"]; O, Hh, L, C, V = a; pc = day["pc"]; st = ST[j]
        pC = np.concatenate([[pc], C[:-1]]); TR = np.maximum(Hh, pC) - np.minimum(L, pC)
        lm = np.log(C / pC); lm[0] = np.nan; RV15 = np.full(390, np.nan)
        for i in range(15, 390): RV15[i] = np.sum(lm[i - 14:i + 1] ** 2) if np.isfinite(lm[i - 14:i + 1]).all() else np.nan
        V15 = np.full(390, np.nan)
        for T in range(615, 946, 15): V15[T - 571] = np.nansum(V[T - 585:T - 570])
        if not day["half"] and np.isfinite(pc):
            sh = st["sh"]
            # 1 LETF-ROD
            c10 = ca(a, 600)
            for T in (810, 870, 930):
                c = ca(a, T)
                if not np.isfinite(c): continue
                m = c / pc - 1; s = 0
                if np.isfinite(sh) and abs(m) >= kthr(sh, T) and m != 0 and np.sign(m) == np.sign(c10 / pc - 1): s = np.sign(m)
                row(X["1_LETF_ROD"], day, s, ca(a, min(T + 60, 955)) - c, ca(a, 955) - c)
            # 2 last half hour by gamma
            c = ca(a, 930)
            if np.isfinite(c) and st["low"] is not None:
                m = c / pc - 1
                row(X["2_LAST_HALF_HOUR_LOW"], day, np.sign(m) if st["low"] else 0, ca(a, 955) - c, ca(a, 955) - c)
                row(X["2s_LAST_HALF_HOUR_HIGH"], day, np.sign(m) if not st["low"] else 0, ca(a, 955) - c, ca(a, 955) - c)
            # 3 1M-OPEN-RUN
            if len(hTR) == 20:
                mTR, mV, mRV = np.nanmedian(np.array(hTR), 0), np.nanmedian(np.array(hV), 0), np.nanmedian(np.array(hRV), 0)
                for i in range(0, 384):
                    s = 0
                    if i >= 1:
                        okw = (1 <= i <= 29) or (30 <= i <= 354 and np.isfinite(RV15[i]) and RV15[i] > mRV[i])
                        b, bp = C[i] - O[i], C[i - 1] - O[i - 1]
                        if okw and np.isfinite(b) and np.isfinite(bp) and b != 0 and np.sign(b) == np.sign(bp) and TR[i] <= 2 * mTR[i] and V[i] <= 2.5 * mV[i]:
                            ibs = (C[i] - L[i]) / max(Hh[i] - L[i], 0.01)
                            if (b > 0 and ibs >= 0.65) or (b < 0 and ibs <= 0.35): s = np.sign(b)
                    row(X["3_1M_OPEN_RUN"], day, s, C[i + 1] - C[i], C[min(i + 4, 384)] - C[i])
            # 4 IB C-period confirm
            ibh, ibl = np.nanmax(Hh[:60]), np.nanmin(L[:60]); c = ca(a, 660)
            if np.isfinite(c):
                s = 1 if c > ibh else -1 if c < ibl else 0; narrow = np.isfinite(st["atr"]) and (ibh - ibl) < 0.5 * st["atr"]
                row(X["4_IB_C_CONFIRM"], day, s, ca(a, 720) - c, ca(a, 955) - c)
                row(X["4s_IB_C_CONFIRM_NARROW"], day, s if narrow else 0, ca(a, 720) - c, ca(a, 955) - c)
            # 5 small gap fade
            g = O[0] / pc - 1; c = ca(a, 575)
            if np.isfinite(c) and np.isfinite(g):
                row(X["5_SMALL_GAP_FADE"], day, -np.sign(g) if 0.001 <= abs(g) <= 0.005 else 0, ca(a, 635) - c, ca(a, 800) - c)
            # 6 daily IBS extremes (next normal day's 15:55, within 4 calendar days)
            if j + 1 < len(D) and not D[j + 1]["half"] and (pd.Timestamp(D[j + 1]["date"]) - pd.Timestamp(day["date"])).days <= 4:
                c = ca(a, 955); hi, lo = np.nanmax(Hh[:385]), np.nanmin(L[:385])
                if np.isfinite(c) and hi > lo:
                    ibs = (c - lo) / (hi - lo); nx = ca(D[j + 1]["a"], 955) - c
                    row(X["6_DAILY_IBS"], day, 1 if ibs < 0.2 else -1 if ibs > 0.8 else 0, nx, nx)
            # 7 Monday morning
            c = ca(a, 571)
            if np.isfinite(c): row(X["7_MONDAY_MORNING"], day, -1 if pd.Timestamp(day["date"]).weekday() == 0 else 0, ca(a, 601) - c, ca(a, 631) - c)
            # 8 15M-GEX-VOL-EXP
            if len(hV15) == 20:
                mV15 = np.nanmedian(np.array(hV15), 0); orh, orl = np.nanmax(Hh[:30]), np.nanmin(L[:30])
                tp = (Hh + L + C) / 3; cv = np.nancumsum(np.nan_to_num(tp * V)); cvol = np.nancumsum(np.nan_to_num(V))
                for T in range(615, 946, 15):
                    i = T - 571; c = C[i]
                    if not np.isfinite(c): continue
                    s = 0
                    if st["low"] and cvol[i] > 0 and np.isfinite(mV15[i]) and mV15[i] > 0 and V15[i] >= 1.5 * mV15[i]:
                        vw = cv[i] / cvol[i]
                        s = 1 if (c > orh and c > vw) else -1 if (c < orl and c < vw) else 0
                    row(X["8_15M_GEX_VOL_EXP"], day, s, ca(a, min(T + 15, 955)) - c, ca(a, min(T + 60, 955)) - c)
        hTR.append(TR); hV.append(V); hRV.append(RV15); hV15.append(V15)
    out = {}
    for k, rows in X.items():
        sc = R1.score(rows); out[k] = dict(H1=sc["next_1_bar"], H2=sc["next_4_bars"]); print(k, sc["next_1_bar"]["WORD"], sc["next_4_bars"]["WORD"], flush=True)
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
