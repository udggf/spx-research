#!/usr/bin/env python3
"""Forward PAPER record of the DIA BUSY-HOUR BUY at 1 point (PREREG_2026-12-08_dia-busy-hour-buy-forward-paper_v1.md and its amendment 1). Shares only; no order is ever placed.
The votes and points are the frozen SPY hourly card (hc_frozen_v1.json) read by its own code (hc_fwd_record_train2_v1.card) on DIA's decision rows; the busy flag is
hb_fwd_record_train2_v1.flag with DIA's own cut. Neither file is edited.
Modes:
  freeze : write dia_frozen_v1.json once: DIA's busy cut per slot (asserted against the plan's values), the freeze time, the start date (the first New York session
           that opens after the freeze) and the checksums of the code and of the moomoo DIA price history behind the votes
  parity : Oct-Dec 2023, this recorder's path against a direct computation from ag_a16_DIA.npz (xf_train2_v1.load) with the same frozen points
  dry    : counts only, nothing written
  record : append every complete DIA session from the start date not yet stored (a stored session is never rescored). The summary holds counts only. The first look
           (15 trades), the interim reading (45) and the final verdict (175 trades or after 31 Dec 2029) are each computed once and written to a read-only file.
Further checks live in dia_checks_train2_v1.py (match | feed | hindsight).
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore dia_fwd_record_train2_v1.py <mode>"""
import glob, hashlib, json, os, sys, time
MODE = sys.argv[1] if (__name__ == "__main__" and len(sys.argv) > 1) else ""
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import hc_fwd_record_train2_v1 as HC
import hb_fwd_record_train2_v1 as HB
HOME = os.path.expanduser("~"); FWD = os.path.join(HERE, "dia_fwd"); FROZEN = os.path.join(HERE, "dia_frozen_v1.json"); MOO = os.path.join(HOME, "mm", "in", "moomoo", "1m", "DIA")
SLOTS = (635, 695, 755, 815, 875); SCREEN = (("2018-11", "2020-12", 20190102, 20201222), ("2022-01", "2023-12", 20220110, 20231229)); PLAN_CUT = {"635": 0.00417, "695": 0.00322, "755": 0.00276, "815": 0.00253, "875": 0.00265}
DEPS = ["dia_fwd_record_train2_v1.py", "dia_fetch_bars_train2_v1.py", "dia_forward_prep_train2_v1.py", os.path.join("dia_fwd", "yahoo_DIA_vol_scale.json"), "hc_frozen_v1.json", "hc_fwd_record_train2_v1.py", "hb_fwd_record_train2_v1.py",
        "ag_a16_prep_symbol_train2_v1.py", "ag_a17_fetch_bars_train2_v1.py", "s3_scorecard_train2_v1.py", "sft_train2_v1.py", "svs4_train2_v1.py"]
md5 = lambda f: hashlib.md5(open(os.path.join(HERE, f), "rb").read()).hexdigest()   # noqa: E731
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()                    # noqa: E731
BASE = dict(hold_minutes=60, cost_cents=9.0, rv_window=60, ffill_limit=5)


def moo(m0, m1): return [f for f in sorted(glob.glob(os.path.join(MOO, "*.parquet"))) if m0 <= os.path.basename(f)[:7] <= m1]


def cuts():
    v = {s: [] for s in SLOTS}
    for m0, m1, lo, hi in SCREEN:
        rth = HC.bars_frame(moo(m0, m1), lo, hi); days = np.sort(rth.di.unique()); d = np.repeat(days, len(SLOTS)); t = np.tile(SLOTS, len(days)); r = HB.rv60(rth, d, t, BASE)
        for s in SLOTS: v[s] += [x for x in r[t == s] if np.isfinite(x)]
    return {str(s): float(np.quantile(np.array(v[s]), 2 / 3)) for s in SLOTS}, {str(s): len(v[s]) for s in SLOTS}


