import json, gzip, glob, re
from datetime import datetime, date
from pathlib import Path
import csv

# Load table 2 airports
table2_path = Path("/home/gem/gem/expand/table2_qualified_airports.csv")
AIRPORTS_32 = []
with open(table2_path, "r", encoding="utf-8") as f:
    r = csv.DictReader(f)
    for row in r:
        AIRPORTS_32.append(row["airport"])

CONTROLS = ["KHOU", "KATL", "KLGA", "EGLC", "KSEA"]
ALL_AIRPORTS = list(dict.fromkeys(CONTROLS + AIRPORTS_32)) # 36 unique

import sys
sys.path.insert(0, "/home/gem/gem/expand")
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

events_list = []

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
            icao = None
            if raw_c in es.CITY2ICAO:
                icao = es.CITY2ICAO[raw_c]
            elif raw_c in ("New York", "NYC"):
                icao = "KLGA"
            elif raw_c == "Seoul":
                icao = "RKSI"
            
            if icao not in ALL_AIRPORTS:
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
                
            markets = e.get('markets', [])
            parsed_mkts = []
            paid_idx = None
            
            for idx, mk in enumerate(markets):
                bucket = mk.get('groupItemTitle') or mk.get('question', '')
                clob_raw = mk.get('clobTokenIds')
                if isinstance(clob_raw, str):
                    try: clob = json.loads(clob_raw)
                    except: clob = []
                else:
                    clob = clob_raw or []
                yes_tok = clob[0] if clob else None
                
                prs = mk.get('outcomePrices')
                if isinstance(prs, str):
                    try: prs = json.loads(prs)
                    except: pass
                outs = mk.get('outcomes')
                if isinstance(outs, str):
                    try: outs = json.loads(outs)
                    except: pass
                is_paid = False
                if outs and prs and len(outs) == len(prs):
                    for o_idx, o in enumerate(outs):
                        if str(o).lower() == 'yes' and str(prs[o_idx]) == '1':
                            is_paid = True
                            paid_idx = idx
                            break
                            
                parsed_mkts.append({
                    'bucket': bucket,
                    'token': yes_tok,
                    'paid': is_paid
                })
                
            if paid_idx is not None:
                events_list.append({
                    'id': eid,
                    'icao': icao,
                    'date': t_date.isoformat(),
                    'title': title,
                    'paid_bucket': parsed_mkts[paid_idx]['bucket'],
                    'markets': parsed_mkts
                })

print(f"Extracted {len(events_list)} resolved events across {len(ALL_AIRPORTS)} airports.")
out_path = Path("/home/gem/gem/highs_screen/events_all.json.gz")
with gzip.open(out_path, "wt", encoding="utf-8") as f:
    json.dump(events_list, f)
print(f"Saved to {out_path} ({out_path.stat().st_size} bytes)")
