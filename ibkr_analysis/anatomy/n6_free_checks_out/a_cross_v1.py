import numpy as np, pandas as pd
MM="/home/replay/mm"
def load(sym):
    m=pd.read_parquet(MM+"/in/moomoo/1m/%s/2026-11.parquet"%sym)
    ts=pd.to_datetime(m.time_key); m["date"]=ts.dt.strftime("%Y-%m-%d"); m["m"]=ts.dt.hour*60+ts.dt.minute
    return m[(m.m>=571)&(m.m<=960)].drop_duplicates(["date","m"]).set_index(["date","m"]).sort_index()
S={s:load(s) for s in ("SPY","QQQ","DIA","IWM")}
def hm(x): return "%02d:%02d"%(x//60,x%60)
d="2026-11-19"; r=S["SPY"].loc[d]
print(r.loc[15*60+47:15*60+55,["open","high","low","close","volume"]].to_string())
for d,a,b in (("2026-11-19",726,815),("2026-11-20",601,622),("2026-11-23",586,607)):
    out=[]
    for s in S:
        x=S[s].loc[d].close; out.append("%s %+.3f%%"%(s,100*(x.loc[b]/x.loc[a]-1)))
    rs=np.log(S["SPY"].loc[d].close).diff(); rq=np.log(S["QQQ"].loc[d].close).diff(); rd=np.log(S["DIA"].loc[d].close).diff()
    w=slice(a-30,b+30)
    print(d,"entry->exit:",", ".join(out),"| corr SPY-QQQ 1m returns whole day %.3f, trade window %.3f; SPY-DIA %.3f"%(rs.corr(rq),rs.loc[w].corr(rq.loc[w]),rs.corr(rd)))
    # residual: SPY 1m return minus beta*QQQ; biggest
    beta=np.polyfit(rq.dropna(),rs.dropna(),1)[0]; res=(rs-beta*rq).abs(); print("   largest |SPY - b*QQQ| 1m residual %.4f%% at %s (b %.2f); in trade window max %.4f%%"%(100*res.max(),hm(int(res.idxmax())),beta,100*res.loc[a:b].max()))
