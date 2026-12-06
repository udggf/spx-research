"""First-touch direction of full-read arm A entries, 2019-2020 (PREREG_2026-12-06_first-touch-direction_v1.md, part 1). Engine unchanged."""
import os, sys, json, hashlib
sys.argv = ["x"]; os.environ["FR_MODE"] = "none"
exec(open("fr_engine_train2_v1.py").read().split('if __name__ == "__main__":')[0])
_h = hashlib.sha256(open("fr_engine_train2_v1.py", "rb").read()).hexdigest()[:16]; assert _h == "059c7ca342e2c470", _h
WORLD = World(O0, H0, L0, C0, V0)
SEC = os.path.expanduser("~/mm/spy1s/out"); KS = (1.0, 0.5, 2.0); M_FIRST, M_LAST = 577, 945
T = pd.read_parquet(os.path.join(OUT, "exit_trades_2019_2020.parquet")); assert T["di"].min() >= 20190101 and T["di"].max() <= 20201231 and len(T) == 1200


def load_sec(d, i):
    p = os.path.join(SEC, f"{d}.parquet")
    if not os.path.exists(p): return None
    x = pd.read_parquet(p); assert str(x["ts"].dt.tz) == "America/New_York"
    sod = (x["ts"].dt.hour * 3600 + x["ts"].dt.minute * 60 + x["ts"].dt.second).to_numpy(); c = np.round(x["c"].to_numpy(float) * 1e4)
    j = sod // 60 + 1 - 571; ok = (j >= 0) & (j < 390); sod, c, j = sod[ok], c[ok], j[ok]
    keep = np.isfinite(c) & np.isfinite(L0[i, j]) & (c >= L0[i, j] - 200) & (c <= H0[i, j] + 200)
    if keep.any(): assert abs(np.nanmedian(c[keep]) / np.nanmedian(C0[i]) - 1) < 0.01            # audit (Qwen 1): same price units as the engine
    return sod[keep], c[keep]


def first_touch(day, sec, m, side, k):
    """+1 favourable line first, -1 adverse first, 0 neither / unresolved; and minutes to the touch."""
    o, h, l = day.o, day.h, day.l; je = m - 571 + 1; u = day.U(m)
    if je >= 390 or not np.isfinite(o[je]) or not np.isfinite(u) or u <= 0: return 0, np.nan, "none"
    e = o[je]; up, dn = e + k * u, e - k * u
    hh, ll = np.nan_to_num(h[je:], nan=-np.inf), np.nan_to_num(l[je:], nan=np.inf)
    a_up = np.flatnonzero(hh >= up); a_dn = np.flatnonzero(ll <= dn)
    iu = a_up[0] if len(a_up) else 10 ** 6; idn = a_dn[0] if len(a_dn) else 10 ** 6
    if iu == idn == 10 ** 6: return 0, np.nan, "none"
    if iu != idn: first_up = iu < idn; t = min(iu, idn)
    else:                                                                                     # both lines inside one minute: resolve with seconds
        t = iu
        if sec is None: return 0, np.nan, "tie_no_seconds"
        sod, c = sec; bar_m = je + t + 571; a, b = np.searchsorted(sod, (bar_m - 1) * 60), np.searchsorted(sod, bar_m * 60)
        cc = c[a:b]; hit = np.flatnonzero((cc >= up) | (cc <= dn))
        if not len(hit): return 0, np.nan, "tie_no_second_beyond"
        first_up = cc[hit[0]] >= up
    return (1 if (first_up == (side > 0)) else -1), float(t + 1), ("tie_resolved" if iu == idn else "clean")


