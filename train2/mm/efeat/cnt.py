import pandas as pd, numpy as np, json, urllib.request
V=pd.read_csv("/home/replay/fwdB/data/VIX_current.csv"); V["d"]=pd.to_datetime(V.DATE,format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); v=V.set_index("d").CLOSE
S=pd.read_csv("/home/replay/fwdB/data/spy_daily_current.csv"); S["date"]=S.date.astype(str).str[:10]
def gaps(dates):
    d=pd.to_datetime(pd.Series(dates)); return (d.shift(-1)-d).dt.days.values
S["gap"]=gaps(S.date); S["vprev"]=S.date.map(lambda x: v[v.index<x].iloc[-1] if (v.index<x).any() else np.nan)
q=S[(S.gap>=3)&(S.vprev>=25)]
E=pd.read_csv("playbook_E_blotter_unit_v1.csv"); E=E[E.config=="L1=OFF L2=OFF L3=OFF"]
print("2015-26 pre-gap sessions with prior VIX>=25:",len(q),"by year",q.date.str[:4].value_counts().sort_index().to_dict())
print("of which in E blotter (2016-23):",q.date.isin(E.entry_date).sum())
# long history: VIX-only count of pre-gap days (weekday gaps from VIX dates)
vv=V[["d","CLOSE"]].copy(); vv["gap"]=gaps(vv.d); vv["vprev"]=vv.CLOSE.shift(1)
o=vv[(vv.gap>=3)&(vv.vprev>=25)&(vv.d<"2015-01-01")&(vv.d>="1993-02-01")]
print("1993-2014 pre-gap sessions with prior VIX>=25:",len(o),"by year",o.d.str[:4].value_counts().sort_index().to_dict())
