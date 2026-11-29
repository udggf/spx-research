import gzip, json, pandas as pd

for path, tz in [
    ('/home/replay/newcities/KSEA/prices_1m/2026-05-15.json.gz', 'America/Los_Angeles'),
    ('/home/gem/gem/cities/candidate_track/KSFO/prices_1m/2026-05-15.json.gz', 'America/Los_Angeles'),
    ('/home/replay/newcities/RJTT/prices_1m/2026-05-15.json.gz', 'Asia/Tokyo')
]:
    try:
        with gzip.open(path, 'rt') as f:
            d = json.load(f)
        s = pd.Timestamp(d['start_ts'], unit='s', tz=tz)
        e = pd.Timestamp(d['end_ts'], unit='s', tz=tz)
        print(f"{path}: start={s}, end={e}, history_toks={len(d.get('history', {}))}")
    except Exception as exc:
        print(f"{path}: {exc}")