def job(args):
    d, rows = args; i = ROW[d]; day = Day(WORLD, d); sec = load_sec(d, i); rng = np.random.default_rng(d); out, ctl = [], []
    for r_ in rows:
        m, side = int(r_["m"]), int(r_["side"]); rec = dict(di=d, m=m, side=side)
        for k in KS: rec[f"ft{k}"], rec[f"tm{k}"], rec[f"why{k}"] = first_touch(day, sec, m, side, k)
        out.append(rec)
        for mm in rng.integers(M_FIRST, M_LAST + 1, 20):
            cr = dict(di=d, side=side)
            for k in KS: cr[f"ft{k}"] = first_touch(day, sec, int(mm), side, k)[0]
            ctl.append(cr)
    return out, ctl


def share(x, col):
    x = x[x[col] != 0]
    if len(x) < 20: return {"n": int(len(x)), "insufficient": True}
    w = (x[col] > 0).astype(float); g = x.assign(w=w).groupby("di")["w"]; sm, cn = g.sum().to_numpy(), g.count().to_numpy()
    bt = sm[(bi := np.random.default_rng(14).integers(0, len(sm), (4000, len(sm))))].sum(1) / cn[bi].sum(1)
    yr = lambda q: float((x[q][col] > 0).mean()) if q.any() else float("nan")
    return {"n": int(len(x)), "days": int(x["di"].nunique()), "share": float(w.mean()), "lb": float(np.percentile(bt, 2.5)),
            "y2019": yr(x["di"] < 20200101), "y2020": yr(x["di"] >= 20200101)}


if __name__ == "__main__":
    res = run_pool(job, [(int(d), g.to_dict("records")) for d, g in T.groupby("di")])
    E = pd.DataFrame([x for r_ in res for x in r_[0]]); R = pd.DataFrame([x for r_ in res for x in r_[1]])
    E.to_parquet(os.path.join(OUT, "ft_trades_2019_2020.parquet"))
    out = {"trades": int(len(E))}
    for k in KS:
        c = f"ft{k}"; out[f"k{k}"] = {"entries": share(E, c), "control": share(R, c), "unresolved_share": float((E[c] == 0).mean()), "why_counts": {str(a): int(b) for a, b in E[f"why{k}"].value_counts().items()},
                                      "mean_minutes_to_touch": float(E.loc[E[c] != 0, f"tm{k}"].mean()),
                                      "by_side": {str(s): share(g, c) for s, g in E.groupby("side")}}
    c = "ft1.0"; ea = E[E[c] != 0].assign(w=lambda z: (z[c] > 0).astype(float)).groupby("di")["w"].mean()
    ra = R[R[c] != 0].assign(w=lambda z: (z[c] > 0).astype(float)).groupby("di")["w"].mean(); jj = ea.index.intersection(ra.index); dd = (ea[jj] - ra[jj]).to_numpy()
    bi = np.random.default_rng(15).integers(0, len(dd), (4000, len(dd))); out["paired_entries_minus_control_k1"] = {"days": int(len(dd)), "mean": float(dd.mean()), "lb": float(np.percentile(dd[bi].mean(1), 2.5))}
    V = pd.read_parquet(os.path.join(OUT, "veto_trades_2019_2020.parquet"))[["di", "m", "side", "veto"]]; assert not V.duplicated(["di", "m", "side"]).any()
    EV = E.merge(V, on=["di", "m", "side"], how="left"); assert len(EV) == len(E) and EV["veto"].notna().all()                    # audit (Qwen 2)
    out["k1_kept_by_owner_checks"] = share(EV[EV["veto"] == False], c); out["k1_vetoed_by_owner_checks"] = share(EV[EV["veto"] == True], c)   # noqa: E712
    s = out["k1.0"]["entries"]; p = out["paired_entries_minus_control_k1"]
    if s.get("insufficient"): raise SystemExit("too few resolved entries to score")                                                  # audit (Qwen 3)
    out["pass"] = bool(s.get("share", 0) > 0.5 and s.get("lb", 0) > 0.5 and s.get("y2019", 0) > 0.5 and s.get("y2020", 0) > 0.5 and p["lb"] > 0)
    json.dump(out, open(os.path.join(OUT, "ft_2019_2020.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
