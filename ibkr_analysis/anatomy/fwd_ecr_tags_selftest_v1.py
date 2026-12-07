#!/usr/bin/env python3
"""Hand-built rows for the paths of fwd_ecr_tags_v1.derive() that the backtest parity test cannot reach (the forward convention, strict7=False): start date,
each block reason, own trade open, an early-close day inside a hold, a missing session, a trade still open at the end, the event eve cell, and the save / reload
round trip of the fact file with NaN cells.   train2:  ~/mm/venv/bin/python -I fwd_ecr_tags_selftest_v1.py"""
import os, sys, tempfile
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fwd_ecr_tags_v1 as TG

D = [str(x)[:10] for x in pd.bdate_range("2027-01-04", periods=40)]


def row(i, kind="flat", **kw):
    r = dict(day=D[i], prev_session=D[i - 1] if i else "", x=D[i + 1] if i + 1 < len(D) else "", ev="", half=False, v1_day=False, div=0.0, sma200=90.0, prev_low=99.0, prev_high=101.0,
             prev_close=100.0, min6=99.0, vix_prev=20.0, o0930=100.0, hi=101.0, lo=99.0, c1556=100.0, c1557=100.0)        # flat: IBS 0.5, no signal, no exit
    if kind in ("frozen", "calm"): r.update(c1556=99.1, c1557=99.1, prev_low=99.5, prev_close=100.5, min6=100.0, o0930=99.0, sma200=90.0 if kind == "frozen" else 110.0)       # opens below the day before: never a gap-up exit for a trade already open
    if kind == "strong": r.update(c1556=100.9, c1557=100.9, o0930=99.2)                                                # IBS 0.95: the frozen exit at the 15:57 close
    if kind == "half": r.update(half=True, o0930=np.nan, hi=np.nan, lo=np.nan, c1556=np.nan, c1557=np.nan)
    r.update(kw); return r


K = {1: "calm", 6: "frozen", 7: "strong", 8: "calm", 9: "calm", 10: "strong", 13: "frozen", 14: "calm", 15: "strong", 18: "calm", 19: "half", 28: "calm", 29: "strong", 31: "frozen", 32: "strong", 34: "calm", 35: "strong"}
R = [row(i, K.get(i, "flat")) for i in range(40)]
R[31]["ev"] = "CPI"                                            # the frozen regime on an event eve: cell b, and NOT a frozen trade
R[34]["v1_day"] = True                                         # a Model V1 day
R[39] = row(39, "frozen", ev="FOMC")                           # the last row: cell b, still open
R = [r for i, r in enumerate(R) if i not in (22,)]             # session 22 is missing
for j in (23, 24, 25, 26): R[[r["day"] for r in R].index(D[j])].update(row(j, "calm"))      # four calm nights right after the hole
tags, frozen, raw = TG.derive(R, D[2]); got = {(t["day"], t["cell"][0]): t for t in tags}; fz = {t["day"]: t for t in frozen}
exp = {(D[1], "a"): "before_start", (D[8], "a"): "closed", (D[9], "a"): "skipped_own_trade_open", (D[14], "a"): "blocked", (D[18], "a"): "dropped_no_full_session",
       (D[23], "a"): "blocked", (D[24], "a"): "blocked", (D[25], "a"): "blocked", (D[26], "a"): "blocked", (D[28], "a"): "closed", (D[31], "b"): "closed",
       (D[34], "a"): "blocked", (D[39], "b"): "open"}
bad = [(k, v, got.get(k, {}).get("status")) for k, v in exp.items() if got.get(k, {}).get("status") != v] + [("unexpected", k) for k in got if k not in exp]
chk = [got[(D[8], "a")]["hold"] == 2 and abs(got[(D[8], "a")]["ret_bp"] - (100.9 / 99.1 - 1) * 1e4) < 1e-6,
       got[(D[14], "a")]["blocked_by"] == "frozen_signal_previous_day+frozen_trade_open", all(got[(D[j], "a")]["blocked_by"] == "rows_missing_within_4_sessions" for j in (23, 24, 25, 26)),
       got[(D[34], "a")]["blocked_by"] == "model_v1_day", sorted(fz) == [D[6], D[13]], fz[D[6]]["hold"] == 1 and fz[D[13]]["hold"] == 2, got[(D[31], "b")]["event"] == "CPI"]
# a Model V1 day on D-1 and the gap-open exit with a dividend
R2 = [row(i, {5: "calm", 6: "flat"}.get(i, "flat")) for i in range(12)]; R2[4]["v1_day"] = True; t2, _, _ = TG.derive(R2, D[0]); chk.append(t2[0]["blocked_by"] == "model_v1_day_previous_day")
R3 = [row(i, {5: "calm"}.get(i, "flat")) for i in range(12)]; R3[6].update(o0930=99.3, div=0.2); t3, _, _ = TG.derive(R3, D[0])
chk.append(t3[0]["status"] == "closed" and t3[0]["how"] == "gap_open" and abs(t3[0]["ret_bp"] - ((99.3 + 0.2) / 99.1 - 1) * 1e4) < 1e-6)
# the fact file round trip as main() does it (pandas 3 keeps NaN missing under astype(str))
p = os.path.join(tempfile.mkdtemp(), "f.csv"); pd.DataFrame([{k: str(r[k]) for k in TG.FACTS} for r in R], columns=TG.FACTS).to_csv(p, index=False)
Z = pd.read_csv(p, dtype=str, keep_default_na=False).to_dict("records")
R4 = [dict(r, half=(r["half"] == "True"), v1_day=(r["v1_day"] == "True"), **{k: float(r[k] or "nan") for k in TG.NUM}) for r in Z]; t4, f4, _ = TG.derive(R4, D[2])
chk.append([(t["day"], t["cell"], t["status"], t.get("ret_bp")) for t in t4] == [(t["day"], t["cell"], t["status"], t.get("ret_bp")) for t in tags] and any(r["half"] for r in R4) and R4[0]["ev"] == "")
print("status mismatches:", bad); print("checks:", chk); ok = not bad and all(chk); print("SELFTEST", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
