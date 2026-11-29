import json, gzip, glob, re
from datetime import datetime, date

PAGES = sorted(glob.glob('/home/replay/v2/cities/events_closed_full/page_*.json.gz'))
TITLE_LOW = re.compile(r'^Lowest temperature in (.+?) on ([A-Za-z]+)\.? (\d{1,2})\s*\??\s*$')
MONTHS = ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december']
MON = {m: i + 1 for i, m in enumerate(MONTHS)}
MON.update({m[:3]: i + 1 for i, m in enumerate(MONTHS)})
MON['sept'] = 9

CITY_MAP = {'NYC': 'NYC', 'New York': 'NYC', 'Chicago': 'Chicago', 'Atlanta': 'Atlanta',
            'Dallas': 'Dallas', 'Austin': 'Austin', 'Houston': 'Houston', 'London': 'London', 'Singapore': 'Singapore'}

dates = {c: [] for c in CITY_MAP.values()}
seen = set()
for p in PAGES:
    with gzip.open(p, 'rt') as f:
        for e in json.load(f):
            eid = str(e.get('id'))
            if eid in seen: continue
            seen.add(eid)
            if e.get('slug', '').startswith('arch-'): continue
            m = TITLE_LOW.match(e.get('title', ''))
            if m and m.group(1).strip() in CITY_MAP:
                can_c = CITY_MAP[m.group(1).strip()]
                mon = MON.get(m.group(2).lower())
                day = int(m.group(3))
                endtxt = e.get('endDate') or ''
                try:
                    end = datetime.strptime(endtxt[:19], '%Y-%m-%dT%H:%M:%S')
                    yr = end.year
                    if end.month == 1 and mon == 12: yr -= 1
                    dates[can_c].append(date(yr, mon, day))
                except: pass

for c in sorted(dates.keys()):
    ds = sorted(dates[c])
    print(f'{c:12}: {len(ds):3} events, min={ds[0]}, max={ds[-1]}')
