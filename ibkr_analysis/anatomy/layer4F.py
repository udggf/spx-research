"""Layer 4 F - reversal entries (earlier vs confirmed) x momentum / trend support, incl. combined 1h + 4h and the owner's rule.
PREREG_2026-11-22_layer4F-reversal-entry-support.md. Owner's rule stays local.  python -I layer4F.py <panel parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import Panel, day_t, forward  # noqa: E402
from nison_patterns import detect  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
P = Panel(sys.argv[1]); OUT = sys.argv[2]
DES = [str(y) for y in range(2016, 2020)]; CON = [str(y) for y in range(2020, 2024)]
BULL = ["HAM", "IH+", "BE", "PRC", "MS", "DJS_B", "HAR_B", "HX_B", "TWB", "BH_B", "CA_B", "DD", "DJ_S", "TS_B", "3WS"]
BEAR = ["HM+", "SE", "DCC", "ES", "DJS_T", "SS", "HAR_S", "HX_S", "TWT", "BH_S", "CA_S", "GD", "DJ_N", "TS_T", "UG2C", "3BC"]
LEN = {k: 1 for k in ("HAM", "SS", "DJ_N", "DJ_S", "GD", "DD", "BH_B", "BH_S")}; LEN.update({k: 3 for k in ("MS", "ES", "UG2C", "3BC", "3WS", "TS_T", "TS_B")})
REV_B = {"SV", "TV", "STx", "DTx", "WV-", "WV+", "SOT-h", "SOT-l", "SOT+h", "SOT+l"}
UP = {"15m": "1h", "1h": "4h", "4h": "daily"}
E_ = lambda x, n: pd.Series(x).ewm(span=n, adjust=False).mean().values


def owner_rule(B, H):
    c, h, l = B["c"], B["h"], B["l"]; s = pd.Series(c)
    ma, sd = s.rolling(20).mean().values, s.rolling(20).std(ddof=0).values
    d = s.diff(); up = d.clip(lower=0).ewm(alpha=1 / 6, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / 6, adjust=False).mean()
    rsi = (100 * up / (up + dn)).values
    hh, ll = pd.Series(h).rolling(21).max().values, pd.Series(l).rolling(21).min().values
    rsv = np.where(hh > ll, (c - ll) / np.where(hh > ll, hh - ll, 1) * 100, 50.0); mid = pd.Series(rsv).ewm(alpha=1 / 5, adjust=False).mean().values
    hs = pd.Series(H["c"]).diff(); hu = hs.clip(lower=0).ewm(alpha=1 / 6, adjust=False).mean(); hd = (-hs.clip(upper=0)).ewm(alpha=1 / 6, adjust=False).mean()
    hrsi = (100 * hu / (hu + hd)).values; j = np.searchsorted(H["key"], B["key"], side="right") - 1; hr = np.where(j >= 0, hrsi[np.clip(j, 0, None)], np.nan)
    bear = (c > ma + 2 * sd) & (rsi > 80) & (mid > 80) & (hr > 80); bull = (c < ma - 2 * sd) & (rsi < 25) & (mid < 20) & (hr < 25)
    return [(j_, 1, 1) for j_ in np.where(bull)[0]] + [(j_, -1, 1) for j_ in np.where(bear)[0]]


def entries(B, ev, same):
    """ev: list of (signal index, direction, pattern length). returns dict entry type -> list of (entry index, direction)."""
    out = {"E0": [], "E1": [], "E2": []}
    for j, d, L in ev:
        out["E0"].append((j, d)); j0 = max(j - L + 1, 0); hi, lo = B["h"][j0:j + 1].max(), B["l"][j0:j + 1].min()
        e1 = e2 = -1
        for u in range(j + 1, min(j + 4, B["n"])):
            if same and B["day"][u] != B["day"][j]:
                break
            if e1 < 0 and d * (B["c"][u] - B["c"][u - 1]) > 0:
                e1 = u
            if e2 < 0 and ((d > 0 and B["c"][u] > hi) or (d < 0 and B["c"][u] < lo)):
                e2 = u
        if e1 >= 0:
            out["E1"].append((e1, d))
        if e2 >= 0:
            out["E2"].append((e2, d))
    return out


def tf_context(tf):
    B = P.bars(tf); same = tf == "15m"; f = forward(B, 6, same)
    Hs = P.bars(UP[tf]); j = np.searchsorted(Hs["key"], B["key"], side="right") - 1
    upst = np.where(j >= 0, np.sign(Hs["st"][np.clip(j, 0, None)]), 0)
    macd = E_(B["c"], 12) - E_(B["c"], 26); hist = np.sign(macd - E_(macd, 9))
    return B, same, f, upst, hist


def rows(B, f, upst, hist, ent, fam, tf):
    out = []
    for e, d in ent:
        if np.isfinite(f[e]):
            out.append((fam, tf, B["day"][e], B["yr"][e], d, f[e], upst[e] == d, hist[e] == d))
    return out


R = []
FAM_EV = {}
for tf in ("15m", "1h", "4h"):
    B, same, f, upst, hist = tf_context(tf)
    F = detect(B["o"], B["h"], B["l"], B["c"], B["st"])
    evA = [(j, 1, LEN.get(k, 2)) for k in BULL for j in np.where(F[k])[0]] + [(j, -1, LEN.get(k, 2)) for k in BEAR for j in np.where(F[k])[0]]
    evA = list({(j, d): (j, d, L) for j, d, L in evA}.values())
    Ev = pd.read_csv(os.path.join(OUT, f"sequences_events_{tf}.csv.gz")); Ev = Ev[Ev.code.isin(REV_B)]
    evB = list({(int(r.bar_index), int(r.direction)): (int(r.bar_index), int(r.direction), 3 if r.code in ("SV", "TV") else 1) for r in Ev.itertuples()}.values())
    fams = {"R-A Nison reversals": evA, "R-B reversal volume sequences": evB}
    if tf == "15m":
        fams["R-O owner's reversal rule"] = owner_rule(B, P.bars("1h"))
    for fam, ev in fams.items():
        for et, ent in entries(B, ev, same).items():
            for r in rows(B, f, upst, hist, ent, fam, tf):
                R.append(r + (et,))
    # drift baselines per tf and period
    for yrs, nm in ((DES, "D"), (CON, "C")):
        m = np.isfinite(f) & np.isin(B["yr"], yrs); x = f[m]
        FAM_EV[(tf, nm, 1)] = np.mean(np.where(x > 0, 1, np.where(x == 0, .5, 0))); FAM_EV[(tf, nm, -1)] = np.mean(np.where(x < 0, 1, np.where(x == 0, .5, 0)))
T = pd.DataFrame(R, columns=["fam", "tf", "day", "yr", "d", "f", "S1", "S2", "entry"])
T["hit"] = np.where(T.f * T.d > 0, 1.0, np.where(T.f == 0, .5, 0.0))
T["base_D"] = [FAM_EV[(tf, "D", d)] for tf, d in zip(T.tf, T.d)]; T["base_C"] = [FAM_EV[(tf, "C", d)] for tf, d in zip(T.tf, T.d)]
T["dayk"] = T.tf.map({"15m": 0, "1h": 0, "4h": 0}) + T.day          # same calendar day pooled across 1h / 4h
SUP = {"S0 none": lambda x: x, "S1 bigger-TF trend": lambda x: x[x.S1], "S2 momentum (MACD)": lambda x: x[x.S2], "S3 both": lambda x: x[x.S1 & x.S2]}


def stat(x, per):
    x = x.copy(); x["edge"] = x.hit - (x.base_D if per == "D" else x.base_C); x["day"] = x.dayk
    return (*day_t(x), len(x)) if len(x) > 2 else (np.nan, np.nan, len(x))


lines = ["LAYER 4 F - REVERSALS: ENTRY TIMING x SUPPORT (edge vs drift, 6 candles; DESIGN 2016-19)", ""]
SEL = []
groups = [(fam, tfs) for fam in T.fam.unique() for tfs in (["15m"], ["1h"], ["4h"], ["1h", "4h"]) if (T[(T.fam == fam) & T.tf.isin(tfs)].shape[0] > 0)]
for fam, tfs in groups:
    G_ = T[(T.fam == fam) & T.tf.isin(tfs) & T.yr.isin(DES)]; ref = stat(G_[G_.entry == "E0"], "D")[0]
    lab = "+".join(tfs); cells = []
    for et in ("E0", "E1", "E2"):
        for sn, sf in SUP.items():
            e, t, n = stat(sf(G_[G_.entry == et]), "D")
            cells.append(f"{et}/{sn.split()[0]} {e:+5.1f}(t{t:+.1f},n{n})")
            if n >= 30 and e >= 3 and t >= 2 and e - ref >= 2:
                SEL.append((fam, tuple(tfs), et, sn))
    lines.append(f"  {fam} | {lab}:")
    for k in range(0, 12, 4):
        lines.append("      " + " | ".join(cells[k:k + 4]))
lines.append(f"\nSELECTED ON DESIGN ({len(SEL)}): " + ("; ".join(f"{a} {'+'.join(b)} {c} {d}" for a, b, c, d in SEL) or "none"))
if SEL:
    zc = norm.ppf(1 - 0.05 / len(SEL))
    for fam, tfs, et, sn in SEL:
        G_ = SUP[sn](T[(T.fam == fam) & T.tf.isin(tfs) & T.yr.isin(CON) & (T.entry == et)])
        e, t, n = stat(G_, "C"); py = [stat(G_[G_.yr == y], "C")[0] for y in CON]
        ok = e >= 3 and t >= zc and sum(x > 0 for x in py if np.isfinite(x)) >= 3
        lines.append(f"  CONFIRM {fam} {'+'.join(tfs)} {et} {sn}: n {n} edge {e:+.1f} (t {t:+.2f}, need {zc:.2f}) by year "
                     + " ".join(f"{y} {x:+.1f}" for y, x in zip(CON, py)) + f" -> {'CONFIRMED' if ok else 'NOT CONFIRMED'}")
else:
    lines.append("Nothing selected -> fails; CONFIRM years not looked at.")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "layer4F_report.txt"), "w", encoding="utf-8").write(txt)
