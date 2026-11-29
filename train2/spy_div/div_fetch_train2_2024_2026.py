"""On train2: SPY ex-dividend dates and amounts 2024-01-01 .. 2026-07-09 (the lockbox and Massive holdout windows) from SSGA's
public spdr-etf-historical-distributions.xlsx, same source and parser as div_fetch_train2.py. Corporate-action calendar only:
no price data. Prints counts and dates only. Also re-checks that the 2015-2023 rows of the same download equal the frozen file."""
import sys, urllib.request, pathlib
import pandas as pd
sys.path.insert(0, str(pathlib.Path.home() / "spy_div"))
from build_spy_dividends import read_dividend_sheet, SSGA_URL, HEADERS
tmp = pathlib.Path.home() / "spy_div" / "ssga_tmp2.xlsx"
req = urllib.request.Request(SSGA_URL, headers=HEADERS)
tmp.write_bytes(urllib.request.urlopen(req, timeout=60).read()); size = tmp.stat().st_size
rows = read_dividend_sheet(tmp); tmp.unlink()
out = []
for r in rows[1:]:
    if len(r) >= 7 and r[1] == "SPY":
        out.append({"ex_date": pd.to_datetime(r[3]).strftime("%Y-%m-%d"), "amount": f"{float(r[6]):.6f}", "source_url": SSGA_URL})
A = pd.DataFrame(out).sort_values("ex_date").reset_index(drop=True)
old = pd.read_csv(pathlib.Path.home() / "spy_div" / "spy_dividends_2015_2023.csv", dtype=str)
re15 = A[(A.ex_date >= "2015-01-01") & (A.ex_date <= "2023-12-31")].reset_index(drop=True)
same = len(re15) == len(old) and (re15.ex_date.values == old.ex_date.values).all() and (re15.amount.values == old.amount.values).all()
H = A[(A.ex_date >= "2024-01-01") & (A.ex_date <= "2026-07-09")].reset_index(drop=True)
H.to_csv(pathlib.Path.home() / "spy_div" / "spy_dividends_2024_20260709_v1.csv", index=False)
print(f"download {size:,} bytes | 2015-2023 rows identical to frozen file: {same} ({len(re15)} rows)")
print(f"2024-01-01..2026-07-09: {len(H)} ex-dates: {list(H.ex_date)}")
