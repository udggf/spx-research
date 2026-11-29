"""SPY dealer gamma (GEX) test, PREREG_2026-11-26_spy-gex-intraday_v1.md.
train2: nice -n 10 ~/mm/venv/bin/python -I -W ignore spy_gex_intraday_v1.py <oi dir> <VIX_History.csv> <out dir>"""
import glob, json, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd, pyarrow.parquet as pq, pyarrow.compute as pc
from scipy.stats import norm

OI_DIR, VXF, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
CH = os.path.expanduser("~/mm/in/owner_spy_chain_20251103_20261030")
M0, M1 = 560, 960; DEC = list(range(600, 901, 5)); R_ = 0.04; KGRID = np.round(np.arange(-0.03, 0.03001, 0.001), 4)


def nymin(ts):
    t = pd.DatetimeIndex(ts).tz_convert("America/New_York"); return (t.hour * 60 + t.minute).values, t.second.values, t


def spy_minutes(day):
    s = day.replace("-", "")
    for p in ("raw/spy", "raw/20251101/spy"):
        f = os.path.join(CH, p, f"equs-mini-{s}.bbo-1s.csv.zst")
        if os.path.exists(f):
            q = pd.read_csv(f, compression="zstd", usecols=["ts_recv", "bid_px_00", "ask_px_00"])
            q = q[(q.bid_px_00 > 0) & (q.ask_px_00 >= q.bid_px_00)]
            mn, sec, _ = nymin(pd.to_datetime(q.ts_recv, utc=True)); tm = mn + sec / 60.0; mid = ((q.bid_px_00 + q.ask_px_00) / 2).values
            keep = (tm >= M0) & (tm <= M1); tm, mid = tm[keep], mid[keep]
            grid = np.arange(M0, M1 + 1, dtype=float); ix = np.searchsorted(tm, grid, side="right") - 1
            out = np.where(ix >= 0, mid[np.clip(ix, 0, None)], np.nan); st = np.where(ix >= 0, grid - tm[np.clip(ix, 0, None)], np.inf); out[st > 1.0] = np.nan
            return out
    return None


def bs(S, K, tau, sig, cp):
    sq = sig * np.sqrt(tau); d1 = (np.log(S / K) + (R_ + 0.5 * sig ** 2) * tau) / sq; d2 = d1 - sq
    c = S * norm.cdf(d1) - K * np.exp(-R_ * tau) * norm.cdf(d2); p = c - S + K * np.exp(-R_ * tau)
    return np.where(cp, c, p), d1


def implied_vol(S, K, tau, price, cp):
    lo, hi = np.full(len(K), 0.01), np.full(len(K), 4.0)
    for _ in range(45):
        mid = 0.5 * (lo + hi); v, _ = bs(S, K, tau, mid, cp); up = v > price; hi = np.where(up, mid, hi); lo = np.where(up, lo, mid)
    iv = 0.5 * (lo + hi); intr = np.where(cp, np.maximum(S - K * np.exp(-R_ * tau), 0), np.maximum(K * np.exp(-R_ * tau) - S, 0))
    return np.where((price > intr + 0.005) & (iv > 0.011) & (iv < 3.9), iv, np.nan)


def gamma(S, K, tau, sig):
    sq = sig * np.sqrt(tau); d1 = (np.log(S / K) + (R_ + 0.5 * sig ** 2) * tau) / sq; return norm.pdf(d1) / (S * sq)


