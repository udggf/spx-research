#!/usr/bin/env python3
"""
Step 2: Fetch Open-Meteo Previous Runs NWP Forecasts (previous_day1 run)
For the 8 qualifying cities:
- KLGA, KORD, KATL, KDAL, KAUS, KHOU, EGLC, WSSS
- Models: ecmwf_ifs025 and gfs_seamless
- Variable: temperature_2m_previous_day1
- Window: 2026-04-01 to 2026-11-12
- Pacing: 1.0s between requests (<= 2 req/s)
- Header: User-Agent: research-check
- Compute daily minimum for ECMWF, GFS, and their mean
"""

import os
import sys
import time
import json
import gzip
import urllib.request
import urllib.parse
from datetime import datetime, date
from pathlib import Path
from zoneinfo import ZoneInfo

OUT_DIR = Path("/home/gem/gem/lows_stage1/nwp")
OUT_DIR.mkdir(parents=True, exist_ok=True)

CITIES = [
    ("NYC", "KLGA", 40.777, -73.874, "America/New_York", "fahrenheit"),
    ("Chicago", "KORD", 41.974, -87.907, "America/Chicago", "fahrenheit"),
    ("Atlanta", "KATL", 33.640, -84.427, "America/New_York", "fahrenheit"),
    ("Dallas", "KDAL", 32.847, -96.852, "America/Chicago", "fahrenheit"),
    ("Austin", "KAUS", 30.194, -97.670, "America/Chicago", "fahrenheit"),
    ("Houston", "KHOU", 29.646, -95.279, "America/Chicago", "fahrenheit"),
    ("London", "EGLC", 51.505, 0.055, "Europe/London", "celsius"),
    ("Singapore", "WSSS", 1.364, 103.991, "Asia/Singapore", "celsius"),
]

URL = "https://previous-runs-api.open-meteo.com/v1/forecast"
START_DATE = "2026-04-01"
END_DATE = "2026-11-12"

def fetch_city_nwp(name, icao, lat, lon, tz_str, unit):
    out_file = OUT_DIR / f"{icao}.json.gz"
    if out_file.exists():
        print(f"[{icao}] Already exists at {out_file}. Skipping fetch.")
        with gzip.open(out_file, "rt") as f:
            return json.load(f)

    params = {
        'latitude': lat,
        'longitude': lon,
        'timezone': tz_str,
        'models': 'ecmwf_ifs025,gfs_seamless',
        'start_date': START_DATE,
        'end_date': END_DATE,
        'hourly': 'temperature_2m_previous_day1',
        'temperature_unit': unit
    }
    full_url = f"{URL}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(full_url, headers={'User-Agent': 'research-check'})
    
    print(f"[{icao}] Fetching NWP for {name} ({lat}, {lon})...", flush=True)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode())
    except Exception as e:
        print(f"ERROR: Failed to fetch NWP for {icao}: {e}", file=sys.stderr)
        sys.exit(1)

    hourly = data.get("hourly", {})
    times = hourly.get("time", [])
    ecmwf = hourly.get("temperature_2m_previous_day1_ecmwf_ifs025", [])
    gfs = hourly.get("temperature_2m_previous_day1_gfs_seamless", [])

    # Group by local date and compute min
    daily_forecasts = {}
    for t_str, ec, gf in zip(times, ecmwf, gfs):
        d_str = t_str[:10]
        if d_str not in daily_forecasts:
            daily_forecasts[d_str] = {"ecmwf": [], "gfs": []}
        if ec is not None:
            daily_forecasts[d_str]["ecmwf"].append(float(ec))
        if gf is not None:
            daily_forecasts[d_str]["gfs"].append(float(gf))

    processed = {}
    for d_str, vals in daily_forecasts.items():
        if vals["ecmwf"] and vals["gfs"]:
            min_ec = min(vals["ecmwf"])
            min_gf = min(vals["gfs"])
            processed[d_str] = {
                "ecmwf_low": min_ec,
                "gfs_low": min_gf,
                "forecast_low": (min_ec + min_gf) / 2.0
            }

    result = {
        "city": name,
        "icao": icao,
        "tz": tz_str,
        "unit": unit,
        "daily": processed
    }

    with gzip.open(out_file, "wt") as f:
        json.dump(result, f)

    print(f"[{icao}] Successfully saved {len(processed)} days of NWP forecast to {out_file.name}")
    return result

def main():
    print(f"=== FETCHING NWP FORECASTS FOR {len(CITIES)} CITIES ===")
    for name, icao, lat, lon, tz_str, unit in CITIES:
        fetch_city_nwp(name, icao, lat, lon, tz_str, unit)
        time.sleep(1.0) # strictly <= 2 requests/s
    print("=== NWP FETCH COMPLETE ===")

if __name__ == "__main__":
    main()
