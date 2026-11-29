"""Layer 4 identification part 2: daily book rules. PREREG_2026-11-22_layer4-identification-daily-v1.md.
python -I layer4_identify_daily_v1.py <spy_daily.csv> <VIX_History.csv> <panel parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import Panel, layer1  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
S = pd.read_csv(sys.argv[1]); S["date"] = S.date.astype(str).str[:10]; S = S[S.date <= "2023-12-31"].reset_index(drop=True)
dt = pd.to_datetime(S.date); fac = np.ones(len(S))
for y in range(2015, 2024):
    for mth in (3, 6, 9, 12):
        f = pd.Timestamp(y, mth, 1); f = f + pd.Timedelta(days=(4 - f.weekday()) % 7 + 14)
        k = np.searchsorted(dt.values, np.datetime64(f), side="right") - 1
        if 0 < k < len(S):
            fac[:k] *= (1 - 0.004)
for col in ("open", "high", "low", "close"):
    S[col] = S[col] * fac
o, h, l, c = S.open.values, S.high.values, S.low.values, S.close.values; n = len(S); yr = S.date.str[:4].values
V = pd.read_csv(sys.argv[2]); V["d"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); V = V.set_index("d")
vc, vo = V.CLOSE.reindex(S.date).values, V.OPEN.reindex(S.date).values
DES, CON = [str(y) for y in range(2016, 2020)], [str(y) for y in range(2020, 2024)]
valid = (S.date.values >= "2016-01-01") & (np.arange(n) < n - 12)
st, piv = layer1(h, l, c, 3)
isH, isL = np.zeros(n, bool), np.zeros(n, bool)
for known, i, kind, p in piv:
    (isH if kind == "H" else isL)[i] = True


def fwd_win(flag, back=0, fwd=3):
    w = np.zeros(n, bool)
    for dk in range(-back, fwd + 1):
        if dk >= 0:
            w[:n - dk] |= flag[dk:]
        else:
            w[-dk:] |= flag[:n + dk]
    return w


botm, topm = fwd_win(isL), fwd_win(isH)
pc = np.r_[np.nan, c[:-1]]
tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc))); atr = pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().values
race = np.zeros(n, int)
for k in range(n - 11):
    for t in range(k + 1, k + 11):
        if c[t] > h[k] + 0.5 * atr[k]:
            race[k] = 1; break
        if c[t] < l[k] - 0.5 * atr[k]:
            race[k] = -1; break


def rsi(x, p):
    s = pd.Series(x); d = s.diff(); u = d.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


sma = lambda x, k: pd.Series(x).rolling(k).mean().values
r2, s200, s5 = rsi(c, 2), sma(c, 200), sma(c, 5); above = c > s200
low7, high7, low10 = pd.Series(c).rolling(7).min().values, pd.Series(c).rolling(7).max().values, pd.Series(c).rolling(10).min().values
vs10 = sma(vc, 10); st3 = pd.Series((vc >= 1.05 * vs10).astype(int)).rolling(3).sum().values == 3; vr2 = rsi(vc, 2)
up = c > pc; dn = c < pc; up4 = pd.Series(up.astype(int)).rolling(4).sum().values == 4
two_dn = dn & np.r_[False, dn[:-1]]; two_up = up & np.r_[False, up[:-1]]
p90 = pd.Series(vc).shift(1).rolling(504).quantile(0.90).values
r30 = rsi(c, 30); hi48, lo48 = pd.Series(c).rolling(48).max().values, pd.Series(c).rolling(48).min().values
c40, c30 = np.r_[np.full(40, np.nan), c[:-40]], np.r_[np.full(30, np.nan), c[:-30]]
rows = []


def z2(a, na, b, nb):
    p = (a + b) / (na + nb); se = np.sqrt(p * (1 - p) * (1 / na + 1 / nb)); return (a / na - b / nb) / se if se > 0 and na and nb else np.nan


def judge(name, claim, sig, hit, base_hit, base_m, yrv=yr, info=None):
    out = dict(rule=name, claim=claim)
    for per, yrs in (("D", DES), ("C", CON)):
        s = sig & np.isin(yrv, yrs); m = base_m & np.isin(yrv, yrs)
        out[f"n{per}"] = int(s.sum()); out[f"h{per}"] = hit[s].mean() if s.sum() else np.nan; out[f"b{per}"] = base_hit[m].mean()
        out[f"z{per}"] = z2(hit[s].sum(), s.sum(), base_hit[m].sum(), m.sum())
        if info is not None:
            mi = info & np.isin(yrv, yrs); out[f"i{per}"] = base_hit[mi].mean()
    ys = [y for y in DES + CON if (sig & (yrv == y)).sum() >= 5]
    good = sum(hit[sig & (yrv == y)].mean() > base_hit[base_m & (yrv == y)].mean() for y in ys)
    out["years"] = f"{good}/{len(ys)}"
    rare = out["nD"] < 30 or out["nC"] < 30
    ok = (not rare) and all(out[f"h{p}"] > out[f"b{p}"] and out[f"z{p}"] >= 2 for p in "DC") and good >= 0.75 * max(len(ys), 1)
    out["verdict"] = "TOO RARE" if rare else ("PASS" if ok else "FAIL"); rows.append(out)


B = valid
fell3, rose3 = B & (c < np.r_[np.full(3, np.nan), c[:-3]]), B & (c > np.r_[np.full(3, np.nan), c[:-3]])
judge("Connors R1 RSI2<5 above SMA200", "bottom", B & above & (r2 < 5), botm, botm, B, info=fell3)
judge("Connors R2 cumulative RSI2(2d)<35 above SMA200", "bottom", B & above & (r2 + np.r_[np.nan, r2[:-1]] < 35), botm, botm, B, info=fell3)
judge("Connors R3 Double 7's", "bottom", B & above & (c <= low7), botm, botm, B, info=fell3)
judge("Connors R4 VIX stretch 3 days", "bottom", B & above & st3, botm, botm, B, info=fell3)
judge("Connors R5 VIX RSI", "bottom", B & above & (vr2 > 90) & (vo > np.r_[np.nan, vc[:-1]]) & (r2 < 30), botm, botm, B, info=fell3)
judge("Connors R6 10-day low above SMA200", "bottom", B & above & (c <= low10), botm, botm, B, info=fell3)
judge("Connors R9 10-day low", "bottom", B & (c <= low10), botm, botm, B, info=fell3)
judge("Connors R8 below SMA200 + 4 up closes", "top", B & (c < s200) & up4, topm, topm, B, info=rose3)
judge("Davey 2-bar LONG (2 lower closes)", "bottom", B & two_dn, botm, botm, B, info=fell3)
judge("Davey 2-bar SHORT (2 higher closes)", "top", B & two_up, topm, topm, B, info=rose3)
judge("Giot VIX >= 90th pct of 504 days", "bottom", B & (vc >= p90), botm, botm, B, info=fell3)
bo_l = B & (c >= hi48) & (r30 > 50); bo_s = B & (c <= lo48) & (r30 < 50)
judge("Davey 48-bar breakout + RSI30 LONG", "trend up", bo_l, race == 1, race == 1, B)
judge("Davey 48-bar breakout + RSI30 SHORT", "trend down", bo_s, race == -1, race == -1, B)
judge("Chan C4 momentum 40 + pullback 30 LONG", "trend up", B & (c > c40) & (c < c30), race == 1, race == 1, B)
judge("Chan C4 momentum 40 + pullback 30 SHORT", "trend down", B & (c < c40) & (c > c30), race == -1, race == -1, B)

# ---- intraday truths (panel)
P = Panel(sys.argv[3]); G = P.G; DAYS = P.DAYS; YR = P.YEAR
idx = {d: k for k, d in enumerate(S.date)}; ki = np.array([idx.get(d, -1) for d in DAYS])
ok_ = ki > 0
pH, pL, pC = np.where(ok_, h[ki - 1], np.nan), np.where(ok_, l[ki - 1], np.nan), np.where(ok_, c[ki - 1], np.nan)
fa = np.where(ok_, fac[ki], 1.0)                                        # panel prices are unadjusted -> adjust for comparison
op = G["open"][:, 0] * fa; e931 = G["close"][:, 0] * fa; cl = G["close"][:, -1] * fa; p1545 = G["close"][:, 374] * fa
ret = pd.Series(np.r_[np.nan, c[1:] / c[:-1] - 1]); s90 = ret.rolling(90).std().shift(0).values
s90p = np.where(ok_, s90[ki - 1], np.nan); vprev = np.where(ok_, vc[ki - 1], np.nan)
Vd = (np.array(DAYS) >= "2016-01-01")
up_day, dn_day = cl > e931, cl < e931
gl = Vd & (vprev <= 35) & (op > pH * (1 + 0.1 * s90p)); gs = Vd & (vprev <= 35) & (op < pL * (1 - 0.1 * s90p))
judge("Chan C2 gap up beyond prior high -> day continues up", "continue up", gl, up_day, up_day, Vd, YR, info=Vd & (op > pH))
judge("Chan C2 gap down beyond prior low -> day continues down", "continue down", gs, dn_day, dn_day, Vd, YR, info=Vd & (op < pL))
r1545 = p1545 / pC - 1; lu, ld = cl > p1545, cl < p1545
judge("Chan C3 +2% by 15:45 -> last 15 min up", "continue up", Vd & (r1545 > 0.02), lu, lu, Vd, YR)
judge("Chan C3 -2% by 15:45 -> last 15 min down", "continue down", Vd & (r1545 < -0.02), ld, ld, Vd, YR)

R = pd.DataFrame(rows); R.to_csv(os.path.join(sys.argv[4], "layer4_identify_daily_v1.csv"), index=False)
lines = ["LAYER 4 IDENTIFICATION PART 2 - DAILY BOOK RULES: does each identify what it claims? (vs every day; z >= 2 both halves)", ""]
for _, r in R.iterrows():
    lab = "after a 3-day move" if r.claim in ("bottom", "top") else "all such gaps"
    inf = f" | [info] vs {lab} {100 * r.iD:.0f}/{100 * r.iC:.0f}%" if "iD" in R and pd.notna(r.get("iD")) else ""
    lines.append(f"{r.rule:55s} [{r.claim}] n {r.nD}/{r.nC} | hit {100 * r.hD:.1f}/{100 * r.hC:.1f}% vs every day {100 * r.bD:.1f}/{100 * r.bC:.1f}% "
                 f"(z {r.zD:+.1f}/{r.zC:+.1f}) | years {r.years}{inf} -> {r.verdict}")
lines.append("\nNot applicable (claim only a return): turn of the month, OpEx week, macro days, FOMC drift, Connors R7, Chan C1 (6 cases).")
txt = "\n".join(lines); print(txt)
open(os.path.join(sys.argv[4], "layer4_identify_daily_v1_report.txt"), "w", encoding="utf-8").write(txt)
