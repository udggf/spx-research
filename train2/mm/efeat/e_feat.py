import pandas as pd, numpy as np
N=pd.read_csv("E_options_study_out_v1/E_options_nights_v1.csv",dtype={"exit":str}); N["exit"]=N.exit.str.zfill(4)
E=pd.read_csv("playbook_E_blotter_unit_v1.csv"); E=E[E.config=="L1=OFF L2=OFF L3=OFF"]
E["wd"]=pd.to_datetime(E.entry_date).dt.dayofweek; E["gap"]=(pd.to_datetime(E.exit_date.str[:10])-pd.to_datetime(E.entry_date)).dt.days
U=N[(N.usable==1)].merge(E[["entry_date","wd","gap","vix_prev","move_in_sd","move_1550_1559_pct","close_window_relvol","pos_in_day_range"]],left_on="date",right_on="entry_date")
U=U[U.vix_prev>=25]
for arm in ["otm10","otm20","otm30","plc10","plc30","ref_atm"]:
  for ex in ["0931","1559"]:
    d=U[(U.arm==arm)&(U.exit==ex)]
    if not len(d): continue
    g=d.groupby(d.gap>=3).r.agg(["size","mean","median",lambda x:(x>=2).sum()])
    s=d.groupby("side").r.agg(["size","mean"])
    print(arm,ex,"| gap>=3:",g.round(2).values.tolist(),"| side:",s.round(2).values.tolist())
# premium cheapness: ask as % of spot vs vix-implied overnight sd
d=U[(U.arm=="otm10")&(U.exit=="1559")].copy()
d["prem_pct"]=d.entry_ask/d.spot*100; d["sd1"]=d.vix_prev/np.sqrt(252)*np.sqrt(d.gap.clip(1,3))
d["cheap"]=d.prem_pct/d.sd1
print(d[["date","side","gap","vix_prev","entry_ask","prem_pct","cheap","r"]].sort_values("r",ascending=False).head(12).round(3).to_string())
print(d.groupby(pd.qcut(d.cheap,3)).r.agg(["size","mean","median"]).round(2))
print(d.groupby("side").apply(lambda g: pd.Series(dict(n=len(g),cheap=g.cheap.median(),r=g.r.mean()))).round(3))
