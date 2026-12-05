"""Second-level trigger at a level, 2019-2020 screen (PREREG_2026-12-06_second-trigger-at-level_v1.md). Reads the full-read engine, unchanged."""
import os, sys, json, hashlib
sys.argv = ["x"]; os.environ["FR_MODE"] = "none"
exec(open("fr_engine_train2_v1.py").read().split('if __name__ == "__main__":')[0])
_h = hashlib.sha256(open("fr_engine_train2_v1.py", "rb").read()).hexdigest()[:16]; assert _h == "059c7ca342e2c470", _h
WORLD = World(O0, H0, L0, C0, V0)
SEC = os.path.expanduser("~/mm/spy1s/out"); HS = (60, 120, 300); M_FIRST, M_LAST = 577, 945        # bar m covers clock seconds [(m-1)*60, m*60)
def roll_band(X):
    """Bollinger mid and sd (20, population) over completed candles in time order across days; NaN where the candle is incomplete."""
    flat = X.reshape(-1); ok = np.isfinite(flat); mid = np.full(flat.shape, np.nan); sd = np.full(flat.shape, np.nan)
    s_ = pd.Series(flat[ok]); mid[ok] = s_.rolling(20, min_periods=20).mean().to_numpy(); sd[ok] = s_.rolling(20, min_periods=20).std(ddof=0).to_numpy()
    return mid, sd


E60 = np.array([630, 690, 750, 810, 870, 930, 960]); C60 = C0[:, E60 - 571].copy()                 # hourly closes (last bar is the 15:30-16:00 half hour)
BANDS = {5: (WORLD.c5.shape[1], *roll_band(WORLD.c5)), 15: (WORLD.c15.shape[1], *roll_band(WORLD.c15)), 60: (7, *roll_band(C60))}


def stretch(i, m, cl):
    """Amendment 1: z per timeframe from the last candle completed by the end of minute m-1 (flat index; q = -1 falls to the previous day)."""
    out = {}
    for tf, (n, mid, sd) in BANDS.items():
        q = (m - 1 - 575) // 5 if tf == 5 else ((m - 1 - 585) // 15 if tf == 15 else int((E60 <= m - 1).sum()) - 1)
        k = i * n + q; ks = k
        while ks >= 0 and not np.isfinite(mid[ks]) and k - ks < n: ks -= 1                         # skip an incomplete candle back to the last completed one
        out[tf] = (cl - mid[ks]) / (2 * sd[ks]) if ks >= 0 and np.isfinite(mid[ks]) and sd[ks] > 0 else np.nan
    return out


DAYS = [d for d in ALLD if TRAIN(d) and 20190101 <= d <= 20201231 and os.path.exists(os.path.join(SEC, f"{d}.parquet"))]   # audit (Qwen 4)
assert DAYS and min(DAYS) >= 20190101 and max(DAYS) <= 20201231


def load_sec(d, i):
    x = pd.read_parquet(os.path.join(SEC, f"{d}.parquet")); assert str(x["ts"].dt.tz) == "America/New_York"   # audit (Qwen 5)
    sod = (x["ts"].dt.hour * 3600 + x["ts"].dt.minute * 60 + x["ts"].dt.second).to_numpy(); c = np.round(x["c"].to_numpy(float) * 1e4)
    m = sod // 60 + 1; j = m - 571; ok = (j >= 0) & (j < 390)
    sod, c, j = sod[ok], c[ok], j[ok]
    lo, hi = L0[i, j], H0[i, j]; keep = np.isfinite(lo) & (c >= lo - 200) & (c <= hi + 200)    # stray: > 2 cents outside its own minute's range
    return sod[keep], c[keep], int((~keep).sum())


def at(sod, c, t, after=None):
    k = np.searchsorted(sod, t, side="right") - 1                                                # audit (Qwen 3): last price at or before t, at most 30 s old
    if k < 0 or t - sod[k] > 30 or (after is not None and sod[k] <= after): return np.nan
    return c[k]


def outcome(sod, c, t0, p0, side):
    return [side * (at(sod, c, t0 + h, after=t0) / p0 - 1) * 1e4 for h in HS]


