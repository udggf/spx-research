import pandas as pd
import json

cdir = '/home/gem/gem/cities/candidate_track/KSFO'
ev = pd.read_parquet(f'{cdir}/events.parquet').drop_duplicates('target_date')

for i in range(5):
    row = ev.iloc[i]
    print(f"Date: {row['target_date']} | Paid: {row['paid_bucket']}")
    bkts = json.loads(row['buckets_json'])
    for b in bkts:
        print("  ", b)
    print("-" * 50)
