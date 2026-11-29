#!/usr/bin/env python3
"""
Patch script to extend CLOB minute price history to cover 17:25 to 18:05 local on D-1.
Ensures decision point D-1 18:00 has valid pre-decision minute prices (<= 30 min age).
Pacing: >= 0.55s between calls (<= 2 req/s)
Header: User-Agent: research-check
"""

import os
import sys
import time
import json
import gzip
import glob
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo
from pathlib import Path
import urllib.request
import urllib.error

ROOT_PRICES = Path("/home/gem/gem/lows_stage1/prices")

def post_clob_batch(tokens, start_ts, end_ts, max_retries=5):
    url = "https://clob.polymarket.com/batch-prices-history"
    all_history = {}
    
    for i in range(0, len(tokens), 20):
        chunk = tokens[i:i+20]
        body = {
            "markets": chunk,
            "start_ts": start_ts,
            "end_ts": end_ts,
            "fidelity": 1
        }
        data_bytes = json.dumps(body).encode("utf-8")
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "research-check", "Content-Type": "application/json"},
            data=data_bytes,
            method="POST"
        )
        
        success = False
        for attempt in range(max_retries):
            try:
                with urllib.request.urlopen(req, timeout=45) as resp:
                    res = json.loads(resp.read().decode("utf-8"))
                    hist = res.get("history", {})
                    all_history.update(hist)
                    success = True
                    break
            except urllib.error.HTTPError as e:
                if e.code == 429:
                    wait_s = 2 ** (attempt + 1) + 2
                    time.sleep(wait_s)
                elif e.code == 400:
                    return None
                else:
                    wait_s = 2 ** attempt
                    time.sleep(wait_s)
            except Exception as e:
                wait_s = 2 ** attempt
                time.sleep(wait_s)
                
        if not success:
            print(f"FATAL: Request to CLOB API failed after {max_retries} attempts.", file=sys.stderr)
            sys.exit(1)
            
        time.sleep(0.55)
        
    return all_history

def main():
    price_files = sorted(glob.glob(str(ROOT_PRICES / "*" / "*.json.gz")))
    total = len(price_files)
    print(f"Checking {total} price files for D-1 18:00 coverage...")
    
    patched = 0
    skipped = 0
    t0 = time.time()
    
    for idx, pf in enumerate(price_files):
        with gzip.open(pf, "rt") as fh:
            data = json.load(fh)
            
        tz = ZoneInfo(data["tz"])
        d = date.fromisoformat(data["date"])
        dt_1800 = datetime(d.year, d.month, d.day, 18, 0, tzinfo=tz) - timedelta(days=1)
        ts_1800 = int(dt_1800.timestamp())
        
        # Check if already has points <= ts_1800 for all buckets
        buckets = data["buckets"]
        has_all_1800 = True
        for b in buckets:
            tok = b["token_id"]
            pts = data.get("history", {}).get(tok, [])
            cand = [x for x in pts if x["t"] <= ts_1800]
            if not cand or (ts_1800 - cand[-1]["t"]) > 1800.0:
                has_all_1800 = False
                break
                
        if has_all_1800:
            skipped += 1
            continue
            
        # Needs fetch: 17:25 to 18:05
        dt1 = dt_1800 - timedelta(minutes=35)
        dt2 = dt_1800 + timedelta(minutes=5)
        ts1, ts2 = int(dt1.timestamp()), int(dt2.timestamp())
        toks = [b["token_id"] for b in buckets]
        
        new_hist = post_clob_batch(toks, ts1, ts2)
        if new_hist:
            for tok, pts in new_hist.items():
                existing = data.get("history", {}).get(tok, [])
                combined = {x["t"]: x["p"] for x in existing}
                for p in pts:
                    combined[p["t"]] = p["p"]
                sorted_pts = [{"t": t, "p": p} for t, p in sorted(combined.items())]
                data["history"][tok] = sorted_pts
                
            with gzip.open(pf, "wt") as fh:
                json.dump(data, fh)
                
            patched += 1
            
        if (patched) % 50 == 0 or idx + 1 == total:
            elapsed = time.time() - t0
            rate = patched / elapsed if elapsed > 0 else 0
            eta = (total - idx - 1) / (rate if rate > 0 else 1.8)
            print(f"[{idx+1}/{total}] Patched: {patched}, Skipped: {skipped}. Elapsed: {elapsed:.0f}s, ETA: {eta:.0f}s", flush=True)

    print(f"\nPatch complete: {patched} files updated, {skipped} files already complete.")

if __name__ == "__main__":
    main()
