#!/usr/bin/env python3
"""PREREG_2026-12-09_owner-chart-state-labels_v1.md: build 200 charts (no outcomes) and the key.
train2: cd ~/mm/ag_work && ~/mm/venv/bin/python -I -B -W ignore lbq_build_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.expanduser("~/mm"))
import holdout_2021 as HO
from antigravity_replay.a100_run_stage2_minute import NYSE_EARLY_CLOSES
BD = os.path.expanduser("~/mm/in/lockbox_build"); OUTC = os.path.join(HERE, "lbq_charts_v1.json"); KEY = os.path.join(HERE, "lbq_key_v1.json")

if __name__ == "__main__":
    assert not os.path.exists(KEY), "built already"
    parts = []
    for y in ("2017", "2019", "2022"):
        b = pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_open", "B_high", "B_low", "B_close", "B_ffill", "B_prev_close"])
        b["date"] = b.date.astype(str).str[:10]; b["di"] = b.date.str.replace("-", "").astype(np.int64); b = b[HO.keep(b.di.to_numpy())]; parts.append(b)
    base = pd.concat(parts, ignore_index=True); HO.refuse(base.di.to_numpy(), "lbq"); base["minute"] = base.minute.astype(int)
    early = set(NYSE_EARLY_CLOSES); days = sorted(d for d in base.date.unique() if d not in early)
    rng = np.random.default_rng(1209); pick = sorted(rng.choice(len(days), 200, replace=False)); charts, key = [], []
    for j, i in enumerate(pick):
        d = days[i]; g = base[base.date == d].set_index("minute").sort_index()
        ms = [m for m in range(600, 901, 5) if m in g.index and g.at[m, "B_ffill"] != 1 and (m + 60) in g.index]
        m = int(rng.choice(ms)); pc = float(g.B_prev_close.dropna().iloc[0])
        s = g.loc[570:m]; c = []
        for k0 in sorted(range(m - 4, 566, -5)):                           # 5-minute candles ending at the cut-off bar m
            w = s.loc[max(k0, 570):k0 + 4]
            if len(w): c.append([round((float(w.B_open.iloc[0]) / pc - 1) * 100, 4), round((float(w.B_high.max()) / pc - 1) * 100, 4),
                                 round((float(w.B_low.min()) / pc - 1) * 100, 4), round((float(w.B_close.iloc[-1]) / pc - 1) * 100, 4)])
        charts.append(dict(id=0, c=c)); key.append(dict(date=d, m=m, close_m=float(g.at[m, "B_close"]), close_m60=float(g.at[m + 60, "B_close"])))
    order = rng.permutation(200); charts = [charts[k] for k in order]; key = [key[k] for k in order]
    for n, ch in enumerate(charts): ch["id"] = n + 1
    for n, k in enumerate(key): k["id"] = n + 1
    json.dump(charts, open(OUTC, "w"), separators=(",", ":")); json.dump(key, open(KEY, "w"), indent=0); os.chmod(KEY, 0o444)
    print(len(charts), "charts;", sum(len(c["c"]) for c in charts), "candles")
