import pandas as pd

cdir = '/home/gem/gem/cities/candidate_track/KSFO'
df = pd.read_parquet(f'{cdir}/obsfeat.parquet')
print("obsfeat shape:", df.shape)
print("obsfeat columns:", df.columns.tolist())
print(df.head(5))
