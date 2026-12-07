#!/usr/bin/env python3
"""PREREG_2026-12-07_up-signal-2017-2018-open-check_v1.md. Modes:
  bars          : the 2016-2023 SPY minute file (read only up to 22 Dec 2020), relabelled to the END of each minute, written as monthly files in the
                  layout of the moomoo folder under sfz/root_overlap (Nov 2018 - 22 Dec 2020) and sfz/root_early (Oct 2016 - Dec 2018)
  prep overlap | prep early : the UNCHANGED feature code ag_a12_prep_train2_v1.py with four replacements (bar folder, months, target days, output)
  check         : the reviewed trade chain (sft_train2_v1.trades(), unchanged) on the rebuilt inputs against the reviewed inputs, 2019-2020
  read          : ONE read of 2017-2018 as single SPY same-day options (needs a passed check). Writes sfz_result_v1.json and sfz_trades_v1.csv.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sfz_train2_v1.py <mode>"""
import glob, json, os, sys
MODE = sys.argv[1] if (__name__ == "__main__" and len(sys.argv) > 1) else ""; KIND = sys.argv[2] if (__name__ == "__main__" and len(sys.argv) > 2) else ""   # read before sft resets sys.argv
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfo_train2_v1 as O                                                       # reviewed: st(), HALF-style handling, KG
import sfc_train2_v1 as C                                                       # reviewed: COMM (SPY); its FILES is replaced below
import sfy_train2_v1 as Y                                                       # reviewed: one() (single SPY options of one trade), bucket(), lab()
HOME = os.path.expanduser("~"); Z = os.path.join(HERE, "sfz"); PANEL = os.path.join(HOME, "mm", "in", "spy_1m_2016_2023_panel.parquet"); LASTREAD = "2020-12-22"
SPAN = {"overlap": ("2018-11-01", "2020-12-22"), "early": ("2016-10-03", "2018-12-31")}; ROOT = {k: os.path.join(Z, "root_" + k) for k in SPAN}; NPZ = {k: os.path.join(Z, "a12_%s.npz" % k) for k in SPAN}
TARGET = {"overlap": ("2018-12-03", "2020-12-22"), "early": ("2017-01-03", "2018-12-31")}
CHECK = os.path.join(HERE, "sfz_check_v1.json"); RES = os.path.join(HERE, "sfz_result_v1.json"); FIRST, LAST = "2017-01-03", "2018-12-31"
HALF = {"2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24"}
FILES = {os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(HOME, "mm", "in", "opra_0dte", "*.parquet")) if FIRST <= os.path.basename(f)[:10] <= LAST}
C.FILES = FILES                                                                 # after the sfy import: I.load("SPY", ...) reads the 2017-2018 option files only


