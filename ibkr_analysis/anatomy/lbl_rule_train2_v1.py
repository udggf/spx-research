#!/usr/bin/env python3
"""PLAN_2026-12-09_down-move-labels-and-model_v1.md, rule v2 (owner 9 Dec: only the end of the hour counts; "you can just compute it").
Labels every down-turn in lbl_events_v1.csv and every falling hour at the card clock times (10:35 ... 14:35, close t below close t-60),
2016 (Oct-Dec), 2017-2020, 2022-2023; 2021 never loaded. Writes lbl_labels_v1.csv and lbl_rates_v1.json (label shares only).
  falling before = close t-15 minus close max(571, t-75) <= -0.5 x (close t-15 minus close t)   [down-turns]
                   close t-60 below close t-120 (or the open for 10:35)                            [falling hours: the hour before also fell]
  kept falling   = close t+60 below close t ; label C (kept, falling before) / R (kept, not) / F (not kept)
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore lbl_rule_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import hen_train2_v1 as E
import lbl_events_train2_v1 as LE                                          # SPANS
OUT, RATES = os.path.join(HERE, "lbl_labels_v1.csv"), os.path.join(HERE, "lbl_rates_v1.json"); SLOTS = (635, 695, 755, 815, 875)

if __name__ == "__main__":
    assert not os.path.exists(OUT), "labels already written"
    Ev = pd.read_csv(os.path.join(HERE, "lbl_events_v1.csv")); HO.refuse(Ev.d.to_numpy(), "lbl rule"); rows = []
    for src, (lo, hi) in LE.SPANS.items():
        b = E.bars_of(V.PERIODS[src]).reset_index(); HO.refuse(b.di.to_numpy(), "lbl rule bars"); b = b[(b.m >= 571) & (b.m <= 960)]
        C = b.pivot_table(index="di", columns="m", values="close")
        g = lambda d, m: float(C.at[d, m]) if (d in C.index and m in C.columns and np.isfinite(C.at[d, m])) else np.nan
        for _, r in Ev[Ev.src == src].iterrows():
            d, t = int(r.d), int(r.t); c, c15, c60 = g(d, t), g(d, t - 15), g(d, t + 60); D = c15 - c
            fb = (c15 - g(d, max(571, t - 75))) <= -0.5 * D
            rows.append(dict(kind="downturn", d=d, t=t, fb=bool(fb), kept=bool(c60 < c) if np.isfinite(c60) else None))
        for d in C.index:
            if not (lo <= d <= hi): continue
            for t in SLOTS:
                c, p60, c60 = g(d, t), g(d, t - 60), g(d, t + 60)
                if not (np.isfinite(c) and np.isfinite(p60)) or c >= p60: continue           # falling hours only
                p120 = g(d, t - 120) if t - 120 >= 571 else g(d, 571)
                rows.append(dict(kind="hour", d=int(d), t=t, fb=bool(p60 < p120) if np.isfinite(p120) else None, kept=bool(c60 < c) if np.isfinite(c60) else None))
    L = pd.DataFrame(rows); HO.refuse(L.d.to_numpy(), "lbl labels"); assert not ((L.d // 10000) == 2021).any()
    L["label"] = np.where(L.kept.isna(), "", np.where(L.kept == True, np.where(L.fb == True, "C", "R"), "F"))
    L.to_csv(OUT, index=False)
    out = {}
    for k, g_ in L[L.label != ""].groupby("kind"):
        g_ = g_.copy(); g_["y"] = g_.d // 10000
        out[k] = dict(n=int(len(g_)), share={x: round(float((g_.label == x).mean() * 100), 1) for x in "CRF"},
                      kept_pct_if_falling_before=round(float(g_[g_.fb == True].kept.astype(bool).mean() * 100), 1),
                      kept_pct_if_not=round(float(g_[g_.fb == False].kept.astype(bool).mean() * 100), 1),
                      by_year={int(y): dict(n=int(len(h)), C=round(float((h.label == "C").mean() * 100)), R=round(float((h.label == "R").mean() * 100)), F=round(float((h.label == "F").mean() * 100))) for y, h in g_.groupby("y")})
    json.dump(out, open(RATES, "w"), indent=1); os.chmod(RATES, 0o444); print(json.dumps(out, indent=1))