def spec():
    c, n = cuts(); assert {k: round(x, 5) for k, x in c.items()} == PLAN_CUT, ("the busy cuts are not the plan's", c)
    ny = pd.Timestamp.now(tz="America/New_York"); start = ny.normalize() if (ny.hour * 60 + ny.minute) < 570 else ny.normalize() + pd.Timedelta(days=1)
    return dict(name="DIA busy-hour buy v1", fund="DIA", main="D1", bars=dict(D1=1.0, D2=2.0), busy_cut=c, busy_cut_rows=n, frozen_at_utc=time.strftime("%FT%TZ", time.gmtime()), forward_from=start.strftime("%Y-%m-%d"),
                first_look_at_trades=15, interim_at_trades=45, final_at_trades=175, final_deadline="2029-12-31", verdict_score=1.5, md5={f: md5(f) for f in DEPS},
                moomoo_history_sha256={os.path.basename(f): sha(f) for f in moo("2026-08", "2026-11")}, **BASE)


def frozen():
    Z = json.load(open(FROZEN)); bad = [f for f in DEPS if md5(f) != Z["md5"].get(f)] + [os.path.basename(f) for f in moo("2026-08", "2026-11") if sha(f) != Z["moomoo_history_sha256"].get(os.path.basename(f))]
    assert not bad and len(moo("2026-08", "2026-11")) == len(Z["moomoo_history_sha256"]), "a file the frozen rule depends on has changed: %s" % bad
    return Z


def forward_inputs(npz="fwd_DIA.npz", store="yahoo_DIA_1m.parquet"):
    return os.path.join(FWD, npz), HC.bars_frame(moo("2026-08", "2026-11") + [os.path.join(FWD, store)], 20260801, 29991231)   # Aug-Nov 2026 bars: price history behind the votes only


def once(name, obj):
    p = os.path.join(FWD, name)
    if not os.path.exists(p): json.dump(obj, open(p, "w"), indent=1); os.chmod(p, 0o444)


def reading(A, n, Z, words):
    X = A.sort_values(["d", "t"], kind="stable").head(n); x = X.after_cost_c.to_numpy(float); s = pd.Series(x - x.mean()).groupby(X.d.to_numpy()).sum(); sc = float(x.mean() / (np.sqrt((s ** 2).sum()) / len(x)))
    hbp = os.path.join(HERE, "hb_fwd", "hb_trades.csv"); spy = set(pd.read_csv(hbp).query("U2 == 1").d.astype(int)) if os.path.exists(hbp) else set(); own = X[~X.d.isin(spy)]
    return dict(trades=int(len(X)), first=[int(X.d.iloc[0]), int(X.t.iloc[0])], last=[int(X.d.iloc[-1]), int(X.t.iloc[-1])], after_cost_c=round(float(x.mean()), 1), right_pct=round(float(X.right.mean() * 100)), day_unit_score=round(sc, 2),
                WORD=words[0] if (x.mean() > 0 and sc >= Z["verdict_score"]) else words[1], days_without_a_spy_part4_trade=dict(trades=int(len(own)), after_cost_c=round(float(own.after_cost_c.mean()), 1) if len(own) else None),
                D2=dict(trades=int((X.D2 == 1).sum()), after_cost_c=round(float(X.after_cost_c[X.D2 == 1].mean()), 1) if (X.D2 == 1).any() else None), written=time.strftime("%FT%TZ", time.gmtime()))


