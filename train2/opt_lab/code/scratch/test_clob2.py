import json, gzip, glob, re
import urllib.request
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo

PAGES = sorted(glob.glob('/home/replay/v2/cities/events_closed_full/page_*.json.gz'))
TITLE_LOW = re.compile(r'^Lowest temperature in NYC on ([A-Za-z]+)\.? (\d{1,2})\s*\??\s*$')

target_event = None
for p in PAGES:
    with gzip.open(p, 'rt') as f:
        for e in json.load(f):
            if e.get('slug', '').startswith('arch-'): continue
            m = TITLE_LOW.match(e.get('title', ''))
            if m and 'April 15' in e.get('title'):
                target_event = e
                break
    if target_event: break

print("Found event:", target_event.get('title'))
tokens = []
for mk in target_event.get('markets', []):
    clob_toks = mk.get('clobTokenIds')
    if isinstance(clob_toks, str):
        try: clob_toks = json.loads(clob_toks)
        except: pass
    if clob_toks:
        tokens.append(clob_toks[0])

print("Tokens count:", len(tokens))

tz = ZoneInfo("America/New_York")
d = date(2026, 4, 15)
start_dt = datetime(d.year, d.month, d.day, 18, 0, tzinfo=tz) - timedelta(days=1)
end_dt = datetime(d.year, d.month, d.day, 12, 0, tzinfo=tz)

start_ts = int(start_dt.timestamp())
end_ts = int(end_dt.timestamp())

print(f"Time range: {start_dt} ({start_ts}) to {end_dt} ({end_ts})")

url = "https://clob.polymarket.com/batch-prices-history"
body = {
    "markets": tokens[:20],
    "start_ts": start_ts,
    "end_ts": end_ts,
    "fidelity": 1
}

req = urllib.request.Request(
    url,
    headers={"User-Agent": "research-check", "Content-Type": "application/json"},
    data=json.dumps(body).encode(),
    method="POST"
)

with urllib.request.urlopen(req, timeout=30) as resp:
    res = json.loads(resp.read().decode())
    hist = res.get('history', {})
    print("Success! Got history keys:", len(hist), "out of", len(tokens))
    for tok, pts in list(hist.items())[:3]:
        print(f"  Token {tok[:10]}... has {len(pts)} price points.")
