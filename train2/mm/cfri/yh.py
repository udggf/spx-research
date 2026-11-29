import json, urllib.request, pandas as pd, zoneinfo
NY=zoneinfo.ZoneInfo("America/New_York")
p1=int(pd.Timestamp("1993-01-01",tz="UTC").timestamp()); p2=int(pd.Timestamp("2015-01-10",tz="UTC").timestamp())
u=f"https://query1.finance.yahoo.com/v8/finance/chart/SPY?period1={p1}&period2={p2}&interval=1d"
j=json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0 (research script)"}),timeout=90).read())
r=j["chart"]["result"][0]; q=r["indicators"]["quote"][0]
d=pd.DataFrame({"date":pd.to_datetime(r["timestamp"],unit="s",utc=True).tz_convert(NY).strftime("%Y-%m-%d"),"open":q["open"],"high":q["high"],"low":q["low"],"close":q["close"]}).dropna()
d.to_csv("spy_daily_1993_2014_yahoo.csv",index=False); print(len(d), d.date.min(), d.date.max())
