import json, gzip, requests
import pandas as pd

with gzip.open('/home/gem/gem/highs_screen/events_all.json.gz', 'rt') as f:
    events = json.load(f)

ev = [e for e in events if e['icao'] == 'KLGA'][0]
tokens = [m['token'] for m in ev['markets'] if m['token']]
tz = "America/New_York"
D = pd.Timestamp(ev['date'], tz=tz)

# Window 11: 10:30 to 11:01 local
start_ts = int((D + pd.Timedelta(hours=10, minutes=30)).timestamp())
end_ts = int((D + pd.Timedelta(hours=11, minutes=1)).timestamp())

url = "https://clob.polymarket.com/batch-prices-history"
headers = {'User-Agent': 'research-check', 'Content-Type': 'application/json'}
payload = {
    'markets': tokens,
    'start_ts': start_ts,
    'end_ts': end_ts,
    'fidelity': 1
}

r = requests.post(url, json=payload, headers=headers, timeout=30)
print("Status:", r.status_code)
hist = r.json().get('history', {})
tok0 = list(hist.keys())[0]
pts = hist[tok0]
print(f"Points returned: {len(pts)}")
print("First point:", pts[0], pd.Timestamp(pts[0]['t'], unit='s', tz=tz))
print("Last point:", pts[-1], pd.Timestamp(pts[-1]['t'], unit='s', tz=tz))
# Points <= 11:00:00
ts_1100 = int((D + pd.Timedelta(hours=11)).timestamp())
pts_le_1100 = [p for p in pts if p['t'] <= ts_1100]
print(f"Points <= 11:00: {len(pts_le_1100)}")
last_p = pts_le_1100[-1]
print("Last point <= 11:00:", last_p, pd.Timestamp(last_p['t'], unit='s', tz=tz), "age:", (ts_1100 - last_p['t'])/60.0, "min")

# Points <= 10:30:00
pts_le_1030 = [p for p in pts if p['t'] <= start_ts]
print(f"Points at 10:30: {len(pts_le_1030)}")
