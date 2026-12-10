#!/usr/bin/env python3
"""Pool 5 preparation: NAMES and row counts only (no outcome is read or printed) of the wide screen's too-rare 'is ON' / 'is HIGH/LOW' states."""
import os, sys, collections
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import hws_train2_v1 as W
PER = W.PER; D = pd.concat([W.rows_of(p) for p in PER], ignore_index=True)[["d", "t", "p"]]; idx = pd.MultiIndex.from_arrays([D.d.to_numpy(), D.t.to_numpy()]); yrs = [y for p in PER for y in W.SPANS[p][4]]
EXC = set(pd.read_csv(os.path.join(W.HOME, "mm", "LEARNER_EXCLUDE_LEVEL_COLUMNS_v1.csv"))["column"].astype(str)); pm = {p: (D.p == p).to_numpy() for p in PER}; out = []
for k, folder in W.SETS:
    T, why = W.table(folder, yrs)
    if T is None: continue
    T = T.reindex(idx)
    for c in T.columns:
        if c in W.KEYS or c == "di" or c in EXC or any(b in c.lower() for b in W.BAD) or not (pd.api.types.is_numeric_dtype(T[c]) or pd.api.types.is_bool_dtype(T[c])): continue
        v = T[c].to_numpy(dtype=np.float64, na_value=np.nan); fin = np.isfinite(v); u = np.unique(v[fin])
        if len(u) < 2 or len(u) > 6: continue
        m = fin & (v > 0); n = [int((m & pm[p]).sum()) for p in PER]
        if min(n) < 40: out.append((k, c, n, [float(x) for x in u]))
print(len(out), "rare ON flags"); print(collections.Counter(k for k, *_ in out))
for k, c, n, u in out: print("%s|%s %s %s" % (k, c, n, u if len(u) > 2 else ""))
