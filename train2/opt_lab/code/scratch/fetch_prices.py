import gzip, json, os, sys, time, urllib.request, shutil
from pathlib import Path
import pandas as pd

PRICES_DIR = Path("/home/gem/gem/highs_screen/prices")
PRICES_DIR.mkdir(parents=True, exist_ok=True)

with open('/home/gem/gem/highs_screen/airports_meta.json', 'r') as f:
    META = json.load(f)

with gzip.open('/home/gem/gem/highs_screen/events_all.json.gz', 'rt') as f:
    ALL_EVENTS = json.load(f)

# Group events by icao
events_by_icao = {}
for e in ALL_EVENTS:
    icao = e['icao']
    events_by_icao.setdefault(icao, []).append(e)

# Controls first, then rest
CONTROLS = ['KHOU', 'KATL', 'KLGA', 'EGLC', 'KSEA']
other_airports = sorted([k for k in events_by_icao.keys() if k not in CONTROLS])
ordered_airports = CONTROLS + other_airports

UA = {"User-Agent": "research-check", "Content-Type": "application/json"}

def http_post(url, body, max_retries=5):
    for k in range(max_retries):
        time.sleep(0.51) # strictly <= 2 req/s
        try:
            req = urllib.request.Request(url, headers=UA, data=json.dumps(body).encode(), method="POST")
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            code = getattr(e, "code", None)
            print(f"Retry {k} (HTTP {code}): {repr(e)[:100]}", flush=True)
            time.sleep(2 ** k + (5 if code == 429 else 0))
    print("FAILED request after retries. Exiting.", flush=True)
    sys.exit(1)

# Paths for reused files
REUSE_DIRS = {
    'KSEA': Path('/home/replay/v2/cities/cand/ksea14/prices_1m_14'),
    'KLAX': Path('/home/replay/v2/cities/cand/klax14/prices_1m_14')
}

audit_file = Path("/home/gem/gem/highs_screen/fetch_prices_audit.json")
if audit_file.exists():
    try:
        with open(audit_file, 'r') as f:
            audit = json.load(f)
    except:
        audit = {}
else:
    audit = {}

print(f"Starting price fetch across {len(ordered_airports)} airports (5 controls first)...")

total_requests_session = 0

for icao in ordered_airports:
    ev_list = events_by_icao.get(icao, [])
    icao_dir = PRICES_DIR / icao
    icao_dir.mkdir(parents=True, exist_ok=True)
    
    if icao not in audit:
        audit[icao] = {
            'dates_reused': 0,
            'dates_downloaded': 0,
            'requests_made': 0,
            'failures': 0
        }
    
    tz = META[icao]['tz']
    print(f"\n--- Airport {icao} ({META[icao]['city']}, {tz}) - {len(ev_list)} events ---", flush=True)
    
    # First: sync any reused files for KSEA and KLAX
    if icao in REUSE_DIRS:
        for ev in ev_list:
            d_str = ev['date']
            f_14 = icao_dir / f"{d_str}_14.json.gz"
            src_reuse = REUSE_DIRS[icao] / f"{d_str}.json.gz"
            if not f_14.exists() and src_reuse.exists():
                shutil.copyfile(src_reuse, f_14)
    
    # Download missing files
    for ev in ev_list:
        d_str = ev['date']
        toks = [m['token'] for m in ev['markets'] if m.get('token')]
        D = pd.Timestamp(d_str, tz=tz)
        
        # 1. Window 14 (13:30 to 14:01 local)
        f_14 = icao_dir / f"{d_str}_14.json.gz"
        if not f_14.exists():
            start_ts = int((D + pd.Timedelta(hours=13, minutes=30)).timestamp())
            end_ts = int((D + pd.Timedelta(hours=14, minutes=1)).timestamp())
            body = {
                "markets": toks,
                "start_ts": start_ts,
                "end_ts": end_ts,
                "fidelity": 1
            }
            res = http_post("https://clob.polymarket.com/batch-prices-history", body)
            with gzip.open(f_14, 'wt') as fh:
                json.dump(res, fh)
            audit[icao]['requests_made'] += 1
            total_requests_session += 1
        
        # 2. Window 11 (10:30 to 11:01 local)
        f_11 = icao_dir / f"{d_str}_11.json.gz"
        if not f_11.exists():
            start_ts = int((D + pd.Timedelta(hours=10, minutes=30)).timestamp())
            end_ts = int((D + pd.Timedelta(hours=11, minutes=1)).timestamp())
            body = {
                "markets": toks,
                "start_ts": start_ts,
                "end_ts": end_ts,
                "fidelity": 1
            }
            res = http_post("https://clob.polymarket.com/batch-prices-history", body)
            with gzip.open(f_11, 'wt') as fh:
                json.dump(res, fh)
            audit[icao]['requests_made'] += 1
            total_requests_session += 1
            
        if total_requests_session > 0 and total_requests_session % 50 == 0:
            print(f"[{icao}] Session total requests: {total_requests_session}", flush=True)

    # Compute audit summary for icao:
    reused_cnt = 0
    if icao in REUSE_DIRS:
        for ev in ev_list:
            if (REUSE_DIRS[icao] / f"{ev['date']}.json.gz").exists():
                reused_cnt += 1
    
    audit[icao]['dates_reused'] = reused_cnt
    audit[icao]['dates_downloaded'] = len(ev_list)
    audit[icao]['failures'] = 0
    
    with open(audit_file, 'w') as f:
        json.dump(audit, f, indent=2)
    print(f"[{icao}] State: reused={audit[icao]['dates_reused']}, downloaded_dates={audit[icao]['dates_downloaded']}, reqs={audit[icao]['requests_made']}", flush=True)

print(f"\nALL AIRPORTS COMPLETE. Total session requests: {total_requests_session}")
