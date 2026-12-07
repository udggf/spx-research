#!/usr/bin/env python3
"""Forward PAPER record of the HOURLY CARD (PREREG_2026-12-07_hourly-card-forward-paper_v1.md). Shares only; no order is ever placed.
Modes:
  freeze  : write hc_frozen_v1.json once (weights of svs8_result_v1.json, the build-period cut-offs of the four added votes, file checksums)
  parity  : open-period check, Oct-Dec 2023: this recorder's own loader and card against the filed rows of svs9_trades_build_v1.csv
  dry     : the forward files through the card, counts only, nothing written
  record  : append every complete forward session not yet stored to hc_fwd/ (a stored session is never rescored)
The votes are the reviewed scorecard code (s3_scorecard_train2_v1.compute, executed by sft_train2_v1) plus svs4_train2_v1.newvotes, unchanged.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -W ignore hc_fwd_record_train2_v1.py <mode>"""
import glob, hashlib, json, os, sys, time
MODE = sys.argv[1] if (__name__ == "__main__" and len(sys.argv) > 1) else ""    # read before sft resets sys.argv
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sft_train2_v1 as S
import svs4_train2_v1 as W
HOME = os.path.expanduser("~"); FWD = os.path.join(HERE, "hc_fwd"); FROZEN = os.path.join(HERE, "hc_frozen_v1.json"); A17 = os.path.join(HERE, "a17_fwd")
MOO = os.path.join(HOME, "mm", "in", "moomoo", "1m", "SPY"); MOO_LAST = "2026-11-25"       # the moomoo history is frozen there (A17 audit of 2 Dec 2026); Yahoo after it
ALL = W.OLD_VOTES + list(W.NEW); DEPS = ["s3_scorecard_train2_v1.py", "sft_train2_v1.py", "svs4_train2_v1.py", "s3_frozen.json", "ag_a16_prep_symbol_train2_v1.py", "ag_a17_forward_prep_train2_v1.py"]
md5 = lambda f: hashlib.md5(open(os.path.join(HERE, f), "rb").read()).hexdigest()   # noqa: E731


def spec():
    """the rule as numbers: weights (addition 7), cut-offs of the four added votes (top / bottom third of the 2022-25 decision rows, addition 3)"""
    import svs_train2_v1 as V
    R8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); Fb = V.load(*V.PERIODS["build"])[1]; cuts = {}
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb[:, j][np.isfinite(Fb[:, j])], [1 / 3, 2 / 3]); cuts[nm] = float(q[1] if how == "hi" else q[0])
    return dict(name="hourly card v1", slots=[635, 695, 755, 815, 875], hold_minutes=60, bar=3.0, cost_cents=9.0, weights_up=R8["weights_up"], weights_down=R8["weights_down"], cuts=cuts,
                forward_from="2026-12-08", review_at_trades=30, md5={f: md5(f) for f in DEPS})


