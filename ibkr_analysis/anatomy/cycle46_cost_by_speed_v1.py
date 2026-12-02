"""Cycle 46 (design: CYCLE_LOG_0dte_v1.md, "Cycle 46 design"; committed to git BEFORE the first run). Pure market data, train2, free.
A measurement, no signal: what a 15-minute and a 60-minute at-the-money SPX option trade costs against the size of the move, by how fast
the market is moving. Sessions 2 May 2022 - 30 Apr 2026 only (later files are never opened).
  index level   from the options themselves: put-call parity, median over the five strikes nearest the money, each minute and expiry
  trade         at the strike where call and put mids are closest: buy at the ask, sell the same contract at the bid after the hold;
                an empty bid is $0; commission $2.60 a contract round trip (0.026 index points); 0DTE and next-session expiry
  speed         root mean square of the one-minute changes of the 0DTE index level over the last 30 minutes (at least 10), ranked against
                all decision points of the previous 60 sessions (ABS); the same after dividing by the usual speed at that clock time (REL)
  right side    the call if the level rose over the hold, the put if it fell.  W / L = average change in mid of the right / wrong side
  p*            (cost - L) / (W - L) = the hit rate that breaks even;  cost = half spread in + half spread out + commission (both sides averaged)
Reading rule (0DTE, 15 minutes, ABS): FALLS if p* of the fastest fifth is >= 2.0 points below the middle (tenths 4-7) in both halves and
in at least two of three parts of the day; RISES if >= 2.0 above in both halves; else FLAT.
Usage (train2):  nice -n 12 ~/mm/venv/bin/python cycle46_cost_by_speed_v1.py run      |  ... check   (parity level against the SPX close)"""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd

H = os.path.expanduser("~"); NY = "America/New_York"; HERE = os.path.dirname(os.path.abspath(__file__)); FIRST, LAST = "2022-05-02", "2026-04-30"
FILES = {}
for sub in ("friend2_spx", "friend_spx"):
    for f in glob.glob(os.path.join(H, "mm", "gex", sub, "*.cbbo.parquet")):
        if FIRST <= os.path.basename(f)[:10] <= LAST: FILES[os.path.basename(f)[:10]] = f
DAYS = sorted(FILES); ALLD = sorted({os.path.basename(f)[:10] for sub in ("friend2_spx", "friend_spx") for f in glob.glob(os.path.join(H, "mm", "gex", sub, "*.cbbo.parquet"))}); osi = lambda d: d[2:4] + d[5:7] + d[8:10]                # noqa: E731
HALF = {"2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28", "2025-12-24"}
M0, M1 = 571, 964; NM = M1 - M0 + 1; COMM = 0.026; HOLDS = (15, 60); GRID = list(range(585, 931, 15))
COLS = ["date", "t", "exp", "hold", "F", "dF", "askC", "askP", "hsC", "hsP", "dmC", "dmP", "netC", "netP", "rv", "pn"]


def grid(Qe):
    Ks = np.sort(Qe.K.unique()); ki = np.searchsorted(Ks, Qe.K.to_numpy()); mi = Qe.qm.to_numpy() - M0; g = {}
    for cp in "CP":
        m = (Qe.cp == cp).to_numpy(); B = np.full((NM, len(Ks)), np.nan); A = B.copy()
        B[mi[m], ki[m]] = Qe.bid.to_numpy()[m]; A[mi[m], ki[m]] = Qe.ask.to_numpy()[m]; g[cp] = (B, A)
    MC, MP = (g["C"][0] + g["C"][1]) / 2, (g["P"][0] + g["P"][1]) / 2; D = np.abs(MC - MP); F = np.full(NM, np.nan); K0 = np.full(NM, -1); PN = np.full(NM, np.nan)
    for i in range(NM):
        if np.isfinite(D[i]).any():
            k = int(np.nanargmin(D[i])); lo, hi = max(0, k - 2), min(len(Ks), k + 3)
            v = Ks[lo:hi] + MC[i, lo:hi] - MP[i, lo:hi]; F[i] = np.nanmedian(v); K0[i] = k; PN[i] = np.nanstd(v) / F[i]     # PN: disagreement of the five parity levels (quote noise)
    return dict(g=g, MC=MC, MP=MP, F=F, K0=K0, PN=PN)


