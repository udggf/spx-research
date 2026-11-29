import gzip, json

with gzip.open('/home/gem/gem/highs_screen/events_all.json.gz', 'rt') as f:
    events = json.load(f)

max_toks = 0
min_toks = 999
for e in events:
    toks = [m['token'] for m in e['markets'] if m.get('token')]
    max_toks = max(max_toks, len(toks))
    min_toks = min(min_toks, len(toks))

print(f"Total events: {len(events)}")
print(f"Min tokens per event: {min_toks}, Max tokens per event: {max_toks}")
