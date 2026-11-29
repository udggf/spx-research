"""OPT-B Part AI: do dip-buy calls pay more when VIX is high at entry? (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part AI). Laptop.
python -I -X utf8 optB_partAI_vix_calls_v1.py <anatomy dir> <option parquet>
Reuses Part AH's trade and pricing code (exec of its top half).
"""
import json
import os
import sys

import numpy as np
import pandas as pd

A, OPT = sys.argv[1], sys.argv[2]; OUTD = os.path.join(A, "optB_out_v1")
P = lambda *a: print(*a, flush=True)  # noqa: E731
src = open(os.path.join(A, "optB_partAH_options_max_v1.py"), encoding="utf-8").read().split("MULT, MIND = ")[0]
argv0 = sys.argv; sys.argv = ["x", A, OPT]; G = {}; exec(compile(src, "partAH_prep", "exec"), G); sys.argv = argv0
d, c, ac, TT, price, path = G["d"], G["c"], G["ac"], G["TT"], G["price"], G["path"]
V = pd.read_csv(r"D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv"); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
vix = pd.Series(V.CLOSE.values.astype(float), index=V.date); vmed = vix.shift(1).rolling(252).median()
ix = {x: k for k, x in enumerate(d)}
RES = {}
for v in ("v1.1", "v1.2"):
    for lab, m, md in (("0.99 x >=21d", 0.99, 21), ("1.00 x >=7d", 1.00, 7)):
        T = pd.DataFrame([p for p in (price(i, x, m, md) for i, x in TT[v]) if p])
        T["vix"] = T.signal.map(vix); T["vmed"] = T.signal.map(vmed); T["high"] = T.vix >= T.vmed
        T["share"] = [ac[ix[x]] / ac[ix[s]] - 1 for s, x in zip(T.signal, T.exit)]
        key = f"{v} {lab}"; RES[key] = {}
        P(f"\n{key}")
        for nm, a, b in (("2014-2019", "2014-01-01", "2019-12-31"), ("2020-2025", "2020-01-01", "2025-12-31")):
            RES[key][nm] = {}
            for grp, sel in (("high VIX", True), ("low VIX", False)):
                g = T[(T.signal >= a) & (T.signal <= b) & (T.high == sel)]
                s = dict(n=int(len(g)), mean=round(float(g.r.mean() * 100), 2) if len(g) else None, median=round(float(g.r.median() * 100), 2) if len(g) else None,
                         win=round(float((g.r > 0).mean() * 100), 1) if len(g) else None, end_10=path(g.r.values, 0.10)[0], shares=round(float(g.share.mean() * 100), 3) if len(g) else None)
                RES[key][nm][grp] = s
                P(f"   {nm} {grp:8s}: n {s['n']:3d} | mean {s['mean']:+7.2f}% of premium | median {s['median']:+7.2f}% | winners {s['win']}% | $10k at 10% -> ${s['end_10']:,} | shares {s['shares']:+.3f}%")
P("\nREADING (fixed): separates = in BOTH halves and for BOTH versions, high-VIX mean on premium > low-VIX mean AND > 0")
for lab in ("0.99 x >=21d", "1.00 x >=7d"):
    ok = all(RES[f"{v} {lab}"][h]["high VIX"]["mean"] is not None and RES[f"{v} {lab}"][h]["high VIX"]["mean"] > 0 and
             RES[f"{v} {lab}"][h]["high VIX"]["mean"] > (RES[f"{v} {lab}"][h]["low VIX"]["mean"] or -1e9) for v in ("v1.1", "v1.2") for h in ("2014-2019", "2020-2025"))
    RES[f"verdict {lab}"] = bool(ok); P(f"   {lab}: VIX SEPARATES = {ok}")
json.dump(RES, open(os.path.join(OUTD, "optB_partAI_result_v1.json"), "w"), indent=1)
P("\ndone")
