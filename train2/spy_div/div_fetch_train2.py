"""On train2: SPY ex-dividend dates and amounts 2015-2023 from SSGA's public spdr-etf-historical-distributions.xlsx
(same source and parser as batch3\scripts\build_spy_dividends.py, only the date window differs). Nothing after 2023 is kept."""
import sys, urllib.request, pathlib
import pandas as pd
sys.path.insert(0, str(pathlib.Path.home() / "spy_div"))
from build_spy_dividends import read_dividend_sheet, SSGA_URL, HEADERS
tmp = pathlib.Path.home() / "spy_div" / "ssga_tmp.xlsx"
req = urllib.request.Request(SSGA_URL, headers=HEADERS)
tmp.write_bytes(urllib.request.urlopen(req, timeout=60).read())
rows = read_dividend_sheet(tmp); tmp.unlink()
print("header:", rows[0][:8])
out = []
for r in rows[1:]:
    if len(r) >= 7 and r[1] == "SPY":
        ex = pd.to_datetime(r[3]).strftime("%Y-%m-%d")
        if "2015-01-01" <= ex <= "2023-12-31":
            out.append({"ex_date": ex, "amount": f"{float(r[6]):.6f}", "source_url": SSGA_URL})
df = pd.DataFrame(out).sort_values("ex_date").reset_index(drop=True)
df.to_csv(pathlib.Path.home() / "spy_div" / "spy_dividends_2015_2023.csv", index=False)
print(df.to_string(index=False))
