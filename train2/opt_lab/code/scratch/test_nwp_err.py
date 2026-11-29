import csv, math
from datetime import datetime, date, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd

def whole_degree(t_float, unit):
    if unit == "F":
        return math.floor(t_float + 0.5)
    else:
        return math.floor((t_float - 32.0) * 5.0 / 9.0 + 0.5)

# Load NWP daily for KLGA
df_nwp = pd.read_csv('/home/gem/gem/highs_screen/nwp_daily.csv')
nwp_klga = df_nwp[df_nwp['icao'] == 'KLGA'].set_index('date')['f_high'].to_dict()

# Load METAR raw for KLGA
raw_file = Path('/home/gem/gem/cities/round2/halfhour/raw_all/KLGA.csv')
if not raw_file.exists():
    raw_file = Path('/home/replay/v2/cities/raw/KLGA.csv')

tz = ZoneInfo("America/New_York")
daily_reports = {}
with open(raw_file, newline="", encoding="utf-8") as fh:
    rd = csv.DictReader(fh)
    for r in rd:
        t_str = r["tmpf"].strip()
        if t_str in ("M", ""): continue
        try:
            t_val = float(t_str)
        except ValueError:
            continue
        dt_utc = datetime.strptime(r["valid"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
        dt_loc = dt_utc.astimezone(tz)
        rt = int(r["report_type"]) if "report_type" in r and r["report_type"] else 3
        # North America: rt == 3 only
        if rt != 3: continue
        d = dt_loc.date()
        daily_reports.setdefault(d, []).append((dt_loc, t_val))

# Compare forecast vs observed high
records = []
for d_str, f_high in sorted(nwp_klga.items()):
    d = date.fromisoformat(d_str)
    reps = daily_reports.get(d, [])
    if not reps: continue
    obs_high = max(whole_degree(t, "F") for _, t in reps)
    err = f_high - obs_high
    iso_year, iso_week, _ = d.isocalendar()
    records.append({
        'date': d_str,
        'iso_week': f"{iso_year}-W{iso_week:02d}",
        'f_high': f_high,
        'obs_high': obs_high,
        'err': err
    })

df_err = pd.DataFrame(records)
print(f"Total days matched for KLGA: {len(df_err)}")
print("Sample errors:")
print(df_err.head(5))
print("Weekly summary:")
print(df_err.groupby('iso_week')['err'].agg(['count', 'mean', 'std']).head(8))
