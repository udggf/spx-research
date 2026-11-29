"""Authenticated KRX Open API raw downloader (ready to run once KRX_OPENAPI_KEY is supplied).

Covers the datasets blocked behind KRX Open API free key approval:
  - A: opt_bydd_trd   (KOSPI 200 options EOD per series: monthly + weekly, IV, settlement, OI)
  - B: kospi_dd_trd   (Official KRX KOSPI 200 index daily)
  - C: drvprod_dd_trd (VKOSPI daily OHLC)
  - D: fut_bydd_trd   (KOSPI 200 futures EOD per contract: settlement, spot, OI, reg/night)

HARD RULE 1: Never logs, prints, or persists the API key. Reads only from:
  1) --key-file <path> (works even under `python -I`, which strips env vars via -E)
  2) KRX_OPENAPI_KEY environment variable (when invoked without `-I` / `-E`)

Example:
    python D:/0dte/kospi/data/scripts/02_fetch_krx_openapi.py --start 20150101 --end 20261118
    python -I D:/0dte/kospi/data/scripts/02_fetch_krx_openapi.py --key-file C:/path/to/key.txt
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import sys
import threading
import time
from pathlib import Path

import requests

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = DATA_DIR / "raw" / "krx_openapi"
FCHART_KPI200 = DATA_DIR / "raw" / "naver" / "fchart_KPI200_day.txt"

ENDPOINTS = {
    "opt_bydd_trd": "https://data-dbg.krx.co.kr/svc/apis/drv/opt_bydd_trd",
    "fut_bydd_trd": "https://data-dbg.krx.co.kr/svc/apis/drv/fut_bydd_trd",
    "drvprod_dd_trd": "https://data-dbg.krx.co.kr/svc/apis/idx/drvprod_dd_trd",
    "kospi_dd_trd": "https://data-dbg.krx.co.kr/svc/apis/idx/kospi_dd_trd",
}


def resolve_api_key(key_file: str | None) -> str:
    if key_file:
        p = Path(key_file)
        if not p.exists():
            raise SystemExit(f"Key file not found: {p}")
        key = p.read_text(encoding="utf-8").strip()
        if key:
            return key
    key = os.environ.get("KRX_OPENAPI_KEY", "").strip()
    if key:
        return key
    raise SystemExit(
        "STOP: Missing KRX Open API key.\n"
        "Set KRX_OPENAPI_KEY or pass --key-file <path>.\n"
        "To obtain a free key:\n"
        "  1. Register at https://openapi.krx.co.kr (free non-commercial account)\n"
        "  2. Request API Key (My Page -> API 인증키 신청)\n"
        "  3. Request access approval (서비스 이용 -> 활용신청) for:\n"
        "     - opt_bydd_trd (옵션 일별매매정보)\n"
        "     - fut_bydd_trd (선물 일별매매정보)\n"
        "     - drvprod_dd_trd (파생상품지수 시세정보)\n"
        "     - kospi_dd_trd (KOSPI 시리즈 일별시세정보)\n"
        "Note: KRX Open API is limited to 10,000 requests/day per key and non-commercial use."
    )


def get_trading_dates(start: str, end: str) -> list[str]:
    if FCHART_KPI200.exists():
        dates = re.findall(r'\["(\d{8})",', FCHART_KPI200.read_text(encoding="utf-8"))
        return [d for d in dates if start <= d <= end]
    raise SystemExit(f"Missing trading date index {FCHART_KPI200}; run 01_fetch_raw_public.py first.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key-file", default=None, help="Path to plain-text file containing ONLY KRX AUTH_KEY.")
    ap.add_argument("--start", default="20150101")
    ap.add_argument("--end", default="20261118")
    ap.add_argument("--apis", nargs="+", default=list(ENDPOINTS.keys()), choices=list(ENDPOINTS.keys()))
    ap.add_argument("--max-requests", type=int, default=9500, help="Guard under KRX 10,000/day key cap.")
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()

    api_key = resolve_api_key(args.key_file)
    dates = get_trading_dates(args.start, args.end)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    tls = threading.local()

    def get_sess() -> requests.Session:
        sess = getattr(tls, "sess", None)
        if sess is None:
            sess = requests.Session()
            sess.headers.update({"AUTH_KEY": api_key})
            tls.sess = sess
        return sess

    total_calls = 0
    for api_name in args.apis:
        url = ENDPOINTS[api_name]
        pending = []
        for dd in dates:
            target = RAW_DIR / api_name / dd[:4] / f"{dd}.json"
            if not target.exists():
                pending.append((dd, target))
        if not pending:
            print(f"[{api_name}] already complete ({len(dates)} days)")
            continue
        remaining_budget = args.max_requests - total_calls
        if remaining_budget <= 0:
            print(f"Stopping at max-requests budget ({args.max_requests}) to respect KRX 10,000/day limit.")
            break
        batch = pending[:remaining_budget]
        print(f"[{api_name}] fetching {len(batch)} of {len(pending)} remaining dates...")

        def fetch_one(item: tuple[str, Path]) -> tuple[str, int, str]:
            dd, target = item
            target.parent.mkdir(parents=True, exist_ok=True)
            sess = get_sess()
            for attempt in range(3):
                try:
                    r = sess.get(url, params={"basDd": dd}, timeout=20)
                    if r.status_code == 200:
                        obj = r.json()
                        if "OutBlock_1" in obj:
                            target.write_bytes(r.content)
                            return dd, 200, ""
                        return dd, 429, str(obj)[:200]
                    if r.status_code in (401, 403):
                        return dd, r.status_code, r.text[:200]
                except Exception as exc:
                    if attempt == 2:
                        return dd, 500, str(exc)[:200]
                time.sleep(0.5 * (attempt + 1))
            return dd, r.status_code, r.text[:200]

        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
            for dd, code, msg in ex.map(fetch_one, batch):
                total_calls += 1
                if code in (401, 403):
                    raise SystemExit(
                        f"Auth/permission failure on {api_name} ({dd}): HTTP {code}. "
                        "Confirm AUTH_KEY validity and API approval on openapi.krx.co.kr."
                    )
                if code != 200:
                    print(f"WARN {api_name} {dd}: HTTP {code} {msg}")
        print(f"[{api_name}] batch complete (cumulative requests this run: {total_calls})")


if __name__ == "__main__":
    main()