def one_day(day):
    try:
        f = os.path.join(OI_DIR, f"{day}.parquet")
        if not os.path.exists(f):
            return None
        st = pd.read_parquet(f); st = st[st.stat_type == 9].copy()
        mn, _, _ = nymin(pd.to_datetime(st.ts_recv, utc=True)); dloc = pd.to_datetime(st.ts_recv, utc=True).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d").values
        st = st[(dloc < day) | ((dloc == day) & (mn < 570))]                              # published before the open only
        if len(st) == 0:
            return None
        oi = st.sort_values("ts_recv").groupby("symbol").quantity.last(); oi = oi[oi > 0]
        spy = spy_minutes(day)
        if spy is None:
            return None
        t = pq.read_table(os.path.join(CH, "options", f"{day}.parquet"), columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"])
        t = t.filter(pc.is_in(t["symbol"], value_set=__import__("pyarrow").array(list(oi.index))))
        o = t.to_pandas(); o = o[(o.bid_px_00 >= 0) & (o.ask_px_00 > 0) & (o.ask_px_00 >= o.bid_px_00)]
        om, _, _ = nymin(o.ts_recv); o = o.assign(m=om); o = o[(o.m >= M0) & (o.m <= M1)]; o["mid"] = (o.bid_px_00 + o.ask_px_00) / 2
        W = o.pivot_table(index="m", columns="symbol", values="mid", aggfunc="last").reindex(range(M0, M1 + 1)).ffill(limit=5)
        sy = W.columns.values; cp = np.array([s_[12] == "C" for s_ in sy]); K = np.array([int(s_[13:21]) / 1000 for s_ in sy])
        ex = pd.to_datetime(["20" + s_[6:12] for s_ in sy], format="%Y%m%d"); ddays = (ex - pd.Timestamp(day)).days.values
        OI = oi.reindex(sy).values.astype(float); sgn = np.where(cp, 1.0, -1.0)
        rows = []
        for T in DEC:
            S = spy[T - M0]; px = W.loc[T].values
            if not np.isfinite(S):
                continue
            tau = (ddays * 1440 + (960 - T)) / (365 * 1440.0); ok = np.isfinite(px) & (tau > 0) & np.isfinite(OI)
            if ok.sum() < 20:
                continue
            iv = implied_vol(S, K[ok], tau[ok], px[ok], cp[ok]); g = np.isfinite(iv)
            Kg, tg, ivg, OIg, sg = K[ok][g], tau[ok][g], iv[g], OI[ok][g], sgn[ok][g]
            def gex_at(Sx):
                return float(np.sum(sg * gamma(Sx, Kg, tg, ivg) * OIg * 100 * Sx * Sx * 0.01))
            G0 = gex_at(S); curve = np.array([gex_at(S * (1 + k)) for k in KGRID])
            ch = np.where(np.sign(curve) != np.sign(G0))[0]
            flip = (KGRID[ch[np.argmin(np.abs(KGRID[ch]))]] * 1e4) if len(ch) else (-400.0 if G0 > 0 else 400.0)   # no flip within 3%: "far" (below when GEX > 0)
            gk = pd.Series(np.abs(gamma(S, Kg, tg, ivg) * OIg)).groupby(Kg).sum(); pin = (gk.idxmax() / S - 1) * 1e4
            s30 = spy[T - 30 - M0]; mv = np.sign(S / s30 - 1) if np.isfinite(s30) else 0.0
            r = dict(date=day, minute=T, S=S, GEX=G0, FLIP=flip, PIN=pin, PINK=float(gk.idxmax()), SxM=mv * (1.0 if G0 < 0 else -1.0), n=int(g.sum()))
            s1 = spy[T + 1 - M0]
            for k, h in (("15m", 15), ("60m", 60), ("close", None)):
                e = 955 if h is None else T + 1 + h
                r["y_" + k] = (spy[e - M0] / s1 - 1) * 1e4 if (e <= 955 and np.isfinite(s1)) else np.nan
            r["S1555"] = spy[955 - M0]
            rows.append(r)
        return rows
    except Exception as e:  # noqa: BLE001
        return [dict(date=day, err=repr(e)[:200])]


def auc(y, s):
    from scipy.stats import rankdata
    f = np.isfinite(s) & np.isfinite(y); y, s = y[f], s[f]; r = rankdata(s); n1 = y.sum(); n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0) if n1 and n0 else np.nan


