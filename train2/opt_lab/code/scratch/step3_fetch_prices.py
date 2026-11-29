#!/usr/bin/env python3
"""
Step 3: Fetch minute CLOB price history for all qualifying events across 8 cities.
Window: 18:00 local (D-1) to 12:00 local (D).
Fidelity: 1
Pacing: >= 0.55s between requests (<= 2 req/s)
Header: User-Agent: research-check
Storage: /home/gem/gem/lows_stage1/prices/<icao>/<event_id>.json.gz
"""

import os
import sys
import time
import json
import gzip
import glob
import re
import math
from datetime import datetime, date, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import urllib.request
import urllib.error

ROOT_PRICES = Path("/home/gem/gem/lows_stage1/prices")
ROOT_PRICES.mkdir(parents=True, exist_ok=True)

QUALIFYING_CITIES = [
    ("NYC", "KLGA", "America/New_York", "F"),
    ("Chicago", "KORD", "America/Chicago", "F"),
    ("Atlanta", "KATL", "America/New_York", "F"),
    ("Dallas", "KDAL", "America/Chicago", "F"),
    ("Austin", "KAUS", "America/Chicago", "F"),
    ("Houston", "KHOU", "America/Chicago", "F"),
    ("London", "EGLC", "Europe/London", "C"),
    ("Singapore", "WSSS", "Asia/Singapore", "C"),
]

CITY_MAP = {c: can_c for can_c, icao, tz, u in QUALIFYING_CITIES for c in ([can_c, "New York"] if can_c == "NYC" else [can_c])}
AIRPORT_MAP = {can_c: icao for can_c, icao, tz, u in QUALIFYING_CITIES}
TZ_MAP = {can_c: tz for can_c, icao, tz, u in QUALIFYING_CITIES}
UNIT_MAP = {can_c: u for can_c, icao, tz, u in QUALIFYING_CITIES}

TITLE_LOW = re.compile(r"^Lowest temperature in (.+?) on ([A-Za-z]+)\.? (\d{1,2})\s*\??\s*$")
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]
MON = {m: i + 1 for i, m in enumerate(MONTHS)}
MON.update({m[:3]: i + 1 for i, m in enumerate(MONTHS)})
MON["sept"] = 9

def parse_bound(label):
    s = label.strip().replace("–", "-").replace("—", "-").replace("−", "-")
    s = re.sub(r"\s+", " ", s)
    m = re.search(r"°\s?([CF])", s)
    unit = m.group(1) if m else None
    core = re.sub(r"\s?°\s?[CF]", "", s).strip()
    core = re.sub(r"\s+", " ", core)
    m = re.fullmatch(r"(-?\d+)", core)
    if m:
        n = int(m.group(1))
        return (n, n, unit)
    m = re.fullmatch(r"(-?\d+) ?- ?(-?\d+)", core)
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        return (a, b, unit)
    m = re.fullmatch(r"(-?\d+) or (higher|above|more)", core)
    if m:
        return (int(m.group(1)), None, unit)
    m = re.fullmatch(r"(-?\d+) or (below|lower|less)", core)
    if m:
        return (None, int(m.group(1)), unit)
    m = re.fullmatch(r"< ?(-?\d+)", core)
    if m:
        return (None, int(m.group(1)) - 1, unit)
    m = re.fullmatch(r"> ?(-?\d+)", core)
    if m:
        return (int(m.group(1)) + 1, None, unit)
    return None

