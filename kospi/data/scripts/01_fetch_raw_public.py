"""Fetch all free, login-free public raw data for the KOSPI 200 options dataset.

Writes ONLY untouched raw responses under data/raw/<source>/.
Re-runnable in isolated mode:
    python -I D:/0dte/kospi/data/scripts/01_fetch_raw_public.py [--refresh] [--skip-trends]
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import shutil
import subprocess
import sys
import threading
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


def make_session() -> requests.Session:
    s = requests.Session()
    s.headers.update(HEADERS)
    return s


def save_bytes(path: Path, data: bytes, refresh: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and not refresh:
        return
    path.write_bytes(data)


def fetch_krx_open(refresh: bool) -> None:
    out = RAW_DIR / "krx_open"
    out.mkdir(parents=True, exist_ok=True)
    s = make_session()

    # 1. Korean official KRX holidays (open.krx.co.kr, 2005..2027)
    otp_url_kr = "https://open.krx.co.kr/contents/COM/GenerateOTP.jspx"
    hol_page_kr = "https://open.krx.co.kr/contents/MKD/01/0110/01100305/MKD01100305.jsp"
    otp_kr = None
    for yy in range(2005, 2028):
        target = out / f"holidays_kr_{yy}.json"
        if target.exists() and not refresh:
            continue
        if otp_kr is None:
            otp_kr = s.get(
                otp_url_kr,
                params={"bld": "MKD/01/0110/01100305/mkd01100305_01", "name": "form"},
                headers={"Referer": hol_page_kr},
                timeout=20,
            ).text.strip()
        resp = s.post(
            "https://open.krx.co.kr/contents/OPN/99/OPN99000001.jspx",
            data={
                "search_bas_yy": str(yy),
                "gridTp": "KRX",
                "code": otp_kr,
                "pagePath": "/contents/MKD/01/0110/01100305/MKD01100305.jsp",
            },
            headers={"Referer": hol_page_kr},
            timeout=20,
        )
        resp.raise_for_status()
        target.write_bytes(resp.content)
        time.sleep(0.05)

    # 2. English official KRX holidays (global.krx.co.kr, 2016..2026)
    otp_url_en = "https://global.krx.co.kr/contents/COM/GenerateOTP.jspx"
    hol_page_en = "https://global.krx.co.kr/contents/GLB/05/0501/0501110000/GLB0501110000.jsp"
    otp_en = None
    for yy in range(2016, 2027):
        target = out / f"holidays_en_{yy}.json"
        if target.exists() and not refresh:
            continue
        if otp_en is None:
            otp_en = s.get(
                otp_url_en,
                params={"bld": "GLB/05/0501/0501110000/glb0501110000_01", "name": "form"},
                headers={"Referer": hol_page_en},
                timeout=20,
            ).text.strip()
        resp = s.post(
            "https://global.krx.co.kr/contents/GLB/99/GLB99000001.jspx",
            data={
                "search_bas_yy": str(yy),
                "gridTp": "KRX",
                "code": otp_en,
                "pagePath": "/contents/GLB/05/0501/0501110000/GLB0501110000.jsp",
            },
            headers={"Referer": hol_page_en},
            timeout=20,
        )
        resp.raise_for_status()
        target.write_bytes(resp.content)
        time.sleep(0.05)

    # 3. Official Global KRX contract specification & rule HTML pages
    spec_pages = {
        "spec_k200_options.html": "https://global.krx.co.kr/contents/GLB/02/0201/0201040202/GLB0201040202.jsp",
        "spec_mini_k200_options.html": "https://global.krx.co.kr/contents/GLB/02/0201/0201040205/GLB0201040205.jsp",
        "spec_k200_futures.html": "https://global.krx.co.kr/contents/GLB/02/0201/0201040201/GLB0201040201.jsp",
        "spec_derivatives_hours.html": "https://global.krx.co.kr/contents/GLB/06/0603/0603010300/GLB0603010300.jsp",
        "spec_options_settlement.html": "https://global.krx.co.kr/contents/GLB/06/0603/0603010803/GLB0603010803.jsp",
        "spec_night_session_overview.html": "https://global.krx.co.kr/contents/GLB/02/0201/0201041003/GLB0201041003.jsp",
        "spec_night_session_regulation.html": "https://global.krx.co.kr/contents/GLB/02/0201/0201041004/GLB0201041004.jsp",
        "spec_holidays_page.html": "https://global.krx.co.kr/contents/GLB/05/0501/0501110000/GLB0501110000.jsp",
        "krx_disclaimer.html": "https://global.krx.co.kr/contents/GLB/98/Disclaimer.jsp",
    }
    for fname, url in spec_pages.items():
        target = out / fname
        if target.exists() and not refresh:
            continue
        r = s.get(url, timeout=20)
        r.raise_for_status()
        target.write_bytes(r.content)
    print(f"[krx_open] saved to {out}")


def fetch_krx_openapi_docs(refresh: bool) -> None:
    out = RAW_DIR / "krx_openapi_docs"
    out.mkdir(parents=True, exist_ok=True)
    s = make_session()

    terms_target = out / "terms_of_use.html"
    if not terms_target.exists() or refresh:
        rt = s.get("https://openapi.krx.co.kr/contents/OPP/INFO/OPPINFO002.jsp", timeout=20)
        rt.raise_for_status()
        terms_target.write_bytes(rt.content)

    doc_targets = {"kospi_dd_trd", "drvprod_dd_trd", "fut_bydd_trd", "opt_bydd_trd", "kospi_bydd_trd"}
    for path_code in ["idx", "drv", "stk"]:
        cat_file = out / f"services_{path_code}.json"
        if not cat_file.exists() or refresh:
            r = s.post(
                "https://openapi.krx.co.kr/contents/OPP/USES/service/OPPUSES001_S1D1.cmd",
                data={"path": path_code},
                headers={"Referer": "https://openapi.krx.co.kr/contents/OPP/USES/service/OPPUSES001_S1.cmd"},
                timeout=20,
            )
            r.raise_for_status()
            cat_file.write_bytes(r.content)
        payload = json.loads(cat_file.read_text(encoding="utf-8"))
        for item in payload.get("output", {}).get("result", []):
            name = item.get("WRTRPT_ENG_NM")
            bo_id = item.get("BO_ID")
            if name in doc_targets and bo_id:
                docx_file = out / f"{name}_spec.docx"
                if not docx_file.exists() or refresh:
                    rd = s.post(
                        "https://openapi.krx.co.kr/contents/OPP/USES/service/downloadApiDoc.cmd",
                        data={"BO_ID": bo_id, "path": path_code},
                        timeout=20,
                    )
                    rd.raise_for_status()
                    docx_file.write_bytes(rd.content)
    print(f"[krx_openapi_docs] saved to {out}")


def fetch_naver_static(refresh: bool) -> list[str]:
    out = RAW_DIR / "naver"
    out.mkdir(parents=True, exist_ok=True)
    s = make_session()

    fchart_symbols = ["KPI200", "KOSPI", "FUT", "069500"]
    for sym in fchart_symbols:
        target = out / f"fchart_{sym}_day.txt"
        if not target.exists() or refresh:
            r = s.get(
                "https://fchart.stock.naver.com/siseJson.nhn",
                params={
                    "symbol": sym,
                    "requestType": "1",
                    "startTime": "19900101",
                    "endTime": "20261119",
                    "timeframe": "day",
                },
                timeout=30,
            )
            r.raise_for_status()
            target.write_bytes(r.content)

    # Extract trading dates from fchart_KPI200_day.txt
    kpi_text = (out / "fchart_KPI200_day.txt").read_text(encoding="utf-8")
    trading_dates = re.findall(r'\["(\d{8})",', kpi_text)

    json_endpoints = {
        "kpi200_minute_latest.json": "https://api.stock.naver.com/chart/domestic/index/KPI200/minute?startDateTime=202611010900&endDateTime=202611191600",
        "kpi200_basic_latest.json": "https://m.stock.naver.com/api/index/KPI200/basic",
        "kpi200_integration_latest.json": "https://m.stock.naver.com/api/index/KPI200/integration",
        "kospi_basic_latest.json": "https://m.stock.naver.com/api/index/KOSPI/basic",
        "kospi_integration_latest.json": "https://m.stock.naver.com/api/index/KOSPI/integration",
        "fut_basic_latest.json": "https://m.stock.naver.com/api/index/FUT/basic",
        "fut_integration_latest.json": "https://m.stock.naver.com/api/index/FUT/integration",
        "fut_price_recent.json": "https://m.stock.naver.com/api/index/FUT/price?pageSize=60&page=1",
    }
    for fname, url in json_endpoints.items():
        target = out / fname
        if not target.exists() or refresh:
            r = s.get(url, timeout=20)
            r.raise_for_status()
            target.write_bytes(r.content)

    # Full Naver FX_USDKRW pagination
    fx_target = out / "fx_usdkrw_pages.json"
    if not fx_target.exists() or refresh:
        all_rows = []
        for pg in range(1, 120):
            r = s.get(
                "https://api.stock.naver.com/marketindex/exchange/FX_USDKRW/prices",
                params={"page": pg, "pageSize": 60},
                timeout=15,
            )
            r.raise_for_status()
            batch = r.json()
            if not batch:
                break
            all_rows.extend(batch)
            time.sleep(0.03)
        fx_target.write_text(json.dumps(all_rows, ensure_ascii=False), encoding="utf-8")

    print(f"[naver_static] saved {len(trading_dates)} KPI200 trading dates to {out}")
    return trading_dates


def fetch_naver_market_trend_daily(refresh: bool = False) -> None:
    """Fetch paginated KRX daily investor breakdown (KOSPI 2005+, FUT 2010-09+) from stock.naver.com."""
    out = RAW_DIR / "naver"
    out.mkdir(parents=True, exist_ok=True)
    s = make_session()
    url = "https://stock.naver.com/api/domestic/market/trend/daily"
    for mt in ["KOSPI", "FUT"]:
        target = out / f"market_trend_daily_{mt}.jsonl"
        if target.exists() and not refresh:
            print(f"[naver_market_trend] {mt}: already exists ({target})", flush=True)
            continue
        rows_by_date: dict[str, dict] = {}
        for idx in range(0, 120):
            batch = None
            for attempt in range(4):
                try:
                    r = s.get(
                        url,
                        params={"tradeType": "KRX", "marketType": mt, "startIdx": idx, "pageSize": 100},
                        timeout=15,
                    )
                    r.raise_for_status()
                    batch = r.json().get("content", [])
                    break
                except Exception:
                    time.sleep(0.4 * (attempt + 1))
            if batch is None:
                raise RuntimeError(f"Failed fetching market trend daily {mt} startIdx={idx}")
            if not batch:
                break
            for item in batch:
                bd = item.get("bizdate")
                if bd:
                    rows_by_date[bd] = item
            time.sleep(0.03)
        ordered = [json.dumps(rows_by_date[d], ensure_ascii=False) for d in sorted(rows_by_date)]
        target.write_text("\n".join(ordered) + ("\n" if ordered else ""), encoding="utf-8")
        print(
            f"[naver_market_trend] {mt}: {len(ordered)} days saved "
            f"({min(rows_by_date) if rows_by_date else None}..{max(rows_by_date) if rows_by_date else None})",
            flush=True,
        )


def fetch_naver_trends(trading_dates: list[str], start_year: int = 2015, refresh: bool = False) -> None:
    """Fetch KPI200-constituent net flows from m.stock.naver.com (not available in market/trend/daily)."""
    out = RAW_DIR / "naver" / "trends"
    out.mkdir(parents=True, exist_ok=True)
    dates_to_fetch = [d for d in trading_dates if int(d[:4]) >= start_year]
    by_year: dict[str, list[str]] = {}
    for d in dates_to_fetch:
        by_year.setdefault(d[:4], []).append(d)

    tls = threading.local()

    def get_sess() -> requests.Session:
        sess = getattr(tls, "sess", None)
        if sess is None:
            sess = make_session()
            tls.sess = sess
        return sess

    def fetch_one(code: str, bd: str) -> tuple[str, str]:
        sess = get_sess()
        url = f"https://m.stock.naver.com/api/index/{code}/trend"
        for attempt in range(4):
            try:
                r = sess.get(url, params={"bizdate": bd}, timeout=15)
                if r.status_code == 200 and r.text.strip():
                    return bd, r.text.strip()
            except Exception:
                pass
            time.sleep(0.3 * (attempt + 1))
        return bd, ""

    for code in ["KPI200"]:
        for yy, ydates in sorted(by_year.items()):
            jpath = out / f"trend_{code}_{yy}.jsonl"
            existing: dict[str, str] = {}
            if jpath.exists() and not refresh:
                for line in jpath.read_text(encoding="utf-8").splitlines():
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        obj = json.loads(line)
                        if "bizdate" in obj:
                            existing[obj["bizdate"]] = line
                    except Exception:
                        pass
            missing = [d for d in ydates if d not in existing]
            if missing:
                with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
                    for bd, raw_txt in ex.map(lambda d: fetch_one(code, d), missing):
                        if raw_txt:
                            existing[bd] = raw_txt
                ordered = [existing[d] for d in sorted(existing)]
                jpath.write_text("\n".join(ordered) + ("\n" if ordered else ""), encoding="utf-8")
            print(f"[naver_trends] {code} {yy}: {len(existing)}/{len(ydates)} days saved", flush=True)


def fetch_yahoo(refresh: bool) -> None:
    out = RAW_DIR / "yahoo"
    out.mkdir(parents=True, exist_ok=True)
    s = make_session()
    queries = {
        "ks200_1d.json": ("^KS200", {"interval": "1d", "period1": "820454400", "period2": "1795132800"}),
        "ks200_1m.json": ("^KS200", {"interval": "1m", "range": "7d"}),
        "ks200_5m.json": ("^KS200", {"interval": "5m", "range": "60d"}),
        "ks200_60m.json": ("^KS200", {"interval": "60m", "range": "730d"}),
        "ks11_1d.json": ("^KS11", {"interval": "1d", "period1": "820454400", "period2": "1795132800"}),
        "etf_069500_1d.json": ("069500.KS", {"interval": "1d", "period1": "820454400", "period2": "1795132800"}),
        "krwx_1d.json": ("KRW=X", {"interval": "1d", "period1": "820454400", "period2": "1795132800"}),
    }
    for fname, (sym, params) in queries.items():
        target = out / fname
        if target.exists() and not refresh:
            continue
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{requests.utils.quote(sym, safe='')}"
        r = s.get(url, params=params, timeout=25)
        r.raise_for_status()
        target.write_bytes(r.content)
        time.sleep(0.1)
    print(f"[yahoo] saved to {out}")


def fetch_fred(refresh: bool) -> None:
    out = RAW_DIR / "fred"
    out.mkdir(parents=True, exist_ok=True)
    target = out / "DEXKOUS.csv"
    url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXKOUS"
    if not target.exists() or refresh:
        last_err: Exception | None = None
        for attempt in range(5):
            try:
                s = make_session()
                s.headers["Connection"] = "close"
                r = s.get(url, timeout=30)
                r.raise_for_status()
                if b"observation_date" in r.content[:200] or b"DATE" in r.content[:200]:
                    target.write_bytes(r.content)
                    last_err = None
                    break
            except Exception as exc:
                last_err = exc
            time.sleep(1.5 * (attempt + 1))
        if last_err is not None:
            curl = shutil.which("curl.exe") or shutil.which("curl")
            if curl:
                res = subprocess.run(
                    [curl, "-fsSL", "--retry", "3", "-o", str(target), url],
                    capture_output=True,
                    text=True,
                    timeout=60,
                )
                if res.returncode == 0 and target.exists() and target.stat().st_size > 1000:
                    last_err = None
            if last_err is not None:
                raise last_err
    print(f"[fred] saved to {target}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--skip-trends", action="store_true")
    ap.add_argument("--trend-start-year", type=int, default=2015)
    args = ap.parse_args()

    fetch_krx_open(args.refresh)
    fetch_krx_openapi_docs(args.refresh)
    trading_dates = fetch_naver_static(args.refresh)
    fetch_yahoo(args.refresh)
    fetch_fred(args.refresh)
    fetch_naver_market_trend_daily(args.refresh)
    if not args.skip_trends:
        fetch_naver_trends(trading_dates, start_year=args.trend_start_year, refresh=args.refresh)


if __name__ == "__main__":
    main()
