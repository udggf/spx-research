#!/usr/bin/env python3
"""Truncation test of the hourly card's bar-driven inputs (audit aid, 8 Dec 2026; not a result). For sampled days of Oct-Dec 2023 and each slot s:
the card is recomputed with every bar AFTER minute s of that day removed (earlier days whole), and the row (day, s) is compared with the full-data row: every vote and net.
Any difference means a vote at s used a later bar of the same day. It does NOT test the stored feature file (ag_a12_dataset.npz): those columns are read as built.
Also rv60 from the truncated bars against the full. Writes trunc_check_v1.json.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore trunc_check_train2_v1.py"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import hc_fwd_record_train2_v1 as HC
import hb_fwd_record_train2_v1 as HB
if __name__ == "__main__":
    Z = HC.frozen(); ZB = HB.frozen(); lo, hi = 20231002, 20231229; npz = os.path.join(HERE, "ag_a12_dataset.npz")
    rth = HC.bars_frame([f for f in sorted(glob.glob(os.path.join(HC.MOO, "*.parquet"))) if "2023-07" <= os.path.basename(f)[:7] <= "2023-12"], 20230703, hi)
    full = HC.card(npz, rth, lo, hi, Z); full["rv60"] = HB.rv60(rth, full.d.to_numpy(), full.t.to_numpy(), ZB); days = sorted(full.d.unique())[::3]; cols = ["net"] + list(HC.ALL); diffs = []; n = 0
    for d in days:
        for s in Z["slots"]:
            f = full[(full.d == d) & (full.t == s)]
            if not len(f): continue
            tr = rth[(rth.di < d) | ((rth.di == d) & (rth.m <= s))]; c = HC.card(npz, tr, int(d), int(d), Z); c = c[c.t == s]
            if not len(c): diffs.append(dict(d=int(d), t=int(s), what="row missing when later bars are removed")); continue
            n += 1; rv = float(HB.rv60(tr, c.d.to_numpy(), c.t.to_numpy(), ZB)[0])
            bad = [k for k in cols if float(c[k].iloc[0]) != float(f[k].iloc[0])] + (["rv60"] if not (abs(rv - float(f.rv60.iloc[0])) < 1e-12 or (np.isnan(rv) and np.isnan(f.rv60.iloc[0]))) else [])
            if bad: diffs.append(dict(d=int(d), t=int(s), differs=bad))
    out = dict(days_sampled=len(days), rows_compared=n, rows_differing=len(diffs), differences=diffs[:40], PASS=bool(n > 0 and not diffs)); print(json.dumps(out, indent=1)); json.dump(out, open(os.path.join(HERE, "trunc_check_v1.json"), "w"), indent=1)
