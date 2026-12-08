#!/usr/bin/env python3
"""Forward PAPER record of the DIA BUSY-HOUR BUY at 1 point (PREREG_2026-12-08_dia-busy-hour-buy-forward-paper_v1.md). Shares only; no order is ever placed.
The votes and points are the frozen SPY hourly card (hc_frozen_v1.json) read by its own code (hc_fwd_record_train2_v1.card) on DIA's decision rows; the busy flag is
hb_fwd_record_train2_v1.flag with DIA's own cut. Neither file is edited.
Modes:
  freeze : write dia_frozen_v1.json once (DIA's busy cut per slot from the screening spans; no returns involved)
  parity : Oct-Dec 2023, this recorder's path against a direct computation from ag_a16_DIA.npz (xf_train2_v1.load) with the same frozen points
  dry    : counts only, nothing written
  record : append every complete DIA session not yet stored to dia_fwd/ (a stored session is never rescored); the summary shows counts only before the first look
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore dia_fwd_record_train2_v1.py <mode>"""
import glob, hashlib, json, os, sys, time
MODE = sys.argv[1] if (__name__ == "__main__" and len(sys.argv) > 1) else ""
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import hc_fwd_record_train2_v1 as HC
import hb_fwd_record_train2_v1 as HB
HOME = os.path.expanduser("~"); FWD = os.path.join(HERE, "dia_fwd"); FROZEN = os.path.join(HERE, "dia_frozen_v1.json"); MOO = os.path.join(HOME, "mm", "in", "moomoo", "1m", "DIA")
SLOTS = (635, 695, 755, 815, 875); SCREEN = (("2018-11", "2020-12", 20190102, 20201222), ("2022-01", "2023-12", 20220110, 20231229))
DEPS = ["dia_fwd_record_train2_v1.py", "dia_fetch_bars_train2_v1.py", "dia_forward_prep_train2_v1.py", os.path.join("dia_fwd", "yahoo_DIA_vol_scale.json"), "hc_frozen_v1.json", "hc_fwd_record_train2_v1.py", "hb_fwd_record_train2_v1.py"]
md5 = lambda f: hashlib.md5(open(os.path.join(HERE, f), "rb").read()).hexdigest()   # noqa: E731
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()                    # noqa: E731
BASE = dict(hold_minutes=60, cost_cents=9.0, rv_window=60, ffill_limit=5)


def moo(m0, m1): return [f for f in sorted(glob.glob(os.path.join(MOO, "*.parquet"))) if m0 <= os.path.basename(f)[:7] <= m1]


def spec():
    v = {s: [] for s in SLOTS}
    for m0, m1, lo, hi in SCREEN:
        rth = HC.bars_frame(moo(m0, m1), lo, hi); days = np.sort(rth.di.unique()); d = np.repeat(days, len(SLOTS)); t = np.tile(SLOTS, len(days)); r = HB.rv60(rth, d, t, BASE)
        for s in SLOTS: v[s] += [x for x in r[t == s] if np.isfinite(x)]
    cuts = {str(s): float(np.quantile(np.array(v[s]), 2 / 3)) for s in SLOTS}
    return dict(name="DIA busy-hour buy v1", fund="DIA", main="D1", bars=dict(D1=1.0, D2=2.0), busy_cut=cuts, busy_cut_rows={str(s): len(v[s]) for s in SLOTS}, forward_from="2026-12-08",
                review_at_trades=15, verdict_at_trades=45, verdict_score=1.5, md5={f: md5(f) for f in DEPS}, **BASE)


def frozen():
    Z = json.load(open(FROZEN)); bad = [f for f in DEPS if md5(f) != Z["md5"].get(f)]
    assert not bad, "a file the frozen rule depends on has changed: %s" % bad
    return Z


def forward_inputs():
    return os.path.join(FWD, "fwd_DIA.npz"), HC.bars_frame(moo("2026-08", "2026-11") + [os.path.join(FWD, "yahoo_DIA_1m.parquet")], 20260801, 29991231)   # Aug-Nov 2026 bars: price history behind the votes only


