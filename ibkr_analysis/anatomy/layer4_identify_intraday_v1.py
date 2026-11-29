"""Layer 4 identification part 1: Nison candles, volume sequences, Crabel contraction. PREREG_2026-11-22_layer4-identification-intraday-v1.md.
python -I layer4_identify_intraday_v1.py <panel parquet> <dir with sequences_flags_*.csv.gz, crabel_states_*.csv.gz> <out dir>"""
import os
import re
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import Panel  # noqa: E402
from nison_patterns import CODES, detect  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
P = Panel(sys.argv[1]); SRC, OUT = sys.argv[2], sys.argv[3]
DES, CON = [str(y) for y in range(2016, 2020)], [str(y) for y in range(2020, 2024)]
LEN2 = {"HM+", "IH+", "BE", "SE", "DCC", "PRC", "HAR_B", "HAR_S", "HX_B", "HX_S", "TWT", "TWB", "CA_B", "CA_S", "DJS_T", "DJS_B"}
LEN3 = {"MS", "ES", "UG2C", "3BC", "3WS", "TS_T", "TS_B", "SV", "TV"}
CH7 = {"RW", "FW", "R3M", "F3M", "SL_B", "SL_S"}
SEQ_DIR = {"SV": 1, "TV": -1, "ST": 1, "STx": -1, "DT": -1, "DTx": 1, "WV-": -1, "WV+": 1, "SOT-h": -1, "SOT-l": -1, "SOT+h": 1, "SOT+l": 1}
CONTR = ["NR4", "NR7", "ID", "IDNR4", "2NR", "3NR", "4NR", "8NR"]; EXPN = ["WS4", "WS7"]
rows, lines = [], ["LAYER 4 IDENTIFICATION PART 1 - does each setup identify what it claims? (vs every bar; z >= 2 both halves; >= 75% of years)", ""]


def z2(a, na, b, nb):
    p = (a + b) / (na + nb); se = np.sqrt(p * (1 - p) * (1 / na + 1 / nb)); return (a / na - b / nb) / se if se > 0 and na and nb else np.nan


def judge(tf, code, kind, sig, hit, base_hit, base_m, yr, matched=None):
    out = dict(tf=tf, code=code, kind=kind)
    for per, yrs in (("D", DES), ("C", CON)):
        s = sig & np.isin(yr, yrs); m = base_m & np.isin(yr, yrs)
        out[f"n{per}"] = int(s.sum()); out[f"h{per}"] = hit[s].mean() if s.sum() else np.nan; out[f"b{per}"] = base_hit[m].mean()
        out[f"z{per}"] = z2(hit[s].sum(), s.sum(), base_hit[m].sum(), m.sum())
        if matched is not None:
            mm = matched & np.isin(yr, yrs); out[f"m{per}"] = base_hit[mm].mean()
    ys = [y for y in DES + CON if (sig & (yr == y)).sum() >= 5]
    good = sum(hit[sig & (yr == y)].mean() > base_hit[base_m & (yr == y)].mean() for y in ys)
    out["years"] = f"{good}/{len(ys)}"
    rare = out["nD"] < 30 or out["nC"] < 30
    ok = (not rare) and all(out[f"h{p}"] > out[f"b{p}"] and out[f"z{p}"] >= 2 for p in "DC") and len(ys) and good >= 0.75 * len(ys)
    out["verdict"] = "TOO RARE" if rare else ("PASS" if ok else "FAIL")
    rows.append(out)


