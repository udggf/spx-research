"""Binance SPOT 4h klines to 31 Dec 2020 (PREREG_2026-11-26_perp-night_v1.md, set C)."""
import csv, json, os, time, urllib.request
OUT = os.path.expanduser("~/cdip/spot_4h"); os.makedirs(OUT, exist_ok=True)
PAIRS = ["BTC", "ETH", "BNB", "LTC", "XRP", "ADA", "LINK", "BCH", "DOGE", "ATOM", "TRX", "XLM", "ETC", "EOS"]
END = 1609459200000
for c in PAIRS:
    rows, start = [], 1483228800000
    while start < END:
        u = f"https://api.binance.com/api/v3/klines?symbol={c}USDT&interval=4h&startTime={start}&endTime={END - 1}&limit=1000"
        try:
            k = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client"}), timeout=30))
        except Exception as e:
            print(c, "error", e); time.sleep(2); continue
        if not k:
            break
        rows += k; start = k[-1][0] + 4 * 3600000; time.sleep(0.25)
    with open(f"{OUT}/{c}USDT.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["open_time", "open", "high", "low", "close", "volume"])
        for r in rows:
            w.writerow(r[:6])
    print(c, len(rows), "bars", flush=True)
