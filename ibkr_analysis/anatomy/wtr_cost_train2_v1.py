#!/usr/bin/env python3
"""FREE cost estimate only (symbology-free: get_cost on raw symbols; no data bought). Who trades at the turn: OPRA trade prints with the
quote at the time of each trade (schema trades; tcbbo starts only 28 Mar 2023, so buy / sell is set against the cbbo-1m quotes already held), same-day SPY calls and puts, +/-15 whole-dollar strikes around the 09:45
parity level (from the quote files we hold), 09:30-16:00, every quote day in the svs5 spans that has a labelled turn or falling hour.
Writes wtr_cost_v1.json. 2021 never touched.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore wtr_cost_train2_v1.py"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.expanduser("~/fwdQ"))
import holdout_2021 as HO
import sfc_train2_v1 as C
import sfo_train2_v1 as O
import sfi_train2_v1 as I
import svs5_train2_v1 as S5
import fwd_realquotes_v1 as base
NY = "America/New_York"; OUT = os.path.join(HERE, "wtr_cost_v1.json")
ts = lambda day, hm: pd.Timestamp(f"{day} {hm}", tz=NY).tz_convert("UTC").isoformat()
sym = lambda exp, r, K: f"{'SPY':<6s}{exp[2:4]}{exp[5:7]}{exp[8:10]}{r}{int(round(K * 1000)):08d}"

if __name__ == "__main__":
    import databento as db
    L = pd.read_csv(os.path.join(HERE, "lbl_labels_v1.csv")); HO.refuse(L.d.to_numpy(), "wtr labels")
    ds_l = set(L.d.astype(str).str[:4] + "-" + L.d.astype(str).str[4:6] + "-" + L.d.astype(str).str[6:8])
    files = {}
    for k, (lo, hi) in S5.SPAN.items():
        for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")):
            d = os.path.basename(f)[:10]
            if lo <= d <= hi and d not in S5.HALF and d in ds_l: files[d] = f
    di = np.array([int(d.replace("-", "")) for d in files]); HO.refuse(di, "wtr days"); C.FILES.clear(); C.FILES.update(files)
    days = sorted(files); smp = days[::10]; cl = db.Historical(base.load_key()); cost = {"trades": 0.0, "ohlcv-1m": 0.0}; n = 0
    for d in smp:
        lv = O.level(I.load("SPY", d, [585]), 585)
        if lv is None: continue
        K0 = round(lv); syms = [sym(d, r, K0 + j) for j in range(-15, 16) for r in "CP"]; n += 1
        for sc in cost:
            cost[sc] += float(cl.metadata.get_cost(dataset=base.DATASET, schema=sc, symbols=syms, stype_in="raw_symbol", start=ts(d, "09:30"), end=ts(d, "16:00")))
    est = dict(days=len(days), sampled=n, by_year={y: sum(1 for d in days if d[:4] == y) for y in sorted({d[:4] for d in days})},
               sample_usd={k: round(v, 5) for k, v in cost.items()}, est_total_usd={k: round(v * len(days) / max(n, 1), 3) for k, v in cost.items()})
    json.dump(est, open(OUT, "w"), indent=1); print(json.dumps(est))
