import pandas as pd
from pathlib import Path

for icao in ['KLGA', 'RJTT', 'EGLC']:
    p = Path(f"/home/gem/gem/cities/round2/halfhour/raw_all/{icao}.csv")
    if not p.exists():
        p = Path(f"/home/replay/v2/cities/raw/{icao}.csv")
    df = pd.read_csv(p, nrows=10)
    print(icao, "columns:", df.columns.tolist())
    print(df[['station', 'valid', 'tmpf']].head(3))
