import glob, numpy as np, pandas as pd
MM="/home/replay/mm"; W=MM+"/ag_work"
fs=sorted(f for f in glob.glob(MM+"/in/moomoo/1m/SPY/*.parquet") if "2025-10"<=f.split("/")[-1][:7]<="2026-11")
raw=pd.concat([pd.read_parquet(f,columns=["time_key","open","high","low","close","volume"]).assign(src=f.split("/")[-1][:7]) for f in fs]); ts=pd.to_datetime(raw.time_key)
raw["date"]=ts.dt.strftime("%Y-%m-%d"); raw["m"]=ts.dt.hour*60+ts.dt.minute
y=pd.read_parquet(W+"/a17_fwd/yahoo_SPY_1m.parquet").assign(src="yahoo")
raw=pd.concat([raw[raw.date<="2026-11-25"], y[(y.date>"2026-11-25")&(y.date<="2026-12-02")]])
r=raw[(raw.m>=571)&(raw.m<=960)&(raw.date>="2025-11-20")].drop_duplicates(["date","m"]).sort_values(["date","m"]).reset_index(drop=True)
rng=r.high-r.low; med=rng.groupby(r.date).transform("median")
uw=r.high-r[["open","close"]].max(axis=1); lw=r[["open","close"]].min(axis=1)-r.low
spk=r[((uw>8*med)|(lw>8*med))&((uw>1.5)|(lw>1.5))]
print("bars scanned %d on %d days; single-bar wick spikes (wick > 8x day median range and > $1.50): %d"%(len(r),r.date.nunique(),len(spk)))
print(spk.assign(uw=uw[spk.index].round(2),lw=lw[spk.index].round(2),med=med[spk.index].round(3))[["date","m","open","high","low","close","uw","lw","med","src"]].to_string())
# close-to-open jumps inside the session
j=(r.open-r.groupby("date").close.shift(1)).abs(); jj=r[j>1.0]; print("intra-session open-vs-prior-close jumps > $1: %d"%len(jj)); print(jj[["date","m","open","close","src"]].assign(j=j[jj.index].round(2)).to_string())
# file boundaries: last close of month vs first open next session (overnight gap, shown)
fb=r.groupby("date").agg(o=("open","first"),c=("close","last"),src=("src","first")); fb["gap"]=fb.o-fb.c.shift(1); fb["src_prev"]=fb.src.shift(1)
print("session gaps where the vendor file changes:"); print(fb[fb.src!=fb.src_prev].round(2).to_string())
# ex-dividend days from moomoo daily none vs qfq
dn=pd.read_parquet(MM+"/in/moomoo/daily/SPY_none.parquet"); dq=pd.read_parquet(MM+"/in/moomoo/daily/SPY_qfq.parquet")
k=dn[["time_key","close"]].merge(dq[["time_key","close"]],on="time_key",suffixes=("_n","_q")); k["ratio"]=k.close_q/k.close_n
k["chg"]=k.ratio.diff().abs()>1e-5; ex=k[k.chg & (k.time_key>="2025-11-20")]
print("ex-dividend dates in the stretch (adjustment-ratio steps):", ex.time_key.str[:10].tolist())
T=pd.read_csv(W+"/n6_reserved/n6_reserved_trades.csv")
exd=set(int(x.replace("-","")) for x in ex.time_key.str[:10]); print("trades on ex-div dates:", T[T.date.isin(exd)].to_dict("records"))
# trades whose day had a spike at or before the exit
sd=spk.assign(di=spk.date.str.replace("-","").astype(int))
for _,t in T.iterrows():
    s=np.load(W+"/n6_reserved/scores/%d.npz"%t.date); jx=np.where(s["tm"]==t.tm)[0][0]; a=0 if t.action=="call_target" else 1; ex_m=int(s["exit_m"][jx,a])
    hit=sd[(sd.di==t.date)&(sd.m<=ex_m)]
    if len(hit): print("trade",t.date,t.tm,t.action,t.result_c,"exit",ex_m,"spike bars at or before exit:",hit.m.tolist())
