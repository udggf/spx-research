"""Learned model v2: v1 inputs + 1-second order flow (PREREG_2026-12-06_learned-orderflow_v2.md). FR_STEP=rows | fit."""
import os, sys, json
MY_STEP = os.environ.get("FR_STEP", "rows")
_l1 = open("fr_learn_v1.py").read().rsplit("\nif __name__ == \"__main__\":", 1)[0]; os.environ["FR_STEP"] = "lib"; exec(_l1)        # v1 inputs, rows, helpers
SEC = os.path.expanduser("~/mm/spy1s/out")


def sec_day(d, i):
    p = os.path.join(SEC, f"{d}.parquet")
    if not os.path.exists(p): return None
    x = pd.read_parquet(p); sod = (x["ts"].dt.hour * 3600 + x["ts"].dt.minute * 60 + x["ts"].dt.second).to_numpy(); c = np.round(x["c"].to_numpy(float) * 1e4)
    v = x["v"].to_numpy(float); j = sod // 60 + 1 - 571; ok = (j >= 0) & (j < 390); sod, c, v, j = sod[ok], c[ok], v[ok], j[ok]
    keep = np.isfinite(c) & np.isfinite(L0[i, j]) & (c >= L0[i, j] - 200) & (c <= H0[i, j] + 200)
    return sod[keep], c[keep], v[keep]


def flow(sec, m, u):
    """Order-flow inputs from seconds before the end of bar m (clock m*60)."""
    f = dict(imb60=0.0, imb300=0.0, hlo60=0.0, hlo300=0.0, act60=0.0, rv300=0.0, sec_ok=0.0)
    if sec is None: return f
    sod, c, v = sec; t1 = m * 60
    for w in (60, 300):
        a, b = np.searchsorted(sod, t1 - w), np.searchsorted(sod, t1)
        if b - a < 5: return f
        cc, vv, ss = c[a:b], v[a:b], sod[a:b]; dc = np.diff(cc); sg = np.sign(dc)
        f[f"imb{w}"] = float(np.sum(sg * vv[1:]) / max(1.0, np.sum(vv)))                                # audit: divided by the window volume
        f[f"hlo{w}"] = float((ss[np.argmax(cc)] - ss[np.argmin(cc)]) / w)
        if w == 300: f["rv300"] = float(np.std(dc) / u) if u > 0 else 0.0
    a30, b = np.searchsorted(sod, t1 - 1800), np.searchsorted(sod, t1); a60 = np.searchsorted(sod, t1 - 60)
    n60, n1800 = b - a60, b - a30                                                                     # audit: the stated ratio
    f["act60"] = float(np.log(n60 / (n1800 / 30.0))) if n60 > 0 and n1800 > 0 else 0.0; f["sec_ok"] = 1.0
    return f


def row_job2(args):
    d, = args; i = ROW[d]; n = DI.index(d); day = Day(WORLD, d); sec = sec_day(d, i); out = []
    mins = set(range(580, 931, 5)) | {int(k["m"]) for k in BLIND.values() if k["d"] == d and k["id"] in ANS and k["kind"] != "mirror"}
    for m in sorted(mins):
        f = feats(i, n, m, day)
        if f is None: continue
        p5 = at(S5, i, m, None); u = S5["U"][p5]
        f.update(flow(sec, m, u))
        pc, _ = his_exit(day, m, 1); pp, _ = his_exit(day, m, -1)
        if pc is None or pp is None: continue
        out.append(dict(di=d, m=m, call=pc * 100, put=pp * 100, y=(pc - pp) * 100, grid=int(m % 5 == 0 and 580 <= m <= 930), **f))
    return out


if __name__ == "__main__":
    if MY_STEP == "rows":
        X = pd.DataFrame([r for rr in run_pool(row_job2, [(d,) for d in DAYS]) for r in rr]); X.to_parquet(os.path.join(OUT, "learn_rows_v2_2019_2020.parquet")); print("rows", len(X), "sec_ok", X["sec_ok"].mean())
    else:
        src = open("fr_learn_v1.py").read(); fit = src[src.index('        from sklearn.ensemble'):]
        fit = fit.replace('"learn_rows_2019_2020.parquet"', '"learn_rows_v2_2019_2020.parquet"').replace('"learn_2019_2020.json"', '"learn_v2_2019_2020.json"')
        exec("if True:\n" + fit)