def one(d):
    Q = pd.read_parquet(FILES[d], columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]).rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"})
    s = Q.symbol.astype(str); t = Q.ts_recv.dt.tz_convert(NY); Q["qm"] = (t.dt.hour * 60 + t.dt.minute).astype(int); Q["bid"] = np.nan_to_num(Q.bid.to_numpy(float), nan=0.0)
    keep = (s.str[:6].str.strip() == "SPXW") & (Q.ask > 0) & (Q.bid >= 0) & (Q.bid <= Q.ask) & (Q.qm >= M0) & (Q.qm <= M1); Q = Q[keep].copy(); s = s[keep]
    Q["exp"] = s.str[6:12]; Q["cp"] = s.str[12]; Q["K"] = s.str[13:21].astype(int) / 1000; Q = Q.drop_duplicates(["exp", "cp", "K", "qm"], keep="last")
    cnt = dict(points=0, no_expiry=0, no_level=0, no_entry=0, no_exit=0, flat=0, days_without_any_expiry=0); exps = set(Q.exp.unique()); n_ = ALLD.index(d) + 1
    nxt = ALLD[n_] if n_ < len(ALLD) and (pd.Timestamp(ALLD[n_]) - pd.Timestamp(d)).days <= 5 else None                # "1DTE" = the expiry of the NEXT SESSION, nothing else
    S = {e: grid(Q[Q.exp == x]) for e, x in ((0, osi(d)), (1, osi(nxt) if nxt else None)) if x in exps}
    if not S: cnt["days_without_any_expiry"] = 1; return [], [], cnt
    SP = S[0] if 0 in S else S[1]; close = 780 if d in HALF else 960            # speed from the 0DTE level (the next-session level on a day with no 0DTE expiry)
    with np.errstate(all="ignore"):
        r = np.diff(np.log(SP["F"]), prepend=np.nan)
    rows, drops = [], []
    for tm in GRID:
        i = tm - M0; w = r[max(1, i - 29):i + 1]; w = w[np.isfinite(w)]; rv = float(np.sqrt(np.mean(w ** 2))) if len(w) >= 10 else np.nan; pn = SP["PN"][i]
        for h in HOLDS:
            if tm + h > close - 5: continue
            for e in (0, 1):
                cnt["points"] += 1
                if e not in S: cnt["no_expiry"] += 1; continue
                X = S[e]; j = i + h; k = X["K0"][i]; why = None
                (BC, AC), (BP, AP) = X["g"]["C"], X["g"]["P"]
                if k < 0 or not np.isfinite(X["F"][i]) or not np.isfinite(X["F"][j]) or not np.isfinite(rv): why = "no_level"
                elif not (np.isfinite(AC[i, k]) and np.isfinite(AP[i, k])): why = "no_entry"
                elif not (np.isfinite(AC[j, k]) and np.isfinite(AP[j, k])): why = "no_exit"                  # no usable quote row at the exit minute: dropped and counted by speed tenth
                if why: cnt[why] += 1; drops.append((d, tm, e, h, rv, why)); continue
                mc0, mp0, mc1, mp1 = X["MC"][i, k], X["MP"][i, k], X["MC"][j, k], X["MP"][j, k]; dF = X["F"][j] - X["F"][i]
                if dF == 0: cnt["flat"] += 1
                rows.append((d, tm, e, h, X["F"][i], dF, AC[i, k], AP[i, k], (AC[i, k] - mc0) + (mc1 - BC[j, k]), (AP[i, k] - mp0) + (mp1 - BP[j, k]), mc1 - mc0, mp1 - mp0,
                             BC[j, k] - AC[i, k] - COMM, BP[j, k] - AP[i, k] - COMM, rv, pn))
    return rows, drops, cnt


def stats(G):
    if len(G) < 30: return dict(n=int(len(G)))
    up, dn = (G.dF > 0).to_numpy(), (G.dF < 0).to_numpy(); mv = up | dn
    W = float(np.where(up, G.dmC, G.dmP)[mv].mean()); L = float(np.where(up, G.dmP, G.dmC)[mv].mean()); cost = float(((G.hsC + G.hsP) / 2).to_numpy()[mv].mean()) + COMM
    R = float(np.where(up, G.netC, G.netP)[mv].mean()); X = float(np.where(up, G.netP, G.netC)[mv].mean()); prem = float(((G.askC + G.askP) / 2).mean()); am = float((G.dF.abs() / G.F).mean())
    return dict(n=int(len(G)), days=int(G.date.nunique()), premium_pts=round(prem, 2), cost_pts=round(cost, 3), cost_pct_of_premium=round(cost / prem * 100, 2), abs_move_pct=round(am * 100, 4),
                abs_move_spy_cents=round(am * 68000, 1), W=round(W, 3), L=round(L, 3), p_star=round((cost - L) / (W - L) * 100, 2), p_star_exact=round(-X / (R - X) * 100, 2),
                spread_part_pts=round(cost / (W - L) * 100, 2), decay_part_pts=round(-(W + L) / 2 / (W - L) * 100, 2), parity_noise_over_speed=round(float(G.pn.mean() / G.rv.mean()), 3))