def bars_frame(files, d_lo, d_hi):
    """bars in the layout of the reviewed load_bars(); a moomoo bar wins over a Yahoo bar of the same minute; moomoo is not read after MOO_LAST"""
    raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]).assign(_y="yahoo_" in os.path.basename(f)) for f in files], ignore_index=True)
    ts = pd.to_datetime(raw["time_key"].astype(str)); raw["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int64)
    raw = raw[(raw["di"] >= d_lo) & (raw["di"] <= d_hi) & (raw["_y"] | (raw["di"] <= int(MOO_LAST.replace("-", ""))))]
    return raw[(raw["m"] >= 571) & (raw["m"] <= 960)].sort_values(["di", "m", "_y"], kind="stable").drop_duplicates(["di", "m"]).drop(columns="_y").reset_index(drop=True)


def card(npz, rth, lo, hi, Z):
    """every hourly decision of the days lo..hi: net points, each vote, the entry (close of minute t+1) and the exit (close of minute t+61)"""
    D = np.load(npz); dt0 = D["dec_dt"].astype(np.int64); m = (dt0 >= lo) & (dt0 <= hi) & np.isin(dt0, rth["di"].unique())
    dt, tm, X, X1 = dt0[m], D["dec_tm"].astype(np.int64)[m], D["Xctx"].astype(np.float32)[m], D["X1m"][D["dec_gk"].astype(np.int64)[m]].astype(np.float32)
    if not len(dt): return pd.DataFrame()
    assert (np.diff(dt) >= 0).all() and all(np.all(np.diff(tm[dt == d]) > 0) for d in np.unique(dt)), "decision rows out of order"
    W.CUT.clear(); W.CUT.update(Z["cuts"]); Vv, _ = W.comp2(dt, tm, X, X1, rth)
    net = sum(np.where(np.asarray(Vv[k]) == 1, Z["weights_up"][k], np.where(np.asarray(Vv[k]) == -1, -Z["weights_down"][k], 0.0)) for k in ALL)
    px = rth.set_index(["di", "m"])["close"]; ent = px.reindex(pd.MultiIndex.from_arrays([dt, tm + 1])).to_numpy(); ex = px.reindex(pd.MultiIndex.from_arrays([dt, tm + 1 + Z["hold_minutes"]])).to_numpy()
    R = pd.DataFrame(dict(d=dt, t=tm, net=np.round(net, 6), entry=ent, exit=ex)); R["move_c"] = (R.exit / R.entry - 1.0) * 68000.0
    med = lambda x: float(x.median()) if len(x) else 0.0   # noqa: E731
    early = {int(d) for d, g in rth.groupby("di") if med(g.volume[g.m > 785]) < 0.10 * med(g.volume[g.m <= 780])}   # a 13:00 close: no bars after it, or only thin after-hours prints
    R["early_close"] = R.d.isin(early).astype(int)
    for k in ALL: R[k] = np.asarray(Vv[k], int)
    return R[np.isin(tm, Z["slots"])].reset_index(drop=True)


def frozen():
    Z = json.load(open(FROZEN)); bad = [f for f in DEPS if md5(f) != Z["md5"][f]]
    assert not bad, "a file the frozen rule depends on has changed: %s" % bad
    return Z


def forward_inputs():
    files = [f for f in sorted(glob.glob(os.path.join(MOO, "*.parquet"))) if "2026-08" <= os.path.basename(f)[:7] <= "2026-11"] + [os.path.join(A17, "yahoo_SPY_1m.parquet")]
    return os.path.join(A17, "fwd_SPY.npz"), bars_frame(files, 20260801, 29991231)        # Aug-Nov 2026 bars are read ONLY as price history behind the votes (as the A17 prep does)


def complete(rth, d):
    last = int(rth.m[rth.di == d].max()); return last >= 955 or last == 780              # a full session, or a 13:00 early close


if __name__ == "__main__":
    if MODE == "freeze":
        assert not os.path.exists(FROZEN), "the rule is frozen already"
        json.dump(spec(), open(FROZEN, "w"), indent=1); os.chmod(FROZEN, 0o444); print(open(FROZEN).read())
    elif MODE == "parity":
        Z = frozen() if os.path.exists(FROZEN) else spec(); lo, hi = 20231002, 20231229
        rth = bars_frame([f for f in sorted(glob.glob(os.path.join(MOO, "*.parquet"))) if "2023-07" <= os.path.basename(f)[:7] <= "2023-12"], 20230703, hi)
        R = card(os.path.join(HERE, "ag_a12_dataset.npz"), rth, lo, hi, Z); R = R[np.isfinite(R.move_c)]
        C = pd.read_csv(os.path.join(HERE, "svs9_trades_build_v1.csv")); C = C[(C.d >= lo) & (C.d <= hi)]; qd = set(C.d.astype(int))
        mine = R[(R.net >= 2.5 - 1e-9) & R.d.isin(qd)]; M = mine.merge(C[["d", "t", "net", "rem"]], on=["d", "t"], how="outer", suffixes=("", "_filed"), indicator=True)
        both = M[M._merge == "both"]; out = dict(days_in_filed=len(qd), filed_rows=int(len(C)), my_rows_on_those_days=int(len(mine)), both=int(len(both)), only_mine=int((M._merge == "left_only").sum()), only_filed=int((M._merge == "right_only").sum()),
                                                max_net_diff=float((both.net - both.net_filed).abs().max()), max_move_diff_c=float((both.move_c - both.rem).abs().max()),
                                                my_3pt_rows_all_days=int((R.net >= 3 - 1e-9).sum()), my_days=int(R.d.nunique()), early_close_days=sorted(int(x) for x in R.d[R.early_close == 1].unique()),
                                                my_rows_on_other_days=sorted(int(x) for x in R.d[(R.net >= 2.5 - 1e-9) & ~R.d.isin(qd)].unique()))
        out["PARITY"] = bool(out["only_mine"] == 0 and out["only_filed"] == 0 and out["max_net_diff"] < 1e-6 and out["max_move_diff_c"] < 1e-6); print(json.dumps(out, indent=1))
    elif MODE in ("dry", "record"):
        Z = frozen(); npz, rth = forward_inputs(); lo = int(Z["forward_from"].replace("-", "")); os.makedirs(FWD, exist_ok=True)
        if MODE == "dry":
            R = card(npz, rth, 20261203, 29991231, Z)                                  # plumbing only: counts, no prices or outcomes printed
            print(json.dumps(dict(bar_days=int(rth.di.nunique()), first_bar_day=int(rth.di.min()), last_bar_day=int(rth.di.max()), decision_days=sorted(int(x) for x in R.d.unique()) if len(R) else [],
                                  hourly_rows=int(len(R)), rows_with_entry_and_exit=int(np.isfinite(R.move_c).sum()) if len(R) else 0, votes_on={k: int((R[k] != 0).sum()) for k in ALL} if len(R) else {},
                                  counted_from=Z["forward_from"], counted_days_now=int((R.d >= lo).sum() > 0) if len(R) else 0), indent=1)); sys.exit(0)
        dp, tp, cp = (os.path.join(FWD, n) for n in ("hc_days.csv", "hc_trades.csv", "hc_decisions.csv")); done = set(pd.read_csv(dp).d.astype(int)) if os.path.exists(dp) else set()
        R = card(npz, rth, lo, 29991231, Z); new = [int(d) for d in (sorted(R.d.unique()) if len(R) else []) if int(d) not in done and complete(rth, int(d))]
        if not new: print(time.strftime("%F %T"), "no new complete session"); sys.exit(0)
        R = R[R.d.isin(new)].copy(); R["signal"] = R.net >= Z["bar"] - 1e-9; R["why"] = np.where(~R.signal, "", np.where((R.early_close == 1) & (R.t + 1 + Z["hold_minutes"] > 780), "after_early_close", np.where(~np.isfinite(R.entry), "no_entry_bar", np.where(~np.isfinite(R.exit), "no_exit_bar", ""))))
        T = R[R.signal & (R.why == "")].copy(); T["after_cost_c"] = T.move_c - Z["cost_cents"]; T["right"] = (T.move_c > 0).astype(int); now = time.strftime("%FT%TZ", time.gmtime())
        days = pd.DataFrame([dict(d=d, decisions=int((R.d == d).sum()), signals=int(R.signal[R.d == d].sum()), trades=int((T.d == d).sum()), recorded_at=now) for d in new])
        for path, X in ((cp, R), (tp, T[["d", "t", "net", "entry", "exit", "move_c", "after_cost_c", "right"]]), (dp, days)): X.to_csv(path, mode="a", header=not os.path.exists(path), index=False)   # the day list is written last
        A = pd.read_csv(tp) if os.path.exists(tp) else pd.DataFrame(); Dd = pd.read_csv(dp)
        summ = dict(rule=Z["name"], counted_from=Z["forward_from"], sessions=int(len(Dd)), trades=int(len(A)), review_at_trades=Z["review_at_trades"], updated=now)
        if len(A): summ.update(after_cost_c=round(float(A.after_cost_c.mean()), 1), right_pct=round(float(A.right.mean() * 100)), by_hour={"%02d:%02d" % (t // 60, t % 60): dict(n=int(len(g)), after_cost_c=round(float(g.after_cost_c.mean()), 1)) for t, g in A.groupby("t")})
        json.dump(summ, open(os.path.join(FWD, "hc_summary.json"), "w"), indent=1); print(now, "stored", new, "| trades so far", summ["trades"])
    else: sys.exit("mode: freeze | parity | dry | record")
