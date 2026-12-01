"""Cycle 2: join grid labels / option features with the v1 and book features. Market data only (safe for train2).
  py -3.14 -X utf8 confluence_v2_merge.py   -> confluence_v2_tune.parquet, confluence_v2_confirm.parquet (features only), confluence_v2_allblocks.json"""
import os, json, numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); J = lambda f: os.path.join(AN, f)
F1 = pd.read_parquet(J("confluence_v1_feats.parquet")); F2 = pd.read_parquet(J("confluence_v2_bookfeats.parquet"))
blk = json.load(open(J("confluence_v1_blocks.json"))); blk.update(json.load(open(J("confluence_v2_bookblocks.json"))))
F = F1.drop(columns=["y_call", "y_put"]).merge(F2, on=["date", "e"], how="left")
for name, src in (("tune", "confluence_v2_labels_tune.parquet"), ("confirm", "confluence_v2_optfeats_confirm.parquet")):
    if not os.path.exists(J(src)):
        print("missing", src); continue
    L = pd.read_parquet(J(src)); L["e"] = L.e.astype(np.int16); M = L.merge(F, on=["date", "e"], how="inner")
    # option-price block (unit-free, same formula for SPX and SPY): is the ATM straddle cheap or dear against the expected remaining move?
    M["O_cheap"] = np.clip((M.strad / M.K) / np.maximum(2 * M.P_est / M.c, 1e-6), 0, 5).astype(np.float32)
    M["O_strad_pct"] = (M.strad / M.K * 100).astype(np.float32); M["O_c_spr"] = M.c_spr.astype(np.float32); M["O_p_spr"] = M.p_spr.astype(np.float32)
    M["O_chg15"] = np.clip(M.get("strad_chg15_sameK", np.nan), -0.6, 0.6).astype(np.float32); M["O_skew"] = ((M.c_ask - M.p_ask) / M.strad).astype(np.float32)
    M.to_parquet(J(f"confluence_v2_{name}.parquet"), index=False); print(name, "rows", len(M), "days", M.date.nunique(), "cols", M.shape[1])
blk.update({k: "O" for k in ("O_cheap", "O_strad_pct", "O_c_spr", "O_p_spr", "O_chg15", "O_skew")}); json.dump(blk, open(J("confluence_v2_allblocks.json"), "w"))
print("blocks", pd.Series(blk).value_counts().to_dict())
