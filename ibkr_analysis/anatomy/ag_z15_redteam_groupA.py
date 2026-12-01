"""Red-team decomposition of Z15 Stage 1 on Group A (2016-2023 ONLY; Group B sealed untouched)."""
import os, numpy as np, pandas as pd, lightgbm as lgb

OUT = os.path.expanduser("~/mm/z15")
DF = pd.read_parquet(os.path.join(OUT, "z15_groupA_rows.parquet"))
day_tbl = DF[(DF.fill == "cross") & (~DF.fomc)].drop_duplicates(["date", "tm"]).sort_values(["date", "tm"]).reset_index(drop=True)
day_tbl["abs_gap"] = day_tbl["L_gap"].abs()
day_tbl["abs_Dbody"] = day_tbl["T_D_body"].abs()
day_tbl["abs_4hbody"] = day_tbl["T_4h_body"].abs()
day_tbl["abs_conf"] = day_tbl["conf_score"].abs()
mfeats = ["prev_gex_z", "prev_dix", "prev_vix", "M_pct", "M_over_rv60", "L_rng_adr", "L_adr_rank",
          "L_vol60", "L_eff", "abs_gap", "abs_Dbody", "abs_4hbody", "abs_conf", "C_D_nr7", "C_D_wide", "wd"]
par = dict(objective="regression", learning_rate=0.05, num_leaves=4, min_data_in_leaf=30,
           lambda_l2=20.0, feature_fraction=0.8, bagging_fraction=0.8, bagging_freq=1, verbose=-1, seed=7)

sub = day_tbl[(day_tbl.tm == 900) & (day_tbl.year >= 2017)].copy().reset_index(drop=True)
sub["pred_move"] = np.nan; sub["q50"] = np.nan; sub["q65"] = np.nan
for yr in range(2018, 2024):
    tr = sub["year"] < yr; te = sub["year"] == yr
    print(f"yr {yr}: tr={tr.sum()}, te={te.sum()}")
    if tr.sum() < 80 or te.sum() == 0:
        continue
    m = lgb.train(par, lgb.Dataset(sub.loc[tr, mfeats], np.clip(sub.loc[tr, "y_move"].values, 0, 5.0)), 60)
    p_tr = m.predict(sub.loc[tr, mfeats]); p_te = m.predict(sub.loc[te, mfeats])
    sub.loc[te, "pred_move"] = p_te
    sub.loc[te, "q50"] = float(np.quantile(p_tr, 0.50))
    sub.loc[te, "q65"] = float(np.quantile(p_tr, 0.65))
    if yr == 2023:
        imp = pd.Series(m.feature_importance("gain"), index=mfeats).sort_values(ascending=False)
        print("Top move-model features (2023 fit):", imp.head(8).round(1).to_dict())

D = DF[(DF.tm == 900) & (~DF.fomc) & (DF.fill == "cross") & (DF.z == 0.5) & (DF.W == 20.0)].merge(
    sub[["date", "pred_move", "q50", "q65"]], on="date", how="inner")
D19 = D[D.pred_move.notna()]

def show(name, g):
    if not len(g):
        print(name, "EMPTY"); return
    yrs = g.groupby("year").ret_risk.mean().round(2).to_dict()
    pcs = g[g.stype == "PCS"]; ccs = g[g.stype == "CCS"]
    pm = pcs.ret_risk.mean() if len(pcs) else np.nan
    cm = ccs.ret_risk.mean() if len(ccs) else np.nan
    print(f"{name:32s} | n={len(g):4d} mean={g.ret_risk.mean():+6.2f}% win={(g.ret_risk > 0).mean() * 100:4.1f}% | PCS={pm:+5.2f}%(n={len(pcs)}) CCS={cm:+5.2f}%(n={len(ccs)}) | yrs={yrs}")

print("\n=== RED-TEAM DECOMPOSITION (15:00, z=0.5, W=20, 2019-2023 OOF) ===")
c_same = ((D19.stype == "PCS") & (D19.conf_score >= 0.15)) | ((D19.stype == "CCS") & (D19.conf_score <= -0.15))
c_opp  = ((D19.stype == "CCS") & (D19.conf_score >= 0.15)) | ((D19.stype == "PCS") & (D19.conf_score <= -0.15))
q50_lo = D19.pred_move <= D19.q50
q50_hi = D19.pred_move > D19.q50
show("1. CONF015 ALL 2019-23", D19[c_same])
show("2. OPPOSITE-SIDE ALL 2019-23", D19[c_opp])
show("3. CONF015 + MOV<=q50 (PASS)", D19[c_same & q50_lo])
show("4. CONF015 + MOV>q50 (SKIPPED)", D19[c_same & q50_hi])
show("5. OPP-SIDE + MOV<=q50", D19[c_opp & q50_lo])
show("6. BASE PCS + MOV<=q50", D19[(D19.stype == "PCS") & q50_lo])
show("7. BASE CCS + MOV<=q50", D19[(D19.stype == "CCS") & q50_lo])
show("8. BASE PCS ALL 2019-23", D19[D19.stype == "PCS"])
show("9. BASE CCS ALL 2019-23", D19[D19.stype == "CCS"])

s19 = sub[sub.pred_move.notna()]
lo_m = s19[s19.pred_move <= s19.q50]; hi_m = s19[s19.pred_move > s19.q50]
print(f"\nMove-model q50 diagnostic (n_lo={len(lo_m)}, n_hi={len(hi_m)}):")
print(f"  mean |close-F|/M: lo={lo_m.y_move.mean():.3f} vs hi={hi_m.y_move.mean():.3f} | P(>1.0): lo={(lo_m.y_move > 1).mean() * 100:.1f}% vs hi={(hi_m.y_move > 1).mean() * 100:.1f}% | P(>1.5): lo={(lo_m.y_move > 1.5).mean() * 100:.1f}% vs hi={(hi_m.y_move > 1.5).mean() * 100:.1f}%")
print(f"  mean M (pts): lo={lo_m.M.mean():.2f} vs hi={hi_m.M.mean():.2f} | mean prev_vix: lo={lo_m.prev_vix.mean():.1f} vs hi={hi_m.prev_vix.mean():.1f} | mean prev_gex_z: lo={lo_m.prev_gex_z.mean():+.2f} vs hi={hi_m.prev_gex_z.mean():+.2f}")
print("  Share of days in lo by year:", s19.groupby("year").apply(lambda g: round((g.pred_move <= g.q50).mean() * 100, 1)).to_dict())
