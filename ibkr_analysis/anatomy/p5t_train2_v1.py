#!/usr/bin/env python3
"""PREREG_2026-12-09_put-candidate-calendar-2021_v1.md: the busy-hour RSI-down put on calendar 2021, plain and below the 200-day average, ONE read.
Owner, 9 Dec 2026: "All approved queue them up you have permission to use full year 2021". Paper only; no order is ever placed.
The path is p5s_train2_v1 (hours = frozen card + busy flag as the forward put book selects them; pricing = the filed hbp_train2_v1.day), imported and not
edited, with the FILED quote loader and the filed SPY same-day quote files of 2021 (~/mm/in/opra_0dte; Mondays, Wednesdays, Fridays). Nothing is bought.
Modes:
  rehearse : seen days only. T1 the whole path on 2020 (2 Jan - 22 Dec) against the filed rows and returns of rdp_trades_v1.csv; T2 the trend label on
             2020 against the filed label; T3 2021 has input sessions and quote files (dates and file names only).
  read     : 2021, once. Needs HOLDOUT_READ=1, a passed rehearsal of this file and of the files it pins, and no result, trade list or start marker.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore p5t_train2_v1.py <mode>"""
import glob, json, os, sys
MODE = sys.argv[1] if (__name__ == "__main__" and len(sys.argv) > 1) else ""
SWITCH = os.environ.pop("HOLDOUT_READ", None)                                  # taken out before the imports (sft refuses to load with it set); not put back
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import p5s_train2_v1 as S                                                       # hours(), price(), summary(), word(), FILED_LOAD, pins(), sha(), iso(); its own MODE is empty here
import hbr_train2_v1 as R                                                       # filed: di_of(), prior_flag() (the trend label of the 2017-23 run)
HO, PP, S5, O = S.HO, S.PP, S.S5, S.O; HOME = os.path.expanduser("~")
RES = os.path.join(HERE, "p5t_result_v1.json"); TRD = os.path.join(HERE, "p5t_trades_v1.csv"); REH = os.path.join(HERE, "p5t_rehearsal_v1.json"); START = RES + ".started"
LO, HI = 20210101, 20211231; QDIR = os.path.join(HOME, "mm", "in", "opra_0dte"); DAILY = os.path.join(R.IN, "spy_daily_to2023.csv")
HALF21 = {"2021-11-26"}                                                         # the 13:00 close of 2021 with a quote day; hours after 13:00 are out by the rule, earlier hours stay


def qfiles(lo, hi): return {os.path.basename(x)[:10]: x for x in glob.glob(os.path.join(QDIR, "*.parquet")) if lo <= os.path.basename(x)[:10] <= hi}


def label(d, last):
    """previous session's SPY close over the mean of the 200 closes ending that session, as rdp_train2_v1; closes after `last` are never read"""
    sp = pd.read_csv(DAILY); sp["di"] = R.di_of(sp["date"]); sp = sp[sp.di <= last].sort_values("di"); sp["rel"] = sp.close / sp.close.rolling(200, min_periods=200).mean()
    return R.prior_flag(np.asarray(d), sp.di.to_numpy(), sp.rel.to_numpy())


def run(lo, hi, hist, files, drop_half):
    A, nd, early = S.hours(lo, hi, hist); PP.C.FILES = files; days = set(files) - (drop_half or set()); A = A[A.ds.isin(days)].reset_index(drop=True)
    P = S.price(A, S.FILED_LOAD); P["rel"] = label(P.d.to_numpy(), hi); P["below"] = P.rel < 1; return P, nd, early


