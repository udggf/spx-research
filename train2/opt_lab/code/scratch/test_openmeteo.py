import urllib.request
import urllib.parse
import json

url = "https://previous-runs-api.open-meteo.com/v1/forecast"
params = {
    'latitude': 40.777,
    'longitude': -73.874,
    'timezone': 'America/New_York',
    'models': 'ecmwf_ifs025,gfs_seamless',
    'start_date': '2026-04-01',
    'end_date': '2026-11-11',
    'hourly': 'temperature_2m_previous_day1',
    'temperature_unit': 'fahrenheit'
}
full_url = f"{url}?{urllib.parse.urlencode(params)}"
req = urllib.request.Request(full_url, headers={'User-Agent': 'research-check'})
try:
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode())
        hourly = data.get('hourly', {})
        times = hourly.get('time', [])
        ec = hourly.get('temperature_2m_previous_day1_ecmwf_ifs025', [])
        gfs = hourly.get('temperature_2m_previous_day1_gfs_seamless', [])
        print(f"Success! {len(times)} hours. ECMWF non-null: {sum(x is not None for x in ec)}, GFS non-null: {sum(x is not None for x in gfs)}")
except Exception as e:
    print(f"Error: {e}")
