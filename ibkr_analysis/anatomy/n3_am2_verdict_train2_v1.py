#!/usr/bin/env python3
"""Design N3, amendment 2 (`n3_am2_verdict_train2_v1.py`): reads the with-bar check of the original null run and of the six new
shuffles of the one-minute configuration and applies the rule written in the plan before any of them was run.
CHANCE = average t of the seven between -0.756 and +0.756 AND at most two of the seven beyond 2 either way; else BIAS.
A shuffle with fewer than 30 trades counts as inside for the count. For the average, the plan does not say what such a shuffle
contributes, so both readings are computed (its own t, and zero) and CHANCE needs BOTH inside: the stricter reading, fixed here
before any new shuffle has finished. The ten five-minute shuffles are listed as the pipeline's null distribution; they decide nothing."""
import glob, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); LIM = 2.0 / np.sqrt(7.0)


def rd(d):
    r = json.load(open(os.path.join(HERE, d, "n1_null_results_v1.json"))); a = r["with_bar"]; b = r["without_bar"]
    return {"dir": d, "trades": a["trades"], "days": a.get("days_with_a_trade"), "mean_c": a.get("mean_c"), "t": a.get("t_before_cost"),
            "nobar_trades": b["trades"], "nobar_mean_c": b.get("mean_c"), "nobar_t": b.get("t_before_cost")}


n3 = [rd("n3_out")] + [rd("n3_null_s%d" % s) for s in range(101, 107)]
t_own = np.array([0.0 if x["t"] is None else float(x["t"]) for x in n3]); few = np.array([x["trades"] < 30 for x in n3])
t_zero = np.where(few, 0.0, t_own); beyond = int(((np.abs(t_own) > 2.0) & ~few).sum())
ok = bool(abs(t_own.mean()) <= LIM and abs(t_zero.mean()) <= LIM and beyond <= 2)
out = {"limit_on_the_average_t": round(float(LIM), 3), "average_t_own": round(float(t_own.mean()), 3), "average_t_few_as_zero": round(float(t_zero.mean()), 3),
       "beyond_2_with_30_or_more_trades": beyond, "verdict": "CHANCE" if ok else "BIAS", "one_minute_shuffles": n3,
       "nobar_average_t": round(float(np.mean([x["nobar_t"] or 0.0 for x in n3])), 3),
       "five_minute_shuffles": [rd(os.path.basename(os.path.dirname(f))) for f in sorted(glob.glob(os.path.join(HERE, "n2_null_s*", "n1_null_results_v1.json")))] + [rd("n2_out")]}
json.dump(out, open(os.path.join(HERE, "n3_out", "amendment2_verdict.json"), "w"), indent=1)
for x in n3: print("%-14s trades %3d days %s mean %s t %s | no bar: trades %3d mean %s t %s" % (x["dir"], x["trades"], x["days"], x["mean_c"], x["t"], x["nobar_trades"], x["nobar_mean_c"], x["nobar_t"]))
print("average t %.3f (few as zero %.3f), limit %.3f, beyond 2: %d -> %s" % (t_own.mean(), t_zero.mean(), LIM, beyond, out["verdict"]), flush=True)
