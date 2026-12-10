#!/usr/bin/env python3
"""PREREG_2026-12-09_research-batch2-1h-gex-gtbr_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore rb2_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import rb1_train2_v1 as R1                                       # load(), close_at(), score()
RES = os.path.join(HERE, "rb2_result_v1.json"); BD = os.path.expanduser("~/mm/in/lockbox_build")

if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    D = R1.load()
    vix = {}
    for y in R1.YEARS:
        b = pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date"]); v = pd.read_parquet(os.path.join(BD, "L4", f"{y}.parquet"), columns=["L4_vix_prev"])
        b["date"] = b.date.astype(str).str[:10]; b["v"] = v.L4_vix_prev.values; b = b[HO.keep(b.date.str.replace("-", "").astype(np.int64).to_numpy())]
        vix.update(b.dropna().groupby("date").v.first().to_dict())
    G = pd.read_csv(os.path.expanduser("~/mm/in/squeezemetrics_dix_gex.csv"), usecols=["date", "gex"]); G["di"] = G.date.str.replace("-", "").astype(np.int64)
    G = G[HO.keep(G.di.to_numpy())].sort_values("date").reset_index(drop=True); HO.refuse(G.di.to_numpy(), "rb2 gex"); gd = G.date.to_numpy(); gv = G.gex.to_numpy(float)
    # daily series from the minute bars (all past-only when used)
    dv, lr = {}, {}
    for day in D:
        a = day["a"]; dv[day["date"]] = float(np.nansum(a[4] * a[3])); last = a[3][np.isfinite(a[3])][-1]
        lr[day["date"]] = float(np.log(last / day["pc"])) if np.isfinite(day["pc"]) else np.nan
    dates = [d["date"] for d in D]; gn_hist = []; rows = []; gn_by = {}
    for j, day in enumerate(D):
        d = day["date"]; a = day["a"]; cap = 775 if day["half"] else 955; last_dec = 750 if day["half"] else 930
        prev = dates[max(0, j - 20):j]; adv = np.mean([dv[x] for x in prev]) if len(prev) == 20 else np.nan
        k = np.searchsorted(gd, d) - 1; gex = gv[k] if k >= 0 else np.nan          # latest GEX row strictly before d
        gn = gex / adv if np.isfinite(adv) and adv > 0 else np.nan
        med = np.median(gn_hist[-126:]) if len([x for x in gn_hist[-126:] if np.isfinite(x)]) == 126 else np.nan
        rets = [lr[x] for x in prev if np.isfinite(lr[x])]; rv = np.std(rets, ddof=1) * np.sqrt(252) if len(rets) == 20 else np.nan
        v = vix.get(d, np.nan); sh = min(v / 100, 1.15 * rv) / np.sqrt(252) if np.isfinite(v) and np.isfinite(rv) else np.nan
        A = np.isfinite(gn) and np.isfinite(med) and gn <= med
        for T in range(630, last_dec + 1, 60):                                       # 10:30 .. 15:30 (12:30 half day)
            c = R1.close_at(a, T); s = 0
            if A and np.isfinite(sh) and np.isfinite(c) and np.isfinite(day["pc"]):
                f = 0.5 + 0.5 * (T - 570) / 390; mv = c / day["pc"] - 1
                if abs(mv) >= 0.75 * np.sqrt(f) * sh and mv != 0: s = 1 if mv > 0 else -1
            rows.append(dict(y=day["y"], date=d, s=s, R1=R1.close_at(a, min(T + 60, cap)) - c, R4=R1.close_at(a, min(T + 240, cap)) - c))
        if np.isfinite(gn): gn_hist.append(gn)
        gn_by[d] = dict(A=bool(A))
    out = dict(days=len(D), low_gamma_day_share={y: round(float(np.mean([gn_by[x["date"]]["A"] for x in D if x["y"] == y])), 4) for y in R1.YEARS},
               read=R1.score(rows))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(out, indent=1, default=float))
