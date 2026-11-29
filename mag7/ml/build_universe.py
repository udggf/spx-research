"""Universe and earnings dates per PREREG_2026-11-19_earnings-runup-broad.md. Uses only file sizes (HF index) and SEC
filing metadata (public, generic client name); no prices. Outputs D:/0dte/mag7/data/universe_200.csv and
D:/0dte/mag7/data/earnings_broad.csv."""
import json
import time
import urllib.request

import pandas as pd

UA = {"User-Agent": "research-script/1.0 (contact: research@example.org)"}
MAG7 = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA"]
sizes = json.load(open("D:/0dte/mag7/data/hf_options_all_sizes.json"))


def get(url):
    time.sleep(0.15)
    return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read())


tick = get("https://www.sec.gov/files/company_tickers.json")
cik_of = {v["ticker"].upper(): int(v["cik_str"]) for v in tick.values()}
rank = sorted([t for t, s in sizes.items() if s.get("2022", 0) > 0 and s.get("2023", 0) > 0], key=lambda t: -sizes[t]["2022"])
order = MAG7 + [t for t in rank if t not in MAG7]


def filings(cik):
    j = get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")
    blocks = [j["filings"]["recent"]] + [get(f"https://data.sec.gov/submissions/{f['name']}") for f in j["filings"].get("files", [])
                                         if f.get("filingFrom", "9999") < "2024-01-01" and f.get("filingTo", "0000") >= "2016-01-01"]
    out = []
    for r in blocks:
        for form, fd, acc, items in zip(r["form"], r["filingDate"], r["acceptanceDateTime"], r["items"]):
            if form == "8-K" and "2.02" in (items or "") and "2016-01-01" <= fd < "2024-01-01":
                out.append(dict(filing_date=fd, acceptance_utc=acc, items=items))
    return out


uni, ev, seen_cik, skipped = [], [], set(), []
for t in order:
    if len(uni) >= 200:
        break
    cik = cik_of.get(t)
    if cik is None or cik in seen_cik:
        skipped.append((t, "no SEC ticker" if cik is None else "same company as an earlier class")); continue
    try:
        f = filings(cik)
    except Exception as e:  # noqa: BLE001
        skipped.append((t, f"SEC error {str(e)[:30]}")); continue
    if not any("2021-01-01" <= x["filing_date"] < "2024-01-01" for x in f):
        skipped.append((t, "no 8-K 2.02 in 2021-23")); continue
    seen_cik.add(cik)
    uni.append(dict(rank=len(uni) + 1, ticker=t, cik=cik, size_2022_mb=round(sizes[t]["2022"] / 1e6, 1), mag7=t in MAG7))
    for x in f:
        ev.append(dict(ticker=t, **x))
U = pd.DataFrame(uni); U.to_csv("D:/0dte/mag7/data/universe_200.csv", index=False)
E = pd.DataFrame(ev)
et = pd.to_datetime(E.acceptance_utc, utc=True).dt.tz_convert("America/New_York")
E["accepted_et"] = et.dt.strftime("%Y-%m-%d %H:%M"); mins = et.dt.hour * 60 + et.dt.minute
E["timing"] = ["after_close" if m >= 960 else ("before_open" if m < 570 else "intraday") for m in mins]
E = E.sort_values(["ticker", "filing_date"]).reset_index(drop=True); E["kind"] = "earnings"
for t, g in E.groupby("ticker"):           # last filing in any 40-day cluster = earnings; earlier ones = other events
    d = pd.to_datetime(g.filing_date).tolist(); idx = g.index.tolist()
    for i in range(len(idx) - 1):
        if (d[i + 1] - d[i]).days <= 40:
            E.loc[idx[i], "kind"] = "other_202"
E.to_csv("D:/0dte/mag7/data/earnings_broad.csv", index=False)
print("universe", len(U), "| skipped before reaching 200:", len(skipped))
print(pd.Series([s[1] for s in skipped]).value_counts().to_dict())
k = E[(E.kind == "earnings") & (E.filing_date >= "2021-10-01")]
print("earnings 2021-10 .. 2023-12 by timing:", k.timing.value_counts().to_dict())
k["y"] = k.filing_date.str[:4]; c = k.groupby(["ticker", "y"]).size().unstack(fill_value=0)
print("tickers with 4 earnings in 2022:", int((c.get("2022", 0) == 4).sum()), "of", len(c), "| distribution 2022:", c.get("2022").value_counts().to_dict())
print(U.head(25).to_string(index=False)); print("...", U.tail(5).to_string(index=False))
