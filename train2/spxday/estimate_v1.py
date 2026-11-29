"""FREE cost estimate (train2 ~/spxday): SPXW same-day calls + puts at every 5-pt strike from the day low - 10 to the day high + 10
(S&P 500 index daily range from Yahoo), 09:30-16:00 New York, cbbo-1m, 2024-01-02 .. 2025-10-31. Free symbol + cost checks on a sample of
days; nothing is bought. No strategy information is used (every near-the-money contract of every day)."""
import json, os, urllib.request
import numpy as np, pandas as pd, databento as db

key = open(os.path.expanduser("~/.databento_key")).read().strip(); C = db.Historical(key)
p1, p2 = int(pd.Timestamp("2023-12-20", tz="UTC").timestamp()), int(pd.Timestamp("2025-11-05", tz="UTC").timestamp())
url = f"https://query1.finance.yahoo.com/v8/finance/chart/%5EGSPC?period1={p1}&period2={p2}&interval=1d"
r = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research script)"}), timeout=60).read())["chart"]["result"][0]
d = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("America/New_York").strftime("%Y-%m-%d"); q = r["indicators"]["quote"][0]
G = pd.DataFrame(dict(date=d, high=q["high"], low=q["low"])).dropna(); G = G[(G.date >= "2024-01-02") & (G.date <= "2025-10-31")]


def osi(e, cp, k):
    return f"SPXW  {e[2:4]}{e[5:7]}{e[8:10]}{cp}{int(k * 1000):08d}"


plan = []
for x in G.itertuples():
    ks = np.arange(np.floor((x.low - 10) / 5) * 5, np.ceil((x.high + 10) / 5) * 5 + 1, 5.0)
    plan.append(dict(date=x.date, symbols=[osi(x.date, cp, k) for k in ks for cp in "CP"]))
json.dump(plan, open(os.path.expanduser("~/spxday/plan_v1.json"), "w"))
rng = np.random.default_rng(0); samp = [plan[i] for i in sorted(rng.choice(len(plan), 12, replace=False))]; cs = []; ok = []
for p in samp:
    day = p["date"]
    s = pd.Timestamp(f"{day} 09:30", tz="America/New_York").tz_convert("UTC"); e = pd.Timestamp(f"{day} 16:00", tz="America/New_York").tz_convert("UTC")
    res = C.symbology.resolve(dataset="OPRA.PILLAR", symbols=p["symbols"], stype_in="raw_symbol", stype_out="instrument_id", start_date=day,
                              end_date=(pd.Timestamp(day) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")).get("result", {})
    live = [z for z in p["symbols"] if z in res]; ok.append(len(live) / len(p["symbols"]))
    cs.append(float(C.metadata.get_cost(dataset="OPRA.PILLAR", symbols=live, schema="cbbo-1m", stype_in="raw_symbol", start=s.isoformat(), end=e.isoformat())) if live else 0.0)
    print(day, len(p["symbols"]), "symbols,", len(live), "listed, cost", round(cs[-1], 5), flush=True)
n = [len(p["symbols"]) for p in plan]
print(f"ESTIMATE: {len(plan)} days, median {int(np.median(n))} contracts a day, ~${np.mean(cs):.4f} a day -> ~${np.mean(cs) * len(plan):.2f} total; "
      f"listed share {np.mean(ok) * 100:.0f}% (nothing bought)")
