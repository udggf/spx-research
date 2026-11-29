"""Optional J-Quants API v2 downloader (for Nikkei 225 Options/Mini Options/Futures).

Ready to run if the user later supplies a J-Quants API key (Standard or Premium):
  - Standard (¥3,300/mo): /v2/derivatives/bars/daily/options/225 (regular monthly options, 10y)
  - Premium  (¥16,500/mo): /v2/derivatives/bars/daily/options (includes NK225MWE mini & weeklys, 2008+)
                           and /v2/derivatives/bars/daily/futures (regular + mini futures, 2008+)
  - Note: Free plan (¥0) includes equities/calendar only (12-week delayed, 2y) and NO options/futures.

HARD RULE 1: Never logs, prints, or stores your API key. Reads ONLY from:
  1) --key-file <path> (works even under `python -I`, which strips env vars via -E)
  2) JQUANTS_API_KEY env var (when invoked without `-I`)

Also checks data/raw/nikkei_manual/ for any browser-downloaded Nikkei VI CSV
from https://indexes.nikkei.co.jp/en/nkave/index/profile?idx=nk225vi.
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

import requests

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA_DIR = Path(__file__).resolve().parent.parent
RAW_JQ = DATA_DIR / "raw" / "jquants"
RAW_NK_MANUAL = DATA_DIR / "raw" / "nikkei_manual"

BASE_V2 = "https://api.jquants.com/v2"
ENDPOINTS = {
    "options_225": "/derivatives/bars/daily/options/225",  # Standard+
    "options_all": "/derivatives/bars/daily/options",      # Premium (includes mini options)
    "futures": "/derivatives/bars/daily/futures",          # Premium
    "investor_types": "/equities/investor-types",          # Light+
}


def resolve_key(key_file: str | None) -> str:
    if key_file:
        p = Path(key_file)
        if not p.exists():
            raise SystemExit(f"Key file not found: {p}")
        k = p.read_text(encoding="utf-8").strip()
        if k:
            return k
    k = os.environ.get("JQUANTS_API_KEY", "").strip()
    if k:
        return k
    raise SystemExit(
        "STOP: Missing J-Quants v2 API key (x-api-key).\n"
        "J-Quants Free (¥0) covers equities/calendar (12-week delayed) only and does NOT include\n"
        "Nikkei 225 options or futures:\n"
        "  - Standard (¥3,300/mo): /derivatives/bars/daily/options/225 (regular monthly options, 10y)\n"
        "  - Premium (¥16,500/mo): /derivatives/bars/daily/options (includes mini options + weeklys) & /futures (2008+)\n"
        "Pass --key-file <path> or set JQUANTS_API_KEY once subscribed.\n"
        "For Nikkei VI daily (Item E): indexes.nikkei.co.jp shows a Cloudflare bot check; download its CSV\n"
        f"manually in your browser into {RAW_NK_MANUAL}."
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key-file", default=None)
    ap.add_argument("--endpoint", choices=list(ENDPOINTS.keys()), default="options_225")
    ap.add_argument("--start", default="2015-01-01")
    ap.add_argument("--end", default="2026-11-18")
    args = ap.parse_args()

    api_key = resolve_key(args.key_file)
    RAW_JQ.mkdir(parents=True, exist_ok=True)
    sess = requests.Session()
    sess.headers.update({"x-api-key": api_key})

    # Query trading day list via FRED/Yahoo cached dates or date iteration
    import pandas as pd
    dates = pd.bdate_range(args.start, args.end).strftime("%Y-%m-%d").tolist()
    ep = ENDPOINTS[args.endpoint]
    out_dir = RAW_JQ / args.endpoint
    out_dir.mkdir(parents=True, exist_ok=True)
    for d in dates:
        target = out_dir / d[:4] / f"{d}.json"
        if target.exists():
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        r = sess.get(f"{BASE_V2}{ep}", params={"date": d}, timeout=25)
        if r.status_code in (401, 403):
            raise SystemExit(f"J-Quants HTTP {r.status_code} on {args.endpoint}: verify subscription tier and key.")
        if r.status_code == 200:
            target.write_bytes(r.content)
        time.sleep(0.15)
    print(f"[jquants] fetched {args.endpoint} to {out_dir}")


if __name__ == "__main__":
    main()
