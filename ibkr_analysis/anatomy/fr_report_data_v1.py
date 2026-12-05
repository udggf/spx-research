"""Report data for the full-read judged run (not part of the judged engine; reads its outputs only).
Per arm: exit reasons (re-derived with the engine's own rules), fixed-15-minute comparison, and chart data for the worst and best trades.
Usage on train2: python fr_report_data_v1.py   -> fr_out/report_data.json"""
import os, sys, json
sys.argv = ["x"]; os.environ["FR_MODE"] = "none"
src = open("fr_engine_train2_v1.py").read().split('if __name__ == "__main__":')[0]
exec(src)
WORLD = World(O0, H0, L0, C0, V0)
P = lambda x: round(float(x) / 1e4, 3)                                      # ticks -> dollars


def manage_reason(day, entry_m, side, stop, cut, score_fn, by_m):
    """Same rules and order as engine.manage, returning the reason too."""
    o, c, h, l = day.o, day.c, day.h, day.l; je = entry_m - 571 + 1
    px_in = o[je]; nb = np.flatnonzero(np.isfinite(c)); last_bar = 571 + int(nb[-1]); touched = set()
    for m in range(entry_m + 1, last_bar + 1):
        j = m - 571
        if not np.isfinite(c[j]): continue
        for zz in day.zones_at(m - 1, -side, kinds=("zone5", "zone1")):
            edge = zz["lo"] if side > 0 else zz["hi"]
            if (side > 0 and h[j] >= edge) or (side < 0 and l[j] <= edge): touched.add(round(edge, 6))
        reason = None
        if m % 5 == 0:
            c5 = day.w.c5[day.i, (m - 575) // 5]
            if np.isfinite(c5) and side * (c5 - stop) < 0: reason = "stop"
            elif touched and np.isfinite(c5) and any(side * (c5 - ed) < 0 for ed in touched): reason = "ceiling"
        if reason is None and m >= entry_m + HOLD: reason = "time"
        if reason is None and any(cd["side"] == -side and score_fn(cd) >= cut for cd in by_m.get(m, [])): reason = "opposite"
        if reason is None and m == last_bar: reason = "close"
        if reason:
            jx = j + 1; px_out = o[jx] if jx < 390 and np.isfinite(o[jx]) else c[j]
            return m, side * (px_out / px_in - 1.0) * 1e4, reason
    return None, None, None


def fixed_bp(day, m, side, k):
    je, jx = m - 571 + 1, m - 571 + 1 + k
    if jx >= 390 or not np.isfinite(day.o[jx]): return np.nan
    return side * (day.o[jx] / day.o[je] - 1.0) * 1e4


cal = json.load(open(os.path.join(OUT, "calib.json"))); B = json.load(open(os.path.join(OUT, "armB.json"))); beta = np.asarray(list(B["beta"].values()))
Cd = load_cands(); Cd = Cd[Cd["di"].map(JUDGE)]; cby = by_day(Cd)
rep = {}
for kind, cut in (("A", cal["c_A"]), ("B", B["cut_B"])):
    tr = pd.read_parquet(os.path.join(OUT, f"trades_{kind}_hold{HOLD}.parquet"))
    rows_out, charts = [], []
    for d, g in tr.groupby("di"):
        d = int(d); day = Day(WORLD, d); cs = from_rows(cby.get(d, []))
        if kind == "A": fn = clarity
        else:
            pr = feats(pd.DataFrame(cby[d])) @ beta
            for cd, p_ in zip(cs, pr): cd["pred"] = float(p_)
            fn = lambda cd: cd["pred"]
        bm = {}
        for cd in cs: bm.setdefault(cd["m"], []).append(cd)
        for t in g.itertuples():
            best = max(bm[int(t.m)], key=fn)
            xm, bp, why = manage_reason(day, int(t.m), int(t.side), best["stop"], cut, fn, bm)
            rows_out.append(dict(di=d, m=int(t.m), side=int(t.side), bp=float(t.bp), bp_check=float(bp) if bp is not None else None, reason=why,
                                 hold=int(t.exit_m - t.m), f5=fixed_bp(day, int(t.m), int(t.side), 5), f15=fixed_bp(day, int(t.m), int(t.side), 15),
                                 f30=fixed_bp(day, int(t.m), int(t.side), 30), stop_dist_bp=float(abs(day.o[int(t.m) - 570] - best["stop"]) / day.o[int(t.m) - 570] * 1e4)))
    R = pd.DataFrame(rows_out)
    rep[kind] = {"n": int(len(R)), "bp_check_max_abs_diff": float((R["bp"] - R["bp_check"]).abs().max()),
                 "by_reason": {k: {"n": int(len(x)), "mean_bp": float(x["bp"].mean()), "mean_hold": float(x["hold"].mean())} for k, x in R.groupby("reason")},
                 "fixed_hold_bp": {k: float(R[k].mean()) for k in ("f5", "f15", "f30")}, "actual_bp": float(R["bp"].mean()),
                 "stop_dist_bp_median": float(R["stop_dist_bp"].median()), "win": float((R["bp"] > 0).mean()),
                 "loss_tail": {"p5": float(R["bp"].quantile(0.05)), "p1": float(R["bp"].quantile(0.01)), "worst": float(R["bp"].min())}}
    R.to_parquet(os.path.join(OUT, f"report_rows_{kind}.parquet"))
    pick = pd.concat([R.nsmallest(12 if kind == "A" else 6, "bp").assign(group="worst"), R.nlargest(4 if kind == "A" else 2, "bp").assign(group="best")])
    tri = tr.set_index(["di", "m"])
    for p in pick.itertuples():
        day = Day(WORLD, int(p.di)); t = tri.loc[(p.di, p.m)]; xm = int(t["exit_m"]); last = min(959, xm + 20)
        zones = []
        for s_ in (1, -1):
            for zz in day.zones_at(int(p.m), s_, kinds=("zone5", "zone1", "swing", "dayext")):
                zones.append(dict(side=s_, kind=zz["kind"], lo=P(zz["lo"]), hi=P(zz["hi"]), n=int(zz["n"])))
        bars = [[571 + j, P(day.o[j]), P(day.h[j]), P(day.l[j]), P(day.c[j]), int(day.v[j]) if np.isfinite(day.v[j]) else 0] for j in range(last - 571 + 1) if np.isfinite(day.c[j])]
        sw5 = [[int(x[0]), x[1], P(x[2])] for x in day.swings[5] if x[0] <= p.m]
        charts.append(dict(arm=kind, group=p.group, d=int(p.di), m=int(p.m), exit_m=xm, side=int(p.side), bp=round(float(p.bp), 1), reason=p.reason,
                           f15=round(float(p.f15), 1) if np.isfinite(p.f15) else None, tf=int(t["tf"]), verdict=t["verdict"], score=round(float(t["score"]), 3),
                           trend=[int(t["t1"]), int(t["t5"]), int(t["t15"])], tests=int(t["tests"]), s=[round(float(t[f"s{k}"]), 2) for k in range(7)],
                           u=P(day.U(int(p.m))), zones=zones, sw5=sw5, bars=bars))
    rep[kind]["charts"] = charts
json.dump(rep, open(os.path.join(OUT, "report_data.json"), "w"), default=float)
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "charts"} for k, v in rep.items()}, indent=1, default=float))
