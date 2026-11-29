"""Multi-year strike-level GEX test, PREREG_2026-11-26_gex-multiyear_v1.md (+ addendum E1 / E2, filed 27 Nov before any result).
Method = spy_gex_intraday_v1.py (imported, unchanged): BS implied vol from the price, calls + / puts -, GEX = sum gamma x OI x 100 x S^2 x 1%,
decisions every 5 min 10:00-15:00 ET, open interest published before 09:30 only.
  SPY  2022-09 .. 2025-10: friend OI (~/mm/gex/friend_oi) + owner's 1-minute TRADE bars (close known at the bar's end, carried <= 15 min),
       SPY price from the lockbox minute bars (price at T = close of the bar ending at T);
  SPY  2025-11 .. 2026-10: the one-year quote-mid rows already built (~/mm/gex/out/gex_rows.parquet), unchanged;
  SPX  2023-04 .. 2026-10: friend quotes + OI (~/mm/gex/friend_spx); SPX level from put-call parity (nearest SPXW expiry, median of the
       3 strikes with the smallest |C - P|); moves and the 30-min move sign (SxM) on SPY.
train2: cd ~/mm/gex && nice -n 10 ~/mm/venv/bin/python -I -W ignore gex_multiyear_v1.py rows spy|rows spx|analyze"""
import glob
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

H = os.path.expanduser("~/mm/gex")
MODE = sys.argv[1:3]
sys.argv = [sys.argv[0], os.path.join(H, "oi"), "unused", os.path.join(H, "out")]
sys.path.insert(0, H)
import spy_gex_intraday_v1 as G  # noqa: E402

OUT = os.path.join(H, "multiyear"); os.makedirs(OUT, exist_ok=True)
FOI, FSPX, HF, BASE = os.path.join(H, "friend_oi"), os.path.join(H, "friend_spx"), os.path.expanduser("~/mm/in/hf_spy_options"), os.path.expanduser("~/mm/in/lockbox_build/base")
VXF = os.path.expanduser("~/mm/oos/VIX_History_ext.csv"); CAL = os.path.join(H, "cal", "macro_2021_2026.json")
GRID = np.arange(G.M0, G.M1 + 1)
_LB = {}


def spy_px(day):
    """SPY price known at each minute of GRID (NaN if none): lockbox to 2025-10-31, then the owner's 1-second quotes."""
    if day >= "2025-11-01":
        return G.spy_minutes(day)
    y = int(day[:4])
    if y not in _LB:
        b = pd.read_parquet(os.path.join(BASE, f"{y}.parquet"), columns=["date", "minute", "B_close"])
        b["date"] = b.date.astype(str).str[:10]; _LB[y] = {d: g.set_index("minute").B_close for d, g in b.groupby("date")}
    s = _LB[y].get(day)
    if s is None:
        return None
    return s.reindex(GRID - 1).values.astype(float)                    # the bar starting at T-1 ends at T


def oi_before_open(st, day):
    st = st[st.stat_type == 9].copy(); t = pd.to_datetime(st.ts_recv, utc=True)
    mn, _, _ = G.nymin(t); dloc = t.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d").values
    pre = st[(dloc < day) | ((dloc == day) & (mn < 570))].sort_values("ts_recv").groupby("symbol").quantity.last()
    # data note (prereg, 27 Nov): before Apr 2023 OPRA OI is one record a day stamped 09:31 ET; a contract with nothing before 09:30
    # takes its first record before the first decision (10:00)
    late = st[(dloc == day) & (mn >= 570) & (mn < 600)].sort_values("ts_recv").groupby("symbol").quantity.first()
    oi = pd.concat([pre, late[~late.index.isin(pre.index)]]); return oi[oi > 0]