def entry_after(sod, c, s):
    k = np.searchsorted(sod, s, side="right")
    return (int(sod[k]), c[k]) if k < len(sod) and sod[k] <= s + 5 else (None, None)


def day_job(args):
    d, = args; i = ROW[d]; day = Day(WORLD, d); sod, c, nstray = load_sec(d, i)
    if len(sod) < 1000: return [], [], nstray + 10 ** 9                                      # audit (Kimi 3): counted and reported as a short day
    w = WORLD; ev, ctl = [], []; rng = np.random.default_rng(d)
    pool = sod[(sod >= (M_FIRST - 1) * 60) & (sod < M_LAST * 60)]
    for side in (1, -1):
        free = -1
        for m in range(M_FIRST, M_LAST + 1):
            j1 = m - 1 - 571; cl = C0[i, j1]
            if not np.isfinite(cl): continue
            lines = [x for x in (w.bb1[i, j1], w.e9[i, j1], w.vwap[i, j1]) if np.isfinite(x) and side * (cl - x) < 0]
            if not lines: continue
            seg = (L0 if side > 0 else H0)[i, m - 5 - 571:m - 571]
            if not np.isfinite(seg).any(): continue
            px = np.nanmin(seg) if side > 0 else np.nanmax(seg)
            if day.level_score(m - 6, side, px, ext_before=m - 5)[0] < 0.5: continue
            tgt = min(lines) if side > 0 else max(lines)
            a, b = np.searchsorted(sod, (m - 1) * 60), np.searchsorted(sod, m * 60)
            hit = np.flatnonzero(side * (c[a:b] - tgt) > 0)
            if not len(hit): continue
            s_tr = int(sod[a + hit[0]])
            if s_tr < free: continue                                                                 # audit (Qwen 1): 10 minutes after the trigger second
            free = s_tr + 600; t0, p0 = entry_after(sod, c, s_tr)
            pre = side * (c[a + hit[0]] / at(sod, c, s_tr - 300) - 1) * 1e4
            cm = C0[i, m - 571]; conf = bool(np.isfinite(cm) and side * (cm - tgt) > 0)
            mo = [np.nan] * 3
            if conf and m - 571 + 1 < 390 and np.isfinite(O0[i, m - 571 + 1]): mo = outcome(sod, c, m * 60, O0[i, m - 571 + 1], side)
            z = stretch(i, m, cl); zs = [side * z[tf] for tf in (5, 15, 60)]
            so = outcome(sod, c, t0, p0, side) if t0 is not None else [np.nan] * 3              # audit (Qwen 2): keep the setup for MINUTE even without a SECOND fill
            ev.append(dict(di=d, m=m, side=side, s=s_tr, lag=(t0 - s_tr) if t0 is not None else np.nan, conf=conf, pre5=pre, z5=z[5], z15=z[15], z60=z[60], stretched=bool(np.nanmax(zs) >= 1) if np.isfinite(zs).any() else False, z_known=bool(np.isfinite(zs).all()), **{f"s{h}": v for h, v in zip(HS, so)}, **{f"m{h}": v for h, v in zip(HS, mo)}))
            rs = rng.choice(pool, 30); rr = []
            for s_ in rs:
                t1, p1 = entry_after(sod, c, int(s_))
                if t1 is not None: rr.append(outcome(sod, c, t1, p1, side))
            if rr: ctl.append(dict(di=d, side=side, **{f"r{h}": v for h, v in zip(HS, np.nanmean(np.array(rr, float), 0))}))
    return ev, ctl, nstray


def st(x, col):
    x = x.dropna(subset=[col])
    if len(x) < 20: return {"n": int(len(x)), "mean": float("nan"), "lb": float("nan"), "y2019": float("nan"), "y2020": float("nan"), "share_days_above_4bp": float("nan")}
    g = x.groupby("di")[col]; sm, cn = g.sum().to_numpy(), g.count().to_numpy(); bi = np.random.default_rng(3).integers(0, len(sm), (4000, len(sm)))
    bt = sm[bi].sum(1) / cn[bi].sum(1)
    return {"n": int(len(x)), "days": int(x["di"].nunique()), "mean": float(x[col].mean()), "lb": float(np.percentile(bt, 2.5)),
            "y2019": float(x[x.di < 20200101][col].mean()), "y2020": float(x[x.di >= 20200101][col].mean()),
            "share_days_above_4bp": float((x.groupby("di")[col].mean() > 4).mean())}                     # audit (Qwen 7)


