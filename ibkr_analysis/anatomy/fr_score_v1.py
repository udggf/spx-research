"""Owner's entry scorecard (PREREG_2026-12-06_entry-scorecard_v1.md). FR_MODE2=fit (2019-2020, writes frozen weights) | judge (2022-2025, once)."""
import os, sys, json, hashlib
MODE2 = os.environ.get("FR_MODE2", "fit"); sys.argv = ["x"]; os.environ["FR_MODE"] = "none"
exec(open("fr_engine_train2_v1.py").read().split('if __name__ == "__main__":')[0])
_h = hashlib.sha256(open("fr_engine_train2_v1.py", "rb").read()).hexdigest()[:16]; assert _h == "059c7ca342e2c470", _h
SELF = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()[:16]
WORLD = World(O0, H0, L0, C0, V0); SEC = os.path.expanduser("~/mm/spy1s/out"); M_FIRST, M_LAST = 577, 945
_src = open("fr_ft_v1.py").read(); FTH = hashlib.sha256(_src.encode()).hexdigest()[:16]; exec(_src[_src.index("def load_sec"):_src.index("def job")])         # audited load_sec, first_touch
LINES = ["L1_spike", "L2_mid15", "L3_trend15", "L4_t5_not_against", "L5_band_ok", "L6_call", "L7_wick", "L8_momentum", "L9_reversal"]
FROZEN = os.path.join(OUT, "scorecard_frozen.json")
if MODE2 == "fit": DAYS = [d for d in ALLD if 20190101 <= d <= 20201231]
elif MODE2 == "judge": DAYS = [d for d in ALLD if 20220110 <= d <= 20251119]
else: raise SystemExit("FR_MODE2 must be fit or judge")


def roll_band(X):
    flat = X.reshape(-1); ok = np.isfinite(flat); mid = np.full(flat.shape, np.nan); sd = np.full(flat.shape, np.nan)
    s_ = pd.Series(flat[ok]); mid[ok] = s_.rolling(20, min_periods=20).mean().to_numpy(); sd[ok] = s_.rolling(20, min_periods=20).std(ddof=0).to_numpy()
    return mid, sd


M1, S1 = [a.reshape(C0.shape) for a in roll_band(C0)]; UP1, DN1 = M1 + 2 * S1, M1 - 2 * S1
BANDS = {5: (WORLD.c5, *roll_band(WORLD.c5)), 15: (WORLD.c15, *roll_band(WORLD.c15))}


def band_at(tf, i, m):
    X, mid, sd = BANDS[tf]; n = X.shape[1]; q = (m - 575) // 5 if tf == 5 else (m - 585) // 15; k = i * n + q; ks = k
    while ks >= 0 and not np.isfinite(mid[ks]) and k - ks < n: ks -= 1
    if ks < 0 or not np.isfinite(mid[ks]) or not sd[ks] > 0: return np.nan, np.nan, np.nan
    return X.reshape(-1)[ks], mid[ks], sd[ks]


