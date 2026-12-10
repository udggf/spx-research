"""Dip-buy calls v2.0 on the 10x scoreboard (train2). Reads the Part AS and Part BA result files; arithmetic only.
Usage: python v20_scoreboard_v1.py <dir with optB_partAS_result_v1.json and optB_partBA_result_v1.json>"""
import json, os, sys, numpy as np
D = sys.argv[1]; AS = json.load(open(os.path.join(D, "optB_partAS_result_v1.json"))); BA = json.load(open(os.path.join(D, "optB_partBA_result_v1.json")))
print("Dip-buy calls v2.0. Per trade q^2 ~ mean x growth-optimal share (Kelly); a year N x q^2. 10x in a year needs about 4.6.")
tot = 0.0
for k, nm in (("F", "A fear"), ("D", "B deep"), ("O", "C ordinary")):
    v = AS["types"][k]; e = v["est_1994_2013"]; nq2 = v["per_year"] * v["mean"] / 100 * v["kelly"]; tot += nq2
    print(f"  {nm:11s} real quotes 2014-25: {v['n']:3d} trades ({v['per_year']}/yr), win {v['win']}%, mean {v['mean']:+.1f}%, median {v['median']:+.1f}%, "
          f"worst {v['worst']:+.0f}%, Kelly {v['kelly']:.2f} -> N x q^2 {nq2:.2f} | 1994-2013 estimate: mean {e['mean']:+.1f}% on {e['n']} trades, w/o best 2 {e['wo2']:+.1f}%")
print(f"  TOTAL, real quotes 2014-25 (contracts chosen on those years: best case): N x q^2 about {tot:.2f} a year")
y = np.array(list(AS["combined_10"]["years"].values()), float); s = y.mean() / y.std(ddof=1)
print(f"  A+B+C at 10% a trade, yearly 2014-25: mean {y.mean():+.1f}%, sd {y.std(ddof=1):.1f}%, Sharpe {s:.2f} (N x q^2 about {s * s:.2f}); worst {y.min():+.1f}%, best {y.max():+.1f}%")
for k, v in BA.items():
    o, t = v["one_year"], v["ten_year"]
    print(f"  {k}: sizes A/B/C {v['best'][:3]} | $5,000 after one year: 10th {o['p10']:,} / middle {o['p50']:,} / 90th {o['p90']:,} | after ten years: middle {t['p50']:,} | chance of a >50% drop {v['p_drop50']}%")
