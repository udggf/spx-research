import requests
import json

url = 'https://previous-runs-api.open-meteo.com/v1/forecast'
params = {
    'latitude': 40.777,
    'longitude': -73.874,
    'timezone': 'America/New_York',
    'models': 'ecmwf_ifs025,gfs_seamless',
    'start_date': '2026-04-30',
    'end_date': '2026-11-06',
    'hourly': 'temperature_2m_previous_day1',
    'temperature_unit': 'fahrenheit'
}
headers = {'User-Agent': 'research-check'}
r = requests.get(url, params=params, headers=headers, timeout=60)
print('Status:', r.status_code)
if r.status_code == 200:
    h = r.json().get('hourly', {})
    print('Keys:', list(h.keys()))
    print('Total hours:', len(h.get('time', [])))
    ec = [x for x in h.get('temperature_2m_previous_day1_ecmwf_ifs025', []) if x is not None]
    gfs = [x for x in h.get('temperature_2m_previous_day1_gfs_seamless', []) if x is not None]
    print(f'Valid hours: ec={len(ec)}, gfs={len(gfs)}')
else:
    print('Error:', r.text[:200])