def job(args):
    d, = args; i = ROW[d]; day = Day(WORLD, d); sec = load_sec(d, i); o, h, l, c, v = day.o, day.h, day.l, day.c, day.v
    rng = np.random.default_rng(d); out = []
    for side in (1, -1):
        last = -100
        for m in range(M_FIRST, M_LAST + 1):
            j = m - 571
            if m - last < 10 or j < 21 or not all(np.isfinite(x) for x in (o[j], c[j], o[j - 1], c[j - 1])): continue
            if not (side * (c[j] - o[j]) > 0 and side * (c[j - 1] - o[j - 1]) < 0): continue
            if not (max(o[j], c[j]) >= max(o[j - 1], c[j - 1]) and min(o[j], c[j]) <= min(o[j - 1], c[j - 1])): continue
            if abs(c[j] - o[j]) < 2 * abs(c[j - 1] - o[j - 1]): continue
            zz = [side * (c[j] - M1[i, j]) / (2 * S1[i, j]) if np.isfinite(M1[i, j]) and S1[i, j] > 0 else np.nan]
            for tf in (5, 15):
                _, mid_, sd_ = band_at(tf, i, m); zz.append(side * (c[j] - mid_) / (2 * sd_) if np.isfinite(mid_) else np.nan)
            if not (np.isfinite(zz).all() and max(zz) <= 1): continue                                        # not stretched (unknown excluded)
            last = m
            vm = np.nanmedian(v[j - 20:j]); c15, mid15, _ = band_at(15, i, m); t5, t15 = day.trend(5, m), day.trend(15, m)
            v1 = False
            if t5 == -side:
                for k in (j - 2, j - 1, j):
                    touched = (l[k] <= DN1[i, k] and c[k] >= DN1[i, k]) if side < 0 else (h[k] >= UP1[i, k] and c[k] <= UP1[i, k])
                    if touched and any((c[k2] >= M1[i, k2]) if side < 0 else (c[k2] <= M1[i, k2]) for k2 in range(k + 1, j + 1)): v1 = True; break
            L = dict(L1_spike=int(np.isfinite(vm) and vm > 0 and v[j] >= 2 * vm), L2_mid15=int(np.isfinite(c15) and side * (c15 - mid15) > 0),
                     L3_trend15=int(t15 == side), L4_t5_not_against=int(t5 != -side), L5_band_ok=int(not v1), L6_call=int(side == 1))
            wk = lambda k: ((min(o[k], c[k]) - l[k]) if side > 0 else (h[k] - max(o[k], c[k]))) >= abs(c[k] - o[k])          # amendment 1
            u_ = day.U(m); e9, e20 = WORLD.e9[i, j], WORLD.e20[i, j]
            L.update(L7_wick=int(wk(j) or wk(j - 1)), L8_momentum=int(np.isfinite(e9) and np.isfinite(e20) and side * (e9 - e20) > 0),
                     L9_reversal=int(np.isfinite(u_) and np.isfinite(c[j - 6]) and np.isfinite(c[j - 1]) and side * (c[j - 1] - c[j - 6]) <= -0.5 * u_))
            ft, tm, why = first_touch(day, sec, m, side, 1.0)
            cw = cn = 0
            for mm in rng.integers(M_FIRST, M_LAST + 1, 20):
                r0 = first_touch(day, sec, int(mm), side, 1.0)[0]
                if r0 != 0: cn += 1; cw += int(r0 > 0)
            je = j + 1; f = lambda k: side * (o[je + k] / o[je] - 1) * 1e4 if je + k < 390 and np.isfinite(o[je + k]) and np.isfinite(o[je]) else np.nan
            out.append(dict(di=d, m=m, side=side, ft=ft, why=why, ctl_w=cw, ctl_n=cn, f5=f(5), f15=f(15), **L))
    return out