if __name__ == "__main__":
    res = run_pool(day_job, [(d,) for d in DAYS])
    E = pd.DataFrame([e for r_ in res for e in r_[0]]); R = pd.DataFrame([e for r_ in res for e in r_[1]]); nstray = int(sum(r_[2] % 10 ** 9 for r_ in res)); nshort = int(sum(r_[2] // 10 ** 9 for r_ in res))
    if len(E): E.to_parquet(os.path.join(OUT, "sec_events_2019_2020.parquet"))
    out = {"days": len(DAYS), "stray_seconds_dropped": nstray, "short_days_skipped": nshort, "events": int(len(E)), "share_confirmed": float(E["conf"].mean()) if len(E) else None}
    if not len(E) or E["s300"].notna().sum() < 300: out["stop"] = "fewer than 300 SECOND events"          # audit 2 (Qwen 1)
    else:
        for h in HS:
            out[f"SECOND_{h}s"] = st(E, f"s{h}"); out[f"MINUTE_{h}s"] = st(E, f"m{h}"); out[f"RANDOM_{h}s"] = st(R, f"r{h}")
        out["SECOND_300s_confirmed"] = st(E[E.conf], "s300"); out["SECOND_300s_failed"] = st(E[~E.conf], "s300")
        out["SECOND_60s_confirmed"] = st(E[E.conf], "s60"); out["SECOND_60s_failed"] = st(E[~E.conf], "s60")
        for h in (60, 300):
            out[f"SECOND_{h}s_stretched"] = st(E[E.stretched], f"s{h}"); out[f"SECOND_{h}s_not_stretched"] = st(E[~E.stretched], f"s{h}")   # amendment 1, shown only
        out["share_z_unknown"] = float((~E["z_known"]).mean()); K_ = E[E.z_known]                     # audit 2 (Qwen 2): the split uses events with all three z known
        for h in (60, 300): out[f"SECOND_{h}s_stretched"] = st(K_[K_.stretched], f"s{h}"); out[f"SECOND_{h}s_not_stretched"] = st(K_[~K_.stretched], f"s{h}")
        out["share_stretched"] = float(K_["stretched"].mean())
        out["SECOND_300s_by_side"] = {str(k): st(g, "s300") for k, g in E.groupby("side")}
        out["pre5_mean"] = float(E["pre5"].mean()); out["lag_mean_s"] = float(E["lag"].mean())
        pairs = {}
        for h in HS:
            a_ = E.groupby("di")[f"s{h}"].mean(); b_ = R.groupby("di")[f"r{h}"].mean(); jj = a_.index.intersection(b_.index); dd = (a_[jj] - b_[jj]).dropna().to_numpy()
            if len(dd) < 2: pairs[f"{h}s"] = {"days": int(len(dd)), "mean": float("nan"), "lb": float("nan")}; continue
            bi = np.random.default_rng(4).integers(0, len(dd), (4000, len(dd))); pairs[f"{h}s"] = {"days": int(len(dd)), "mean": float(dd.mean()), "lb": float(np.percentile(dd[bi].mean(1), 2.5))}
        out["paired_SECOND_minus_RANDOM"] = pairs
        s = out["SECOND_300s"]; p = pairs["300s"]
        out["worth_taking_further"] = bool(np.isfinite(s["lb"]) and np.isfinite(p["lb"]) and s["mean"] > 0 and s["lb"] > 0 and s["y2019"] > 0 and s["y2020"] > 0 and p["lb"] > 0)
    json.dump(out, open(os.path.join(OUT, "sec_trigger_2019_2020.json"), "w"), indent=1); print(json.dumps(out, indent=1))