def decisions(day, W, oi, spy, spot_fn, am_mask, extra=None):
    """W: minute x symbol option price table on GRID; spot_fn(T) -> underlying level at T; am_mask: symbols that settle at the open."""
    sy = W.columns.values; cp = np.array([s[12] == "C" for s in sy]); K = np.array([int(s[13:21]) / 1000 for s in sy])
    ex = pd.to_datetime(["20" + s[6:12] for s in sy], format="%Y%m%d"); dd = (ex - pd.Timestamp(day)).days.values
    OI = oi.reindex(sy).values.astype(float); sgn = np.where(cp, 1.0, -1.0); rows = []
    if not np.isfinite(spy[955 - G.M0]):
        return rows                                                       # full days only
    for T in G.DEC:
        S = spot_fn(T); px = W.loc[T].values
        if not np.isfinite(S):
            continue
        tau = (dd * 1440 + (np.where(am_mask, 570, 960) - T)) / (365 * 1440.0); ok = np.isfinite(px) & (tau > 0) & np.isfinite(OI)
        if ok.sum() < 20:
            continue
        iv = G.implied_vol(S, K[ok], tau[ok], px[ok], cp[ok]); g = np.isfinite(iv)
        if g.sum() < 20:
            continue
        Kg, tg, ivg, OIg, sg = K[ok][g], tau[ok][g], iv[g], OI[ok][g], sgn[ok][g]
        gx = lambda Sx: float(np.sum(sg * G.gamma(Sx, Kg, tg, ivg) * OIg * 100 * Sx * Sx * 0.01))  # noqa: E731
        G0 = gx(S); curve = np.array([gx(S * (1 + k)) for k in G.KGRID]); ch = np.where(np.sign(curve) != np.sign(G0))[0]
        flip = (G.KGRID[ch[np.argmin(np.abs(G.KGRID[ch]))]] * 1e4) if len(ch) else (-400.0 if G0 > 0 else 400.0)
        gk = pd.Series(np.abs(G.gamma(S, Kg, tg, ivg) * OIg)).groupby(Kg).sum(); pin = (gk.idxmax() / S - 1) * 1e4
        sp = spy[T - G.M0]; s30 = spy[T - 30 - G.M0]; mv = np.sign(sp / s30 - 1) if np.isfinite(s30) and np.isfinite(sp) else 0.0
        r = dict(date=day, minute=T, S=S, GEX=G0, FLIP=flip, PIN=pin, PINK=float(gk.idxmax()), SxM=mv * (1.0 if G0 < 0 else -1.0), n=int(g.sum()))
        s1 = spy[T + 1 - G.M0]
        for k, h in (("15m", 15), ("60m", 60), ("close", None)):
            e = 955 if h is None else T + 1 + h
            r["y_" + k] = (spy[e - G.M0] / s1 - 1) * 1e4 if (e <= 955 and np.isfinite(s1)) else np.nan
        if extra is not None:
            r.update(extra(T))
        rows.append(r)
    return rows


def spy_trade_day(day):
    try:
        oi = oi_before_open(pd.read_parquet(os.path.join(FOI, f"{day}.parquet")), day)
        spy = spy_px(day)
        if spy is None or not len(oi):
            return None
        hf = ds.dataset(os.path.join(HF, f"hf_spy_options_{day[:4]}.parquet"), format="parquet")
        d0 = pd.Timestamp(day, tz="America/New_York")
        t = hf.to_table(columns=["ts", "expiry", "right", "strike", "close", "volume"],
                        filter=(ds.field("expiry") >= d0.date()) & (ds.field("expiry") <= (d0 + pd.Timedelta(days=7)).date())
                        & (ds.field("ts") >= d0.tz_convert("UTC")) & (ds.field("ts") < (d0 + pd.Timedelta(days=1)).tz_convert("UTC"))).to_pandas()
        m, _, _ = G.nymin(t.ts); t["m"] = m + 1                            # a bar's close is known at its end
        z = t[(pd.to_datetime(t.expiry) == pd.Timestamp(day)) & (m >= 570)]
        v0 = z.groupby("m").volume.sum().reindex(GRID, fill_value=0.0).cumsum()   # 0DTE contracts traded 09:30 .. T
        t["symbol"] = [f"SPY   {pd.Timestamp(e):%y%m%d}{r}{int(round(k * 1000)):08d}" for e, r, k in zip(t.expiry, t.right, t.strike)]
        t = t[t.symbol.isin(oi.index)]
        W = t.pivot_table(index="m", columns="symbol", values="close", aggfunc="last").reindex(GRID).ffill(limit=15)
        return decisions(day, W, oi, spy, lambda T: spy[T - G.M0], np.zeros(W.shape[1], bool), lambda T: dict(VOL0raw=float(v0.loc[T])))
    except Exception as e:  # noqa: BLE001
        return [dict(date=day, err=repr(e)[:200])]