for tf in ("15m", "1h", "4h", "daily"):
    B = P.bars(tf); n = B["n"]; o, h, l, c, atr, yr = B["o"], B["h"], B["l"], B["c"], B["atr"], B["yr"]
    isH = np.zeros(n, bool); isL = np.zeros(n, bool)
    for known, i, kind, p in B["piv"]:
        (isH if kind == "H" else isL)[i] = True
    valid = np.arange(n) < n - 12
    valid[:40] = False

    def win(flag, back, fwd=3):
        w = np.zeros(n, bool)
        for dk in range(-back, fwd + 1):
            if dk >= 0:
                w[:n - dk] |= flag[dk:]
            else:
                w[-dk:] |= flag[:n + dk]
        return w
    # direction race: +1 up first, -1 down first, 0 none within 10 bars
    race = np.zeros(n, int)
    for k in range(n - 11):
        up, dn = h[k] + 0.5 * atr[k], l[k] - 0.5 * atr[k]
        for t in range(k + 1, k + 11):
            if c[t] > up:
                race[k] = 1; break
            if c[t] < dn:
                race[k] = -1; break
    rng = h - l; med20 = pd.Series(rng).rolling(20).median().shift(1).values
    nxt_big = np.r_[rng[1:] > med20[1:], False]; nxt_small = np.r_[rng[1:] < med20[1:], False]
    up3, dn3 = c > np.r_[np.full(3, np.nan), c[:-3]], c < np.r_[np.full(3, np.nan), c[:-3]]
    # ---- Nison
    F = detect(o, h, l, c, B["st"])
    for code, (name, ch, d) in CODES.items():
        if d == 0 or code not in F:
            continue
        sig = F[code] & valid
        if code in CH7:
            hit = race == d; judge(tf, code, "direction", sig, hit, hit, valid, yr)
        else:
            back = 2 if code in LEN3 else (1 if code in LEN2 else 0)
            hit = win(isL if d > 0 else isH, back)
            judge(tf, code, "reversal", sig, hit, hit, valid, yr, matched=valid & (dn3 if d > 0 else up3))
    # ---- volume sequences (base codes on the bar they are flagged; confirmation / '!' / 'x' suffixes ignored)
    f = os.path.join(SRC, f"sequences_flags_{tf}.csv.gz")
    if os.path.exists(f):
        S = pd.read_csv(f); di = P.di; nb = B["nb"]
        for code, d in SEQ_DIR.items():
            sig = np.zeros(n, bool)
            pat = re.compile(r"(^|\|)" + re.escape(code) + r"(c|!|x)*(\||$)")
            mk = S.codes.astype(str).apply(lambda s_: bool(pat.search(s_)))
            for dte, bar in zip(S.date[mk], S.bar[mk]):
                if dte in di:
                    sig[di[dte] * nb + bar] = True
            sig &= valid
            if code in ("SV", "TV"):
                hit = win(isL if d > 0 else isH, 2); judge(tf, "seq " + code, "reversal", sig, hit, hit, valid, yr, matched=valid & (dn3 if d > 0 else up3))
            else:
                hit = race == d; judge(tf, "seq " + code, "direction", sig, hit, hit, valid, yr)
    # ---- Crabel
    f = os.path.join(SRC, f"crabel_states_{tf}.csv.gz")
    if os.path.exists(f):
        S = pd.read_csv(f); di = P.di; nb = B["nb"]
        for code in CONTR + EXPN:
            sig = np.zeros(n, bool)
            mk = S.states.astype(str).apply(lambda s_: code in s_.split("|"))
            for dte, bar in zip(S.date[mk], S.bar[mk]):
                if dte in di:
                    sig[di[dte] * nb + bar] = True
            sig &= valid & np.isfinite(med20)
            hit = nxt_big if code in CONTR else nxt_small
            judge(tf, "crabel " + code, "expansion" if code in CONTR else "contraction", sig, hit, hit, valid & np.isfinite(med20), yr)

R = pd.DataFrame(rows)
R.to_csv(os.path.join(OUT, "layer4_identify_intraday_v1.csv"), index=False)
for v in ("PASS", "FAIL", "TOO RARE"):
    lines.append(f"{v}: {int((R.verdict == v).sum())} of {len(R)} items")
lines.append("")
for tf in ("15m", "1h", "4h", "daily"):
    lines.append(f"== {tf}")
    for _, r in R[R.tf == tf].iterrows():
        mt = f" | after-3-bar-move base {100 * r.mD:.0f}/{100 * r.mC:.0f}%" if "mD" in r and pd.notna(r.get("mD")) else ""
        lines.append(f"  {r.code:12s} {r.kind:11s} n {r.nD:5d}/{r.nC:5d} | hit {100 * r.hD:5.1f}/{100 * r.hC:5.1f}% vs base {100 * r.bD:4.1f}/{100 * r.bC:4.1f}% "
                     f"(z {r.zD:+5.1f}/{r.zC:+5.1f}) | years {r.years}{mt} -> {r.verdict}")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "layer4_identify_intraday_v1_report.txt"), "w", encoding="utf-8").write(txt)
