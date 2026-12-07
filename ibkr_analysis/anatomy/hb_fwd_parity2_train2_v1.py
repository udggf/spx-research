#!/usr/bin/env python3
"""Fable audit finding 4 (8 Dec 2026): TWO-SIDED parity of the busy-hour forward recorder's own functions against the filed test rows,
over all of 10 Jan 2022 - 29 Dec 2023 (the recorder's built-in check covers Oct-Dec 2023 and one side only). Reads no new day; writes
hb_fwd_parity2_v1.json. The frozen recorder is imported, not edited."""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import hb_fwd_record_train2_v1 as HB
HC = HB.HC; lo, hi = 20220110, 20231229
Z = HB.frozen(); ZC = HC.frozen()
rth = HC.bars_frame([f for f in sorted(glob.glob(os.path.join(HC.MOO, "*.parquet"))) if "2022-01" <= os.path.basename(f)[:7] <= "2023-12"], 20220103, hi)
R = HC.card(os.path.join(HERE, "ag_a12_dataset.npz"), rth, lo, hi, ZC); R = HB.flag(R[np.isfinite(R.move_c)], rth, Z)
F = pd.read_csv(os.path.join(HERE, "hbc_trades_v1.csv")); F = F[(F.d >= lo) & (F.d <= hi)]; qd = set(pd.read_csv(os.path.join(HERE, "svs9_trades_build_v1.csv")).d.astype(int)) | set(F.d.astype(int))
mine = R[(R.net >= 1 - 1e-9) & (R.busy == 1)]; M = mine.merge(F[["d", "t", "net", "rem", "rv60"]], on=["d", "t"], how="outer", suffixes=("", "_filed"), indicator=True); both = M[M._merge == "both"]; om = M[M._merge == "left_only"]
out = dict(span=[lo, hi], filed_rows=int(len(F)), my_busy_rows=int(len(mine)), both=int(len(both)), only_filed=int((M._merge == "right_only").sum()), only_mine=int(len(om)), only_mine_on_filed_days=int(om.d.isin(set(F.d.astype(int))).sum()),
           only_mine_on_known_quote_days=int(om.d.isin(qd).sum()), max_net_diff=float((both.net - both.net_filed).abs().max()), max_move_diff_c=float((both.move_c - both.rem).abs().max()), max_rv60_rel_diff=float(((both.rv60 - both.rv60_filed).abs() / both.rv60_filed).max()),
           u2_mine=int((mine.net >= 2 - 1e-9).sum()), u2_filed=int((F.net >= 2 - 1e-9).sum()))
out["PARITY_TWO_SIDED"] = bool(out["only_filed"] == 0 and out["only_mine_on_filed_days"] == 0 and out["both"] > 100 and out["max_net_diff"] < 1e-6 and out["max_move_diff_c"] < 1e-6 and out["max_rv60_rel_diff"] < 1e-9)
print(json.dumps(out, indent=1)); json.dump(out, open(os.path.join(HERE, "hb_fwd_parity2_v1.json"), "w"), indent=1)
