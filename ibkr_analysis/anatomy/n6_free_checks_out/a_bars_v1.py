import numpy as np, pandas as pd
MM="/home/replay/mm"
m=pd.read_parquet(MM+"/in/moomoo/1m/SPY/2026-11.parquet")
ts=pd.to_datetime(m.time_key); m["date"]=ts.dt.strftime("%Y-%m-%d"); m["m"]=ts.dt.hour*60+ts.dt.minute
y=pd.read_parquet(MM+"/ag_work/a17_fwd/yahoo_SPY_1m.parquet")
T=[("2026-11-19",725,726,815,-1,-452.78),("2026-11-20",600,601,622,1,-622.57),("2026-11-23",585,586,607,-1,-422.87)]
def hm(x): return "%02d:%02d"%(x//60,x%60)
for d,tm,em,xm,sg,res in T:
    md=m[(m.date==d)]; rth=md[(md.m>=571)&(md.m<=960)]
    dup=int(rth.duplicated("m").sum()); miss=sorted(set(range(571,961))-set(rth.m)); 
    r=rth.drop_duplicates("m").set_index("m").sort_index()
    stale=int(((r.open==r.high)&(r.high==r.low)&(r.low==r.close)&(r.volume<=0)).sum()); zerov=int((r.volume<=0).sum())
    jumps=(r.open - r.close.shift(1)).abs(); bigj=jumps[jumps>0.30]
    rr=(r.high-r.low); 
    print("=== %s trade tm %s (%s) entry close of bar %s, exit close of bar %s, side %+d, result %.2f"%(d,tm,hm(tm),hm(em),hm(xm),sg,res))
    print(" moomoo RTH bars %d dup %d missing %s stale(flat,0vol) %d zero-vol %d; open-vs-prior-close gaps>30c: %s"%(len(r),dup,miss[:10],stale,zerov,bigj.round(3).to_dict()))
    print(" day open %.2f high %.2f low %.2f close %.2f; prior close(last_close) %.2f; 1m range median %.3f max %.3f at %s"%(r.open.iloc[0],r.high.max(),r.low.min(),r.close.iloc[-1],r.last_close.iloc[0],rr.median(),rr.max(),hm(int(rr.idxmax()))))
    ent=r.close.loc[em]; ex=r.close.loc[xm]; print(" entry %.3f exit %.3f move %.3f -> recomputed %.2f c (x68000/px)"%(ent,ex,ex-ent,sg*(ex/ent-1)*68000))
    seg=r.loc[tm-3:xm+3,["open","high","low","close","volume"]]
    yd=y[y.date==d].drop_duplicates("m").set_index("m").sort_index()
    if len(yd):
        j=r.join(yd[["open","high","low","close","volume_raw"]],rsuffix="_y",how="inner")
        dc=(j.close-j.close_y).abs()
        print(" Yahoo bars %d, joined %d; |close diff| median %.4f, 99pct %.4f, max %.4f at %s; within 1c %.1f%%; vol corr %.3f"%(len(yd),len(j),dc.median(),dc.quantile(.99),dc.max(),hm(int(dc.idxmax())),100*(dc<=0.01).mean(),np.corrcoef(j.volume,j.volume_raw)[0,1]))
        ye=yd.close.get(em); yx=yd.close.get(xm)
        print(" Yahoo entry %s exit %s -> %.2f c"%(ye,yx,sg*(yx/ye-1)*68000 if ye and yx else float("nan")))
        seg=seg.join(yd[["close"]].rename(columns={"close":"close_y"}))
    else: print(" Yahoo: no bars this day")
    seg.index=[hm(i) for i in seg.index]; print(seg.to_string())
