#!/usr/bin/env python3
"""PREREG_2026-12-09_factor-search-30m-1h-by-gamma_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore fs1_train2_v1.py"""
import json, os, sys
from collections import defaultdict, deque
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import rb1_train2_v1 as R1                                       # load(), close_at(), YEARS
RES = os.path.join(HERE, "fs1_result_v1.json"); BD = os.path.expanduser("~/mm/in/lockbox_build")
TRAIN = ["2016", "2018", "2020", "2023"]; JUDGED = ["2017", "2019", "2022"]; NF = 25; FN = [f"F{i:02d}" for i in range(1, NF + 1)]
NSH = 200


def med(q, n=20):
    q = [v for v in q if np.isfinite(v)][-n:]
    return float(np.median(q)) if len(q) == n else np.nan


def keep_dates(s):
    return HO.keep(pd.Series(s).str.replace("-", "").astype(np.int64).to_numpy())


def side_data():
    vix = {}
    for y in R1.YEARS:
        b = pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date"]); v = pd.read_parquet(os.path.join(BD, "L4", f"{y}.parquet"), columns=["L4_vix_prev"])
        b["date"] = b.date.astype(str).str[:10]; b["v"] = v.L4_vix_prev.values; b = b[keep_dates(b.date)]; vix.update(b.dropna().groupby("date").v.first().to_dict())
    G = pd.read_csv(os.path.expanduser("~/mm/in/squeezemetrics_dix_gex.csv"), usecols=["date", "gex"]); G = G[keep_dates(G.date)].sort_values("date")
    HO.refuse(G.date.str.replace("-", "").astype(np.int64).to_numpy(), "fs1 gex")
    V9 = pd.read_csv(os.path.join(HERE, "a16_inputs", "VIX9D_History.csv")); V9["date"] = pd.to_datetime(V9.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
    V9 = V9[keep_dates(V9.date)].sort_values("date"); HO.refuse(V9.date.str.replace("-", "").astype(np.int64).to_numpy(), "fs1 vix9d")
    F = pd.read_parquet(os.path.join(BD, "flow_spy_qqq_iwm_2016_2025.parquet"),
                        columns=["symbol", "date", "mod", "call_premium", "put_premium", "call_ask_premium", "call_bid_premium", "put_ask_premium", "put_bid_premium", "put_ask_volume", "put_bid_volume"])
    F["date"] = F.date.astype(str).str[:10]; F = F[F.symbol.isin(["SPY", "QQQ"]) & keep_dates(F.date)]; HO.refuse(F.date.str.replace("-", "").astype(np.int64).to_numpy(), "fs1 flow")
    FL = {}
    cols = ["call_premium", "put_premium", "call_ask_premium", "call_bid_premium", "put_ask_premium", "put_bid_premium", "put_ask_volume", "put_bid_volume"]
    for (s, d), g in F.groupby(["symbol", "date"]):
        a = np.full((len(cols), 78), np.nan); k = ((g["mod"].to_numpy(int) - 570) // 5); ok = (k >= 0) & (k < 78)
        for i, c in enumerate(cols): a[i, k[ok]] = g[c].to_numpy(float)[ok]
        FL[(s, d)] = a
    return vix, G.date.to_numpy(), G.gex.to_numpy(float), V9.date.to_numpy(), V9.CLOSE.to_numpy(float), FL


def flow_feats(FL, sym, d, T):
    a = FL.get((sym, d))
    if a is None: return np.nan, np.nan
    s0, s1 = max(0, (T - 60 - 570) // 5), (T - 5 - 570) // 5                  # bars starting T-60 .. T-5
    w = a[:, s0:s1 + 1]
    if w.shape[1] == 0 or not np.isfinite(w).any(): return np.nan, np.nan
    S = np.nansum(w, axis=1); tot = S[0] + S[1]
    net = ((S[2] - S[3]) - (S[4] - S[5])) / tot if tot > 0 else np.nan
    pb = S[6] / (S[6] + S[7]) if (S[6] + S[7]) > 0 else np.nan
    return net, pb


def build():
    D = R1.load(); vix, gd, gv, v9d, v9v, FL = side_data()
    dates = [x["date"] for x in D]; n = len(D)
    lr = np.array([np.log(x["a"][3][np.isfinite(x["a"][3])][-1] / x["pc"]) if np.isfinite(x["pc"]) else np.nan for x in D])
    on = np.array([np.log(x["a"][0, 0] / x["pc"]) if np.isfinite(x["pc"]) and np.isfinite(x["a"][0, 0]) else np.nan for x in D])
    dv = np.array([np.nansum(x["a"][4] * x["a"][3]) for x in D])
    dh = np.array([np.nanmax(x["a"][1]) for x in D]); dl = np.array([np.nanmin(x["a"][2]) for x in D])
    tr = np.array([max(dh[j], D[j]["pc"]) - min(dl[j], D[j]["pc"]) if np.isfinite(D[j]["pc"]) else np.nan for j in range(n)])
    ew = np.full(n, np.nan); e = np.nan
    for j in range(n):
        if np.isfinite(on[j]): e = on[j] if not np.isfinite(e) else e + (on[j] - e) / 121
        ew[j] = e
    ym = [d_[:7] for d_ in dates]; kend = np.zeros(n, int); kst = np.zeros(n, int)
    for j in range(n):
        kst[j] = sum(1 for i in range(j - 1, max(-1, j - 40), -1) if ym[i] == ym[j])
        kend[j] = sum(1 for i in range(j + 1, min(n, j + 40)) if ym[i] == ym[j])
    gn_hist = []; H = defaultdict(lambda: deque(maxlen=40)); rows = []; prev_ac = np.nan
    for j, day in enumerate(D):
        d = day["date"]; a = day["a"]; pc = day["pc"]; C = a[3]
        prev = list(range(max(0, j - 20), j))
        adv = float(np.mean(dv[prev])) if len(prev) == 20 else np.nan
        k = np.searchsorted(gd, d) - 1; gn = gv[k] / adv if k >= 0 and np.isfinite(adv) and adv > 0 else np.nan
        hh = [x for x in gn_hist[-126:]]; medg = float(np.median(hh)) if len(hh) == 126 else np.nan
        rets = lr[prev][np.isfinite(lr[prev])]; rv = float(np.std(rets, ddof=1) * np.sqrt(252)) if len(rets) == 20 else np.nan
        v = vix.get(d, np.nan); sh = min(v / 100, 1.15 * rv) / np.sqrt(252) if np.isfinite(v) and np.isfinite(rv) else np.nan
        k9 = np.searchsorted(v9d, d) - 1; v9 = v9v[k9] if k9 >= 0 else np.nan
        trs = tr[max(0, j - 14):j]; atr = float(np.mean(trs)) if len(trs) == 14 and np.isfinite(trs).all() else np.nan
        low_g = bool(np.isfinite(gn) and np.isfinite(medg) and gn <= medg); gam_ok = np.isfinite(gn) and np.isfinite(medg)
        lm = np.full(390, np.nan); lm[1:] = np.log(C[1:] / C[:-1]); lm[0] = np.log(C[0] / a[0, 0]) if np.isfinite(a[0, 0]) else np.nan
        tp = (a[1] + a[2] + a[3]) / 3; cv = np.nancumsum(np.nan_to_num(tp * a[4])); cvol = np.nancumsum(np.nan_to_num(a[4]))
        wd = pd.Timestamp(d).weekday(); yd = D[j - 1] if j > 0 else None
        if not day["half"] and np.isfinite(pc) and np.isfinite(sh) and gam_ok:
            for tf in (30, 60):
                for T in range(600 if tf == 30 else 630, 931, tf):
                    ie = T - 571; i0 = T - tf - 570; c = C[ie]
                    if not np.isfinite(c): continue
                    m = c / pc - 1; f = 0.5 + 0.5 * (T - 570) / 390; kk = 0.75 * np.sqrt(f) * sh
                    ctx = "UP" if m >= kk else "DOWN" if m <= -kk else "SIDE"; dd = 1.0 if m >= 0 else -1.0
                    bo = a[0, i0]; bh = np.nanmax(a[1, i0:ie + 1]); bl = np.nanmin(a[2, i0:ie + 1]); bv = np.nansum(a[4, i0:ie + 1])
                    DH = np.nanmax(a[1, :ie + 1]); DL = np.nanmin(a[2, :ie + 1]); x = np.full(NF, np.nan)
                    x[0] = (c / bo - 1) / sh * dd
                    x[1] = (DH - DL) / atr if np.isfinite(atr) else np.nan
                    if T >= 630:
                        ibh, ibl = np.nanmax(a[1, :60]), np.nanmin(a[2, :60]); x[2] = (ibh - ibl) / atr if np.isfinite(atr) else np.nan
                        if T >= 660: c11 = C[89]; x[3] = (1.0 if c11 > ibh else -1.0 if c11 < ibl else 0.0) * dd
                    ib = (c - bl) / max(bh - bl, 0.01); x[4] = ib if dd > 0 else 1 - ib
                    idy = (c - DL) / max(DH - DL, 0.01); x[5] = idy if dd > 0 else 1 - idy
                    vw = cv[ie] / cvol[ie] if cvol[ie] > 0 else np.nan; x[6] = (c - vw) / c / sh * dd
                    x[7] = (a[0, 0] / pc - 1) / sh * dd; x[8] = ew[j] * dd
                    x[9] = bv / med(H[("bv", tf, T)]) if med(H[("bv", tf, T)]) > 0 else np.nan
                    x[10] = cvol[ie] / med(H[("cv", T)]) if med(H[("cv", T)]) > 0 else np.nan
                    seg = lm[i0:ie + 1]
                    if np.isfinite(seg).any():
                        kx = int(np.nanargmax(np.abs(seg))); mm = med(H[("am", i0 + kx)])
                        x[11] = seg[kx] / mm * dd if mm > 0 else np.nan
                    pts = C[list(range(ie, max(-1, ie - 61), -5))[::-1]]; pts = pts[np.isfinite(pts)]   # closes every 5 minutes back to t-60
                    if len(pts) >= 4:
                        r5 = np.diff(np.log(pts)); rp, rn = np.sum(r5[r5 > 0] ** 2), np.sum(r5[r5 < 0] ** 2)
                        x[12] = (rp - rn) / (rp + rn) * dd if rp + rn > 0 else np.nan
                    x[13] = v9 / v if np.isfinite(v9) and v > 0 else np.nan; x[14] = v
                    x[15] = float(wd == 0); x[16] = float(kend[j] <= 2 or kst[j] <= 2); x[17] = float(4 <= kend[j] <= 8)
                    x[18] = T - 570; x[19] = prev_ac
                    if yd is not None and not yd["half"]:
                        yc, yo = yd["a"][3, ie], yd["a"][0, i0]; x[20] = (yc / yo - 1) / sh * dd if np.isfinite(yc) and np.isfinite(yo) else np.nan
                    n22, pb = flow_feats(FL, "SPY", d, T); n23, _ = flow_feats(FL, "QQQ", d, T)
                    x[21] = n22 * dd; x[22] = n23 * dd; x[23] = pb
                    rv60 = np.nansum(lm[max(0, ie - 59):ie + 1] ** 2); mr = med(H[("rv", T)]); x[24] = rv60 / mr if mr > 0 else np.nan
                    R = R1.close_at(a, min(T + tf, 955)) - c
                    rows.append(dict(tf=tf, T=T, date=d, y=d[:4], ctx=ctx, gam="LOW" if low_g else "HIGH", R=R, **{FN[i]: x[i] for i in range(NF)}))
        # histories (after today's rows are made)
        for tf in (30, 60):
            for T in range(600 if tf == 30 else 630, 931, tf):
                ie, i0 = T - 571, T - tf - 570
                if np.isfinite(C[ie]): H[("bv", tf, T)].append(np.nansum(a[4, i0:ie + 1]))
        for T in range(600, 931, 30):
            ie = T - 571
            if np.isfinite(C[ie]): H[("cv", T)].append(cvol[ie]); H[("rv", T)].append(np.nansum(lm[max(0, ie - 59):ie + 1] ** 2))
        for i in range(390):
            if np.isfinite(lm[i]): H[("am", i)].append(abs(lm[i]))
        c5 = C[4::5]; c5 = c5[np.isfinite(c5)]; r5 = np.diff(np.log(c5)) if len(c5) > 3 else np.array([])
        prev_ac = float(np.corrcoef(r5[:-1], r5[1:])[0, 1]) if len(r5) > 3 and np.std(r5[:-1]) > 0 and np.std(r5[1:]) > 0 else np.nan
        if np.isfinite(gn): gn_hist.append(gn)
    return pd.DataFrame(rows)


def yof(ctx, R):
    Y = np.where(ctx == "DOWN", (R < 0), (R > 0)).astype(float); Y[~np.isfinite(R)] = np.nan; return Y


def screen(Y, masks, yrs, trn):
    out = {}
    for f, (top, bot) in masks.items():
        t, b = top & trn, bot & trn
        if t.sum() < 100 or b.sum() < 100: continue
        g = np.nanmean(Y[t]) - np.nanmean(Y[b])
        if not np.isfinite(g) or abs(g) < 0.03: continue
        ok = True
        for y in TRAIN:
            ty, by = t & (yrs == y), b & (yrs == y)
            if ty.sum() < 20 or by.sum() < 20: ok = False; break
            gy = np.nanmean(Y[ty]) - np.nanmean(Y[by])
            if not (np.isfinite(gy) and np.sign(gy) == np.sign(g)): ok = False; break
        if ok: out[f] = float(g)
    return out


def lcb(on_df):
    g = on_df.groupby("date").Y.agg(["sum", "size"]); p = g["sum"].sum() / g["size"].sum(); Dn = len(g)
    se = np.sqrt(Dn / (Dn - 1) * ((g["sum"] - p * g["size"]) ** 2).sum()) / g["size"].sum() if Dn > 1 else np.nan
    return float(p - 1.96 * se)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    X = build(); HO.refuse(X.date.str.replace("-", "").astype(np.int64).to_numpy(), "fs1 rows")
    rng = np.random.default_rng(1209); out = dict(rows=int(len(X)), cells={})
    # shuffle maps: per tf, per year, permute whole days; R taken slot for slot
    perm_R = {}
    for tf in (30, 60):
        Z = X[X.tf == tf]; piv = Z.pivot_table(index="date", columns="T", values="R", aggfunc="first")
        days = piv.index.to_numpy(); yrs_d = np.array([d[:4] for d in days]); Rm = piv.to_numpy(); col = {T: i for i, T in enumerate(piv.columns)}
        di = {d: i for i, d in enumerate(days)}; rix = np.array([di[d] for d in Z.date]); cix = np.array([col[T] for T in Z["T"]])
        sh = np.empty((NSH, len(Z)))
        for s in range(NSH):
            p = np.arange(len(days))
            for y in np.unique(yrs_d):
                ii = np.where(yrs_d == y)[0]; p[ii] = rng.permutation(ii)
            sh[s] = Rm[p[rix], cix]
        perm_R[tf] = (Z.index.to_numpy(), sh)
    for tf in (30, 60):
        idx_all, SH = perm_R[tf]; pos = {ix: i for i, ix in enumerate(idx_all)}
        for ctx in ("UP", "DOWN", "SIDE"):
            for gam in ("LOW", "HIGH"):
                C = X[(X.tf == tf) & (X.ctx == ctx) & (X.gam == gam)].copy(); name = f"{tf}m|{ctx}|{gam}"
                yrs = C.y.to_numpy(); trn = np.isin(yrs, TRAIN); jud = np.isin(yrs, JUDGED); ctxa = C.ctx.to_numpy()
                C["Y"] = yof(ctxa, C.R.to_numpy()); Y = C.Y.to_numpy()
                masks = {}
                for f in FN:
                    v = C[f].to_numpy(float); vt = v[trn & np.isfinite(v)]
                    if len(vt) < 200: continue
                    u = np.unique(vt)
                    if len(u) <= 3: top, bot = (v == u.max()), (v == u.min())
                    else: q20, q80 = np.quantile(vt, [0.2, 0.8]); top, bot = (v >= q80), (v <= q20)
                    masks[f] = (top & np.isfinite(v), bot & np.isfinite(v))
                real = screen(Y, masks, yrs, trn)
                sp = np.array([pos[i] for i in C.index]); counts = []
                for s in range(NSH):
                    counts.append(len(screen(yof(ctxa, SH[s][sp]), masks, yrs, trn)))
                counts = np.array(counts); p95 = float(np.percentile(counts, 95))
                cell = dict(rows=int(len(C)), train_rows=int(trn.sum()), judged_rows=int(jud.sum()), base_train=round(float(np.nanmean(Y[trn])), 4),
                            base_judged=round(float(np.nanmean(Y[jud])), 4), passing={f: round(g * 100, 2) for f, g in sorted(real.items(), key=lambda kv: -abs(kv[1]))},
                            n_pass=len(real), shuffle_median=float(np.median(counts)), shuffle_p95=p95, REAL=bool(len(real) > p95 and len(real) >= 2))
                if cell["REAL"]:
                    sc = np.zeros(len(C))
                    for f, g in real.items():
                        top, bot = masks[f]; sc += np.sign(g) * top.astype(float) - np.sign(g) * bot.astype(float)
                    thr = float(np.percentile(sc[trn], 80)); ON = (sc >= thr) & (sc > 0); C["ON"] = ON
                    def rd(mk):
                        a_, b_ = C[mk & ON], C[mk & ~ON]
                        return dict(on_n=int(len(a_)), on=round(float(a_.Y.mean()), 4) if len(a_) else None, off_n=int(len(b_)), off=round(float(b_.Y.mean()), 4) if len(b_) else None)
                    J = rd(jud); Tn = rd(trn); yrsr = {y: rd(yrs == y) for y in JUDGED}
                    is22 = yrs == "2022"; pre = is22 & (C.date.to_numpy() < "2022-05-01")
                    gap = (J["on"] - J["off"]) if J["on"] is not None and J["off"] is not None else -1
                    ahead = [((v["on"] or 0) > (v["off"] or 0)) and v["on_n"] >= 20 for v in yrsr.values()]
                    lb = lcb(C[jud & ON]) if J["on_n"] > 1 else np.nan
                    word = ("PASS" if J["on"] is not None and J["on"] >= 0.55 and gap >= 0.05 and all(ahead) and J["on_n"] >= 100 and lb > cell["base_judged"]
                            else "LEAN" if gap >= 0.03 and sum(ahead) >= 2 else "FAIL")
                    cell.update(threshold=thr, train=Tn, judged=J, judged_years=yrsr, lcb95_on=round(lb, 4), WORD=word,
                                y2022_before_may=rd(pre), y2022_from_may=rd(is22 & ~pre))
                else:
                    cell["WORD"] = "NOT REAL"
                out["cells"][name] = cell; print(name, cell["n_pass"], cell["shuffle_median"], p95, cell["WORD"], flush=True)
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(out, indent=1, default=float))