if __name__ == "__main__":
    if MODE == "freeze":
        assert not os.path.exists(FROZEN), "the rule is frozen already"
        json.dump(spec(), open(FROZEN, "w"), indent=1); os.chmod(FROZEN, 0o444); print(open(FROZEN).read()); print("sha256", sha(FROZEN))
    elif MODE == "parity":
        Z = frozen() if os.path.exists(FROZEN) else dict(BASE, busy_cut=cuts()[0]); ZC = HC.frozen(); lo, hi = 20231002, 20231229
        rth = HC.bars_frame(moo("2023-07", "2023-12"), 20230703, hi); R = HC.card(os.path.join(HERE, "ag_a16_DIA.npz"), rth, lo, hi, ZC); R = HB.flag(R[np.isfinite(R.move_c)], rth, Z)
        import xf_train2_v1 as X                                                    # after card(): the vote cut-offs in force are the frozen ones
        D, Vd = X.load("DIA", "build"); D["net"] = sum(np.where(Vd[k] == 1, ZC["weights_up"][k], np.where(Vd[k] == -1, -ZC["weights_down"][k], 0.0)) for k in HC.ALL); D = D[(D.d >= lo) & (D.d <= hi)]
        D["busy"] = (D.rv60 > D.t.astype(int).astype(str).map(Z["busy_cut"]).astype(float)).astype(int); M = R[["d", "t", "net", "move_c", "rv60", "busy"]].merge(D[["d", "t", "net", "rem", "rv60", "busy"]], on=["d", "t"], how="outer", suffixes=("", "_direct"), indicator=True)
        both = M[M._merge == "both"]; out = dict(my_rows=int(len(R)), direct_rows=int(len(D)), both=int(len(both)), only_mine=int((M._merge == "left_only").sum()), only_direct=int((M._merge == "right_only").sum()),
                                                max_net_diff=float((both.net - both.net_direct).abs().max()), max_move_diff_c=float((both.move_c - both.rem).abs().max()), max_rv60_rel_diff=float(((both.rv60 - both.rv60_direct).abs() / both.rv60_direct).max()),
                                                busy_flag_differs=int((both.busy != both.busy_direct).sum()), my_D1=int(((R.net >= 1 - 1e-9) & (R.busy == 1)).sum()), direct_D1=int(((D.net >= 1 - 1e-9) & (D.busy == 1)).sum()), nonzero_net_rows=int((both.net != 0).sum()))
        out["PARITY"] = bool(out["only_mine"] == 0 and out["only_direct"] == 0 and out["both"] > 0 and out["max_net_diff"] < 1e-6 and out["max_move_diff_c"] < 1e-6 and out["max_rv60_rel_diff"] < 1e-9 and out["busy_flag_differs"] == 0); print(json.dumps(out, indent=1))
    elif MODE in ("dry", "record"):
        Z = frozen(); ZC = HC.frozen(); lo = int(Z["forward_from"].replace("-", "")); npz, rth = forward_inputs(); R = HC.card(npz, rth, lo, 29991231, ZC); bar_days = sorted(int(d) for d in rth.di.unique() if d >= lo)
        os.makedirs(FWD, exist_ok=True); dp, tp, cp = (os.path.join(FWD, n) for n in ("dia_days.csv", "dia_trades.csv", "dia_decisions.csv")); done = set(pd.read_csv(dp).d.astype(int)) if os.path.exists(dp) else set()
        new = [int(d) for d in (sorted(R.d.unique()) if len(R) else []) if int(d) not in done and int(d) >= lo and HC.complete(rth, int(d))]
        if MODE == "dry": print(json.dumps(dict(bar_sessions_in_frame=int(rth.di.nunique()), last_bar_day=int(rth.di.max()), counted_from=Z["forward_from"], frozen_at_utc=Z["frozen_at_utc"], bar_days_from_start=bar_days, stored=len(done), new=new, frozen_sha256=sha(FROZEN)))); sys.exit(0)
        for p in (cp, tp): assert not os.path.exists(p) or not (set(pd.read_csv(p).d.astype(int)) - done), "half-written run in %s" % p
        now = time.strftime("%FT%TZ", time.gmtime())
        if new:
            N = HB.flag(R[R.d.isin(new)][["d", "t", "net", "entry", "exit", "move_c", "early_close"]], rth, Z)
            N["D1"] = ((N.busy == 1) & (N.net >= Z["bars"]["D1"] - 1e-9)).astype(int); N["D2"] = ((N.busy == 1) & (N.net >= Z["bars"]["D2"] - 1e-9)).astype(int)
            N["why"] = np.where(N.D1 == 0, "", np.where((N.early_close == 1) & (N.t + 1 + Z["hold_minutes"] > 780), "after_early_close", np.where(~np.isfinite(N.entry), "no_entry_bar", np.where(~np.isfinite(N.exit), "no_exit_bar", ""))))
            N.loc[~np.isfinite(N.rv60), "why"] = "no_rv60"; T = N[(N.D1 == 1) & (N.why == "")].copy(); T["after_cost_c"] = T.move_c - Z["cost_cents"]; T["right"] = (T.move_c > 0).astype(int)
            days = pd.DataFrame([dict(d=d, decisions=int((N.d == d).sum()), busy=int(N.busy[N.d == d].sum()), D1=int((T.d == d).sum()), D2=int((T.D2[T.d == d]).sum()), D1_dropped=int(((N.d == d) & (N.D1 == 1) & (N.why != "")).sum()), recorded_at=now) for d in new])
            HB.put(cp, N); HB.put(tp, T[["d", "t", "net", "rv60", "D2", "entry", "exit", "move_c", "after_cost_c", "right"]]); HB.put(dp, days)                 # the day list is written last
            with open(os.path.join(HERE, "dia_fwd_hashes.log"), "a") as fh: fh.write("%s %s\n" % (now, " ".join("%s=%s" % (os.path.basename(p), sha(p)) for p in (dp, tp, cp))))   # kept outside the record folder
        Dd = pd.read_csv(dp) if os.path.exists(dp) else pd.DataFrame(columns=["d"]); A = pd.read_csv(tp) if os.path.exists(tp) else pd.DataFrame(columns=["D2"]); n = len(A)
        if n >= Z["first_look_at_trades"]: once("dia_first_look.json", dict(trades=Z["first_look_at_trades"], after_cost_c=round(float(A.sort_values(["d", "t"], kind="stable").head(Z["first_look_at_trades"]).after_cost_c.mean()), 1), written=now))
        if n >= Z["interim_at_trades"]: once("dia_interim.json", reading(A, Z["interim_at_trades"], Z, ("AHEAD", "BEHIND")))
        late = len(Dd) and int(Dd.d.max()) > int(Z["final_deadline"].replace("-", ""))
        if n >= Z["final_at_trades"] or (late and n >= 1): once("dia_final.json", reading(A, min(n, Z["final_at_trades"]), Z, ("HOLDS", "FAILS")))
        summ = dict(rule=Z["name"], frozen_sha256=sha(FROZEN), counted_from=Z["forward_from"], sessions=int(len(Dd)), D1_trades=int(n), D2_trades=int((A.D2 == 1).sum()) if n else 0, D1_dropped=int(Dd.D1_dropped.sum()) if len(Dd) else 0,
                    first_look_at=Z["first_look_at_trades"], interim_at=Z["interim_at_trades"], final_at=Z["final_at_trades"], final_deadline=Z["final_deadline"],
                    files_written=[f for f in ("dia_first_look.json", "dia_interim.json", "dia_final.json") if os.path.exists(os.path.join(FWD, f))], bar_sessions_not_stored=[d for d in bar_days if d not in set(Dd.d.astype(int))], updated=now)
        json.dump(summ, open(os.path.join(FWD, "dia_summary.json.tmp"), "w"), indent=1); os.replace(os.path.join(FWD, "dia_summary.json.tmp"), os.path.join(FWD, "dia_summary.json"))
        print(now, "stored" if new else "no new complete session", new, "| sessions", summ["sessions"], "| D1 trades", summ["D1_trades"], "| D2 trades", summ["D2_trades"], "| not stored:", summ["bar_sessions_not_stored"])
    else: sys.exit("mode: freeze | parity | dry | record")
