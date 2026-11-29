"""Earnings release dates for the Mag 7 from SEC EDGAR (8-K item 2.02), 2016-2023 only, incl. older filing pages.
Public data, generic client name, no personal details. kind = 'earnings' if accepted 16:00-18:59 ET, else 'other_202'
(e.g. Tesla delivery reports, pre-announcements). Output: D:/0dte/mag7/data/earnings_8k.csv"""
import json
import time
import urllib.request
from pathlib import Path

import pandas as pd

CIK = {"AAPL": 320193, "MSFT": 789019, "NVDA": 1045810, "AMZN": 1018724, "GOOGL": 1652044, "META": 1326801, "TSLA": 1318605}
UA = {"User-Agent": "research-script/1.0 (contact: research@example.org)"}


def get(url):
    time.sleep(0.4)
    return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read())


rows = []
for sym, cik in CIK.items():
    j = get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")
    blocks = [j["filings"]["recent"]] + [get(f"https://data.sec.gov/submissions/{f['name']}") for f in j["filings"].get("files", [])
                                         if f.get("filingFrom", "9999") < "2024-01-01" and f.get("filingTo", "0000") >= "2016-01-01"]
    for r in blocks:
        for form, fd, acc, items in zip(r["form"], r["filingDate"], r["acceptanceDateTime"], r["items"]):
            if form == "8-K" and "2.02" in (items or "") and "2016-01-01" <= fd < "2024-01-01":
                rows.append(dict(symbol=sym, filing_date=fd, acceptance_utc=acc, items=items))
e = pd.DataFrame(rows).drop_duplicates(["symbol", "acceptance_utc"]).sort_values(["symbol", "filing_date"])
et = pd.to_datetime(e.acceptance_utc, utc=True).dt.tz_convert("America/New_York")
e["accepted_et"] = et.dt.strftime("%Y-%m-%d %H:%M")
# earnings = filed after the close (16:00 ET or later) and not a 7.01 report (e.g. Tesla deliveries); if two fall within
# 40 days for the same company, the earlier one is a separate event (e.g. Apple's 2 Jan 2019 revenue warning).
e["kind"] = ["earnings" if (h >= 16 and "7.01" not in it) else "other_202" for h, it in zip(et.dt.hour, e["items"])]
e = e.reset_index(drop=True)
for sym, g in e[e.kind == "earnings"].groupby("symbol"):
    dts = pd.to_datetime(g.filing_date).tolist(); idx = g.index.tolist()
    for i in range(len(idx) - 1):
        if (dts[i + 1] - dts[i]).days <= 40:
            e.loc[idx[i], "kind"] = "other_202"
e.to_csv("D:/0dte/mag7/data/earnings_8k.csv", index=False)
print(e.groupby(["symbol", "kind"]).size().unstack(fill_value=0))
print(e[e.symbol.isin(["GOOGL", "META"]) | (e.kind == "other_202")][["symbol", "accepted_et", "kind"]].to_string(index=False))
