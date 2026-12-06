"""Scorecard v2 candidates graded by the owner's exits, 2019-2020 (PREREG_2026-12-06_scorecard-his-exits_v1.md)."""
import os, sys, json, hashlib
sys.argv = ["x"]; os.environ["FR_MODE"] = "none"
exec(open("fr_engine_train2_v1.py").read().split('if __name__ == "__main__":')[0])
WORLD = World(O0, H0, L0, C0, V0)
flat = C0.reshape(-1); ok = np.isfinite(flat); MID = np.full(flat.shape, np.nan); SD = np.full(flat.shape, np.nan)
s_ = pd.Series(flat[ok]); MID[ok] = s_.rolling(20, min_periods=20).mean().to_numpy(); SD[ok] = s_.rolling(20, min_periods=20).std(ddof=0).to_numpy()
UP, DN = (MID + 2 * SD).reshape(C0.shape), (MID - 2 * SD).reshape(C0.shape)


def against(o, c, k, side): return np.isfinite(o[k]) and np.isfinite(c[k]) and side * (c[k] - o[k]) < 0
def solid(o, c, h, l, k, side):
    if not against(o, c, k, side): return False
    body = abs(c[k] - o[k]); wick = (h[k] - max(o[k], c[k])) if side < 0 else (min(o[k], c[k]) - l[k]); return wick < body
def big_eng(o, c, k, side):
    return k >= 1 and against(o, c, k, side) and np.isfinite(o[k - 1]) and side * (c[k - 1] - o[k - 1]) > 0 and max(o[k], c[k]) >= max(o[k - 1], c[k - 1]) \
        and min(o[k], c[k]) <= min(o[k - 1], c[k - 1]) and abs(c[k] - o[k]) >= 2 * abs(c[k - 1] - o[k - 1])


def his_exit(day, m, side):
    """The Replay Fifteen re-grade's exit, unchanged."""
    i = day.i; o, h, l, c = day.o, day.h, day.l, day.c; je = m - 571 + 1
    if je >= 390 or not np.isfinite(o[je]): return None, None
    e = o[je]; sw = [x for x in day.swings[5] if x[0] <= m and x[1] == ("L" if side > 0 else "H")]; lvl = sw[-1][2] if sw else None
    nb = np.flatnonzero(np.isfinite(c)); last = int(nb[-1])
    for k in range(je, last + 1):
        if not np.isfinite(c[k]): continue
        mm = 571 + k; why = None; prof = side * (c[k] - e) > 0
        if prof:
            if (side > 0 and h[k] >= UP[i, k]) or (side < 0 and l[k] <= DN[i, k]): why = "tp"
            elif (k - 1 >= je and against(o, c, k, side) and against(o, c, k - 1, side)) or big_eng(o, c, k, side): why = "rev"
        else:
            if (k - 2 >= je and all(solid(o, c, h, l, q, side) for q in (k - 2, k - 1, k))) or big_eng(o, c, k, side): why = "cut"
            elif lvl is not None and mm % 5 == 0:
                c5 = day.w.c5[i, (mm - 575) // 5]
                if np.isfinite(c5) and side * (c5 - lvl) < 0: why = "swing"
        if why is None and k == last: why = "close"
        if why:
            px = o[k + 1] if k + 1 < 390 and np.isfinite(o[k + 1]) else c[k]
            return float(side * (px / e - 1) * 100), mm - m
    return None, None


A = pd.read_parquet(os.path.join(OUT, "score2_fit.parquet")); FZ = json.load(open(os.path.join(OUT, "scorecard2_frozen.json")))
Xa = (A[FZ["lines"]].to_numpy(float) - np.array(FZ["mu"])) / np.array(FZ["sd"]); A["p"] = 1 / (1 + np.exp(-(Xa @ np.array(FZ["coef"]) + FZ["intercept"])))
A["grp"] = np.where(A.p >= FZ["cut_top_third"], "top", np.where(A.p <= FZ["cut_bottom_third"], "bottom", "middle"))


def job(args):
    d, rows = args; day = Day(WORLD, d); out = []
    for r in rows:
        pct, hold = his_exit(day, int(r["m"]), int(r["side"])); rec = dict(di=d, m=int(r["m"]), side=int(r["side"]), grp=r["grp"], pct=pct, hold=hold)
        rng = np.random.default_rng([d, int(r["m"]), (int(r["side"]) + 1) // 2]); cp = []
        for mm in rng.integers(577, 945, 5):
            x, _ = his_exit(day, int(mm), int(r["side"]))
            if x is not None: cp.append(x)
        rec["ctl"] = float(np.mean(cp)) if cp else np.nan; out.append(rec)
    return out


def st(x, col):
    x = x.dropna(subset=[col])
    if len(x) < 20: return {"n": int(len(x)), "mean_pct": float("nan"), "lb": float("nan"), "y2019": float("nan"), "y2020": float("nan"), "lb2019": float("nan"), "lb2020": float("nan")}
    g = x.groupby("di")[col]; sm, cn = g.sum().to_numpy(), g.count().to_numpy(); bt = sm[(bi := np.random.default_rng(41).integers(0, len(sm), (4000, len(sm))))].sum(1) / cn[bi].sum(1)
    return {"n": int(len(x)), "mean_pct": float(x[col].mean()), "lb": float(np.percentile(bt, 2.5)), "win": float((x[col] > 0).mean()),
            "y2019": float(x[x.di < 20200101][col].mean()), "y2020": float(x[x.di >= 20200101][col].mean()), "lb2019": yb(x[x.di < 20200101], col), "lb2020": yb(x[x.di >= 20200101], col)}


def yb(x, col):
    """Day-clustered 2.5% bound within one year (audit: per-year bounds, as the prereg asks)."""
    g = x.groupby("di")[col]; sm, cn = g.sum().to_numpy(), g.count().to_numpy()
    if len(sm) < 10: return float("nan")
    bt = sm[(bi := np.random.default_rng(43).integers(0, len(sm), (4000, len(sm))))].sum(1) / cn[bi].sum(1); return float(np.percentile(bt, 2.5))


if __name__ == "__main__":
    R = pd.DataFrame([x for rr in run_pool(job, [(int(d), g.to_dict("records")) for d, g in A.groupby("di")]) for x in rr]); R.to_parquet(os.path.join(OUT, "hisexit_2019_2020.parquet"))
    out = {g: st(R[R.grp == g], "pct") for g in ("top", "middle", "bottom")}; out["all"] = st(R, "pct"); out["random_control"] = st(R, "ctl")
    out["top_hold_min"] = float(R[R.grp == "top"]["hold"].mean())
    T = R[R.grp == "top"]; T2 = T.dropna(subset=["pct", "ctl"]); dd = (T2.groupby("di")["pct"].mean() - T2.groupby("di")["ctl"].mean()).dropna().to_numpy(); bi = np.random.default_rng(42).integers(0, len(dd), (4000, len(dd)))
    out["top_minus_random"] = {"days": int(len(dd)), "mean": float(dd.mean()), "lb": float(np.percentile(dd[bi].mean(1), 2.5))}
    out["top_calls"] = st(T[T.side == 1], "pct"); out["top_puts"] = st(T[T.side == -1], "pct")
    s = out["top"]; out["screen_pass"] = bool(s["mean_pct"] > 0 and s["lb"] > 0 and s["lb2019"] > 0 and s["lb2020"] > 0 and out["top_minus_random"]["lb"] > 0)
    json.dump(out, open(os.path.join(OUT, "hisexit_2019_2020.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