def pstar(G):
    up, dn = (G.dF > 0).to_numpy(), (G.dF < 0).to_numpy(); mv = up | dn
    if mv.sum() < 30: return np.nan
    W = np.where(up, G.dmC, G.dmP)[mv].mean(); L = np.where(up, G.dmP, G.dmC)[mv].mean(); return float(((G.hsC + G.hsP).to_numpy()[mv].mean() / 2 + COMM - L) / (W - L) * 100)


def gap(G, col="abs10"):
    """p* of the fastest fifth minus p* of the middle (tenths 4-7), in points"""
    a, b = pstar(G[G[col] >= 9]), pstar(G[(G[col] >= 4) & (G[col] <= 7)]); return (round(a - b, 2) if np.isfinite(a) and np.isfinite(b) else None), int((G[col] >= 9).sum()), int(((G[col] >= 4) & (G[col] <= 7)).sum())


def tenths(P):
    """causal ranks: each decision point against all decision points of the previous 60 sessions"""
    days = np.array(sorted(P.date.unique()))
    piv = P.pivot(index="date", columns="t", values="rv").reindex(days); usual = piv.rolling(60, min_periods=60).median().shift(1)   # usual speed at each clock time: median of the previous 60 sessions
    rel = (piv / usual).stack().rename("rel").reset_index(); P = P.merge(rel, on=["date", "t"], how="left")
    for col, src in (("abs10", "rv"), ("rel10", "rel")):
        vals = {d: g[src].dropna().to_numpy() for d, g in P.groupby("date")}; res = np.full(len(P), np.nan); pos = {d: i for i, d in enumerate(days)}; ix = P.groupby("date").indices
        for d in days:
            i = pos[d]
            if i < 60: continue
            ref = np.sort(np.concatenate([vals[x] for x in days[i - 60:i]]))
            if len(ref) < 1380: continue                                    # about 57 full sessions of values (24 a session): the time-adjusted rank waits for its own 60 sessions
            v = P[src].to_numpy()[ix[d]]; res[ix[d]] = np.where(np.isfinite(v), np.minimum(np.searchsorted(ref, v, side="left") * 10 // len(ref), 9) + 1, np.nan)
        P[col] = res
    return P


def run():
    with Pool(2) as p: R = p.map(one, DAYS, chunksize=4)
    A = pd.DataFrame([x for rows, _, _ in R for x in rows], columns=COLS); cnt = {k: int(sum(c[k] for _, _, c in R)) for k in R[0][2]}
    Dp = pd.DataFrame([x for _, dr, _ in R for x in dr], columns=["date", "t", "exp", "hold", "rv", "why"])
    P = pd.concat([A[["date", "t", "rv"]], Dp[["date", "t", "rv"]]], ignore_index=True).dropna().drop_duplicates(["date", "t"]); P = tenths(P.sort_values(["date", "t"]).reset_index(drop=True))
    A = A.merge(P[["date", "t", "rel", "abs10", "rel10"]], on=["date", "t"], how="left"); Dp = Dp.merge(P[["date", "t", "abs10"]], on=["date", "t"], how="left")
    vx = pd.read_csv(os.path.join(H, "mm", "conf_v1", "c37", "data", "VIX_daily.csv")); vx["date"] = vx.date.astype(str).str[:10]; prev = dict(zip(vx.date.iloc[1:], vx.close.iloc[:-1]))
    A["vixb"] = np.digitize(A.date.map(prev).to_numpy(float), [14, 17, 20, 25]); A.loc[A.date.map(prev).isna(), "vixb"] = -1
    A["part"] = np.where(A.t < 660, "before 11:00", np.where(A.t < 840, "11:00-14:00", "after 14:00")); A["half"] = np.where(A.date < "2024-05-01", "May 2022 - Apr 2024", "May 2024 - Apr 2026")
    A.to_parquet(os.path.join(HERE, "cycle46_points_v1.parquet"), index=False)
    res = dict(setup=dict(sessions=len(DAYS), first=DAYS[0], last=DAYS[-1], counts=cnt, rows=int(len(A)), rows_with_tenth=int(A.abs10.notna().sum())), tables={})
    for e, en in ((0, "0DTE"), (1, "1DTE")):
        for h in HOLDS:
            G = A[(A.exp == e) & (A.hold == h)]; key = f"{en} {h}m"; T = dict(all=stats(G))
            T["by_speed_tenth"] = {int(k): stats(g) for k, g in G[G.abs10.notna()].groupby("abs10")}
            T["by_speed_tenth_time_adjusted"] = {int(k): stats(g) for k, g in G[G.rel10.notna()].groupby("rel10")}
            T["by_prev_day_vix"] = {("under 14", "14-17", "17-20", "20-25", "25 and over")[int(k)]: stats(g) for k, g in G[G.vixb >= 0].groupby("vixb")}
            T["by_part_of_day"] = {k: stats(g) for k, g in G.groupby("part")}
            dg = Dp[(Dp.exp == e) & (Dp.hold == h) & Dp.abs10.notna()]; kept = G[G.abs10.notna()].groupby("abs10").size()
            T["dropped_by_speed_tenth_pct"] = {int(k): {w: round(float(((dg.abs10 == k) & (dg.why == w)).sum() / (kept.get(k, 0) + (dg.abs10 == k).sum()) * 100), 2) for w in ("no_entry", "no_exit")} for k in sorted(kept.index)}
            T["fastest_fifth_minus_middle_pts"] = dict(all=gap(G), by_half={k: gap(g) for k, g in G.groupby("half")}, by_part={k: gap(g) for k, g in G.groupby("part")}, time_adjusted=gap(G, "rel10"))
            res["tables"][key] = T; print(key, json.dumps(T["fastest_fifth_minus_middle_pts"]), flush=True)
    G = A[(A.exp == 0) & (A.hold == 15) & A.abs10.notna()]; rng = np.random.default_rng(20261202); dl = np.array(sorted(G.date.unique())); byd = {d: g for d, g in G.groupby("date")}; bs = []
    for _ in range(500):
        bs.append(gap(pd.concat([byd[d] for d in rng.choice(dl, len(dl))], ignore_index=True))[0])
    bs = np.array([x for x in bs if x is not None], float); g = res["tables"]["0DTE 15m"]["fastest_fifth_minus_middle_pts"]
    hv = [v[0] for v in g["by_half"].values()]; pv = [v[0] for v in g["by_part"].values() if v[0] is not None]
    falls = all(v is not None and v <= -2.0 for v in hv) and sum(v <= -2.0 for v in pv) >= 2; rises = all(v is not None and v >= 2.0 for v in hv)
    res["primary"] = dict(cell="0DTE 15m", gap_pts=g["all"][0], by_half=g["by_half"], by_part=g["by_part"], range_90pct=[round(float(np.percentile(bs, 5)), 2), round(float(np.percentile(bs, 95)), 2)],
                          verdict="FALLS" if falls else "RISES" if rises else "FLAT")
    print(json.dumps(res["primary"]), cnt); json.dump(res, open(os.path.join(HERE, "cycle46_results_v1.json"), "w"), indent=1)


def check():
    """the parity level at 16:00 against the SPX close on 20 spread-out sessions (free Yahoo daily download, generic client)"""
    sys.path.insert(0, f"{H}/fwdD"); import fwd_dipbuy_tracker_v1 as fd
    y, _ = fd.yahoo_daily("%5EGSPC", "2022-04-01"); cl = dict(zip(y.date.astype(str).str[:10], y.close)); out = []
    for d in DAYS[::max(1, len(DAYS) // 20)][:20]:
        Q = pd.read_parquet(FILES[d], columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]).rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"})
        s = Q.symbol.astype(str); t = Q.ts_recv.dt.tz_convert(NY); Q["qm"] = (t.dt.hour * 60 + t.dt.minute).astype(int); Q["bid"] = np.nan_to_num(Q.bid.to_numpy(float), nan=0.0)
        keep = (s.str[:6].str.strip() == "SPXW") & (Q.ask > 0) & (Q.bid <= Q.ask) & (Q.qm >= M0) & (Q.qm <= M1) & (s.str[6:12] == osi(d)); Q = Q[keep].copy(); s = s[keep]
        Q["exp"] = s.str[6:12]; Q["cp"] = s.str[12]; Q["K"] = s.str[13:21].astype(int) / 1000; Q = Q.drop_duplicates(["exp", "cp", "K", "qm"], keep="last"); F = grid(Q)["F"]
        tm = (780 if d in HALF else 960) - 1 - M0; out.append((d, round(float(F[tm]), 2), round(float(cl.get(d, np.nan)), 2), round(float((F[tm] / cl.get(d, np.nan) - 1) * 100), 3)))
        print(out[-1], flush=True)
    print("largest |difference| %:", max(abs(x[3]) for x in out if np.isfinite(x[3])))


if __name__ == "__main__":
    {"run": run, "check": check}[sys.argv[1]]()