def spx_day(day):
    try:
        fs, fq = os.path.join(FSPX, f"{day}.stats.parquet"), os.path.join(FSPX, f"{day}.cbbo.parquet")
        if not (os.path.exists(fs) and os.path.exists(fq)):
            return None
        oi = oi_before_open(pd.read_parquet(fs), day); spy = spy_px(day)
        if spy is None or not len(oi):
            return None
        q = pd.read_parquet(fq, columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]); q["symbol"] = q.symbol.astype(str)
        q = q[q.symbol.isin(oi.index) & (q.bid_px_00 >= 0) & (q.ask_px_00 > 0) & (q.ask_px_00 >= q.bid_px_00)]
        m, _, _ = G.nymin(pd.to_datetime(q.ts_recv, utc=True)); q = q.assign(m=m, mid=(q.bid_px_00 + q.ask_px_00) / 2)
        q = q[(q.m >= G.M0) & (q.m <= G.M1)]
        W = q.pivot_table(index="m", columns="symbol", values="mid", aggfunc="last").reindex(GRID).ffill(limit=5)
        sy = W.columns.values; am = np.array([s[:4] == "SPX " for s in sy])
        ex = pd.to_datetime(["20" + s[6:12] for s in sy], format="%Y%m%d"); dd = (ex - pd.Timestamp(day)).days.values
        K = np.array([int(s[13:21]) / 1000 for s in sy]); cp = np.array([s[12] == "C" for s in sy])

        def spot(T):                                                      # put-call parity, nearest SPXW expiry still open
            px = W.loc[T].values; tau = (dd * 1440 + (960 - T)) / (365 * 1440.0)
            for e in np.unique(dd[~am & (tau > 0)]):
                sel = (~am) & (dd == e) & np.isfinite(px)
                c = pd.Series(px[sel & cp], K[sel & cp]); p = pd.Series(px[sel & ~cp], K[sel & ~cp]); both = c.index.intersection(p.index)
                if len(both) >= 3:
                    diff = (c[both] - p[both]); k3 = diff.abs().nsmallest(3).index; ta = (e * 1440 + (960 - T)) / (365 * 1440.0)
                    return float(np.median(diff[k3].values + k3.values * np.exp(-G.R_ * ta)))
            return np.nan
        return decisions(day, W, oi, spy, spot, am)
    except Exception as e:  # noqa: BLE001
        return [dict(date=day, err=repr(e)[:200])]


def build(kind):
    if kind == "spy":
        days = sorted(os.path.basename(f)[:10] for f in glob.glob(os.path.join(FOI, "*.parquet")))
        fn = spy_trade_day
    else:
        days = sorted(os.path.basename(f)[:10] for f in glob.glob(os.path.join(FSPX, "*.cbbo.parquet")) if "partial" not in f)
        fn = spx_day
    with ProcessPoolExecutor(4) as ex_:
        res = list(ex_.map(fn, days, chunksize=4))
    allr = [r for rs in res if rs for r in rs]; errs = [r for r in allr if "err" in r]
    D = pd.DataFrame([r for r in allr if "err" not in r])
    if kind == "spy":
        Q = pd.read_parquet(os.path.join(H, "out", "gex_rows.parquet")); Q = Q[Q.date >= "2025-11-01"].assign(VOL0raw=np.nan)
        D = pd.concat([D, Q[[c for c in D.columns if c in Q.columns]]], ignore_index=True)
    D = D.sort_values(["date", "minute"]).reset_index(drop=True); D.to_parquet(os.path.join(OUT, f"rows_{kind}.parquet"))
    print(kind, "days asked", len(days), "days with rows", D.date.nunique(), "rows", len(D), "errors", len(errs), errs[:3],
          "contracts per decision (median)", int(D.n.median()), flush=True)


# ---------------------------------------------------------------- analysis
def auc(y, s):
    return G.auc(y.astype(float), s.astype(float))


def boot_ci(y, s, dates, n=4000, seed=11):
    rng = np.random.default_rng(seed); u, inv = np.unique(dates, return_inverse=True); pos = [np.where(inv == i)[0] for i in range(len(u))]; b = []
    for _ in range(n):
        pk = np.concatenate([pos[i] for i in rng.integers(0, len(u), len(u))]); b.append(auc(y[pk], s[pk]))
    return [round(float(np.nanpercentile(b, 2.5)), 4), round(float(np.nanpercentile(b, 97.5)), 4)]


