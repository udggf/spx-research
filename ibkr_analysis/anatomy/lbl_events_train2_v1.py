#!/usr/bin/env python3
"""PLAN_2026-12-09_down-move-labels-and-model_v1.md step 1-2: find every down-turn by the written rule in 2016 (Oct-Dec), 2017-2020,
2022-2023 and draw 80 at random for the owner's labelling sheet. Writes lbl_events_v1.csv (all events, no outcome columns) and
lbl_sheet_v1.json (80 events with closes from the open to t+90 for the charts). 2021 is never loaded.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore lbl_events_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import hen_train2_v1 as E
OUT_CSV, OUT_JS = os.path.join(HERE, "lbl_events_v1.csv"), os.path.join(HERE, "lbl_sheet_v1.json"); NPREV = 20; GRID = range(600, 901, 5); SEED = 20261209; NSHEET = 80
SPANS = {"early": (20161003, 20181231), "check": (20190102, 20201222), "build": (20220103, 20231229)}

if __name__ == "__main__":
    assert not os.path.exists(OUT_JS), "sheet already drawn"
    ev, closes = [], {}
    for src, (lo, hi) in SPANS.items():
        b = E.bars_of(V.PERIODS[src]).reset_index(); HO.refuse(b.di.to_numpy(), "lbl bars"); b = b[(b.m >= 571) & (b.m <= 960)]
        C = b.pivot_table(index="di", columns="m", values="close").sort_index(); days = C.index.to_numpy()
        for i, d in enumerate(days):
            if not (lo <= d <= hi) or i < NPREV: continue
            row = C.loc[d]; P = C.iloc[i - NPREV:i]; last = -999
            for t in GRID:
                if t not in C.columns or t - 30 not in C.columns: continue
                c = row.get(t); c15 = row.get(t - 15)
                if not (np.isfinite(c) and np.isfinite(c15)): continue
                usual = np.nanmedian(np.abs(P[t].to_numpy() / P[t - 15].to_numpy() - 1))
                win = row.loc[[m for m in C.columns if t - 30 <= m <= t]]
                if np.isfinite(usual) and usual > 0 and (c / c15 - 1) <= -usual and c <= win.min() and t - last > 30:
                    ev.append(dict(d=int(d), t=int(t), src=src)); last = t
                    closes[(int(d), int(t))] = [None if not np.isfinite(x) else round(float(x), 3) for x in row.loc[[m for m in C.columns if 571 <= m <= min(t + 90, 960)]].to_numpy()]
    Ev = pd.DataFrame(ev); HO.refuse(Ev.d.to_numpy(), "lbl events"); assert HO.keep(Ev.d.to_numpy()).all() and not ((Ev.d >= 20210101) & (Ev.d <= 20211231)).any()
    Ev.to_csv(OUT_CSV, index=False)
    S = Ev.sample(NSHEET, random_state=SEED).sort_values(["d", "t"]).reset_index(drop=True)
    sheet = [dict(id=i + 1, d=int(r.d), t=int(r.t), closes=closes[(int(r.d), int(r.t))]) for i, r in S.iterrows()]
    json.dump(dict(rule="5-min grid 10:00-15:00; fall over 15 min >= median |15-min move| of 20 prior sessions at that time; lowest close of last 30 min; 30 min apart",
                   events=int(len(Ev)), per_year={int(y): int(n) for y, n in Ev.groupby(Ev.d // 10000).size().items()}, sheet=sheet), open(OUT_JS, "w"))
    os.chmod(OUT_JS, 0o444); print(len(Ev), Ev.groupby(Ev.d // 10000).size().to_dict())
