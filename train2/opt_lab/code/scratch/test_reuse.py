import gzip, json, pandas as pd

for icao, path in [
    ('KSEA', '/home/replay/v2/cities/cand/ksea14/prices_1m_14/2026-05-01.json.gz'),
    ('KLAX', '/home/replay/v2/cities/cand/klax14/prices_1m_14/2026-05-01.json.gz')
]:
    with gzip.open(path, 'rt') as f:
        d = json.load(f)
    print(icao, "keys:", list(d.keys()))
    hist = d.get('history', {})
    print(icao, "tokens:", len(hist))
    if hist:
        tok0 = list(hist.keys())[0]
        pts = hist[tok0]
        print(icao, f"token {tok0}: {len(pts)} points")
        if pts:
            print("  first:", pts[0])
            print("  last:", pts[-1])
