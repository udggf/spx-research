"""Route 4 (PREREG_2026-11-26_option-implied-direction_v1.md): do same-day SPY option quotes call SPY's next move?
train2:  nice -n 10 ~/mm/venv/bin/python -I option_implied_direction_v1.py ~/mm/in/owner_spy_chain_20251103_20261030 <out dir>"""
import glob, json, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd, pyarrow.parquet as pq, pyarrow.compute as pc

ROOT, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
M0, M1 = 560, 960                     # minutes after midnight New York kept
DEC = list(range(600, 901, 5))         # decisions 10:00 .. 15:00
HOR = {"5m": 5, "15m": 15, "60m": 60, "close": None}
FEATS = ["FWD", "IVCH", "RR", "RRCH", "MOM"]


def spy_file(day):
    s = day.replace("-", "")
    for p in (os.path.join(ROOT, "raw", "spy"), os.path.join(ROOT, "raw", "20251101", "spy")):
        f = os.path.join(p, f"equs-mini-{s}.bbo-1s.csv.zst")
        if os.path.exists(f):
            return f
    return None


def nymin(ts):
    t = pd.DatetimeIndex(ts).tz_convert("America/New_York")
    return (t.hour * 60 + t.minute).values, t.second.values


def one_day(day):
    try:
        sf = spy_file(day)
        if sf is None:
            return None
        q = pd.read_csv(sf, compression="zstd", usecols=["ts_recv", "bid_px_00", "ask_px_00"])
        q = q[(q.bid_px_00 > 0) & (q.ask_px_00 >= q.bid_px_00)]
        ts = pd.to_datetime(q.ts_recv, utc=True)
        mn, sec = nymin(ts)
        q = q.assign(m=mn + sec / 60.0)
        q = q[(q.m >= M0) & (q.m <= M1)]
        mid = ((q.bid_px_00 + q.ask_px_00) / 2).values; tm = q.m.values
        grid = np.arange(M0, M1 + 1, dtype=float)
        ix = np.searchsorted(tm, grid, side="right") - 1
        spy = np.where(ix >= 0, mid[np.clip(ix, 0, None)], np.nan)
        stale = np.where(ix >= 0, grid - tm[np.clip(ix, 0, None)], np.inf); spy[stale > 1.0] = np.nan
        yymmdd = day[2:4] + day[5:7] + day[8:10]
        t = pq.read_table(os.path.join(ROOT, "options", f"{day}.parquet"), columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"])
        t = t.filter(pc.equal(pc.utf8_slice_codeunits(t["symbol"], 6, 12), yymmdd))
        o = t.to_pandas()
        if len(o) == 0:
            return None
        o = o[(o.bid_px_00 >= 0) & (o.ask_px_00 > 0) & (o.ask_px_00 >= o.bid_px_00)]
        om, _ = nymin(o.ts_recv); o = o.assign(m=om); o = o[(o.m >= M0) & (o.m <= M1)]
        o["mid"] = (o.bid_px_00 + o.ask_px_00) / 2
        W = o.pivot_table(index="m", columns="symbol", values="mid", aggfunc="last").reindex(range(M0, M1 + 1)).ffill(limit=5)
        syms = W.columns.values; cp = np.array([s[12] for s in syms]); K = np.array([int(s[13:21]) / 1000.0 for s in syms])
        if np.isnan(W.loc[950].values).all():
            return None                    # early close / no late quotes
        ks = np.unique(K); ci = {k: i for i, k in enumerate(ks)}
        C = np.full((len(W), len(ks)), np.nan); Pm = np.full((len(W), len(ks)), np.nan); V = W.values
        for j in range(len(syms)):
            (C if cp[j] == "C" else Pm)[:, ci[K[j]]] = V[:, j]
        def feats(m):
            r = m - M0; S = spy[r]
            if not np.isfinite(S):
                return None
            c, p = C[r], Pm[r]; both = np.isfinite(c) & np.isfinite(p)
            if both.sum() < 3:
                return None
            kb = ks[both]; k0 = kb[np.argmin(np.abs(kb - S))]; i0 = ci[k0]
            strad = c[i0] + p[i0]; tau = 960 - m
            if not (strad > 0):
                return None
            near = both & (np.abs(ks / S - 1) <= 0.01)
            fwd = (np.median(ks[near] + c[near] - p[near]) / S - 1) * 1e4 if near.sum() >= 1 else np.nan
            E = strad / 2; okp = np.isfinite(p); okc = np.isfinite(c)
            kp = ks[okp][np.argmin(np.abs(ks[okp] - (S - E)))]; kc = ks[okc][np.argmin(np.abs(ks[okc] - (S + E)))]
            rr = (p[ci[kp]] - c[ci[kc]]) / strad
            return dict(S=S, iv=strad / (S * np.sqrt(tau)), fwd=fwd, rr=rr)
        rows = []
        for T in DEC:
            a, b = feats(T), feats(T - 15)
            if a is None or b is None:
                continue
            s1 = spy[T + 1 - M0]
            row = dict(date=day, minute=T, FWD=a["fwd"], IVCH=np.log(a["iv"] / b["iv"]), RR=a["rr"], RRCH=a["rr"] - b["rr"], MOM=np.log(a["S"] / b["S"]) * 1e4)
            for k, h in HOR.items():
                e = 955 if h is None else T + 1 + h
                row["y_" + k] = (spy[e - M0] / s1 - 1) * 1e4 if (e <= 955 and np.isfinite(s1)) else np.nan
            rows.append(row)
        return rows
    except Exception as ex:  # noqa: BLE001
        return [dict(date=day, err=repr(ex))]


def auc(y, s):
    o = np.argsort(s, kind="mergesort"); r = np.empty(len(s)); r[o] = np.arange(1, len(s) + 1)
    # ties: average ranks
    _, inv, cnt = np.unique(s, return_inverse=True, return_counts=True); sums = np.bincount(inv, r); r = (sums / cnt)[inv]
    n1 = y.sum(); n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0) if n1 and n0 else np.nan


