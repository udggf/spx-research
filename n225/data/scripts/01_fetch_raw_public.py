"""Fetch all free, login-free public raw data for the Nikkei 225 options research dataset.

Writes ONLY untouched raw responses under D:/0dte/n225/data/raw/<source>/.
Re-runnable in isolated mode:
    python -I D:/0dte/n225/data/scripts/01_fetch_raw_public.py [--refresh]

Policy: Does not summarise, inspect, or print statistics for any data dated >= 2025-07-01.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import requests

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = DATA_DIR / "raw"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    )
}


def download_bytes(url: str, timeout: int = 25, browser_ua: bool = True) -> bytes:
    """Download URL reliably using curl.exe (auto IP, -4 fallback) and requests fallback."""
    curl = shutil.which("curl.exe") or shutil.which("curl")
    ua_args = ["-A", HEADERS["User-Agent"]] if browser_ua else []
    req_headers = {**HEADERS, "Connection": "close"} if browser_ua else {"Connection": "close"}
    last_err: Exception | None = None
    for attempt in range(4):
        if curl:
            flags = ["-4"] if attempt >= 2 else []
            res = subprocess.run(
                [curl, *flags, "-fsSL", "--max-time", str(timeout), *ua_args, url],
                capture_output=True,
            )
            if res.returncode == 0 and res.stdout:
                return res.stdout
            last_err = RuntimeError(f"curl exit {res.returncode} for {url}")
        try:
            r = requests.get(url, headers=req_headers, timeout=timeout)
            r.raise_for_status()
            return r.content
        except Exception as exc:
            last_err = exc
        time.sleep(0.5 * (attempt + 1))
    raise RuntimeError(f"Failed downloading {url}: {last_err}")


def save_url(url: str, target: Path, refresh: bool = False, timeout: int = 25, browser_ua: bool = True) -> Path:
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists() or refresh:
        data = download_bytes(url, timeout=timeout, browser_ua=browser_ua)
        target.write_bytes(data)
        time.sleep(0.05)
    return target


def fetch_fred(refresh: bool) -> None:
    out = RAW_DIR / "fred"
    for fid in ["NIKKEI225", "DEXJPUS"]:
        save_url(
            f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={fid}",
            out / f"{fid}.csv",
            refresh=refresh,
            timeout=20,
            browser_ua=False,
        )
    print("[fred] NIKKEI225.csv and DEXJPUS.csv saved", flush=True)


def fetch_yahoo(refresh: bool) -> None:
    out = RAW_DIR / "yahoo"
    queries = {
        "n225_1d.json": ("^N225", "interval=1d&period1=0&period2=1795132800"),
        "n225_1m.json": ("^N225", "interval=1m&range=7d"),
        "n225_5m.json": ("^N225", "interval=5m&range=60d"),
        "n225_60m.json": ("^N225", "interval=60m&range=730d"),
        "niy_f_1d.json": ("NIY=F", "interval=1d&period1=0&period2=1795132800"),
        "nkd_f_1d.json": ("NKD=F", "interval=1d&period1=0&period2=1795132800"),
        "jpyx_1d.json": ("JPY=X", "interval=1d&period1=0&period2=1795132800"),
    }
    for fname, (sym, qs) in queries.items():
        q_sym = requests.utils.quote(sym, safe="")
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{q_sym}?{qs}"
        save_url(url, out / fname, refresh=refresh, timeout=25)
    print(f"[yahoo] {len(queries)} JSON files saved to {out}", flush=True)


def fetch_cao(refresh: bool) -> None:
    out = RAW_DIR / "cao"
    save_url("https://www8.cao.go.jp/chosei/shukujitsu/syukujitsu.csv", out / "syukujitsu.csv", refresh=refresh)
    print("[cao] syukujitsu.csv saved", flush=True)


def fetch_jpx(refresh: bool) -> None:
    out = RAW_DIR / "jpx"
    base = "https://www.jpx.co.jp"

    static_files = {
        # Calendar & Holiday Trading
        "calendar_en.html": f"{base}/english/corporate/about-jpx/calendar/index.html",
        "calendar_jp.html": f"{base}/corporate/about-jpx/calendar/index.html",
        "holidaytrading_en.html": f"{base}/english/derivatives/rules/holidaytrading/index.html",
        "last_trading_day_en.html": f"{base}/english/derivatives/rules/last-trading-day/index.html",
        # SQ pages & PDFs
        "sq_en.html": f"{base}/english/markets/derivatives/special-quotation/index.html",
        "sq_jp.html": f"{base}/markets/derivatives/special-quotation/index.html",
        "sq.pdf": f"{base}/english/markets/derivatives/special-quotation/dh3otn0000002axj-att/sq.pdf",
        "sq_mini_weekly.pdf": f"{base}/english/markets/derivatives/special-quotation/dh3otn0000002axj-att/sq(mini,weekly).pdf",
        "sq_his.pdf": f"{base}/markets/derivatives/special-quotation/mklp7700000028jz-att/sq_his.pdf",
        "sq_his_mini_weekly.pdf": f"{base}/markets/derivatives/special-quotation/mklp7700000028jz-att/sq_his(mini,weekly).pdf",
        # Contract Specs, Trading Hours, Limits, Fees
        "spec_225options.html": f"{base}/english/derivatives/products/domestic/225options/01.html",
        "spec_225mini_options.html": f"{base}/english/derivatives/products/domestic/225mini-options/01.html",
        "spec_225futures.html": f"{base}/english/derivatives/products/domestic/225futures/01.html",
        "spec_225mini_futures.html": f"{base}/english/derivatives/products/domestic/225mini/01.html",
        "spec_trading_hours.html": f"{base}/english/derivatives/rules/trading-hours/index.html",
        "spec_price_limit_cb.html": f"{base}/english/derivatives/rules/price-limit-cb/index.html",
        "spec_price_range.html": f"{base}/english/derivatives/rules/price-range/index.html",
        "spec_fees.html": f"{base}/english/rules-participants/participants/fees/index.html",
    }
    for fname, url in static_files.items():
        save_url(url, out / fname, refresh=refresh)

    # Extract Holiday Trading xlsx & Last Trading Day xlsx dynamically
    ht_html = (out / "holidaytrading_en.html").read_text(encoding="utf-8", errors="ignore")
    for lk in sorted(set(re.findall(r'href="([^"]+\.xlsx?)"', ht_html, re.I))):
        save_url(base + lk if lk.startswith("/") else lk, out / Path(lk).name, refresh=refresh)

    ltd_html = (out / "last_trading_day_en.html").read_text(encoding="utf-8", errors="ignore")
    for lk in sorted(set(re.findall(r'href="([^"]+indexfutures_options[^"]+\.xlsx?)"', ltd_html, re.I))):
        save_url(base + lk if lk.startswith("/") else lk, out / Path(lk).name, refresh=refresh)

    # Derivatives Trading by Type of Investors (CSVs + Guides + OI zips)
    sec_dir = out / "sector"
    sec_pages = {
        "sector_index.html": f"{base}/english/markets/statistics-derivatives/sector/index.html",
        "sector_01.html": f"{base}/english/markets/statistics-derivatives/sector/01.html",
        "sector_02.html": f"{base}/english/markets/statistics-derivatives/sector/02.html",
        "sector_03.html": f"{base}/english/markets/statistics-derivatives/sector/03.html",
    }
    csv_count = 0
    for pname, url in sec_pages.items():
        p = save_url(url, sec_dir / pname, refresh=refresh)
        html = p.read_text(encoding="utf-8", errors="ignore")
        for lk in sorted(set(re.findall(r'href="([^"]+\.(?:csv|xls|xlsx|pdf|zip))"', html, re.I))):
            if "Tousi_DV" in lk or "guide" in lk.lower() or "tategyoku" in lk.lower():
                full = base + lk if lk.startswith("/") else lk
                save_url(full, sec_dir / Path(lk).name, refresh=refresh)
                if lk.lower().endswith(".csv"):
                    csv_count += 1

    # Cash Equities Trading by Type of Investors (weekly xlsx/xls + yearly archives)
    eq_dir = out / "equities"
    eq_pages = {
        "eq_index.html": f"{base}/english/markets/statistics-equities/investor-type/index.html",
        "eq_00_01.html": f"{base}/english/markets/statistics-equities/investor-type/00-01.html",
        "eq_00_02.html": f"{base}/english/markets/statistics-equities/investor-type/00-02.html",
    }
    eq_count = 0
    for pname, url in eq_pages.items():
        p = save_url(url, eq_dir / pname, refresh=refresh)
        html = p.read_text(encoding="utf-8", errors="ignore")
        for lk in sorted(set(re.findall(r'href="([^"]+\.(?:xlsx?|zip))"', html, re.I))):
            if any(k in lk.lower() for k in ["stock_", "revision_information", "20220104"]):
                full = base + lk if lk.startswith("/") else lk
                save_url(full, eq_dir / Path(lk).name, refresh=refresh)
                eq_count += 1

    print(f"[jpx] saved static rules/SQ, {csv_count} derivatives Tousi_DV CSV links, {eq_count} equity flow files", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    fetch_fred(args.refresh)
    fetch_yahoo(args.refresh)
    fetch_cao(args.refresh)
    fetch_jpx(args.refresh)


if __name__ == "__main__":
    main()
