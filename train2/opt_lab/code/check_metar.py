import pandas as pd
import numpy as np

cdir = '/home/gem/gem/cities/candidate_track/KSFO'
rep = pd.read_parquet(f'{cdir}/reports.parquet')

print("Reports shape:", rep.shape)
print("Sample rows:")
print(rep.head(10))
print("\nUnique weather codes:", rep['wxcodes'].value_counts().head(10))
print("\nSky cover codes:", rep['skyc1'].value_counts().head(10))
print("\nCeiling stats:")
print(rep['skyl1'].describe())