def bars():
    real = os.path.join(HOME, "mm", "in", "moomoo", "1m")
    for kind, (lo, hi) in SPAN.items():
        assert hi <= LASTREAD
        P = pd.read_parquet(PANEL, engine="pyarrow", filters=[("d", ">=", lo), ("d", "<=", hi)]); assert len(P) and P.d.max() <= hi <= LASTREAD and P.d.min() >= lo
        me = P.m.to_numpy(int) + 1                                              # the file labels a bar by its first minute; moomoo by its last
        P["time_key"] = P.d + " " + pd.Series(me // 60, index=P.index).astype(str).str.zfill(2) + ":" + pd.Series(me % 60, index=P.index).astype(str).str.zfill(2) + ":00"
        d = os.path.join(ROOT[kind], "in", "moomoo", "1m", "SPY"); os.makedirs(d, exist_ok=True)
        for mth, g in P.groupby(P.d.str[:7]): g[["time_key", "open", "high", "low", "close", "volume"]].to_parquet(os.path.join(d, mth + ".parquet"), index=False)
        for tk in ("QQQ", "IWM"):
            t = os.path.join(ROOT[kind], "in", "moomoo", "1m", tk); os.makedirs(t, exist_ok=True)
            for f in sorted(glob.glob(os.path.join(d, "*.parquet"))):
                src = os.path.join(real, tk, os.path.basename(f)) if kind == "overlap" else f      # early: no QQQ / IWM bars exist; SPY stands in so the day is not skipped, and gate E is NOT used
                assert os.path.exists(src), src
                if not os.path.lexists(os.path.join(t, os.path.basename(f))): os.symlink(src, os.path.join(t, os.path.basename(f)))
        print(kind, "bars", len(P), P.d.min(), P.d.max(), "months", P.d.str[:7].nunique(), flush=True)


def prep(kind):
    src = open(os.path.join(HERE, "ag_a12_prep_train2_v1.py")).read(); (m0, m1), (t0, t1) = (SPAN[kind][0][:7], SPAN[kind][1][:7]), TARGET[kind]

    def rep(a, b):
        nonlocal src
        assert src.count(a) == 1, "replacement target not found exactly once: " + a
        src = src.replace(a, b)
    rep('M1_DIR = os.path.join(MM, "in", "moomoo", "1m", "SPY")', "M1_DIR = %r" % os.path.join(ROOT[kind], "in", "moomoo", "1m", "SPY"))
    rep('mfiles = [f for f in mfiles if "2018-11" <= os.path.basename(f)[:7] <= "2026-04"]', 'mfiles = [f for f in mfiles if "%s" <= os.path.basename(f)[:7] <= "%s"]' % (m0, m1))
    rep('target_days = [d for d in valid_dates if "2018-12-03" <= d < CUTOFF_SEALED]', 'target_days = [d for d in valid_dates if "%s" <= d <= "%s"]' % (t0, t1))
    rep('npz_p = os.path.join(OUT_DIR, "ag_a12_dataset.npz")', "npz_p = %r" % NPZ[kind])
    gen = os.path.join(Z, "_prep_%s_generated.py" % kind); open(gen, "w").write(src); os.execv(sys.executable, [sys.executable, "-I", gen])


def chain(kind, lo, hi, m0, m1, blo):
    """The reviewed trades() on rebuilt inputs: its three data locations are pointed at sfz/ (feature file, bar root); the code is not changed."""
    import sft_train2_v1 as S
    old = (S.G["OLD"], S.G["MM"], S.MM); S.G["OLD"], S.G["MM"], S.MM = NPZ[kind], ROOT[kind], ROOT[kind]
    try: T, sk = S.trades(lo, hi, m0, m1, blo)
    finally: S.G["OLD"], S.G["MM"], S.MM = old
    return T.copy(), sk


def f3(T): return (T.A.astype(int) + T.C.astype(int) + T.D.astype(int)) >= 2      # frozen without gate E


def check():
    assert not os.path.exists(CHECK), "the overlap check has been run"
    import sft_train2_v1 as S
    args = (20190102, 20201222, "2018-11", "2020-12", 20181101); R, skr = S.trades(*args); N, skn = chain("overlap", *args)
    key = lambda T: set(zip(T.d.astype(int), T.t0.astype(int), T.s.astype(int)))   # noqa: E731
    r3, n3, ra, na = key(R[f3(R)]), key(N[f3(N)]), key(R), key(N)
    a, b = np.load(S.G["OLD"]), np.load(NPZ["overlap"]); ka = pd.DataFrame(dict(d=a["dec_dt"].astype(np.int64), t=a["dec_tm"].astype(np.int64), i=np.arange(len(a["dec_dt"])))); ka = ka[(ka.d >= 20190102) & (ka.d <= 20201222)]
    kb = pd.DataFrame(dict(d=b["dec_dt"].astype(np.int64), t=b["dec_tm"].astype(np.int64), j=np.arange(len(b["dec_dt"])))); J = ka.merge(kb, on=["d", "t"])
    xa, xb = a["Xctx"][J.i.to_numpy()][:, [4, 5, 6, 37]].astype(float), b["Xctx"][J.j.to_numpy()][:, [4, 5, 6, 37]].astype(float)
    ya, yb = a["X1m"][a["dec_gk"].astype(np.int64)[J.i.to_numpy()]][:, [5, 6]].astype(float), b["X1m"][b["dec_gk"].astype(np.int64)[J.j.to_numpy()]][:, [5, 6]].astype(float)
    M = R.merge(N, on=["d", "t0", "s"], suffixes=("_r", "_n"))
    out = dict(reviewed_trades=len(ra), rebuilt_trades=len(na), all_reproduced_pct=len(ra & na) / len(ra) * 100, reviewed_frozen_without_E=len(r3), rebuilt_frozen_without_E=len(n3),
               reproduced_pct=len(r3 & n3) / len(r3) * 100, extra_pct=len(n3 - r3) / len(r3) * 100, decision_rows_reviewed=int(len(ka)), decision_rows_rebuilt=int(((kb.d >= 20190102) & (kb.d <= 20201222)).sum()),
               decision_rows_common=int(len(J)), input_rows_differing_pct=float(((np.abs(xa - xb) > 1e-4).any(axis=1) | (np.abs(ya - yb) > 1e-4).any(axis=1)).mean() * 100),
               input_max_diff_ctx=float(np.nanmax(np.abs(xa - xb))), input_max_diff_1m=float(np.nanmax(np.abs(ya - yb))), share_result_max_diff_cents=float((M.rc_r - M.rc_n).abs().max()),
               gates_differing_pct={g: float((M[g + "_r"] != M[g + "_n"]).mean() * 100) for g in ("A", "C", "D", "E")}, skipped_reviewed=skr, skipped_rebuilt=skn)
    out["PASS"] = bool(out["reproduced_pct"] >= 95.0 and out["extra_pct"] <= 5.0)
    json.dump(out, open(CHECK, "w"), indent=1, default=float); os.chmod(CHECK, 0o444); print(json.dumps(out, default=float))


def read():
    assert not os.path.exists(RES), "one read: the result file exists"
    ck = json.load(open(CHECK)); assert ck["PASS"] or KIND == "owner-word-amendment-2", "the overlap check has not passed: no read"      # amendment 2
    assert FILES and min(FILES) >= FIRST and max(FILES) <= LAST
    import sft_train2_v1 as S
    T, skipped = chain("early", 20170103, 20181231, "2016-10", "2018-12", 20161003); HO.refuse(T.d.to_numpy(), "sfz trades"); assert HO.keep(T.d.to_numpy()).all()
    T["ds"] = T.d.astype(str).str[:4] + "-" + T.d.astype(str).str[4:6] + "-" + T.d.astype(str).str[6:8]; assert T.ds.is_unique and (T.ds >= FIRST).all() and (T.ds <= LAST).all()
    n_days = int(len(T)); T = T[f3(T)].reset_index(drop=True)
    vx = pd.read_csv(os.path.join(HOME, "mm", "oos", "VIX_yahoo_daily.csv")); vx["date"] = vx.date.astype(str).str[:10]; vx = vx[(vx.date >= "2016-12-01") & (vx.date <= LAST)].dropna(subset=["close"]).sort_values("date"); assert vx.date.is_unique
    vd, vc = vx.date.to_numpy(), vx.close.to_numpy(float); vi = np.searchsorted(vd, T.ds.to_numpy()); assert (vi > 0).all(), "VIX file starts after a trade day"      # amendment 1
    assert all((pd.Timestamp(x) - pd.Timestamp(vd[i - 1])).days <= 5 for x, i in zip(T.ds, vi)), "stale VIX close"; T["vix"] = vc[vi - 1]                          # the last close BEFORE the trade day
    drops = dict(days_with_a_signal=n_days, frozen_up=int((T.s > 0).sum()), frozen_down=int((T.s < 0).sum()), up_no_spy_file=int(((T.s > 0) & ~T.ds.isin(FILES)).sum()), down_no_spy_file=int(((T.s < 0) & ~T.ds.isin(FILES)).sum()),
                 up_half_day=int(((T.s > 0) & T.ds.isin(FILES) & T.ds.isin(HALF)).sum()), down_half_day=int(((T.s < 0) & T.ds.isin(FILES) & T.ds.isin(HALF)).sum()))
    J = T[T.ds.isin(FILES) & ~T.ds.isin(HALF)].reset_index(drop=True)
    with Pool(4) as p: R = p.map(Y.one, list(zip(J.ds, J.t0.astype(int), J.s.astype(int))), chunksize=8)
    R = {r["date"]: r for r in R}; rows = []; cnt = lambda k: drops.__setitem__(k, drops.get(k, 0) + 1); nn = lambda v: np.nan if v is None else v   # noqa: E731
    for t in J.itertuples():
        r = R[t.ds]; side = "UP" if t.s > 0 else "DOWN"
        if r["why"]: cnt(side.lower() + "_" + r["why"]); continue
        row = dict(side=side, date=t.ds, yr=int(t.ds[:4]), t0=int(t.t0), bucket=Y.bucket(int(t.t0)), vix=t.vix, band="under 15" if t.vix < 15 else ("15 to 20" if t.vix < 20 else "20 and over"),
                   level=r["level"], K=r["K"], K_in=r["K_in"], spy_c=float(t.rc) - S.COST)
        for a in ("ATM", "ITM", "OTHER"):
            x = r[a]
            if x["miss"]: cnt("%s_%s_no_%s" % (side.lower(), a, x["miss"]))
            row.update({a: nn(x.get("ret")), a + "_at0": nn(x.get("at0")), a + "_usd": nn(x.get("usd")), a + "_ask": nn(x.get("ask")), a + "_spread_pct": nn(x.get("spread_pct"))})
        rows.append(row)
    D = pd.DataFrame(rows); D["DIR"] = D.ATM - D.OTHER

    def cell(X):
        med = lambda s: float(s.median()) if s.notna().any() else None           # noqa: E731
        return dict(ATM=O.st(X.ATM), ATM_at0=O.st(X.ATM_at0), ATM_usd=O.st(X.ATM_usd), ITM=O.st(X.ITM), ITM_at0=O.st(X.ITM_at0), ITM_usd=O.st(X.ITM_usd), OTHER=O.st(X.OTHER), DIR=O.st(X.DIR),
                    spy_c=O.st(X.spy_c[X.ATM.notna()]), ATM_price_usd=None if med(X.ATM_ask) is None else med(X.ATM_ask) * 100, ITM_price_usd=None if med(X.ITM_ask) is None else med(X.ITM_ask) * 100,
                    ATM_spread_pct=med(X.ATM_spread_pct), ITM_spread_pct=med(X.ITM_spread_pct), in_depth_pct=med((X.level - X.K_in).abs() / X.level * 100), vix_median=med(X.vix))
    res = dict(overlap_check=dict(PASS=ck["PASS"], reproduced_pct=ck["reproduced_pct"], extra_pct=ck["extra_pct"], run_on="check passed" if ck["PASS"] else "the owner word (amendment 2)"), drops=drops, skipped_by_trades=skipped, files=dict(n=len(FILES), first=min(FILES), last=max(FILES)), sides={})
    for side in ("UP", "DOWN"):
        X = D[D.side == side]
        res["sides"][side] = dict(all=cell(X), by_year={int(y): cell(g) for y, g in X.groupby("yr")}, by_vix={k: cell(g) for k, g in X.groupby("band")}, by_entry={k: cell(g) for k, g in X.groupby("bucket")})
    U = res["sides"]["UP"]; order = ["HOLDS", "SAME SIGN", "DOES NOT HOLD"]; rd = {}
    for a in ("ITM", "ATM"):
        lo = U["by_vix"].get("under 15", {}); pays = any(Y.lab(lo.get(k, {})) == "HOLDS" for k in (a, a + "_at0")) and all(Y.lab(lo.get(k, {})) == "HOLDS" for k in (a, a + "_at0"))
        rd[a] = dict(whole_period=max(Y.lab(U["all"][a]), Y.lab(U["all"][a + "_at0"]), key=order.index), under_15=lo.get(a, {}),
                     PREDICTION="NOT JUDGED (fewer than 5 trades under 15)" if lo.get(a, {}).get("n", 0) < 5 else ("CONTRADICTED" if pays else "STANDS"))   # amendment 1
    res["reading"] = rd
    D.to_csv(os.path.join(HERE, "sfz_trades_v1.csv"), index=False); json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(res, default=float))


if __name__ == "__main__":
    os.makedirs(Z, exist_ok=True)
    if MODE == "prep": prep(KIND)
    else: {"bars": bars, "check": check, "read": read}[MODE]()