def periods(kind, d):
    if kind == "spy":
        return np.select([d < "2022-09-01", d <= "2023-08-31", d <= "2024-08-31", d <= "2025-10-31"], ["pre", "fit", "R1", "R2"], "R3")
    return np.select([d < "2023-04-01", d <= "2024-03-31", d <= "2025-10-31"], ["pre", "fit", "A"], "B")


def analyze():
    from sklearn.linear_model import LogisticRegression
    V = pd.read_csv(VXF); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); vx = V.set_index("date").CLOSE.sort_index()
    cal = {e["date"] for e in json.load(open(CAL))}
    RES = {}; FE = ["GEXN", "FLIP", "PIN", "SxM"]; ROWS = {}
    for kind, clean in (("spy", ["R1", "R2"]), ("spx", ["A", "B"])):
        f = os.path.join(OUT, f"rows_{kind}.parquet")
        if not os.path.exists(f):
            continue
        D = pd.read_parquet(f)
        dm = D.groupby("date").GEX.apply(lambda x: np.median(np.abs(x))); scale = dm.rolling(20, min_periods=10).median().shift(1)
        D["GEXN"] = D.GEX / D.date.map(scale)
        vi = vx.index.values; D["VIXP"] = D.date.map({d: float(vx.iloc[np.searchsorted(vi, d) - 1]) for d in D.date.unique()})
        D["per"] = periods(kind, D.date.values); D["macro"] = D.date.isin(cal)
        if kind == "spy":
            piv = D.pivot_table(index="date", columns="minute", values="VOL0raw"); base = piv.rolling(20, min_periods=10).median().shift(1)
            r = (piv / base).stack().rename("VOL0").reset_index(); D = D.merge(r, on=["date", "minute"], how="left")
        ROWS[kind] = D; fit = (D.per == "fit").values
        out = dict(days={p: int(D[D.per == p].date.nunique()) for p in sorted(D.per.unique())}, share_negative_gex={p: round(float((D[D.per == p].GEX < 0).mean()), 3) for p in sorted(D.per.unique())},
                   contracts_median=int(D.n.median()), direction={}, movement={}, extras={})
        X = D[FE].values.astype(float); okx = np.isfinite(X).all(1); mu, sd = X[fit & okx].mean(0), X[fit & okx].std(0); Z = np.nan_to_num((X - mu) / sd)
        rd = D.per.isin(clean).values; pas_any = False; score60 = None
        for k in ("15m", "60m", "close"):
            y = D["y_" + k].values; v = np.isfinite(y) & (y != 0); yy = (y > 0).astype(int)
            mdl = LogisticRegression(C=0.1).fit(Z[fit & v & okx], yy[fit & v & okx]); sc = mdl.decision_function(Z)
            if k == "60m":
                score60 = sc
            res_k = {}
            for nm, s in (("model (4 inputs)", sc), ("GEXN alone (low = up?)", -D.GEXN.values.astype(float)), ("SxM (hedging rule)", D.SxM.values.astype(float))):
                R = rd & v & okx; a = auc(yy[R], s[R]); per = {p: round(float(auc(yy[(D.per == p).values & v & okx], s[(D.per == p).values & v & okx])), 4) for p in sorted(set(D.per)) if p != "pre"}
                ci = boot_ci(yy[R], s[R], D.date.values[R])
                passed = bool(a >= 0.60 and ci[0] > 0.5 and all(per[p] > 0.5 for p in clean))
                res_k[nm] = dict(read_pooled=round(float(a), 4), ci95=ci, by_period=per, PASS=passed)
                if nm == "model (4 inputs)":
                    pas_any |= passed
                print(f"{kind} direction {k:5s} {nm:24s} pooled {a:.4f} {ci} {per} PASS={passed}", flush=True)
            out["direction"][k] = res_k
        out["direction_verdict"] = "PASS" if pas_any else "FAIL"
        a60 = np.abs(D.y_60m.values); neg = D.GEX.values < 0; holds = True
        for p in sorted(set(D.per) - {"pre"}):
            msk = (D.per == p).values; terc = pd.qcut(D.VIXP[msk], 3, labels=False, duplicates="drop").values; tr = {}
            for tq in range(3):
                mm = np.zeros(len(D), bool); mm[np.where(msk)[0][terc == tq]] = True; nn = int((mm & neg).sum())
                if nn >= 200 and (mm & ~neg).sum() >= 200:
                    ratio = float(np.nanmean(a60[mm & neg]) / np.nanmean(a60[mm & ~neg])); tr[f"VIX tercile {tq + 1}"] = dict(ratio=round(ratio, 3), n_neg=nn)
                    if p in clean and ratio < 1.10:
                        holds = False
                else:
                    tr[f"VIX tercile {tq + 1}"] = dict(ratio="n/a", n_neg=nn)
            out["movement"][p] = dict(neg_share=round(float(neg[msk].mean()), 3), ratio_all=round(float(np.nanmean(a60[msk & neg]) / np.nanmean(a60[msk & ~neg])), 3), by_vix_tercile=tr)
            print(kind, "movement", p, out["movement"][p], flush=True)
        out["movement_verdict"] = "HOLDS" if holds else "DOES NOT HOLD"
        # E1 macro days (reported only)
        y60 = D.y_60m.values; v60 = np.isfinite(y60) & (y60 != 0) & okx
        for nm, mk in (("macro days", D.macro.values), ("other days", ~D.macro.values)):
            msk = rd & mk
            out["extras"][f"E1 {nm}"] = dict(decisions=int(msk.sum()), days=int(D[msk].date.nunique()),
                                             movement_ratio=round(float(np.nanmean(a60[msk & neg]) / np.nanmean(a60[msk & ~neg])), 3),
                                             auc60_model=round(float(auc((y60[msk & v60] > 0).astype(int), score60[msk & v60])), 4))
        # E2 SPY 0DTE volume so far (reported only)
        if kind == "spy":
            lv = np.log(D.VOL0.values.astype(float)); X5 = np.column_stack([X, lv]); ok5 = np.isfinite(X5).all(1)
            mu5, sd5 = X5[fit & ok5].mean(0), X5[fit & ok5].std(0); Z5 = np.nan_to_num((X5 - mu5) / sd5); e2 = {}
            for k in ("15m", "60m", "close"):
                y = D["y_" + k].values; v = np.isfinite(y) & (y != 0) & ok5; yy = (y > 0).astype(int)
                s5 = LogisticRegression(C=0.1).fit(Z5[fit & v], yy[fit & v]).decision_function(Z5)
                R = rd & v; e2[f"auc_{k}_5inputs"] = round(float(auc(yy[R], s5[R])), 4)
            cuts = np.nanpercentile(lv[fit & ok5], [100 / 3, 200 / 3])
            for nm, sg in (("GEX<0", neg), ("GEX>0", ~neg)):
                lo = rd & sg & ok5 & (lv <= cuts[0]); hi = rd & sg & ok5 & (lv > cuts[1])
                e2[f"{nm} |60m| top third / bottom third VOL0"] = round(float(np.nanmean(a60[hi]) / np.nanmean(a60[lo])), 3)
            out["extras"]["E2 0DTE volume"] = e2
        print(kind, "extras", out["extras"], flush=True)
        RES[kind] = out
    if "spy" in ROWS and "spx" in ROWS:
        M = ROWS["spy"].merge(ROWS["spx"], on=["date", "minute"], suffixes=("_spy", "_spx"))
        ok = np.isfinite(M.GEXN_spy) & np.isfinite(M.GEXN_spx)
        RES["spy_vs_spx"] = dict(decisions=int(len(M)), days=int(M.date.nunique()), corr_gexn=round(float(np.corrcoef(M.GEXN_spy[ok], M.GEXN_spx[ok])[0, 1]), 3),
                                 sign_agree=round(float((np.sign(M.GEX_spy) == np.sign(M.GEX_spx)).mean()), 3))
        print("spy vs spx", RES["spy_vs_spx"], flush=True)
    json.dump(RES, open(os.path.join(OUT, "gex_multiyear_v1.json"), "w"), indent=1); print("done", flush=True)


if __name__ == "__main__":
    if MODE[0] == "rows":
        build(MODE[1])
    else:
        analyze()
