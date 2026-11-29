import pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
N=pd.read_csv("E_options_study_out_v1/E_options_nights_v1.csv",dtype={"exit":str}); N["exit"]=N.exit.str.zfill(4)
E=pd.read_csv("playbook_E_blotter_unit_v1.csv"); E=E[E.config=="L1=OFF L2=OFF L3=OFF"]
E["gap"]=(pd.to_datetime(E.exit_date.str[:10])-pd.to_datetime(E.entry_date)).dt.days
U=N[N.usable==1].merge(E[["entry_date","gap"]],left_on="date",right_on="entry_date")
print("count only (no returns): VIX 20-25 weekend nights with otm10/1559 usable:", len(U[(U.band=="20-25")&(U.gap>=3)&(U.exit=="1559")&(U.arm=="otm10")]), "| 15-20:", len(U[(U.band=="15-20")&(U.gap>=3)&(U.exit=="1559")&(U.arm=="otm10")]))
