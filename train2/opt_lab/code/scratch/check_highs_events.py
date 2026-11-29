import json, gzip, glob, re
from datetime import datetime, date
from pathlib import Path

# Load table 2 airports
table2_path = Path("/home/gem/gem/expand/table2_qualified_airports.csv")
import csv

AIRPORTS_32 = []
with open(table2_path, "r", encoding="utf-8") as f:
    r = csv.DictReader(f)
    for row in r:
        AIRPORTS_32.append(row["airport"])

CONTROLS = ["KHOU", "KATL", "KLGA", "EGLC", "KSEA"]
ALL_AIRPORTS = list(dict.fromkeys(CONTROLS + AIRPORTS_32)) # 36 unique

print(f"32 candidate airports: {len(AIRPORTS_32)}")
print(f"5 controls: {CONTROLS}")
print(f"Total distinct airports: {len(ALL_AIRPORTS)}")

# Load city mappings from expand_screening
sys_path = Path("/home/gem/gem/expand")
import sys
sys.path.insert(0, str(sys_path))
import expand_screening as es

TITLE_HIGH = re.compile(r"^Highest temperature in (.+?) on ([A-Za-z]+)\.? (\d{1,2})\s*\??\s*$")
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]
MON = {m: i + 1 for i, m in enumerate(MONTHS)}
MON.update({m[:3]: i + 1 for i, m in enumerate(MONTHS)})
MON["sept"] = 9

START_D = date(2026, 5, 1)
END_D = date(2026, 11, 5)

pages = sorted(glob.glob('/home/replay/v2/cities/events_closed_full/page_*.json.gz'))
seen_ids = set()

events_by_icao = {icao: [] for icao in ALL_AIRPORTS}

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
            m = TITLE_HIGH.match(title)
            if not m: continue
            
            raw_c = m.group(1).strip()
            # Map raw_c to ICAO
            icao = None
            if raw_c in es.CITY2ICAO:
                icao = es.CITY2ICAO[raw_c]
            elif raw_c in ("New York", "NYC"):
                icao = "KLGA"
            elif raw_c == "Seoul":
                icao = "RKSI"
            
            if icao not in events_by_icao:
                continue
                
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
                
            if not t_date or not (START_D <= t_date <= END_D):
                continue
                
            # Check paid bucket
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
                
            if t_date and paid_bucket:
                events_by_icao[icao].append({
                    'id': eid,
                    'title': title,
                    'date': t_date.isoformat(),
                    'paid_bucket': paid_bucket,
                    'n_markets': len(markets)
                })

print("\nEvents between 2026-05-01 and 2026-11-05 per airport:")
total_evs = 0
for icao in ALL_AIRPORTS:
    evs = events_by_icao[icao]
    total_evs += len(evs)
    print(f"{icao:5s} ({es.ICAO2CITY.get(icao, icao):15s}): {len(evs):3d} events")

print(f"\nTotal closed events in window across all 36 airports: {total_evs}")
