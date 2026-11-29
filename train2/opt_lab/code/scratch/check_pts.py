import json, gzip, glob
f = glob.glob('/home/gem/gem/lows_stage1/prices/*/*.json.gz')[0]
with gzip.open(f, 'rt') as fh:
    data = json.load(fh)
    print('start_ts:', data['start_ts'])
    for tok, pts in list(data['history'].items())[:3]:
        print('tok:', tok[:8], 'pts count:', len(pts))
        if pts:
            print('  first pt t:', pts[0]['t'], 'diff to start_ts:', pts[0]['t'] - data['start_ts'])
