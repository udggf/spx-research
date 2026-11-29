"""Download Binance daily klines (monthly zips) for every USDT symbol, delisted included, from data.binance.vision.
python -I dl_vision.py futures|spot   -> ~/cdip/vision_<kind>/<SYM>.csv  (PREREG_2026-11-26_dip-universe_v1.md)"""
import io
import os
import re
import sys
import time
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor

KIND = sys.argv[1]
BASE = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
PFX = {"futures": "data/futures/um/monthly/klines/", "spot": "data/spot/monthly/klines/"}[KIND]
DL = "https://data.binance.vision/"
MONTHS = ("2021-01", "2026-10") if KIND == "futures" else ("2017-08", "2020-12")
OUT = os.path.expanduser(f"~/cdip/vision_{KIND}")
os.makedirs(OUT, exist_ok=True)
EXCL = ("USDCUSDT", "BUSDUSDT", "TUSDUSDT", "FDUSDUSDT", "USDPUSDT", "DAIUSDT", "EURUSDT", "GBPUSDT", "PAXUSDT", "USDSUSDT",
        "BTCDOMUSDT", "DEFIUSDT", "BLUEBIRDUSDT", "FOOTBALLUSDT", "AEURUSDT", "USDSBUSDT", "SUSDUSDT")


def get(url, tries=5):
    for a in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=60).read()
        except Exception as e:  # noqa: BLE001
            if "404" in str(e):
                return None
            time.sleep(2 * (a + 1))
    return None


def listing(prefix):
    out, marker = [], ""
    while True:
        x = get(f"{BASE}?prefix={prefix}&delimiter=/" + (f"&marker={marker}" if marker else "")).decode()
        out += re.findall(r"<Prefix>([^<]*)</Prefix>", x)[1:] if not marker else re.findall(r"<Prefix>([^<]*)</Prefix>", x)[1:]
        keys = re.findall(r"<Key>([^<]*)</Key>", x)
        out += keys
        if "<IsTruncated>true" not in x:
            return out
        marker = (re.findall(r"<NextMarker>([^<]*)</NextMarker>", x) or [ (out[-1] if out else "") ])[0]


def one(sym):
    f = f"{OUT}/{sym}.csv"
    if os.path.exists(f):
        return sym, -1
    rows = []
    y, m = map(int, MONTHS[0].split("-"))
    ye, me = map(int, MONTHS[1].split("-"))
    while (y, m) <= (ye, me):
        z = get(f"{DL}{PFX}{sym}/1d/{sym}-1d-{y}-{m:02d}.zip")
        if z:
            with zipfile.ZipFile(io.BytesIO(z)) as zz:
                for ln in zz.read(zz.namelist()[0]).decode().splitlines():
                    p = ln.split(",")
                    if p and p[0].isdigit():
                        rows.append(",".join(p[:8]))
        m += 1
        if m > 12:
            y, m = y + 1, 1
    with open(f, "w") as fh:
        fh.write("open_time,open,high,low,close,volume,close_time,quote_volume\n" + "\n".join(rows) + ("\n" if rows else ""))
    return sym, len(rows)


if __name__ == "__main__":
    pre = [p for p in listing(PFX) if p.endswith("/")]
    syms = sorted({p[len(PFX):].strip("/") for p in pre})
    syms = [s for s in syms if s.endswith("USDT") and s not in EXCL and not re.search(r"(UP|DOWN|BULL|BEAR)USDT$", s)]
    print(f"{KIND}: {len(syms)} USDT symbols", flush=True)
    with ThreadPoolExecutor(6) as ex:
        for i, (s, n) in enumerate(ex.map(one, syms)):
            if i % 25 == 0:
                print(f"  {i}/{len(syms)} {s} {n}", flush=True)
    print("done", flush=True)
