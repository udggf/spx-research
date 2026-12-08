#!/usr/bin/env python3
"""Removes the running result figures (blocks U2 and U1: mean, hit rate, score) from hb_fwd/hb_summary.json after each recorder run (owner 8 Dec 2026: "Yes fix").
Why a separate file: the recorder hb_fwd_record_train2_v1.py is pinned by fingerprint in three frozen records (hb, hv2, dia); editing it would mean re-freezing all three.
The recorder, its trades file and its counts are untouched. Figures are read only through hb_u1_look_train2_v1.py at the written counts (15 / 45).
train2: cd ~/mm/ag_work && ~/mm/venv/bin/python -I -B -W ignore hb_summary_scrub_train2_v1.py"""
import json, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); NOTE = "held back: read with the look scripts at the written counts"
JOBS = ((os.path.join(HERE, "hb_fwd", "hb_summary.json"), ("U2", "U1")), (os.path.join(HERE, "hc_fwd", "hc_summary.json"), ("after_cost_c", "right_pct", "day_unit_score", "by_hour")))   # the card's summary too (review round 3, item 3 finding 4)
if __name__ == "__main__":
    for P, KEYS in JOBS:
        if not os.path.exists(P): print(time.strftime("%FT%TZ", time.gmtime()), os.path.basename(P), "no summary yet"); continue
        s = json.load(open(P)); cut = [k for k in KEYS if k in s]
        if cut:
            for k in cut: del s[k]
            s["figures"] = NOTE; json.dump(s, open(P + ".scrub.tmp", "w"), indent=1); os.replace(P + ".scrub.tmp", P)
        print(time.strftime("%FT%TZ", time.gmtime()), os.path.basename(P), "removed" if cut else "nothing to remove", cut)