if __name__ == "__main__":
    me = S.sha(os.path.abspath(__file__)); pin = lambda: dict(S.pins(), **{"p5s_train2_v1.py": S.sha(os.path.join(HERE, "p5s_train2_v1.py")), "hbr_train2_v1.py": S.sha(os.path.join(HERE, "hbr_train2_v1.py"))})   # noqa: E731
    if MODE == "rehearse":
        assert SWITCH != "1"; out = dict(script_sha256=me, checks={}); F = pd.read_csv(S.FILED); lo, hi = 20200102, 20201222; slo, shi = S5.SPAN["check"]
        P, nd, early = run(lo, hi, "2019-09", qfiles(slo, shi), S5.HALF); S.open_only(P.d, "T1 hours"); f = F[(F.d >= lo) & (F.d <= hi)]
        M = P.merge(f[["d", "t", "rem", "ITM", "ITM_at0", "ATM", "rel"]], on=["d", "t"], how="outer", suffixes=("", "_filed"), indicator=True); b = M[M._merge == "both"]
        same = lambda x, y: bool(((x - y).abs().fillna(0) < 1e-9).all() and (x.isna() == y.isna()).all())   # noqa: E731
        t1 = dict(sessions=nd, my_hours=int(len(P)), filed_rows=int(len(f)), both=int(len(b)), only_mine=int((M._merge == "left_only").sum()), only_filed=int((M._merge == "right_only").sum()),
                  move_same=bool((b.move_c - b.rem).abs().max() < 1e-6) if len(b) else False, ITM_same=same(b.ITM, b.ITM_filed), ITM_at0_same=same(b.ITM_at0, b.ITM_at0_filed), ATM_same=same(b.ATM, b.ATM_filed))
        t1["PASS"] = bool(len(b) >= 40 and t1["only_mine"] == 0 and t1["only_filed"] == 0 and t1["move_same"] and t1["ITM_same"] and t1["ITM_at0_same"] and t1["ATM_same"]); out["checks"]["T1 the whole path on 2020"] = t1
        t2 = dict(rows=int(len(b)), max_label_diff=float((b.rel - b.rel_filed).abs().max()) if len(b) else None, below=int(b.below.sum())); t2["PASS"] = bool(len(b) and t2["max_label_diff"] < 1e-9); out["checks"]["T2 trend label on 2020"] = t2
        sd = sorted({int(x) for x in np.load(S.A12)["dec_dt"] if LO <= int(x) <= HI}); qf = qfiles("2021-01-01", "2021-12-31")
        t3 = dict(input_sessions=len(sd), quote_days=len(qf), quote_days_with_inputs=int(sum(O.di(d) in set(sd) for d in qf))); t3["PASS"] = bool(len(sd) >= 245 and len(qf) >= 140 and t3["quote_days_with_inputs"] == len(qf)); out["checks"]["T3 2021 inputs and quote files exist"] = t3
        out["pins"] = pin(); out["PASS"] = bool(all(c["PASS"] for c in out["checks"].values())); print(json.dumps(out, indent=1, default=float)); json.dump(out, open(REH, "w"), indent=1, default=float)
    elif MODE == "read":
        assert not os.path.exists(RES) and not os.path.exists(TRD) and not os.path.exists(START), "ONE read: a result, trade list or start marker exists"; assert SWITCH == "1", "the read needs HOLDOUT_READ=1 (owner's word of 9 Dec 2026)"
        assert os.path.exists(REH); rh = json.load(open(REH)); assert rh["PASS"] and rh["script_sha256"] == me and rh["pins"] == pin(), "the rehearsal on file did not pass, or a file changed since it ran"
        files = qfiles("2021-01-01", "2021-12-31"); assert files and all(d.startswith("2021") for d in files)
        with open(START, "x") as fh: fh.write(me)                                  # from here on the read counts as made
        P, nd, early = run(LO, HI, "2020-09", files, None); assert len(P) and ((P.d >= LO) & (P.d <= HI)).all(); P["month"] = P.d // 100
        s = S.summary(P); g = S.summary(P[P.below]) if P.below.any() else dict(with_entry=0); ng = int(g.get("with_entry", 0))
        gw = "TOO FEW" if ng < 10 else "HOLDS" if g["main_raw"] > 0 else "FAILS"
        out = dict(WORD_plain=S.word(s), WORD_below_200d=gw, year=[LO, HI], sessions=nd, quote_days=len(files), early_close_days=early, script_sha256=me, past=dict(mean_pct=S.PAST_MEAN, sd_pct=S.PAST_SD, n=S.PAST_N),
                   contradiction_floor_pct=round(S.PAST_MEAN - 2.0 * S.PAST_SD / np.sqrt(max(s.get("with_entry", 0), 1)), 1), plain=s, below_200d=g, above_200d=S.summary(P[~P.below]) if (~P.below).any() else dict(with_entry=0),
                   month={int(m): S.summary(x) for m, x in P.groupby("month")}, slot={int(t): S.summary(x) for t, x in P.groupby("t")},
                   trades=P[["d", "t", "move_c", "rel", "ITM_ask", "ITM_at0", "ITM_usd", "ITM_miss", "ATM", "why"]].to_dict("records"))
        P.to_csv(TRD, index=False); json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); os.chmod(TRD, 0o444); print(json.dumps({k: v for k, v in out.items() if k not in ("trades", "month", "slot")}, indent=1, default=float))
    else: sys.exit("mode: rehearse | read")
