import requests

url = 'https://previous-runs-api.open-meteo.com/v1/forecast'
params = {
    'latitude': 40.777,
    'longitude': -73.874,
    'timezone': 'America/New_York',
    'models': 'ecmwf_ifs025,gfs_seamless',
    'start_date': '2026-05-01',
    'end_date': '2026-05-03',
    'hourly': 'temperature_2m_previous_day1',
    'temperature_unit': 'fahrenheit'
}
headers = {'User-Agent': 'research-check'}
r = requests.get(url, params=params, headers=headers)
print('Status:', r.status_code)
if r.status_code == 200:
    h = r.json().get('hourly', {})
    print('Keys:', list(h.keys()))
    print('Time sample:', h.get('time')[:3])
    for k in h:
        if k != 'time':
            print(k, h[k][:3])
else:
    print('Error:', r.text[:200])
