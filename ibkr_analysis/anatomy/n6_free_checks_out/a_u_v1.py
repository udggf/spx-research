import glob, numpy as np, pandas as pd
MM="/home/replay/mm"; MED=None
import pickle; MED=float(pickle.load(open(MM+"/ag_work/n6_out/frozen_v1/params.pkl","rb"))["median_dec_vol_train"])
fs=sorted(f for f in glob.glob(MM+"/in/moomoo/1m/SPY/*.parquet") if "2026-09"<=f.split("/")[-1][:7]<="2026-11")
r=pd.concat([pd.read_parquet(f,columns=["time_key","open","high","low","close"]) for f in fs]); ts=pd.to_datetime(r.time_key); r["date"]=ts.dt.strftime("%Y-%m-%d"); r["m"]=ts.dt.hour*60+ts.dt.minute
r=r[(r.m>=571)&(r.m<=960)&(r.date<="2026-11-25")].drop_duplicates(["date","m"]).sort_values(["date","m"])
def u_of(rr):
    db=rr.groupby("date").agg(h=("high","max"),l=("low","min"),c=("close","last"))
    atr=(db.h-db.l).rolling(14,min_periods=5).mean().shift(1); return (np.maximum(atr,0.0008*db.c.shift(1))/db.c.shift(1))/MED
c=r.copy(); bad=[("2026-10-07",893),("2026-11-04",601)]
for d,mm in bad:
    k=(c.date==d)&(c.m==mm); c.loc[k,"high"]=c.loc[k,["open","close"]].max(axis=1)
u0=u_of(r); u1=u_of(c)
for d in ("2026-11-19","2026-11-20","2026-11-23"): print(d,"u as read %.3f, with the 4 Nov / 7 Oct bad highs removed %.3f (%.1f%%)"%(u0[d],u1[d],100*(u1[d]/u0[d]-1)))
