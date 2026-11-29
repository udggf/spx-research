import gzip, json, re

def parse_bucket(title):
    t = title.replace("−", "-")
    nums = [int(x) for x in re.findall(r"-?\d+", t)]
    if "or below" in t or "or lower" in t:
        return (-999, nums[0])
    if "or higher" in t or "or above" in t:
        return (nums[0], 999)
    return (nums[0], nums[1]) if len(nums) == 2 else (nums[0], nums[0])

with gzip.open('/home/gem/gem/highs_screen/events_all.json.gz', 'rt') as f:
    events = json.load(f)

unsorted_count = 0
for e in events[:200]:
    buckets = [parse_bucket(m['bucket']) for m in e['markets']]
    lows = [b[0] for b in buckets]
    if lows != sorted(lows):
        unsorted_count += 1

print(f"Events checked: 200, unsorted: {unsorted_count}")
if unsorted_count > 0:
    for e in events:
        buckets = [parse_bucket(m['bucket']) for m in e['markets']]
        lows = [b[0] for b in buckets]
        if lows != sorted(lows):
            print("Example unsorted:", [m['bucket'] for m in e['markets']])
            break
