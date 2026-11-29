"""VIX family history from Yahoo's public chart endpoint (free): daily bars, full history, for ^VIX ^VIX9D ^VIX1D ^VIX3M ^VIX6M ^VVIX ^SKEW;
and ^VIX 1-minute bars for the last ~29 days (Yahoo keeps 1-minute data only that long). Run on train2:
  ~/mm/venv/bin/python -I vix_family_yahoo_v1.py <out dir>"""
import json, os, sys, time, urllib.request
import pandas as pd

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); UA = {"User-Agent": "Mozilla/5.0"}


def get(url):
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.loads(r.read())
        except Exception as e:  # noqa: BLE001
            if k == 2:
                raise
            time.sleep(5 * (k + 1))


def chart(sym, interval, p1, p2):
    r = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1={p1}&period2={p2}&interval={interval}")["chart"]["result"][0]
    if not r.get("timestamp"):
        return pd.DataFrame()
    q = r["indicators"]["quote"][0]
    return pd.DataFrame(dict(ts=pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("America/New_York"), open=q["open"], high=q["high"],
                             low=q["low"], close=q["close"])).dropna(subset=["close"])


now = int(time.time()); rows = []
for s in ("^VIX", "^VIX9D", "^VIX1D", "^VIX3M", "^VIX6M", "^VVIX", "^SKEW"):
    d = chart(urllib.request.quote(s), "1d", 0, now); d["date"] = d.ts.dt.strftime("%Y-%m-%d"); d = d.drop(columns=["ts"])
    f = os.path.join(OUT, f"{s[1:]}_daily.csv"); d.to_csv(f, index=False); rows.append((f, len(d), d.date.min() if len(d) else "", d.date.max() if len(d) else ""))
    print(s, len(d), "days", rows[-1][2], "..", rows[-1][3], flush=True); time.sleep(1)
parts = []
for k in range(5):                                       # Yahoo serves 1-minute bars only for recent weeks; older chunks are refused (HTTP 422)
    try:
        parts.append(chart("%5EVIX", "1m", now - (k + 1) * 6 * 86400, now - k * 6 * 86400))
    except Exception as e:  # noqa: BLE001
        print("^VIX 1m chunk", k, "refused:", str(e)[:60])
m = pd.concat(parts).drop_duplicates("ts").sort_values("ts"); f = os.path.join(OUT, "VIX_1m_recent.csv"); m.to_csv(f, index=False)
print("^VIX 1m", len(m), "bars", m.ts.min(), "..", m.ts.max())
