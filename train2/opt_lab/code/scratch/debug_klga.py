import gzip, json, re

def parse_bucket(title):
    t = title.replace("−", "-")
    # Replace hyphen between numbers with ' to ' so second number isn't parsed as negative
    t = re.sub(r'(?<=\d)-(?=-?\d)', ' to ', t)
    nums = [int(x) for x in re.findall(r"-?\d+", t)]
    if "or below" in t or "or lower" in t:
        return (-999, nums[0])
    if "or higher" in t or "or above" in t:
        return (nums[0], 999)
    return (nums[0], nums[1]) if len(nums) == 2 else (nums[0], nums[0])

with gzip.open('/home/gem/gem/highs_screen/events_all.json.gz', 'rt') as f:
    events = json.load(f)

for e in events:
    if e['icao'] == 'KLGA':
        print("Title:", e['title'])
        print("Date:", e['date'])
        print("Paid bucket:", e['paid_bucket'])
        for m in e['markets']:
            print("  Bucket:", m['bucket'], "Parsed:", parse_bucket(m['bucket']), "Paid:", m['paid'])
        break
