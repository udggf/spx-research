#!/usr/bin/env python3
"""Removes the running result figures (blocks U2 and U1: mean, hit rate, score) from hb_fwd/hb_summary.json after each recorder run (owner 8 Dec 2026: "Yes fix").
Why a separate file: the recorder hb_fwd_record_train2_v1.py is pinned by fingerprint in three frozen records (hb, hv2, dia); editing it would mean re-freezing all three.
The recorder, its trades file and its counts are untouched. Figures are read only through hb_u1_look_train2_v1.py at the written counts (15 / 45).
train2: cd ~/mm/ag_work && ~/mm/venv/bin/python -I -B -W ignore hb_summary_scrub_train2_v1.py"""
import json, os, time
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hb_fwd", "hb_summary.json")
if __name__ == "__main__":
    if not os.path.exists(P): print(time.strftime("%FT%TZ", time.gmtime()), "no summary yet"); raise SystemExit(0)
    s = json.load(open(P)); cut = [k for k in ("U2", "U1") if k in s]
    if cut:
        for k in cut: del s[k]
        s["figures"] = "held back: read with hb_u1_look_train2_v1.py at 15 / 45 trades"; json.dump(s, open(P + ".tmp", "w"), indent=1); os.replace(P + ".tmp", P)
    print(time.strftime("%FT%TZ", time.gmtime()), "removed" if cut else "nothing to remove", cut)
