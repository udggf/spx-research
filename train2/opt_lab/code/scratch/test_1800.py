import urllib.request, json
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo
import gzip, glob

f = glob.glob('/home/gem/gem/lows_stage1/prices/*/*.json.gz')[0]
with gzip.open(f, 'rt') as fh:
    data = json.load(fh)

tz = ZoneInfo(data['tz'])
d = date.fromisoformat(data['date'])
# 17:20 D-1 to 18:05 D-1
dt1 = datetime(d.year, d.month, d.day, 17, 20, tzinfo=tz) - timedelta(days=1)
dt2 = datetime(d.year, d.month, d.day, 18, 5, tzinfo=tz) - timedelta(days=1)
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
    hist = res.get('history', {})
    print('Tokens with history in 17:20-18:05:', len(hist))
    ts_1800 = int((datetime(d.year, d.month, d.day, 18, 0, tzinfo=tz) - timedelta(days=1)).timestamp())
    for tok, pts in list(hist.items())[:3]:
        pts_before = [x for x in pts if x['t'] <= ts_1800]
        print('  tok:', tok[:8], 'pts before 18:00:', len(pts_before), 'last pt age (min):', (ts_1800 - pts_before[-1]['t'])/60.0 if pts_before else None)