if __name__ == "__main__":
    if MODE == "freeze":
        assert not os.path.exists(FROZEN), "the rule is frozen already"
        json.dump(spec(), open(FROZEN, "w"), indent=1); os.chmod(FROZEN, 0o444); print(open(FROZEN).read()); print("sha256", sha(FROZEN))
    elif MODE == "parity":
        Z = frozen() if os.path.exists(FROZEN) else spec(); ZC = HC.frozen(); lo, hi = 20231002, 20231229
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
        new = [int(d) for d in (sorted(R.d.unique()) if len(R) else []) if int(d) not in done and HC.complete(rth, int(d))]
        if MODE == "dry": print(json.dumps(dict(bar_sessions_in_frame=int(rth.di.nunique()), last_bar_day=int(rth.di.max()), counted_from=Z["forward_from"], bar_days_from_start=bar_days, stored=len(done), new=new, frozen_sha256=sha(FROZEN)))); sys.exit(0)
        for p in (cp, tp): assert not os.path.exists(p) or not (set(pd.read_csv(p).d.astype(int)) - done), "half-written run in %s" % p
        now = time.strftime("%FT%TZ", time.gmtime())
        if new:
            N = HB.flag(R[R.d.isin(new)][["d", "t", "net", "entry", "exit", "move_c", "early_close"]], rth, Z)
            N["D1"] = ((N.busy == 1) & (N.net >= Z["bars"]["D1"] - 1e-9)).astype(int); N["D2"] = ((N.busy == 1) & (N.net >= Z["bars"]["D2"] - 1e-9)).astype(int)
            N["why"] = np.where(N.D1 == 0, "", np.where((N.early_close == 1) & (N.t + 1 + Z["hold_minutes"] > 780), "after_early_close", np.where(~np.isfinite(N.entry), "no_entry_bar", np.where(~np.isfinite(N.exit), "no_exit_bar", ""))))
            N.loc[~np.isfinite(N.rv60), "why"] = "no_rv60"; T = N[(N.D1 == 1) & (N.why == "")].copy(); T["after_cost_c"] = T.move_c - Z["cost_cents"]; T["right"] = (T.move_c > 0).astype(int)
            days = pd.DataFrame([dict(d=d, decisions=int((N.d == d).sum()), busy=int(N.busy[N.d == d].sum()), D1=int((T.d == d).sum()), D2=int((T.D2[T.d == d]).sum()), recorded_at=now) for d in new])
            HB.put(cp, N); HB.put(tp, T[["d", "t", "net", "rv60", "D2", "entry", "exit", "move_c", "after_cost_c", "right"]]); HB.put(dp, days)                 # the day list is written last
        Dd = pd.read_csv(dp) if os.path.exists(dp) else pd.DataFrame(columns=["d"]); A = pd.read_csv(tp) if os.path.exists(tp) else pd.DataFrame(columns=["D2"])
        summ = dict(rule=Z["name"], frozen_sha256=sha(FROZEN), counted_from=Z["forward_from"], sessions=int(len(Dd)), D1_trades=int(len(A)), D2_trades=int((A.D2 == 1).sum()) if len(A) else 0, review_at_trades=Z["review_at_trades"],
                    verdict_at_trades=Z["verdict_at_trades"], first_look_due=bool(len(A) >= Z["review_at_trades"]), verdict_due=bool(len(A) >= Z["verdict_at_trades"]), bar_sessions_not_stored=[d for d in bar_days if d not in set(Dd.d.astype(int))], updated=now)
        if summ["first_look_due"]: summ["D1"] = dict(after_cost_c=round(float(A.after_cost_c.mean()), 1), right_pct=round(float(A.right.mean() * 100)), day_unit_score=HB.dayscore(A) if summ["verdict_due"] else None)
        json.dump(summ, open(os.path.join(FWD, "dia_summary.json.tmp"), "w"), indent=1); os.replace(os.path.join(FWD, "dia_summary.json.tmp"), os.path.join(FWD, "dia_summary.json"))
        print(now, "stored" if new else "no new complete session", new, "| sessions", summ["sessions"], "| D1 trades", summ["D1_trades"], "| D2 trades", summ["D2_trades"], "| not stored:", summ["bar_sessions_not_stored"])
    else: sys.exit("mode: freeze | parity | dry | record")
