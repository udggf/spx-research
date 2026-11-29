#!/usr/bin/env python3
"""
Open-Meteo Previous Runs NWP Downloader for Top 6 Candidates:
- ZUUU (Chengdu)
- ZUCK (Chongqing)
- ZHHH (Wuhan)
- SAEZ (Buenos Aires)
- SBGR (Sao Paulo)
- KSFO (San Francisco)

Polite incremental download:
- 15 seconds between requests
- Exponential backoff on HTTP 429
- Output saved strictly to /home/gem/gem/cities/nwp/hourly/
"""

import os
import sys
import time
import json
import requests
import pandas as pd
from pathlib import Path
from datetime import date, timedelta

OUT_DIR = Path('/home/gem/gem/cities/nwp')
(OUT_DIR / 'hourly').mkdir(parents=True, exist_ok=True)

URL = "https://previous-runs-api.open-meteo.com/v1/forecast"
VARS = ["temperature_2m", "temperature_2m_previous_day1", "temperature_2m_previous_day2"]

MODELS = [
    "ecmwf_ifs025",
    "gfs_seamless",
    "icon_seamless",
    "meteofrance_seamless",
    "ecmwf_aifs025_single"
]

CANDIDATES = {
    'ZUUU': {'lat': 30.58, 'lon': 103.95, 'tz': 'Asia/Shanghai', 'unit': 'celsius'},
    'ZUCK': {'lat': 29.72, 'lon': 106.64, 'tz': 'Asia/Shanghai', 'unit': 'celsius'},
    'ZHHH': {'lat': 30.78, 'lon': 114.21, 'tz': 'Asia/Shanghai', 'unit': 'celsius'},
    'SAEZ': {'lat': -34.82, 'lon': -58.53, 'tz': 'America/Argentina/Buenos_Aires', 'unit': 'celsius'},
    'SBGR': {'lat': -23.44, 'lon': -46.47, 'tz': 'America/Sao_Paulo', 'unit': 'celsius'},
    'KSFO': {'lat': 37.62, 'lon': -122.38, 'tz': 'America/Los_Angeles', 'unit': 'fahrenheit'}
}

def fetch_one(session, model: str, sid: str, meta: dict, start: str, end: str, retries: int = 5):
    params = {
        'latitude': meta['lat'],
        'longitude': meta['lon'],
        'timezone': meta['tz'],
        'models': model,
        'start_date': start,
        'end_date': end,
        'hourly': ",".join(VARS),
        'temperature_unit': meta['unit']
    }
    r = None
    for attempt in range(retries):
        try:
            r = session.get(URL, params=params, timeout=120)
        except Exception as exc:
            print(f"[{model} {sid}] Network exception: {exc}. Sleeping 25s...", flush=True)
            time.sleep(25)
            continue
        if r.status_code == 429:
            wait_time = 45 * (attempt + 1)
            print(f"[{model} {sid}] HTTP 429 received. Backing off for {wait_time}s...", flush=True)
            time.sleep(wait_time)
            continue
        break
        
    if r is None or r.status_code != 200:
        return None, (r.status_code if r is not None else -1), (r.text[:200] if r is not None else "")
        
    h = r.json().get("hourly", {})
    df = pd.DataFrame({
        "time": pd.to_datetime(h.get("time", [])),
        "l0": pd.to_numeric(pd.Series(h.get("temperature_2m")), errors="coerce"),
        "l1": pd.to_numeric(pd.Series(h.get("temperature_2m_previous_day1")), errors="coerce"),
        "l2": pd.to_numeric(pd.Series(h.get("temperature_2m_previous_day2")), errors="coerce")
    })
    return df, 200, ""

def merge(path: Path, new_df: pd.DataFrame) -> pd.DataFrame:
    if path.exists():
        old = pd.read_parquet(path)
        both = pd.concat([old[~old["time"].isin(new_df["time"])], new_df], ignore_index=True)
    else:
        both = new_df
    return both.sort_values("time").reset_index(drop=True)

def main():
    start_date = "2025-11-01"
    end_date = "2026-11-09"
    status_file = OUT_DIR / "status.json"
    status = json.loads(status_file.read_text()) if status_file.exists() else {}
    
    session = requests.Session()
    session.headers["User-Agent"] = "polymarket-weather-bot (research; candidate NWP archive)"
    
    total_tasks = len(MODELS) * len(CANDIDATES)
    completed = 0
    
    print(f"Starting NWP extraction for {len(CANDIDATES)} candidates x {len(MODELS)} models ({total_tasks} calls)", flush=True)
    print(f"Date range: {start_date} to {end_date}", flush=True)
    print(f"Output directory: {OUT_DIR / 'hourly'}", flush=True)
    
    for model in MODELS:
        for sid, meta in CANDIDATES.items():
            key = f"{model}__{sid}"
            fpath = OUT_DIR / "hourly" / f"{key}.parquet"
            
            if fpath.exists() and fpath.stat().st_size > 1000:
                print(f"[{completed+1}/{total_tasks}] {key} already downloaded ({fpath.stat().st_size} bytes). Skipping.", flush=True)
                completed += 1
                continue
                
            print(f"[{completed+1}/{total_tasks}] Fetching {key}...", flush=True)
            df, code, body = fetch_one(session, model, sid, meta, start_date, end_date)
            
            if df is None:
                status[key] = {"http": code, "body": body, "start": start_date, "end": end_date}
                print(f"FAILED {key}: HTTP {code} ({body[:100]})", flush=True)
            else:
                merged = merge(fpath, df)
                merged.to_parquet(fpath)
                nn = df[["l0", "l1", "l2"]].notna()
                status[key] = {
                    "http": 200,
                    "start": start_date,
                    "end": end_date,
                    "n_total": len(merged),
                    "last_l1": str(df.loc[nn["l1"], "time"].max()) if nn["l1"].any() else None
                }
                print(f"SUCCESS {key}: {len(merged)} hours saved to {fpath.name}", flush=True)
                
            status_file.write_text(json.dumps(status, indent=2))
            completed += 1
            time.sleep(15.0)

    print("Candidate NWP extraction complete.", flush=True)

if __name__ == "__main__":
    main()
