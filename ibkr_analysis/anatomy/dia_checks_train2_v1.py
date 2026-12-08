#!/usr/bin/env python3
"""Checks asked for by the independent review of 8 Dec 2026 (PREREG_2026-12-08_dia-busy-hour-buy-forward-paper_v1.md, amendment 1). Nothing here writes to the record.
  match     : the recorder's path with the test's leave-one-period-out points and vote cuts must reproduce the filed DIA rows of xf_trades_v1.csv row for row
              (278 trades, +82.1c, 2.96). Beside it: what the frozen points give on the same days (fitted on SPY data of those dates; not a claim).
  feed      : 27 Nov - 7 Dec 2026 through prep, card and flag from the Yahoo store and from moomoo bars. No outcomes printed.
  hindsight : three (day, minute) points with later days dropped, later bars flattened (prep input and card bars) and the VIX file cut at the prior session.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore dia_checks_train2_v1.py <mode>"""
import json, os, subprocess, sys
MODE = sys.argv[1] if (__name__ == "__main__" and len(sys.argv) > 1) else ""
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import dia_fwd_record_train2_v1 as R
HC, HB = R.HC, R.HB; FWD = R.FWD; PY = sys.executable


def rows(npz, rth, lo, hi, ZC, Z): return HB.flag(HC.card(npz, rth, lo, hi, ZC), rth, Z)


def prep(env):
    e = dict(os.environ); e.update(env); r = subprocess.run([PY, "-I", os.path.join(HERE, "dia_forward_prep_train2_v1.py")], env=e, capture_output=True, text=True); assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]


