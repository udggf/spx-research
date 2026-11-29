import csv
from pathlib import Path

# Lat/Lon dictionary for all 36 airports
COORDS = {
    'RJTT': (35.553, 139.781),
    'LFPB': (48.969, 2.441),
    'ZSPD': (31.144, 121.808),
    'ZBAA': (40.079, 116.603),
    'EDDM': (48.354, 11.786),
    'NZWN': (-41.327, 174.805),
    'EFHK': (60.317, 24.963),
    'EHAM': (52.311, 4.768),
    'ZUUU': (30.578, 103.947),
    'SBGR': (-23.436, -46.473),
    'LLBG': (32.005, 34.885),
    'LIMC': (45.630, 8.723),
    'LEMD': (40.484, -3.568),
    'EPWA': (52.167, 20.967),
    'KLAX': (33.942, -118.408),
    'ZUCK': (29.719, 106.642),
    'ZHHH': (30.784, 114.208),
    'SAEZ': (-34.822, -58.535),
    'ZGGG': (23.392, 113.299),
    'KSEA': (47.450, -122.309),
    'FACT': (-33.971, 18.602),
    'LTAC': (40.128, 32.995),
    'KSFO': (37.619, -122.375),
    'RCSS': (25.070, 121.552),
    'RPLL': (14.508, 121.020),
    'VILK': (26.761, 80.883),
    'WMKK': (2.746, 101.710),
    'LTFM': (41.275, 28.751),
    'OEJN': (21.680, 39.156),
    'UUWW': (55.592, 37.261),
    'OPKC': (24.907, 67.161),
    'MPMG': (8.973, -79.556),
    'KHOU': (29.645, -95.279),
    'KATL': (33.640, -84.427),
    'KLGA': (40.777, -73.874),
    'EGLC': (51.505, 0.055)
}

META = {}
# Load table2
with open('/home/gem/gem/expand/table2_qualified_airports.csv', 'r', encoding='utf-8') as f:
    r = csv.DictReader(f)
    for row in r:
        icao = row['airport']
        META[icao] = {
            'icao': icao,
            'city': row['city'],
            'tz': row['tz'],
            'unit': 'fahrenheit' if row['unit'] == 'F' else 'celsius',
            'unit_raw': row['unit'],
            'med_vol': float(row['med_vol'])
        }

# Controls
CONTROLS_DATA = [
    ('KHOU', 'Houston', 'America/Chicago', 'fahrenheit', 'F'),
    ('KATL', 'Atlanta', 'America/New_York', 'fahrenheit', 'F'),
    ('KLGA', 'New York', 'America/New_York', 'fahrenheit', 'F'),
    ('EGLC', 'London', 'Europe/London', 'celsius', 'C'),
    ('KSEA', 'Seattle', 'America/Los_Angeles', 'fahrenheit', 'F')
]

for icao, city, tz, unit, unit_raw in CONTROLS_DATA:
    if icao not in META:
        META[icao] = {
            'icao': icao,
            'city': city,
            'tz': tz,
            'unit': unit,
            'unit_raw': unit_raw,
            'med_vol': None
        }

for icao in META:
    lat, lon = COORDS[icao]
    META[icao]['lat'] = lat
    META[icao]['lon'] = lon

print(f"Total airports mapped: {len(META)}")
for icao, m in sorted(META.items()):
    print(f"{icao:5s} | {m['city']:15s} | {m['tz']:28s} | {m['unit']:10s} | ({m['lat']:7.3f}, {m['lon']:8.3f})")

import json
with open('/home/gem/gem/highs_screen/airports_meta.json', 'w') as f:
    json.dump(META, f, indent=2)
print("Saved /home/gem/gem/highs_screen/airports_meta.json")