if __name__ == "__main__":
    days = sorted(os.path.basename(f)[:10] for f in glob.glob(os.path.join(ROOT, "options", "*.parquet")))
    days = [d for d in days if d <= "2026-10-29"]
    cache = os.path.join(OUT, "option_implied_rows.parquet")
    if os.path.exists(cache):
        D = pd.read_parquet(cache)
    else:
        with ProcessPoolExecutor(4) as ex:
            res = list(ex.map(one_day, days))
        allr = [r for rs in res if rs for r in rs]
        errs = [r for r in allr if "err" in r]
        print("errors:", len(errs), errs[:3], flush=True)
        D = pd.DataFrame([r for r in allr if "err" not in r]); D.to_parquet(cache)
    print("rows", len(D), "days", D.date.nunique(), flush=True)
    from sklearn.linear_model import LogisticRegression
    fit = D.date <= "2026-04-30"; rd = ~fit
    rng = np.random.default_rng(7); RES = dict(days_fit=int(D[fit].date.nunique()), days_read=int(D[rd].date.nunique()), horizons={})
    for k in HOR:
        y = D["y_" + k].values; X = D[FEATS].values.astype(float); ok = np.isfinite(y) & (y != 0) & np.isfinite(X).all(1)
        mu, sd = X[ok & fit].mean(0), X[ok & fit].std(0); Z = (X - mu) / sd
        m = LogisticRegression(C=0.1).fit(Z[ok & fit], y[ok & fit] > 0)
        sc = m.decision_function(np.nan_to_num(Z)); yy = (y > 0).astype(int)
        R = ok & rd.values; a = auc(yy[R], sc[R])
        dd = D.date.values[R]; ud = np.unique(dd); idx = {d: np.where(dd == d)[0] for d in ud}; ys, ss = yy[R], sc[R]; bs = []
        for _ in range(1000):
            pick = np.concatenate([idx[d] for d in rng.choice(ud, len(ud))]); bs.append(auc(ys[pick], ss[pick]))
        mon = pd.Series(D.date.values[R]).str[:7].values
        bym = {mo: round(float(auc(ys[mon == mo], ss[mon == mo])), 3) for mo in sorted(set(mon))}
        alone = {}
        for j, f in enumerate(FEATS):
            sg = 1 if auc(yy[ok & fit.values], Z[ok & fit.values, j]) >= 0.5 else -1
            alone[f] = dict(sign=sg, fit=round(float(auc(yy[ok & fit.values], sg * Z[ok & fit.values, j])), 4), read=round(float(auc(ys, sg * Z[R, j])), 4))
        top = ss >= np.quantile(ss, 0.95); bot = ss <= np.quantile(ss, 0.05)
        RES["horizons"][k] = dict(n_read=int(R.sum()), auc_read=round(float(a), 4), ci=[round(float(np.nanpercentile(bs, 2.5)), 4), round(float(np.nanpercentile(bs, 97.5)), 4)],
                                  months_above=int(sum(v > 0.5 for v in bym.values())), by_month=bym, coef=dict(zip(FEATS, np.round(m.coef_[0], 3).tolist())), alone=alone,
                                  model_minus_mom=round(float(a - alone["MOM"]["read"]), 4),
                                  top5_up=round(float(ys[top].mean()), 3), top5_bp=round(float(D["y_" + k].values[R][top].mean()), 2),
                                  bot5_up=round(float(ys[bot].mean()), 3), bot5_bp=round(float(D["y_" + k].values[R][bot].mean()), 2),
                                  PASS=bool(a >= 0.60 and np.nanpercentile(bs, 2.5) > 0.5 and sum(v > 0.5 for v in bym.values()) >= 5))
        h = RES["horizons"][k]
        print(f"{k}: AUC {h['auc_read']} {h['ci']} months>0.5 {h['months_above']}/6 PASS={h['PASS']} | alone(read) " +
              ", ".join(f"{f} {v['read']}" for f, v in alone.items()) + f" | top5% up {h['top5_up']} {h['top5_bp']}bp, bottom5% up {h['bot5_up']} {h['bot5_bp']}bp", flush=True)
    json.dump(RES, open(os.path.join(OUT, "option_implied_direction_v1.json"), "w"), indent=1); print("done")
