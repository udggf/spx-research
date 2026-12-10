import numpy as np, pandas as pd
MM="/home/replay/mm"
db=pd.read_parquet(MM+"/oos/dbn_spy_1m/2026.parquet"); db["date"]=db.date.astype(str).str[:10]
print("dbn minute convention sample:", db[(db.date=="2026-06-26")].minute.min(), db[(db.date=="2026-06-26")].minute.max())
for d,mm in (("2026-06-09",951),("2026-06-26",960),("2026-10-07",893),("2026-11-04",601),("2026-11-05",791),("2026-11-19",951)):
    mo=pd.read_parquet(MM+"/in/moomoo/1m/SPY/%s.parquet"%d[:7]); ts=pd.to_datetime(mo.time_key); mo["date"]=ts.dt.strftime("%Y-%m-%d"); mo["m"]=ts.dt.hour*60+ts.dt.minute
    day=mo[(mo.date==d)&(mo.m>=571)&(mo.m<=960)]
    hi=day.high.max(); lo=day.low.min(); x=day[day.m==mm].iloc[0]
    hi_wo=day[day.m!=mm].high.max(); lo_wo=day[day.m!=mm].low.min()
    s="%s m%d (%02d:%02d end): moomoo O %.2f H %.2f L %.2f C %.2f | day H %.2f L %.2f; without this bar H %.2f L %.2f -> day range %.2f vs %.2f"%(d,mm,mm//60,mm%60,x.open,x.high,x.low,x.close,hi,lo,hi_wo,lo_wo,hi-lo,hi_wo-lo_wo)
    dd=db[db.date==d]
    if len(dd):
        z=dd[dd.minute.isin([mm-1])]  # dbn start-stamped minute = moomoo end-stamp - 1
        if len(z): z=z.iloc[0]; s+=" | Databento mid bar (start %d): H %.3f L %.3f C %.3f"%(mm-1,z.M_high,z.M_low,z.M_close)
    print(s)