def load_events():
    pages = sorted(glob.glob('/home/replay/v2/cities/events_closed_full/page_*.json.gz'))
    seen_ids = set()
    events = []
    
    for p in pages:
        with gzip.open(p, 'rt', encoding='utf-8') as f:
            data = json.load(f)
            for e in data:
                eid = str(e.get('id'))
                if eid in seen_ids: continue
                seen_ids.add(eid)
                slug = e.get('slug', '')
                if slug.startswith('arch-'): continue
                title = e.get('title', '')
                
                m = TITLE_LOW.match(title)
                if not m: continue
                raw_c = m.group(1).strip()
                if raw_c not in CITY_MAP: continue
                can_c = CITY_MAP[raw_c]
                icao = AIRPORT_MAP[can_c]
                tz_str = TZ_MAP[can_c]
                unit = UNIT_MAP[can_c]
                
                # Check description airport
                desc = e.get('description', '')
                m_awc = re.search(r'[?&]ids=([A-Za-z0-9]{4})\b', desc)
                m_noaa = re.search(r'[?&]site=([A-Za-z0-9]{4})\b', desc)
                m_wu = re.search(r'wunderground\.com/(?:history/daily|weather)/(?:.*/)?([A-Za-z0-9]{4})', desc)
                named_icao = None
                if m_awc: named_icao = m_awc.group(1).upper()
                elif m_noaa: named_icao = m_noaa.group(1).upper()
                elif m_wu: named_icao = m_wu.group(1).upper()
                else:
                    m_paren = re.search(r'\(([A-Z0-9]{4})\)', desc)
                    if m_paren: named_icao = m_paren.group(1).upper()
                if named_icao and named_icao != icao:
                    continue
                
                # Date
                mon = MON.get(m.group(2).lower())
                day = int(m.group(3))
                endtxt = e.get('endDate') or ''
                try:
                    end = datetime.strptime(endtxt[:19], "%Y-%m-%dT%H:%M:%S")
                    yr = end.year
                    if end.month == 1 and mon == 12: yr -= 1
                    t_date = date(yr, mon, day)
                except:
                    t_date = None
                if not t_date: continue
                
                # Find paid bucket and build buckets
                paid_bucket = None
                markets = e.get('markets', [])
                for mk in markets:
                    prs = mk.get('outcomePrices')
                    if isinstance(prs, str):
                        try: prs = json.loads(prs)
                        except: pass
                    outs = mk.get('outcomes')
                    if isinstance(outs, str):
                        try: outs = json.loads(outs)
                        except: pass
                    if outs and prs and len(outs) == len(prs):
                        for idx, o in enumerate(outs):
                            if str(o).lower() == 'yes' and str(prs[idx]) == '1':
                                paid_bucket = mk.get('groupItemTitle')
                                break
                    if paid_bucket: break
                    
                if not paid_bucket: continue
                
                bucket_list = []
                for mk in markets:
                    lbl = mk.get('groupItemTitle') or mk.get('question', '')
                    clob_toks = mk.get('clobTokenIds')
                    if isinstance(clob_toks, str):
                        try: clob_toks = json.loads(clob_toks)
                        except: pass
                    tok = clob_toks[0] if clob_toks else None
                    parsed = parse_bound(lbl)
                    if tok and parsed:
                        bucket_list.append({
                            "label": lbl,
                            "token_id": tok,
                            "low": parsed[0],
                            "high": parsed[1],
                            "unit": parsed[2] or unit,
                            "is_paid": (lbl == paid_bucket)
                        })
                
                if not bucket_list: continue
                # Sort buckets by lower bound (or -999 if None)
                bucket_list.sort(key=lambda b: (b["low"] if b["low"] is not None else -999))
                
                events.append({
                    "id": eid,
                    "city": can_c,
                    "icao": icao,
                    "tz": tz_str,
                    "unit": unit,
                    "title": title,
                    "date": t_date.isoformat(),
                    "paid_bucket": paid_bucket,
                    "buckets": bucket_list
                })
                
    return events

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
                    print(f"  [HTTP 429] Rate limit hit. Backing off for {wait_s}s...", flush=True)
                    time.sleep(wait_s)
                elif e.code == 400:
                    print(f"  [HTTP 400] Bad request: {e}", file=sys.stderr)
                    return None
                else:
                    wait_s = 2 ** attempt
                    print(f"  [HTTP {e.code}] Error: {e}. Retrying in {wait_s}s...", flush=True)
                    time.sleep(wait_s)
            except Exception as e:
                wait_s = 2 ** attempt
                print(f"  [Exception] {e}. Retrying in {wait_s}s...", flush=True)
                time.sleep(wait_s)
                
        if not success:
            print(f"FATAL: Request to CLOB API failed after {max_retries} attempts.", file=sys.stderr)
            sys.exit(1)
            
        time.sleep(0.55) # Rate limit: <= 2 req/s
        
    return all_history

def main():
    events = load_events()
    print(f"Total loaded qualifying events: {len(events)}")
    
    # Group by ICAO for organization
    events.sort(key=lambda x: (x["icao"], x["date"]))
    
    total = len(events)
    downloaded = 0
    skipped = 0
    
    t0 = time.time()
    for idx, ev in enumerate(events):
        icao = ev["icao"]
        eid = ev["id"]
        d_str = ev["date"]
        d = date.fromisoformat(d_str)
        tz = ZoneInfo(ev["tz"])
        
        city_dir = ROOT_PRICES / icao
        city_dir.mkdir(parents=True, exist_ok=True)
        out_file = city_dir / f"{eid}.json.gz"
        
        if out_file.exists():
            skipped += 1
            if (idx + 1) % 100 == 0 or idx + 1 == total:
                print(f"[{idx+1}/{total}] Progress: {skipped} cached, {downloaded} fetched. ({time.time()-t0:.1f}s)", flush=True)
            continue
            
        # Target window: 18:00 D-1 to 12:00 D local
        start_dt = datetime(d.year, d.month, d.day, 18, 0, tzinfo=tz) - timedelta(days=1)
        end_dt = datetime(d.year, d.month, d.day, 12, 0, tzinfo=tz)
        start_ts = int(start_dt.timestamp())
        end_ts = int(end_dt.timestamp())
        
        toks = [b["token_id"] for b in ev["buckets"]]
        hist = post_clob_batch(toks, start_ts, end_ts)
        
        record = {
            "id": eid,
            "city": ev["city"],
            "icao": icao,
            "tz": ev["tz"],
            "unit": ev["unit"],
            "date": d_str,
            "title": ev["title"],
            "paid_bucket": ev["paid_bucket"],
            "buckets": ev["buckets"],
            "start_ts": start_ts,
            "end_ts": end_ts,
            "history": hist
        }
        
        with gzip.open(out_file, "wt", encoding="utf-8") as f:
            json.dump(record, f)
            
        downloaded += 1
        if (idx + 1) % 25 == 0 or idx + 1 == total:
            elapsed = time.time() - t0
            rate = (downloaded / elapsed) if elapsed > 0 else 0
            remaining = (total - idx - 1) / (rate if rate > 0 else 1.8)
            print(f"[{idx+1}/{total}] {icao} {d_str} fetched ({len(hist)}/{len(toks)} toks). Elapsed: {elapsed:.0f}s, ETA: {remaining:.0f}s", flush=True)

    print(f"\nPrice fetching complete: {total} total ({skipped} existing, {downloaded} freshly downloaded).")

if __name__ == "__main__":
    main()
