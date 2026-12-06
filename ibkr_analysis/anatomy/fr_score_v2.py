"""Owner's entry scorecard v2 (PREREG_2026-12-06_entry-scorecard_v2.md). FR_MODE2=fit (2019-2020, freezes) | judge (2022-2025, write-once)."""
import os, sys, json, hashlib
MODE2 = os.environ.get("FR_MODE2", "fit"); sys.argv = ["x"]; os.environ["FR_MODE"] = "none"
exec(open("fr_engine_train2_v1.py").read().split('if __name__ == "__main__":')[0])
_h = hashlib.sha256(open("fr_engine_train2_v1.py", "rb").read()).hexdigest()[:16]; assert _h == "059c7ca342e2c470", _h
SELF = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()[:16]
WORLD = World(O0, H0, L0, C0, V0); SEC = os.path.expanduser("~/mm/spy1s/out"); M_FIRST, M_LAST = 577, 944
_src = open("fr_ft_v1.py").read(); FTH = hashlib.sha256(_src.encode()).hexdigest()[:16]; exec(_src[_src.index("def load_sec"):_src.index("def job")])
FROZEN, JUDGED = os.path.join(OUT, "scorecard2_frozen.json"), os.path.join(OUT, "scorecard2_judge.json")
LINES = ["s0", "s1", "s2", "s3", "s4", "s5", "s6", "v_turn", "v_pull", "v_cont", "tests", "meng", "spike", "mid15", "trend15", "t5_ok", "band_ok", "call", "wick", "mom", "rev"]
if MODE2 == "fit": Y0, Y1 = 20190101, 20201231
elif MODE2 == "judge": Y0, Y1 = 20220110, 20251119
else: raise SystemExit("FR_MODE2 must be fit or judge")
DAYS = [d for d in ALLD if Y0 <= d <= Y1 and os.path.exists(os.path.join(SEC, f"{d}.parquet"))]; assert DAYS                  # audit (Qwen 1)
NO_SEC = [d for d in ALLD if Y0 <= d <= Y1 and d not in set(DAYS)]
CH = hashlib.sha256(open(os.path.join(OUT, "cands.parquet"), "rb").read()).hexdigest()[:16]                                        # audit (Qwen 2)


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


CD = pd.read_parquet(os.path.join(OUT, "cands.parquet")); CD = CD[(CD["di"] >= Y0) & (CD["di"] <= Y1)]; CBY = {int(d): g for d, g in CD.groupby("di")}


def is_meng(o, c, j, side):
    if j < 1 or not all(np.isfinite(x) for x in (o[j], c[j], o[j - 1], c[j - 1])): return False
    if not (side * (c[j] - o[j]) > 0 and side * (c[j - 1] - o[j - 1]) < 0): return False
    if not (max(o[j], c[j]) >= max(o[j - 1], c[j - 1]) and min(o[j], c[j]) <= min(o[j - 1], c[j - 1])): return False
    return abs(c[j] - o[j]) >= 2 * abs(c[j - 1] - o[j - 1])


