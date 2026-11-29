import pandas as pd
import numpy as np

cdir = '/home/gem/gem/cities/candidate_track/KSFO'
daily = pd.read_parquet(f'{cdir}/daily.parquet').set_index('date')
nwp = pd.read_parquet(f'{cdir}/nwp_daily.parquet')

df_oct = daily.loc['2026-10-01':'2026-10-31'].join(nwp)
print("October 2026 at KSFO:")
print(df_oct[['day_high', 'f_ai', 'f_ec', 'f_gf']])
