"""Playbook B on QQQ / IWM / DIA (+ SPY parity) via Yahoo daily data (PREREG_2026-11-24_B-other-etfs_v1.md).
python -I B_other_etfs_v1.py <VIX csv> <official SPY B blotter csv> <out dir>   (run from the folder holding playbook_B_v1.py and lockbox_BE_scorer_v1.py)"""
import json, os, sys, urllib.request, zoneinfo
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lockbox_BE_scorer_v1 as L  # noqa: E402
VIXF, OFFICIAL, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
NY = zoneinfo.ZoneInfo("America/New_York")


def yahoo(sym):
    p1 = int(pd.Timestamp("2015-01-01", tz="UTC").timestamp()); p2 = int(pd.Timestamp.utcnow().timestamp())
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1={p1}&period2={p2}&interval=1d&events=div"
    j = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (research script)"}), timeout=90).read())
    r = j["chart"]["result"][0]; q = r["indicators"]["quote"][0]
    d = pd.DataFrame({"date": pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(NY).strftime("%Y-%m-%d"), "open": q["open"],
                      "high": q["high"], "low": q["low"], "close": q["close"], "volume": q["volume"]}).dropna().drop_duplicates("date", keep="last")
    dv = pd.DataFrame([(pd.Timestamp(int(v["date"]), unit="s", tz="UTC").tz_convert(NY).strftime("%Y-%m-%d"), float(v["amount"]))
                       for v in (r.get("events", {}) or {}).get("dividends", {}).values()], columns=["ex_date", "amount"]).sort_values("ex_date")
    return d, dv


def per(d):
    return np.where(d < "2024-01-01", "2016-23", np.where(d <= "2026-07-09", "2024-26 holdouts", "2026-07-10+ paper"))


res = {}; allT = []
for sym in ("SPY", "QQQ", "IWM", "DIA"):
    d, dv = yahoo(sym)
    fd, fv = os.path.join(OUT, f"{sym}_daily.csv"), os.path.join(OUT, f"{sym}_div.csv"); d.to_csv(fd, index=False); dv.to_csv(fv, index=False)
    B = L.load_defs("playbook_B_v1.py", [fd, VIXF, fv, OUT], "W = World()")
    W = B.World(d.date.max()); W.st = int(np.argmax(W.dates >= "2016-01-01"))
    T, _, _ = B.simulate(W, B.mask(W), "none", "sma5")
    t = pd.DataFrame(T); t = t[t.exit_reason != "end of data"].assign(sym=sym); t["period"] = per(t.entry_date.values); allT.append(t)
    res[sym] = {p: dict(n=int(len(g)), win=round(float((g.raw_ret > 0).mean()), 3), mean_pct=round(float(g.raw_ret.mean() * 100), 3),
                        median_pct=round(float(g.raw_ret.median() * 100), 3), total_pct=round(float(((1 + g.raw_ret).prod() - 1) * 100), 1),
                        mean_ex2best_pct=round(float(g.raw_ret.sort_values(ascending=False).iloc[2:].mean() * 100), 3) if len(g) > 2 else None,
                        years_pos=f"{int((g.groupby(g.entry_date.str[:4]).raw_ret.sum() > 0).sum())}/{g.entry_date.str[:4].nunique()}")
                for p, g in t.groupby("period")}
A = pd.concat(allT); A.to_csv(os.path.join(OUT, "B_other_etfs_trades_v1.csv"), index=False)
O = pd.read_csv(OFFICIAL); O = O[O.config.str.startswith("BASE")]
s = A[(A.sym == "SPY") & (A.period == "2016-23")]
res["parity_SPY_2016_23"] = dict(official=int(len(O)), yahoo=int(len(s)), same_entry_dates=int(len(set(O.entry_date) & set(s.entry_date))),
                                 only_official=sorted(set(O.entry_date) - set(s.entry_date)), only_yahoo=sorted(set(s.entry_date) - set(O.entry_date)))
ok = sum(1 for k in ("QQQ", "IWM", "DIA") if res[k].get("2016-23", {}).get("mean_pct", -1) > 0 and res[k].get("2024-26 holdouts", {}).get("mean_pct", -1) > 0)
res["reading"] = f"{ok}/3 funds positive in both 2016-23 and 2024-26 -> " + ("general dip-buying" if ok >= 2 else "SPY-specific")
json.dump(res, open(os.path.join(OUT, "B_other_etfs_v1.json"), "w"), indent=1)
for k, v in res.items():
    print(k); [print("  ", p, s_) for p, s_ in v.items()] if isinstance(v, dict) else print("  ", v)