if __name__ == "__main__":
    days = sorted(os.path.basename(f)[:10] for f in glob.glob(os.path.join(OI_DIR, "*.parquet")))
    cache = os.path.join(OUT, "gex_rows.parquet")
    if os.path.exists(cache):
        D = pd.read_parquet(cache)
    else:
        with ProcessPoolExecutor(4) as ex_:
            res = list(ex_.map(one_day, days))
        allr = [r for rs in res if rs for r in rs]; errs = [r for r in allr if "err" in r]; print("errors", len(errs), errs[:3], flush=True)
        D = pd.DataFrame([r for r in allr if "err" not in r]); D.to_parquet(cache)
    print("rows", len(D), "days", D.date.nunique(), "contracts per decision (median)", int(D.n.median()), flush=True)
    # GEXN: scale by the median |GEX| of the previous 20 days
    dm = D.groupby("date").GEX.apply(lambda x: np.median(np.abs(x))); scale = dm.rolling(20, min_periods=10).median().shift(1)
    D["GEXN"] = D.GEX / D.date.map(scale)
    V = pd.read_csv(VXF); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); vx = V.set_index("date").CLOSE
    ud = sorted(D.date.unique()); allv = sorted(vx.index); prevv = {d: vx[[x for x in allv if x < d][-1]] for d in ud}; D["VIXP"] = D.date.map(prevv)
    fit = (D.date <= "2026-04-30").values; rd = ~fit
    from sklearn.linear_model import LogisticRegression
    RES = dict(days=int(D.date.nunique()), share_negative_gex=round(float((D.GEX < 0).mean()), 3), direction={}, movement={}, pinning={})
    rng = np.random.default_rng(4); FE = ["GEXN", "FLIP", "PIN", "SxM"]
    for k in ("15m", "60m", "close"):
        y = D["y_" + k].values; v = np.isfinite(y) & (y != 0); yy = (y > 0).astype(int)
        X = D[FE].values.astype(float); okx = np.isfinite(X).all(1); mu, sd = X[fit & okx].mean(0), X[fit & okx].std(0); Z = np.nan_to_num((X - mu) / sd)
        m = LogisticRegression(C=0.1).fit(Z[fit & v & okx], yy[fit & v & okx]); sc = m.decision_function(Z)
        out = {}
        for nm, s in (("SxM (hedging rule)", D.SxM.values.astype(float)), ("model (4 inputs)", sc)):
            R = rd & v & okx; a = auc(yy[R], s[R]); dd = D.date.values[R]; u = np.unique(dd); pos = {d: np.where(dd == d)[0] for d in u}; bsz = []
            for _ in range(500):
                pk = np.concatenate([pos[d] for d in rng.choice(u, len(u))]); bsz.append(auc(yy[R][pk], s[R][pk]))
            mon = pd.Series(dd).str[:7].values; bym = {mo: round(float(auc(yy[R][mon == mo], s[R][mon == mo])), 3) for mo in sorted(set(mon))}
            out[nm] = dict(fit=round(float(auc(yy[fit & v & okx], s[fit & v & okx])), 4), read=round(float(a), 4), ci=[round(float(np.nanpercentile(bsz, 2.5)), 4), round(float(np.nanpercentile(bsz, 97.5)), 4)],
                           months_above=int(sum(x > 0.5 for x in bym.values())), by_month=bym,
                           PASS=bool(a >= 0.60 and np.nanpercentile(bsz, 2.5) > 0.5 and sum(x > 0.5 for x in bym.values()) >= 5))
            print(f"direction {k:5s} {nm:20s} fit {out[nm]['fit']} read {out[nm]['read']} {out[nm]['ci']} months>0.5 {out[nm]['months_above']}/6 PASS={out[nm]['PASS']}", flush=True)
        RES["direction"][k] = out
    a60 = np.abs(D.y_60m.values); neg = D.GEX.values < 0
    for nm, msk in (("fit half", fit), ("read half", rd)):
        r_ = dict(neg_mean_abs60=round(float(np.nanmean(a60[msk & neg])), 2), pos_mean_abs60=round(float(np.nanmean(a60[msk & ~neg])), 2), neg_share=round(float(neg[msk].mean()), 3))
        r_["ratio"] = round(r_["neg_mean_abs60"] / r_["pos_mean_abs60"], 3)
        terc = pd.qcut(D.VIXP[msk], 3, labels=False, duplicates="drop").values; tr = {}
        for tq in range(3):
            mm = np.zeros(len(D), bool); mm[np.where(msk)[0][terc == tq]] = True
            if (mm & neg).sum() > 50 and (mm & ~neg).sum() > 50:
                tr[f"VIX tercile {tq + 1}"] = round(float(np.nanmean(a60[mm & neg]) / np.nanmean(a60[mm & ~neg])), 3)
        r_["by_vix_tercile"] = tr; RES["movement"][nm] = r_; print("movement", nm, r_, flush=True)
    P14 = D[D.minute == 840].copy(); P14["closer"] = (P14.S1555 - P14.PINK).abs() < (P14.S - P14.PINK).abs()
    for nm, msk in (("fit half", P14.date <= "2026-04-30"), ("read half", P14.date > "2026-04-30")):
        g = P14[msk]; near = g.PIN.abs() < 15
        RES["pinning"][nm] = dict(near_days=int(near.sum()), near_closer=round(float(g.closer[near].mean()), 3), other_days=int((~near).sum()), other_closer=round(float(g.closer[~near].mean()), 3))
        print("pinning", nm, RES["pinning"][nm], flush=True)
    json.dump(RES, open(os.path.join(OUT, "spy_gex_intraday_v1.json"), "w"), indent=1); print("done")
