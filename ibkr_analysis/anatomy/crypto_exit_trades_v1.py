"""PREREG_2026-12-07_crypto-newrule-exit-rules_v1.md, step 1 (train2 ~/mm/crypto1s): the 574 either-model trades with their market ids -> exit_trades_v1.json"""
import json
import numpy as np
import pandas as pd
from crypto_newrule_wf_v1 import D, fee

X = pd.read_parquet(f"{D}/realask_solxrp_rows_v2.parquet").rename(columns={"p": "p1", "p_m2": "p2"})
B = pd.DataFrame(json.load(open(f"{D}/books_oldrule_rich_v1.json"))); B2 = pd.DataFrame(json.load(open(f"{D}/books_oldrule_rich_solxrp_v1.json")))
W = pd.read_parquet(f"{D}/wf_s1base_preds.parquet", columns=["coin", "t0", "p"]).rename(columns={"p": "p1"}).merge(
    pd.read_parquet(f"{D}/wf_mech_base_preds.parquet", columns=["coin", "t0", "p_m2"]).rename(columns={"p_m2": "p2"}), on=["coin", "t0"]).merge(B.drop(columns=["market_id", "rules", "fee_type"]), on=["coin", "t0"])
c = ["coin", "t0", "p1", "p2", "up_actual", "ask_up", "ask_dn"]; J = pd.concat([X[c], W[c]], ignore_index=True)
J = J.merge(pd.concat([B[["coin", "t0", "market_id"]], B2[["coin", "t0", "market_id"]]]), on=["coin", "t0"], how="left")
for k in ("1", "2"):
    s = np.where(J["p" + k] >= .5, 1, -1); a = np.where(s > 0, J.ask_up, J.ask_dn).astype(float)
    J["s" + k] = s; J["a" + k] = a; J["e" + k] = (np.maximum(J["p" + k], 1 - J["p" + k]) - a - fee(a)); J["e" + k] = J["e" + k].fillna(-9)
c1, c2 = J.e1 >= .03, J.e2 >= .03; T = J[(c1 | c2) & ~(c1 & c2 & (J.s1 != J.s2))].copy(); u = T.e1 >= .03
T["side"] = np.where(u, T.s1, T.s2); T["ask"] = np.where(u, T.a1, T.a2); T["win"] = ((T.up_actual == 1) == (T.side > 0)).astype(int)
T["by"] = np.where((T.e1 >= .03) & (T.e2 >= .03), "both", np.where(u, "S1", "M2"))
out = T[["coin", "t0", "market_id", "side", "ask", "win", "by"]].assign(side=np.where(T.side > 0, "Up", "Down")); print(len(out), "trades; market id missing:", int(out.market_id.isna().sum() + (out.market_id == "").sum()), "total", round(float((out.win / (out.ask + fee(out.ask)) - 1).sum()), 1))
out.to_json(f"{D}/exit_trades_v1.json", orient="records")
