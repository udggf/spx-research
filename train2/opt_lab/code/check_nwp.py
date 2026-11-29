import pandas as pd
import numpy as np

cdir = '/home/gem/gem/cities/candidate_track/KSFO'
daily = pd.read_parquet(f'{cdir}/daily.parquet').set_index('date')
nwp = pd.read_parquet(f'{cdir}/nwp_daily.parquet')

df = daily.join(nwp).dropna(subset=['day_high'])

print("NWP Daily Columns:", df.columns.tolist())

# Correlation with day_high
corr_high = df.corr()['day_high'].sort_values(ascending=False)
print("\nTop Correlations with day_high:")
print(corr_high.head(20))

# Model forecast errors:
for m in ['ec', 'ai', 'gf', 'ic', 'mf']:
    f_col = f'f_{m}'
    if f_col in df.columns:
        diff = df['day_high'] - df[f_col]
        mae = diff.abs().mean()
        rmse = np.sqrt((diff**2).mean())
        print(f"Model {m}: MAE = {mae:.2f} F | RMSE = {rmse:.2f} F | Bias = {diff.mean():+.2f} F")
