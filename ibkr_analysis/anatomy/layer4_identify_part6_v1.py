"""Layer 4 identification part 6: Carver EWMAC forecasts. PREREG_2026-11-22_layer4-identification-carver-v1.md.
python -I layer4_identify_part6_v1.py <panel parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import Panel  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
P = Panel(sys.argv[1]); OUT = sys.argv[2]
DES, CON = [str(y) for y in range(2016, 2020)], [str(y) for y in range(2020, 2024)]
rows = []
SPEEDS = [(2, 8, 10.6), (4, 16, 7.5), (8, 32, 5.3), (16, 64, 3.75), (32, 128, 2.65), (64, 256, 1.87)]


def z2(a, na, b, nb):
    p = (a + b) / (na + nb); se = np.sqrt(p * (1 - p) * (1 / na + 1 / nb)); return (a / na - b / nb) / se if se > 0 and na and nb else np.nan


def judge(name, sig, hit, base_m, yr, info=None):
    out = dict(item=name)
    for per, yrs in (("D", DES), ("C", CON)):
        s = sig & np.isin(yr, yrs); m = base_m & np.isin(yr, yrs)
        out[f"n{per}"] = int(s.sum()); out[f"h{per}"] = hit[s].mean() if s.sum() else np.nan; out[f"b{per}"] = hit[m].mean()
        out[f"z{per}"] = z2(hit[s].sum(), s.sum(), hit[m].sum(), m.sum()) if s.sum() else np.nan
        if info is not None:
            mi = info & np.isin(yr, yrs); out[f"i{per}"] = hit[mi].mean() if mi.sum() else np.nan
    ys = [y for y in DES + CON if (sig & (yr == y)).sum() >= 5]
    good = sum(hit[sig & (yr == y)].mean() > hit[base_m & (yr == y)].mean() for y in ys)
    out["years"] = f"{good}/{len(ys)}"; rare = out["nD"] < 30 or out["nC"] < 30
    ok = (not rare) and all(out[f"h{p}"] > out[f"b{p}"] and out[f"z{p}"] >= 2 for p in "DC") and good >= 0.75 * max(len(ys), 1)
    out["verdict"] = "TOO RARE" if rare else ("PASS" if ok else "FAIL"); rows.append(out)


def forecasts(c):
    s = pd.Series(c); sig = c * s.pct_change().ewm(span=36, adjust=False).std().values
    F = {}
    for f_, sl_, sc in SPEEDS:
        raw = (s.ewm(span=f_, adjust=False).mean() - s.ewm(span=sl_, adjust=False).mean()).values / sig
        F[f"{f_}:{sl_}"] = np.clip(sc * raw, -20, 20)
    F["combined"] = np.clip(1.3 * np.mean([F[k] for k in list(F)], 0), -20, 20)
    return F


for tf in ("daily", "4h", "1h", "15m"):
    B = P.bars(tf); n = B["n"]; h, l, c, atr, yr = B["h"], B["l"], B["c"], B["atr"], B["yr"]
    valid = np.arange(n) >= 300; valid[n - 12:] = False
    race = np.zeros(n, int)
    for k in range(n - 11):
        for t in range(k + 1, k + 11):
            if c[t] > h[k] + 0.5 * atr[k]:
                race[k] = 1; break
            if c[t] < l[k] - 0.5 * atr[k]:
                race[k] = -1; break
    for name, f in forecasts(c).items():
        fp = np.r_[np.nan, f[:-1]]
        up_x, dn_x = (f >= 10) & ~(fp >= 10), (f <= -10) & ~(fp <= -10)
        judge(f"{tf} EWMAC {name} reaches +10 -> trend up", valid & up_x, race == 1, valid, yr, info=valid & (f > 0))
        judge(f"{tf} EWMAC {name} reaches -10 -> trend down", valid & dn_x, race == -1, valid, yr, info=valid & (f < 0))

R = pd.DataFrame(rows); R.to_csv(os.path.join(OUT, "layer4_identify_part6_v1.csv"), index=False)
lines = ["LAYER 4 IDENTIFICATION PART 6 - CARVER EWMAC FORECASTS (vs every bar; z >= 2 both halves)", ""]
for _, r in R.iterrows():
    lines.append(f"{r['item']:48s} n {r.nD}/{r.nC} | hit {100 * r.hD:.1f}/{100 * r.hC:.1f}% vs every bar {100 * r.bD:.1f}/{100 * r.bC:.1f}% "
                 f"(z {r.zD:+.1f}/{r.zC:+.1f}) | years {r.years} | [info] f same sign {100 * r.iD:.0f}/{100 * r.iC:.0f}% -> {r.verdict}")
cnt = R.verdict.value_counts().to_dict()
lines.append(f"\nTOTAL: {cnt.get('PASS', 0)} PASS, {cnt.get('FAIL', 0)} FAIL, {cnt.get('TOO RARE', 0)} TOO RARE ({len(R)} items)")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "layer4_identify_part6_v1_report.txt"), "w", encoding="utf-8").write(txt)
