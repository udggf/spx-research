"""After a dry-run decision: recompute M3's inputs for that window from the public 1-second klines (independently of the pilot's stream / back-fill)
and compare with what the pilot recorded. VPS: run in the dry-run folder: python test_m3_live_vs_klines_v1.py data/newrule_paper models"""
import glob, json, sys, time
from pathlib import Path
import httpx
import newrule_m3 as LM

out, md = sys.argv[1], Path(sys.argv[2]); m = LM.M3(md)
rows = [json.loads(l) for f in sorted(glob.glob(f"{out}/decisions_*.jsonl")) for l in open(f)]
t0 = max(r["t0"] for r in rows); rows = [r for r in rows if r["t0"] == t0]; worst = 0.0; n = 0
with httpx.Client(timeout=10.0) as c:
    for r in rows:
        if "p4" not in r: print(r["coin"], "no M3 entry:", "missing" if r.get("m3_missing") else r.get("m3_error", r.get("skip"))); continue
        agg = {}; t = t0 - 140 * 60
        while t < t0 - 5:
            js = c.get("https://data-api.binance.vision/api/v3/klines", params={"symbol": r["coin"] + "USDT", "interval": "1s", "startTime": t * 1000, "limit": 1000}).json()
            if not js: break
            for k in js:
                s = int(k[0]) // 1000
                if s >= t0 - 5: break
                mid = (float(k[2]) + float(k[3])) / 2; i = (s + 5) // 60; v = agg.get(i)
                if v is None: agg[i] = [mid, mid, mid, mid]
                else: v[1] = max(v[1], mid); v[2] = min(v[2], mid); v[3] = mid
            t = int(js[-1][0]) // 1000 + 1; time.sleep(0.05)
        f = LM.features(agg, t0)
        if f is None: print(r["coin"], "recomputed inputs missing"); continue
        d = max(abs(f[k] - r["m3_feats"][k]) for k in LM.FEATS); p = m.p(f); worst = max(worst, d, abs(p - r["p4"])); n += 1
        print(f"{r['coin']}: M3 recorded {r['side4']} {r['p4_side']:.4f}; recomputed chance {max(p, 1 - p):.4f}; largest input difference {d:.2e}")
print(f"coins compared {n}; largest difference {worst:.2e} -> {'MATCH' if n == 4 and worst < 1e-6 else 'CHECK'}")