def job(args):
    d, = args; i = ROW[d]; day = Day(WORLD, d)
    try: sec = load_sec(d, i)
    except AssertionError: return [dict(di=d, bad_day=True)]                                                                       # audit (Qwen 1): reported, not silent
    o, h, l, c, v = day.o, day.h, day.l, day.c, day.v
    g = CBY.get(d); eng = {}
    if g is not None:
        for (m, side), gg in g.groupby(["m", "side"]):
            vd = set(gg["verdict"])
            eng[(int(m), int(side))] = dict(**{f"s{k}": float(gg[f"s{k}"].max()) for k in range(7)}, v_turn=int(bool(vd & {"recovery", "rejection"})),
                                            v_pull=int("pullback-hold" in vd), v_cont=int("continuation" in vd), tests=float(min(gg["tests"].max(), 5)) / 5.0)
    out = []
    for side in (1, -1):
        last = -100
        for m in range(M_FIRST, M_LAST + 1):
            j = m - 571
            if m - last < 10 or j < 6 or not np.isfinite(c[j]): continue                                                  # audit (Qwen 3): 09:36 onward
            me = is_meng(o, c, j, side); e = eng.get((m, side))
            if e is None and not me: continue
            zz = [side * (c[j] - M1[i, j]) / (2 * S1[i, j]) if np.isfinite(M1[i, j]) and S1[i, j] > 0 else np.nan]
            for tf in (5, 15):
                _, mid_, sd_ = band_at(tf, i, m); zz.append(side * (c[j] - mid_) / (2 * sd_) if np.isfinite(mid_) else np.nan)
            if not (np.isfinite(zz).all() and max(zz) <= 1): continue                                       # hard gate: not stretched
            last = m
            e = e or dict(**{f"s{k}": 0.0 for k in range(7)}, v_turn=0, v_pull=0, v_cont=0, tests=0.0)
            vm = np.nanmedian(v[max(0, j - 20):j]); c15, mid15, _ = band_at(15, i, m); t5, t15 = day.trend(5, m), day.trend(15, m); u_ = day.U(m)
            v1 = False
            if t5 == -side:
                for k in (j - 2, j - 1, j):
                    touched = (l[k] <= DN1[i, k] and c[k] >= DN1[i, k]) if side < 0 else (h[k] >= UP1[i, k] and c[k] <= UP1[i, k])
                    if touched and any((c[k2] >= M1[i, k2]) if side < 0 else (c[k2] <= M1[i, k2]) for k2 in range(k + 1, j + 1)): v1 = True; break
            wk = lambda k: ((min(o[k], c[k]) - l[k]) if side > 0 else (h[k] - max(o[k], c[k]))) >= abs(c[k] - o[k])
            e9, e20 = WORLD.e9[i, j], WORLD.e20[i, j]
            L = dict(e, meng=int(me), spike=int(np.isfinite(vm) and vm > 0 and v[j] >= 2 * vm), mid15=int(np.isfinite(c15) and side * (c15 - mid15) > 0),
                     trend15=int(t15 == side), t5_ok=int(t5 != -side), band_ok=int(not v1), call=int(side == 1), wick=int(wk(j) or wk(j - 1)),
                     mom=int(np.isfinite(e9) and np.isfinite(e20) and side * (e9 - e20) > 0),
                     rev=int(np.isfinite(u_) and np.isfinite(c[j - 6]) and np.isfinite(c[j - 1]) and side * (c[j - 1] - c[j - 6]) <= -0.5 * u_))
            ft, tm, why = first_touch(day, sec, m, side, 1.0)
            cw = cn = 0; rng = np.random.default_rng([d, m, (side + 1) // 2])                                             # audit (Qwen 5): seeded per candidate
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
    bt = sm[(bi := np.random.default_rng(22).integers(0, len(sm), (4000, len(sm))))].sum(1) / cn[bi].sum(1)
    return {"n": int(len(x)), "days": int(x["di"].nunique()), "share": float(w.mean()), "lb": float(np.percentile(bt, 2.5)),
            "by_year": {int(y): float((g_["ft"] > 0).mean()) for y, g_ in x.groupby(x["di"] // 10000)}}


def paired(a, bw):
    ea = a[a.ft != 0].assign(w=lambda z: (z.ft > 0).astype(float)).groupby("di")["w"].mean(); jj = ea.index.intersection(bw.dropna().index); dd = (ea[jj] - bw[jj]).to_numpy()
    if len(dd) < 2: return {"days": int(len(dd)), "insufficient": True}
    bi = np.random.default_rng(23).integers(0, len(dd), (4000, len(dd))); return {"days": int(len(dd)), "mean": float(dd.mean()), "lb": float(np.percentile(dd[bi].mean(1), 2.5))}


if __name__ == "__main__":
    if os.path.exists(JUDGED): raise SystemExit("refused: the judged run has already been made (write-once)")
    if MODE2 == "fit" and os.path.exists(FROZEN): raise SystemExit("refused: the fit is already frozen (write-once)")             # audit (Qwen 2)
    if MODE2 == "judge":
        if not os.path.exists(FROZEN): raise SystemExit("refused: no frozen weights")
        FZ = json.load(open(FROZEN))
        if FZ["script"] != SELF or FZ["engine"] != _h or FZ["ft"] != FTH or FZ["cands"] != CH: raise SystemExit("refused: script, engine or first-touch code changed since the fit")
    A = pd.DataFrame([x for r_ in run_pool(job, [(d,) for d in DAYS]) for x in r_])
    BAD = sorted(int(x) for x in A.loc[A.get("bad_day", pd.Series(False, index=A.index)).fillna(False).astype(bool), "di"]) if "bad_day" in A else []
    A = A[~A["di"].isin(BAD)].drop(columns=[c_ for c_ in ("bad_day",) if c_ in A]); USED = sorted(set(DAYS) - set(BAD))
    A.to_parquet(os.path.join(OUT, f"score2_{MODE2}.parquet"))
    if MODE2 == "fit":
        from sklearn.linear_model import LogisticRegression
        from sklearn.model_selection import GroupKFold
        Rz = A[A.ft != 0].reset_index(drop=True); X = Rz[LINES].to_numpy(float); y = (Rz.ft > 0).astype(int).to_numpy(); grp = Rz["di"].to_numpy()
        mu, sd = X.mean(0), X.std(0); sd[sd == 0] = 1.0; Xs = (X - mu) / sd
        cv, oof = {}, {}
        for C_ in (0.01, 0.1, 1.0):
            p = np.zeros(len(y))
            for tr, te in GroupKFold(5).split(X, y, grp):                                                                    # audit (Qwen 4): scaler inside each fold
                m_, s_ = X[tr].mean(0), X[tr].std(0); s_[s_ == 0] = 1.0
                p[te] = LogisticRegression(C=C_, max_iter=2000).fit((X[tr] - m_) / s_, y[tr]).predict_proba((X[te] - m_) / s_)[:, 1]
            cv[str(C_)] = float(-np.mean(y * np.log(np.clip(p, 1e-9, 1)) + (1 - y) * np.log(np.clip(1 - p, 1e-9, 1)))); oof[str(C_)] = p
        Cb = min(cv, key=cv.get); M_ = LogisticRegression(C=float(Cb), max_iter=2000).fit(Xs, y)
        Xa = (A[LINES].to_numpy(float) - mu) / sd; A["p"] = M_.predict_proba(Xa)[:, 1]
        cut, lo, c10 = [float(A["p"].quantile(q)) for q in (2 / 3, 1 / 3, 0.9)]
        if not cut > lo: raise SystemExit("ties: thirds overlap")
        Rz["oof"] = oof[Cb]; oc = float(Rz["oof"].quantile(2 / 3))
        FZ = {"lines": LINES, "mu": mu.tolist(), "sd": sd.tolist(), "coef": M_.coef_[0].tolist(), "intercept": float(M_.intercept_[0]), "C": float(Cb), "cv_logloss": cv,
              "cut_top_third": cut, "cut_bottom_third": lo, "cut_top_tenth": c10, "script": SELF, "engine": _h, "ft": FTH, "cands": CH, "days_used": len(USED), "days_no_seconds": NO_SEC, "days_bad_units": BAD, "fit_candidates": int(len(A)),
              "fit_per_day": float(len(A) / len(USED)), "why": {str(a): int(b) for a, b in A["why"].value_counts().items()}, "fit_top_third_in_sample": share(A[A.p >= cut]), "fit_top_third_cross_validated": share(Rz[Rz.oof >= oc]),
              "fit_all": share(A), "weights_readable": dict(zip(LINES, (M_.coef_[0] / sd).round(4).tolist()))}
        json.dump(FZ, open(FROZEN, "w"), indent=1, default=float); print(json.dumps(FZ, indent=1, default=float))
    else:
        Xa = (A[LINES].to_numpy(float) - np.array(FZ["mu"])) / np.array(FZ["sd"]); z = Xa @ np.array(FZ["coef"]) + FZ["intercept"]; A["p"] = 1 / (1 + np.exp(-z))
        top, bot = A[A.p >= FZ["cut_top_third"]], A[A.p <= FZ["cut_bottom_third"]]; assert not (set(top.index) & set(bot.index))
        g_ = top[top.ft != 0].groupby("di")[["ctl_w", "ctl_n"]].sum(); ctl = g_["ctl_w"] / g_["ctl_n"].where(g_["ctl_n"] > 0)
        bot_day = bot[bot.ft != 0].assign(w=lambda q: (q.ft > 0).astype(float)).groupby("di")["w"].mean()
        out = {"candidates": int(len(A)), "per_day": float(len(A) / len(USED)), "days_used": len(USED), "days_no_seconds": NO_SEC, "days_bad_units": BAD,
               "why": {str(a): int(b) for a, b in A["why"].value_counts().items()}, "top_third": share(top), "bottom_third": share(bot), "all": share(A),
               "top_tenth": share(A[A.p >= FZ["cut_top_tenth"]]), "top_minus_bottom": paired(top, bot_day), "top_minus_random": paired(top, ctl),
               "top_calls": share(top[top.side == 1]), "top_puts": share(top[top.side == -1]), "top_per_day": float(len(top) / len(USED)),
               "top_f5": float(top["f5"].mean()), "top_f15": float(top["f15"].mean()), "realised_shares": {"top": float(len(top) / len(A)), "bottom": float(len(bot) / len(A))}}
        dec = pd.qcut(A["p"].rank(method="first"), 10, labels=False); out["by_decile"] = {int(q): share(A[dec == q]).get("share") for q in range(10)}
        t = out["top_third"]; yrs = t.get("by_year", {}); npos = sum(1 for y_ in (2022, 2023, 2024, 2025) if yrs.get(y_, 0) > 0.5)
        out["pass"] = bool(not t.get("insufficient") and t["share"] > 0.5 and t["lb"] > 0.5 and npos >= 3 and out["top_minus_bottom"].get("lb", -1) > 0 and out["top_minus_random"].get("lb", -1) > 0)
        json.dump(out, open(JUDGED, "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
