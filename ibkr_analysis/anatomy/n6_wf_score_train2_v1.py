#!/usr/bin/env python3
"""N6 stage-1 score, walk-forward: for each test year 2022-2025 the ridge is fitted only on earlier kept sessions (last 5 purged), exactly as in n6_gate_train2_v1.py fit_fold.
The frozen N6 is not used or changed. Output n6_out/n6_wf_scores_v1.parquet: SPY rows, date, decision minute, call-target and put-target predictions in volatility units."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.argv = ["n6_gate", "gate"]
s = open(os.path.join(HERE, "n6_gate_train2_v1.py"), encoding="utf-8").read(); G = {"__file__": os.path.join(HERE, "n6_gate_train2_v1.py"), "__name__": "n6g"}
exec(compile(s[: s.index("def stage2_inputs(m_fit):")], "n6_gate_top", "exec"), G)
dt, tm, sym, vol, Y, SESS, ROWOK = G["dt"], G["tm"], G["sym"], G["vol"], G["Y"], G["SESS"], G["ROWOK"]; out = []
for f in G["FOLDS"]:
    s_tr = SESS[SESS <= f["tr_end"]][:-5]; m_tr = np.isin(dt, s_tr) & ROWOK; med = float(np.median(vol[m_tr])); u = vol / med; Zs = Y / u[:, None]; cap = float(np.quantile(np.abs(Zs[m_tr]), 0.998)); Zc = np.clip(Zs, -cap, cap)
    pred, _ = G["stage1_fit"](m_tr, Zc, f["name"]); te = np.where((sym == 0) & (dt >= f["te"][0]) & (dt <= f["te"][1]))[0]; p = pred(te)
    out.append(pd.DataFrame(dict(di=dt[te], m=tm[te], n6_call=p[:, 1], n6_put=p[:, 5]))); print(f["name"], "train rows", int(m_tr.sum()), "scored", len(te), flush=True)
o = pd.concat(out).sort_values(["di", "m"]).drop_duplicates(["di", "m"]); o.to_parquet(os.path.join(HERE, "n6_out", "n6_wf_scores_v1.parquet"), index=False)
g = pd.read_csv(os.path.join(HERE, "n6_out", "n6_gate_trades_v1.csv")); j = g.merge(o, left_on=["date", "tm"], right_on=["di", "m"]); z = np.where(j["action"] == 1, j["n6_call"], j["n6_put"]) * j["u"]
print("rows", len(o), "| check against the gate trades: matched", len(j), "of", len(g), "correlation of my score with the recorded entry score %.4f" % np.corrcoef(z, j["score_c"])[0, 1]); print("N6_WF_END")
