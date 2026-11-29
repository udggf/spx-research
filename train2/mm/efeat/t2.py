import pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
N=pd.read_csv("E_options_study_out_v1/E_options_nights_v1.csv",dtype={"exit":str}); N["exit"]=N.exit.str.zfill(4)
E=pd.read_csv("playbook_E_blotter_unit_v1.csv"); E=E[E.config=="L1=OFF L2=OFF L3=OFF"]
E["gap"]=(pd.to_datetime(E.exit_date.str[:10])-pd.to_datetime(E.entry_date)).dt.days
U=N[N.usable==1].merge(E[["entry_date","gap"]],left_on="date",right_on="entry_date")
for b in ["20-25","15-20"]:
  for wk in [True,False]:
    d=U[(U.band==b)&((U.gap>=3)==wk)&(U.exit=="1559")&(U.arm=="otm10")]; r=d.r.values
    rng=np.random.default_rng(7); bt=np.array([rng.choice(r,len(r)).mean() for _ in range(10000)])
    print(b,"weekend" if wk else "weekday","n",len(r),"mean %+.2f med %+.2f ci [%+.2f %+.2f] >=3x %d"%(r.mean(),np.median(r),*np.percentile(bt,[2.5,97.5]),(r>=2).sum()))
    if wk: print("   ",[(a,int(s),round(v,2)) for a,s,v in zip(d.date,d.side,d.r)])
