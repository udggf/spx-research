import json, gzip, time, sys
from pathlib import Path
import requests
import pandas as pd

NWP_DIR = Path("/home/gem/gem/highs_screen/nwp")
NWP_DIR.mkdir(parents=True, exist_ok=True)

with open('/home/gem/gem/highs_screen/airports_meta.json', 'r') as f:
    META = json.load(f)

URL = "https://previous-runs-api.open-meteo.com/v1/forecast"
START_DATE = "2026-05-01"
END_DATE = "2026-11-05"

headers = {'User-Agent': 'research-check'}

session = requests.Session()
session.headers.update(headers)

daily_records = []
total = len(META)
print(f"Fetching NWP forecasts for {total} airports from {START_DATE} to {END_DATE}...")

for idx, (icao, m) in enumerate(sorted(META.items())):
    out_file = NWP_DIR / f"{icao}.json.gz"
    
    if out_file.exists():
        print(f"[{idx+1}/{total}] {icao} already exists. Loading cached.", flush=True)
        with gzip.open(out_file, 'rt') as f:
            data = json.load(f)
    else:
        params = {
            'latitude': m['lat'],
            'longitude': m['lon'],
            'timezone': m['tz'],
            'models': 'ecmwf_ifs025,gfs_seamless',
            'start_date': START_DATE,
            'end_date': END_DATE,
            'hourly': 'temperature_2m_previous_day1',
            'temperature_unit': m['unit']
        }
        
        print(f"[{idx+1}/{total}] Fetching {icao} ({m['city']}) ...", flush=True)
        r = session.get(URL, params=params, timeout=60)
        if r.status_code != 200:
            print(f"FAILED request for {icao}: HTTP {r.status_code} - {r.text[:200]}", file=sys.stderr)
            sys.exit(1)
            
        data = r.json()
        with gzip.open(out_file, 'wt') as f:
            json.dump(data, f)
        time.sleep(1.0) # rate limit <= 2 req/s
        
    # Process hourly data
    h = data.get('hourly', {})
    times = h.get('time', [])
    ec = h.get('temperature_2m_previous_day1_ecmwf_ifs025', [])
    gfs = h.get('temperature_2m_previous_day1_gfs_seamless', [])
    
    # Group by date
    by_date = {}
    for t_str, ec_v, gfs_v in zip(times, ec, gfs):
        d_str = t_str[:10]
        if d_str not in by_date:
            by_date[d_str] = {'ec': [], 'gfs': []}
        if ec_v is not None:
            by_date[d_str]['ec'].append(ec_v)
        if gfs_v is not None:
            by_date[d_str]['gfs'].append(gfs_v)
            
    for d_str, vals in sorted(by_date.items()):
        if not (START_DATE <= d_str <= END_DATE):
            continue
        if not vals['ec'] or not vals['gfs']:
            print(f"WARNING: Missing values for {icao} on {d_str}", file=sys.stderr)
            sys.exit(1)
        ec_max = max(vals['ec'])
        gfs_max = max(vals['gfs'])
        f_high = (ec_max + gfs_max) / 2.0
        daily_records.append({
            'icao': icao,
            'date': d_str,
            'unit': m['unit_raw'],
            'ec_max': ec_max,
            'gfs_max': gfs_max,
            'f_high': f_high
        })

df_daily = pd.DataFrame(daily_records)
df_daily.to_csv("/home/gem/gem/highs_screen/nwp_daily.csv", index=False)
print(f"Done! Saved {len(df_daily)} daily forecast records to /home/gem/gem/highs_screen/nwp_daily.csv")
