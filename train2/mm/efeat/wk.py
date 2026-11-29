import pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
N=pd.read_csv("E_options_study_out_v1/E_options_nights_v1.csv",dtype={"exit":str}); N["exit"]=N.exit.str.zfill(4)
E=pd.read_csv("playbook_E_blotter_unit_v1.csv"); E=E[E.config=="L1=OFF L2=OFF L3=OFF"]
E["gap"]=(pd.to_datetime(E.exit_date.str[:10])-pd.to_datetime(E.entry_date)).dt.days
U=N[N.usable==1].merge(E[["entry_date","gap"]],left_on="date",right_on="entry_date")
W=U[(U.vix_prev if "vix_prev" in U else U.band.isin(["25-30","30-40","40+"])) & (U.gap>=3) & (U.exit=="1559")] if False else U[U.band.isin(["25-30","30-40","40+"])&(U.gap>=3)&(U.exit=="1559")]
for arm in ["otm10","ref_atm","otm20"]:
  d=W[W.arm==arm].sort_values("date"); r=d.r.values
  rng=np.random.default_rng(7); b=np.array([rng.choice(r,len(r)).mean() for _ in range(10000)])
  eq=np.cumprod(1+0.01*r); dd=(eq/np.maximum.accumulate(eq)-1).min()
  x20=d[d.yr!=2020].r
  print(arm,"n",len(r),"mean %.2f med %.2f ci [%.2f %.2f] >=3x %d | 1%%/night total %+.1f%% maxDD %.1f%% | ex2020 n %d mean %.2f"%(r.mean(),np.median(r),*np.percentile(b,[2.5,97.5]),(r>=2).sum(),(eq[-1]-1)*100,dd*100,len(x20),x20.mean()))
  print("   ",[(a,int(s),round(v,2)) for a,s,v in zip(d.date,d.side,d.r)])
