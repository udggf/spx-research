import json, gzip, glob, urllib.request
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo

f = glob.glob('/home/gem/gem/lows_stage1/prices/*/*.json.gz')[0]
with gzip.open(f, 'rt') as fh:
    data = json.load(fh)

tz = ZoneInfo(data['tz'])
d = date.fromisoformat(data['date'])
dt_1800 = datetime(d.year, d.month, d.day, 18, 0, tzinfo=tz) - timedelta(days=1)
ts_1800 = int(dt_1800.timestamp())

# Check before patch
tok0 = data['buckets'][0]['token_id']
pts0 = [x for x in data['history'].get(tok0, []) if x['t'] <= ts_1800]
print(f"Before patch: points <= 18:00 for {tok0[:8]}: {len(pts0)}")

# Fetch 17:25 to 18:05
dt1 = dt_1800 - timedelta(minutes=35)
dt2 = dt_1800 + timedelta(minutes=5)
ts1, ts2 = int(dt1.timestamp()), int(dt2.timestamp())
toks = [b['token_id'] for b in data['buckets']]

req = urllib.request.Request(
    'https://clob.polymarket.com/batch-prices-history',
    headers={'User-Agent': 'research-check', 'Content-Type': 'application/json'},
    data=json.dumps({'markets': toks[:20], 'start_ts': ts1, 'end_ts': ts2, 'fidelity': 1}).encode(),
    method='POST'
)

with urllib.request.urlopen(req) as resp:
    res = json.loads(resp.read().decode())
    new_hist = res.get('history', {})

# Merge
for tok, pts in new_hist.items():
    existing = data['history'].get(tok, [])
    # Combine by unique timestamp
    combined = {x['t']: x['p'] for x in existing}
    for p in pts:
        combined[p['t']] = p['p']
    sorted_pts = [{'t': t, 'p': p} for t, p in sorted(combined.items())]
    data['history'][tok] = sorted_pts

# Check after patch
pts0_after = [x for x in data['history'].get(tok0, []) if x['t'] <= ts_1800]
print(f"After patch: points <= 18:00 for {tok0[:8]}: {len(pts0_after)}")
if pts0_after:
    print(f"Last point age: {(ts_1800 - pts0_after[-1]['t'])/60.0:.2f} min")
