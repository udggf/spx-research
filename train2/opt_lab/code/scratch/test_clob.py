import json, gzip, requests
import pandas as pd

with gzip.open('/home/gem/gem/highs_screen/events_all.json.gz', 'rt') as f:
    events = json.load(f)

# Pick an event for KLGA
ev = [e for e in events if e['icao'] == 'KLGA'][0]
print("Event:", ev['title'], "Date:", ev['date'])
tokens = [m['token'] for m in ev['markets'] if m['token']]
print(f"Tokens ({len(tokens)}):", tokens[:3])

# Local target day 10:25 to 14:05
tz = "America/New_York"
start_ts = int(pd.Timestamp(f"{ev['date']} 10:25:00", tz=tz).timestamp())
end_ts = int(pd.Timestamp(f"{ev['date']} 14:05:00", tz=tz).timestamp())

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
if r.status_code == 200:
    hist = r.json().get('history', {})
    print("History tokens returned:", len(hist))
    for t in list(hist.keys())[:3]:
        pts = hist[t]
        print(f"Token {t}: {len(pts)} points. First: {pts[0] if pts else None}, Last: {pts[-1] if pts else None}")
else:
    print("Error:", r.text[:200])
