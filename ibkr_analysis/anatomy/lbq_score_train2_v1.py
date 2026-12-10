#!/usr/bin/env python3
"""PREREG_2026-12-09_owner-chart-state-labels_v1.md: score the owner's labels. ONE run.
train2: cd ~/mm/ag_work && ~/mm/venv/bin/python -I -B -W ignore lbq_score_train2_v1.py "<code from the page>"
Code = comma list of id:label, label in U / D / S / N."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, "lbq_result_v1.json")

if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    key = {k["id"]: k for k in json.load(open(os.path.join(HERE, "lbq_key_v1.json")))}
    lab = {}
    for tok in sys.argv[1].strip().split(","):
        i, l = tok.split(":"); assert l in "UDSN" and len(l) == 1; lab[int(i)] = l
    assert set(lab) <= set(key)
    r = {i: key[i]["close_m60"] / key[i]["close_m"] - 1 for i in lab}
    out = dict(labelled=len(lab), missing=len(key) - len(lab), labels={})
    for l, nm in (("U", "Up"), ("D", "Down"), ("S", "Sideways"), ("N", "Not sure")):
        x = np.array([r[i] for i in lab if lab[i] == l])
        out["labels"][nm] = dict(n=int(len(x)), share_higher=round(float((x > 0).mean()), 4) if len(x) else None,
                                 mean_bp=round(float(x.mean() * 1e4), 2) if len(x) else None)
    calls = [(1 if lab[i] == "U" else -1, r[i]) for i in lab if lab[i] in "UD"]
    out["calls"] = n = len(calls)
    if n:
        hit = np.array([float(s * v > 0) for s, v in calls]); up = np.array([float(v > 0) for _, v in calls])
        rng = np.random.default_rng(9); idx = rng.integers(0, n, (2000, n)); b = hit[idx].mean(1)
        out.update(right=round(float(hit.mean()), 4), always_up=round(float(up.mean()), 4), bound95=[round(float(v), 4) for v in np.percentile(b, [2.5, 97.5])],
                   signed_bp=round(float(np.mean([s * v for s, v in calls]) * 1e4), 2))
        gap = out["right"] - out["always_up"]
        out["WORD"] = ("PASS" if out["right"] >= 0.55 and n >= 100 and gap >= 0.02 and out["bound95"][0] > 0.5 else
                       "LEAN" if out["right"] >= 0.53 and gap >= 0.01 else "FAIL")
    lo = lambda nm: out["labels"][nm]["share_higher"]
    if out["labels"]["Down"]["n"] and out["labels"]["Sideways"]["n"]:
        out["down_vs_sideways_share_lower"] = [round(1 - lo("Down"), 4), round(1 - lo("Sideways"), 4)]
    if out["labels"]["Up"]["n"] and out["labels"]["Sideways"]["n"]:
        out["up_vs_sideways_share_higher"] = [lo("Up"), lo("Sideways")]
    out["by_hour"] = {}
    for i in lab:
        h = str((key[i]["m"] - 570) // 60 + 9) + ":30"; e = out["by_hour"].setdefault(h, dict(n=0, calls=0, right=0))
        e["n"] += 1
        if lab[i] in "UD": e["calls"] += 1; e["right"] += int((1 if lab[i] == "U" else -1) * r[i] > 0)
    json.dump(dict(out, code=sys.argv[1].strip()), open(RES, "w"), indent=1); os.chmod(RES, 0o444); print(json.dumps(out, indent=1))
