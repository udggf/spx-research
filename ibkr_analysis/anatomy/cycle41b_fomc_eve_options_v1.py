"""Cycle 41 stage 2 (design: CYCLE_LOG_0dte_v1.md, "Cycle 41 design" reading rule and the stage 2 lines in "Cycle 41 RESULT, stage 1";
committed BEFORE the first run). The eve of a scheduled Federal Reserve decision as a next-day SPX call, on the quotes already owned.
On day D (the session before decision day F): SPXW call, at-the-money by put-call parity of its own expiry, bought at the 16:01 New York ask
(first of 16:01-16:03 with a valid call and put at one strike); sold on F at the bid (first row within 3 minutes after the stamp);
missing / NaN / <= 0 bid = $0; $2.60 a contract round trip.
  PRIMARY      E1 (expires on F), sold at 13:55, before the 14:00 statement
  information  E1 sold at 09:36; E2 (expires one session after F) sold at 13:55; both also at 15:55 for reference
Groups: EVE = D is the session before a scheduled decision (the FOMC flag of ~/mm/conf_v1/cycle41_sessions_v1.csv); CONTROL = every other day.
The pricing function is cycle 38's (cycle 33's reviewed code with the exit loop), used unchanged with these exit stamps.
Usage (train2, from ~/mm/conf_v1): nice -n 10 ~/mm/venv/bin/python cycle41b_fomc_eve_options_v1.py"""
import json, os
from multiprocessing import Pool
import numpy as np, pandas as pd
import cycle38_exit_time_v1 as c38

c38.EXITS = dict(X0936=576, X1355=835, X1555=955); c38.STAMPS = [961, 962, 963] + [m + j for m in c38.EXITS.values() for j in range(4)]   # set before the workers are started
HERE = os.path.dirname(os.path.abspath(__file__)); FORMS = [f"{e}_{x}" for e in c38.EXP for x in c38.EXITS]; st, welch = c38.st, c38.welch

if __name__ == "__main__":
    with Pool(4) as p: R = p.map(c38.one, c38.DAYS, chunksize=8)
    R = {r["date"]: r for r in R}; rows = []; drop = dict(half_day=0, no_entry=0)
    for d in c38.DAYS[:-1]:
        x = c38.NEXT[d]; r = R[d]
        if d in c38.HALF or x in c38.HALF: drop["half_day"] += 1; continue
        if "E1" not in r: drop["no_entry"] += 1; continue
        row = dict(date=d, x=x)
        for e in c38.EXP:
            if e not in r: drop[e + "_no_entry"] = drop.get(e + "_no_entry", 0) + 1; continue
            ex, K, ask, F = r[e]
            for xn in c38.EXITS:
                b = R[x]["exit"][xn].get((ex, K))
                if b is None: drop[f"{e}_{xn}_no_exit_row"] = drop.get(f"{e}_{xn}_no_exit_row", 0) + 1; continue
                row[f"{e}_{xn}"] = (b - ask - c38.COMM) / ask * 100; row[f"{e}_{xn}_idx"] = (b - ask - c38.COMM) / F * 100
            row[e + "_ask"] = ask
        rows.append(row)
    T = pd.DataFrame(rows).set_index("date")
    S1 = pd.read_csv(os.path.join(HERE, "cycle41_sessions_v1.csv")); eve = set(S1[S1.FOMC.astype(str) == "True"].date)
    T["grp"] = np.where(T.index.isin(eve), "EVE", "CONTROL"); T.to_csv(os.path.join(HERE, "cycle41b_sessions_v1.csv"))
    res = dict(sessions=int(len(T)), drops=drop, days=T.grp.value_counts().to_dict(), median_premium_usd=dict(EVE=round(float(T[T.grp == "EVE"].E1_ask.median() * 100)), CONTROL=round(float(T[T.grp == "CONTROL"].E1_ask.median() * 100))))
    ctl = T[T.grp == "CONTROL"]; ctl2 = ctl[pd.to_datetime(ctl.index).dayofweek == 1]      # review of stage 1: decision eves are Tuesdays (83 of 86), so a Tuesday-only control is printed and required too
    for grp in ("EVE", "CONTROL"):
        X = T[T.grp == grp]; res[grp] = {}
        for nm in FORMS:
            a = st(X[nm]); a["welch_t_vs_control"] = round(welch(X[nm], ctl[nm]), 2) if grp == "EVE" else None; a["welch_t_vs_tuesday_control"] = round(welch(X[nm], ctl2[nm]), 2) if grp == "EVE" else None; a["pnl_pct_of_index"] = st(X[nm + "_idx"]).get("mean")
            if grp == "EVE": a["by_year"] = {y: [int(q.notna().sum()), round(float(q.mean()), 1)] for y, q in X[nm].groupby(X.index.str[:4])}
            res[grp][nm] = a
        print(chr(10) + "== " + grp, flush=True); [print(nm, {k_: v for k_, v in a.items() if k_ != "raw"}, flush=True) for nm, a in res[grp].items()]
    a = res["EVE"]["E1_X1355"]
    res["verdict"] = "FORWARD PAPER" if a.get("raw", [0, 0])[0] > 0 and a.get("raw", [0, 0])[1] >= 2 and welch(T[T.grp == "EVE"]["E1_X1355"], ctl["E1_X1355"]) >= 2 and welch(T[T.grp == "EVE"]["E1_X1355"], ctl2["E1_X1355"]) >= 2 else ("lead kept on the forward record, not a pass" if a.get("raw", [0, 0])[0] > 0 else "closed in this form")
    res["tuesday_control"] = {nm: st(ctl2[nm]) for nm in FORMS}; print("Tuesday control:", {nm: [v.get("n"), v.get("mean")] for nm, v in res["tuesday_control"].items()})
    print({k_: v for k_, v in res.items() if k_ in ("verdict", "drops", "days", "sessions", "median_premium_usd")}); json.dump(res, open(os.path.join(HERE, "cycle41b_results_v1.json"), "w"), indent=1)