def share(x):
    x = x[x["ft"] != 0]
    if len(x) < 20: return {"n": int(len(x)), "insufficient": True}
    w = (x["ft"] > 0).astype(float); g = x.assign(w=w).groupby("di")["w"]; sm, cn = g.sum().to_numpy(), g.count().to_numpy()
    bt = sm[(bi := np.random.default_rng(20).integers(0, len(sm), (4000, len(sm))))].sum(1) / cn[bi].sum(1)
    return {"n": int(len(x)), "days": int(x["di"].nunique()), "share": float(w.mean()), "lb": float(np.percentile(bt, 2.5)),
            "by_year": {int(y): float((g_["ft"] > 0).mean()) for y, g_ in x.groupby(x["di"] // 10000)}}


def paired(a, bw, label):
    """Per-day difference: a's first-touch share minus bw (a per-day Series of shares); day bootstrap."""
    ea = a[a.ft != 0].assign(w=lambda z: (z.ft > 0).astype(float)).groupby("di")["w"].mean(); jj = ea.index.intersection(bw.dropna().index); dd = (ea[jj] - bw[jj]).to_numpy()
    if len(dd) < 2: return {"days": int(len(dd)), "insufficient": True}
    bi = np.random.default_rng(21).integers(0, len(dd), (4000, len(dd))); return {"vs": label, "days": int(len(dd)), "mean": float(dd.mean()), "lb": float(np.percentile(dd[bi].mean(1), 2.5))}


def lg(p): p = min(max(p, 1e-6), 1 - 1e-6); return float(np.log(p / (1 - p)))


if __name__ == "__main__":
    JUDGED = os.path.join(OUT, "scorecard_judge.json")
    if os.path.exists(JUDGED): raise SystemExit("refused: the judged run has already been made (write-once)")       # audit (Qwen 2)
    if MODE2 == "judge":
        if not os.path.exists(FROZEN): raise SystemExit("refused: no frozen weights")
        FZ = json.load(open(FROZEN))
        if FZ["script"] != SELF or FZ["engine"] != _h or FZ.get("ft") != FTH: raise SystemExit(f"refused: script, engine or first-touch code changed since the fit")   # audit (Qwen 1)
    A = pd.DataFrame([x for r_ in run_pool(job, [(d,) for d in DAYS]) for x in r_]); A.to_parquet(os.path.join(OUT, f"score_{MODE2}.parquet"))
    R = A[A.ft != 0]
    if MODE2 == "fit":
        W = {}
        for k in LINES:
            on, off = R[R[k] == 1], R[R[k] == 0]
            W[k] = 0.0 if min(len(on), len(off)) < 100 else lg((on.ft > 0).mean()) - lg((off.ft > 0).mean())
        A["score"] = sum(W[k] * A[k] for k in LINES); cut = float(A["score"].quantile(2 / 3)); lo = float(A["score"].quantile(1 / 3)); c10 = float(A["score"].quantile(0.9))
        if not cut > lo: raise SystemExit("score ties make the top and bottom thirds overlap")                          # audit (Qwen 5)
        top = A[A.score >= cut]
        FZ = {"weights": W, "cut_top_third": cut, "cut_bottom_third": lo, "cut_top_tenth": c10, "script": SELF, "engine": _h, "ft": FTH,    # audit (Qwen 1, 4, 6)
              "fit_share_top": float(len(top) / len(A)), "fit_share_bottom": float((A.score <= lo).mean()), "fit_candidates": int(len(A)), "fit_top_third": share(top), "fit_all": share(A),
              "line_counts": {k: int(A[k].sum()) for k in LINES}, "fit_top_tenth": share(A[A.score >= c10])}
        json.dump(FZ, open(FROZEN, "w"), indent=1, default=float); print(json.dumps(FZ, indent=1, default=float))
    else:
        W, cut = FZ["weights"], FZ["cut_top_third"]; A["score"] = sum(W[k] * A[k] for k in LINES)
        top, bot = A[A.score >= cut], A[A.score <= FZ["cut_bottom_third"]]; assert not (set(top.index) & set(bot.index))      # audit (Qwen 4, 5)
        g_ = top[top.ft != 0].groupby("di")[["ctl_w", "ctl_n"]].sum();                                                                  # audit (Qwen 3) ctl = g_["ctl_w"] / g_["ctl_n"].where(g_["ctl_n"] > 0)
        bot_day = bot[bot.ft != 0].assign(w=lambda z: (z.ft > 0).astype(float)).groupby("di")["w"].mean()
        out = {"candidates": int(len(A)), "top_third": share(top), "bottom_third": share(bot), "all": share(A), "top_minus_bottom": paired(top, bot_day, "bottom third"),
               "top_minus_random": paired(top, ctl, "random minutes"), "top_calls": share(top[top.side == 1]), "top_puts": share(top[top.side == -1]),
               "top_per_day": float(len(top) / len(DAYS)), "top_f5": float(top["f5"].mean()), "top_f15": float(top["f15"].mean())}
        dec = pd.qcut(A["score"].rank(method="first"), 10, labels=False); out["by_decile"] = {int(q): share(A[dec == q]).get("share") for q in range(10)}
        out["top_tenth"] = share(A[A.score >= FZ["cut_top_tenth"]]); out["realised_shares"] = {"top": float(len(top) / len(A)), "bottom": float(len(bot) / len(A))}   # audit (Qwen 6)
        out["line_lift_judge"] = {k: (lg((R[R[k] == 1].ft > 0).mean()) - lg((R[R[k] == 0].ft > 0).mean())) if min((R[k] == 1).sum(), (R[k] == 0).sum()) >= 100 else None for k in LINES}
        t = out["top_third"]; yrs = t.get("by_year", {}); npos = sum(1 for y in (2022, 2023, 2024, 2025) if yrs.get(y, 0) > 0.5)
        out["pass"] = bool(not t.get("insufficient") and t["share"] > 0.5 and t["lb"] > 0.5 and npos >= 3 and out["top_minus_bottom"].get("lb", -1) > 0 and out["top_minus_random"].get("lb", -1) > 0)
        json.dump(out, open(os.path.join(OUT, "scorecard_judge.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