if __name__ == "__main__":
    Z = R.frozen() if os.path.exists(R.FROZEN) else dict(R.BASE, busy_cut=R.cuts()[0]); ZC = HC.frozen()
    if MODE == "match":
        import svs_train2_v1 as V
        import svs4_train2_v1 as W
        import svs8_train2_v1 as H
        Fb0 = V.load(*V.PERIODS["build"])[1]
        for nm, (j, how, sg) in W.NEW.items():
            if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
        cutsQ = dict(W.CUT); print("vote cuts: test", cutsQ, "| frozen", ZC["cuts"], "| largest difference", max(abs(cutsQ[k] - ZC["cuts"][k]) for k in ZC["cuts"]))
        P = {p: H.load(*V.PERIODS[p]) for p in ("early", "check", "build")}

        def weights(ps):
            def sc(k, st, sign):
                x = np.concatenate([P[p][0].exc.to_numpy()[P[p][2][k] == st] * sign for p in ps]); d = np.concatenate([P[p][0].d.to_numpy()[P[p][2][k] == st] for p in ps]); return round(max(round(H.score(x, d), 2), 0.0), 1)
            return {k: sc(k, 1, 1.0) for k in H.ALL}, {k: sc(k, -1, -1.0) for k in H.ALL}
        mine, froz = [], []
        for p in ("check", "build"):
            kind, lo, hi, m0, m1, blo = V.PERIODS[p]; wu, wd = weights([q for q in ("early", "check", "build") if q != p]); rth = HC.bars_frame(R.moo(m0, m1), blo, hi); HO.refuse(rth.di.to_numpy(), "DIA match")
            a = rows(os.path.join(HERE, "ag_a16_DIA.npz"), rth, lo, hi, dict(ZC, weights_up=wu, weights_down=wd, cuts=cutsQ), Z); a = a[np.isfinite(a.move_c)]; a["p"] = p; mine.append(a)
            b = rows(os.path.join(HERE, "ag_a16_DIA.npz"), rth, lo, hi, ZC, Z); b = b[np.isfinite(b.move_c)]; b["p"] = p; froz.append(b)
        A = pd.concat(mine, ignore_index=True); B = pd.concat(froz, ignore_index=True); F = pd.read_csv(os.path.join(HERE, "xf_trades_v1.csv")); F = F[(F.f == "DIA") & F.busy & (F.net >= 1 - 1e-9)]
        M1 = A[(A.net >= 1 - 1e-9) & (A.busy == 1)]; M = M1.merge(F[["d", "t", "net", "rem", "rv60"]], on=["d", "t"], how="outer", suffixes=("", "_filed"), indicator=True); both = M[M._merge == "both"]
        st = lambda X: dict(n=int(len(X)), after=round(float((X.move_c - 9.0).mean()), 1), score=round(H.score((X.move_c - 9.0).to_numpy(), X.d.to_numpy()), 2), per={p: (int((X.p == p).sum()), round(float((X.move_c[X.p == p] - 9.0).mean()), 1)) for p in ("check", "build")})   # noqa: E731
        out = dict(filed_rows=int(len(F)), my_rows=int(len(M1)), both=int(len(both)), only_mine=int((M._merge == "left_only").sum()), only_filed=int((M._merge == "right_only").sum()),
                   max_net_diff=float((both.net - both.net_filed).abs().max()), max_move_diff_c=float((both.move_c - both.rem).abs().max()), max_rv60_rel_diff=float(((both.rv60 - both.rv60_filed).abs() / both.rv60_filed).max()),
                   recorder_path_with_test_points=st(M1), recorder_path_with_FROZEN_points_same_days_not_a_claim=st(B[(B.net >= 1 - 1e-9) & (B.busy == 1)]))
        out["MATCH"] = bool(out["only_mine"] == 0 and out["only_filed"] == 0 and out["both"] == 278 and out["max_net_diff"] < 1e-6 and out["max_move_diff_c"] < 1e-6 and out["max_rv60_rel_diff"] < 1e-9); print(json.dumps(out, indent=1))
    elif MODE == "feed":
        mo = pd.read_parquet(os.path.join(FWD, "moomoo_DIA_overlap_20261127_20261207.parquet"), columns=["time_key", "open", "high", "low", "close", "volume"]); mo["time_key"] = mo["time_key"].astype(str)
        ts = pd.to_datetime(mo["time_key"]); mo["date"] = ts.dt.strftime("%Y-%m-%d"); mo["m"] = ts.dt.hour * 60 + ts.dt.minute; mo = mo[(mo.m >= 571) & (mo.m <= 960)]
        mo[["time_key", "date", "m", "open", "high", "low", "close", "volume"]].to_parquet(os.path.join(FWD, "yahoo_DIAmoo_check.parquet"), index=False); prep(dict(DIA_FEED="moo"))
        ny, ry = R.forward_inputs(); nm, rm = R.forward_inputs("feedmoo_DIA.npz", "yahoo_DIAmoo_check.parquet"); lo, hi = 20261127, 20261207
        a = rows(ny, ry, lo, hi, ZC, Z); b = rows(nm, rm, lo, hi, ZC, Z); M = a.merge(b, on=["d", "t"], how="outer", suffixes=("", "_moo"), indicator=True); both = M[M._merge == "both"]
        d1 = lambda X, s: ((X["net" + s] >= 1 - 1e-9) & (X["busy" + s] == 1)); d2 = lambda X, s: ((X["net" + s] >= 2 - 1e-9) & (X["busy" + s] == 1))   # noqa: E731
        rel = ((both.rv60 - both.rv60_moo).abs() / both.rv60_moo).dropna()
        out = dict(rows_yahoo=int(len(a)), rows_moomoo=int(len(b)), both=int(len(both)), net_differs=int(((both.net - both.net_moo).abs() > 1e-9).sum()), largest_net_diff=float((both.net - both.net_moo).abs().max()),
                   votes_differ={k: int((both[k] != both[k + "_moo"]).sum()) for k in HC.ALL if (both[k] != both[k + "_moo"]).any()}, rv60_rel_diff_median=float(rel.median()), rv60_rel_diff_max=float(rel.max()),
                   busy_differs=int((both.busy != both.busy_moo).sum()), busy_rows_yahoo=int(both.busy.sum()), D1_differs=int((d1(both, "") != d1(both, "_moo")).sum()), D2_differs=int((d2(both, "") != d2(both, "_moo")).sum()),
                   D1_rows_yahoo=int(d1(both, "").sum()), rv60_nan_mismatch=int((both.rv60.isna() != both.rv60_moo.isna()).sum()))
        out["FEED_PASS"] = bool(len(a) == len(b) == len(both) and out["busy_differs"] == 0 and out["D1_differs"] == 0 and out["D2_differs"] == 0); print(json.dumps(out, indent=1))
        j = ry.merge(rm, on=["di", "m"], suffixes=("_y", "_m")); j = j[(j.di >= lo)]; bad = j[(j.close_y - j.close_m).abs() > 0.10]; print("bars more than 10c apart on the close:", len(bad), "of", len(j))
        for r in bad.itertuples():
            nb = j[(j.di == r.di) & (j.m >= r.m - 2) & (j.m <= r.m + 2)]; print(int(r.di), int(r.m), "yahoo", [round(x, 2) for x in nb.close_y], "moomoo", [round(x, 2) for x in nb.close_m], "volume y/m", int(r.volume_y), int(r.volume_m))
    elif MODE == "hindsight":
        npz, rth = R.forward_inputs(); vx = pd.read_csv(os.path.join(HC.A17, "VIX_History_fwd.csv")); vd = pd.to_datetime(vx["DATE"], format="%m/%d/%Y"); res = []
        for fd, ft in (("2026-12-07", 755), ("2026-12-02", 635), ("2026-11-30", 875)):
            di = int(fd.replace("-", "")); vx[vd < pd.Timestamp(fd)].to_csv(os.path.join(FWD, "VIX_freeze.csv"), index=False); prep(dict(DIA_FREEZE="%s,%d" % (fd, ft)))
            f = rth[rth.di <= di].copy(); lc = float(f.close[(f.di == di) & (f.m == ft)].iloc[0]); late = (f.di == di) & (f.m > ft); f.loc[late, ["open", "high", "low", "close"]] = lc; f.loc[late, "volume"] = 0.0
            a = rows(npz, rth, di, di, ZC, Z); a = a[a.t == ft].iloc[0]; b = rows(os.path.join(FWD, "freeze_%s_%d.npz" % (fd, ft)), f, di, di, ZC, Z); b = b[b.t == ft].iloc[0]
            o = dict(day=fd, minute=ft, vix_file_ends=str(vd[vd < pd.Timestamp(fd)].max().date()), votes_differ=[k for k in HC.ALL if int(a[k]) != int(b[k])], net_diff=float(abs(a.net - b.net)), rv60_rel_diff=float(abs(a.rv60 - b.rv60) / a.rv60), busy_same=bool(a.busy == b.busy), nonzero_votes=int(sum(int(a[k]) != 0 for k in HC.ALL)))
            o["SAME"] = bool(not o["votes_differ"] and o["net_diff"] < 1e-9 and o["rv60_rel_diff"] < 1e-12 and o["busy_same"]); res.append(o); print(json.dumps(o))
        print("HINDSIGHT_PASS", all(o["SAME"] for o in res))
    else: sys.exit("mode: match | feed | hindsight")
