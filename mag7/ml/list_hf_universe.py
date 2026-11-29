"""List every ticker's option files (sizes) under data/options/1m via the HF tree API (paginated). No data downloaded."""
import json, re, time, urllib.request
URL = "https://huggingface.co/api/datasets/syncster-data/historical-market-data/tree/main/data/options/1m?recursive=true"
H = {"User-Agent": "research-client/1.0"}
files, url, pages = [], URL, 0
while url:
    req = urllib.request.Request(url, headers=H)
    with urllib.request.urlopen(req, timeout=120) as r:
        files += [x for x in json.loads(r.read()) if x.get("type") == "file"]
        link = r.headers.get("Link") or ""
    m = re.search(r'<([^>]+)>;\s*rel="next"', link); url = m.group(1) if m else None; pages += 1
    time.sleep(0.2)
sizes = {}
for f in files:
    parts = f["path"].split("/")
    if len(parts) == 5 and parts[-1].endswith(".parquet"):
        sizes.setdefault(parts[3], {})[parts[4][:4]] = f.get("size", 0)
json.dump(sizes, open("D:/0dte/mag7/data/hf_options_all_sizes.json", "w"))
print("pages", pages, "files", len(files), "tickers", len(sizes))
