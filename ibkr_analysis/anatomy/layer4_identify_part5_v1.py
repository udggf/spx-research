"""Layer 4 identification part 5: the rest of Antigravity's round 2 (gaps, LETF flow, Grimes, Bulkowski 2nd ed.).
PREREG_2026-11-22_layer4-identification-round2-rest-v1.md.
python -I layer4_identify_part5_v1.py <panel parquet> <out dir>"""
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


def z2(a, na, b, nb):
    p = (a + b) / (na + nb); se = np.sqrt(p * (1 - p) * (1 / na + 1 / nb)); return (a / na - b / nb) / se if se > 0 and na and nb else np.nan


def judge(name, sig, hit, base_m, yr, info=None, claim=""):
    out = dict(item=name, claim=claim)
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


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


def roll_any(b, k):
    return pd.Series(b.astype(float)).rolling(k, min_periods=1).max().values > 0


def alternating(piv):
    seq = []
    for p in sorted(piv):
        if seq and seq[-1][2] == p[2]:
            if (p[2] == "H" and p[3] > seq[-1][3]) or (p[2] == "L" and p[3] < seq[-1][3]):
                seq[-1] = p
            continue
        seq.append(p)
    return seq


# ======================= daily gap / flow rules (O2C truths)
G = P.G; YR = P.YEAR; D = P.D
op, cl, hi, lo = G["open"][:, 0], G["close"][:, -1], G["high"].max(1), G["low"].min(1)
pc, ph, pl = shift(cl, 1), shift(hi, 1), shift(lo, 1)
gap = op / pc - 1
VD = np.arange(D) >= 100
up_d, dn_d = cl > op, cl < op
h1 = G["close"][:, 59]; fh_dn = h1 < op
for lo_, hi_, lab in ((0.0025, 0.0075, "0.25-0.75%"), (0.0075, 9.0, ">= 0.75%")):
    gu, gd = VD & (gap >= lo_) & (gap < hi_), VD & (-gap >= lo_) & (-gap < hi_)
    judge(f"daily 4B.6a gap UP {lab} -> day continues up", gu, up_d, VD, YR, claim="O2C up")
    judge(f"daily 4B.6a gap DOWN {lab} -> day continues down", gd, dn_d, VD, YR, claim="O2C down")
    judge(f"daily 4B.6b positive gap {lab} -> day reverses down", gu, dn_d, VD, YR, claim="O2C down")
    judge(f"daily 4B.6b positive gap {lab} -> first hour down", gu, fh_dn, VD, YR, claim="09:30-10:30 down")
ret = cl / pc - 1; s90 = shift(pd.Series(ret).rolling(90).std().values, 1); s20 = shift(pd.Series(cl).rolling(20).mean().values, 1)
bog, sog = VD & (op < pl * (1 - s90)), VD & (op > ph * (1 + s90))
judge("daily 4B.22 Chan buy-on-gap (open > SMA20)", bog & (op > s20), up_d, VD, YR, info=bog, claim="O2C up")
judge("daily 4B.22 Chan short-on-gap (open < SMA20)", sog & (op < s20), dn_d, VD, YR, info=sog, claim="O2C down")
p15 = G["close"][:, 329]; m15 = p15 / op - 1
judge("daily 4B.10 up > 1% by 15:00 -> last hour up", VD & (m15 > 0.01), cl > p15, VD, YR, claim="15:00-16:00 up")
judge("daily 4B.10 down > 1% by 15:00 -> last hour down", VD & (m15 < -0.01), cl < p15, VD, YR, claim="15:00-16:00 down")

# ======================= bar-based setups
for tf in ("daily", "4h", "1h", "15m"):
    B = P.bars(tf); n = B["n"]; o, h, l, c, atr, yr = B["o"], B["h"], B["l"], B["c"], B["atr"], B["yr"]
    valid = np.arange(n) >= 260; valid[n - 12:] = False
    isH, isL = np.zeros(n, bool), np.zeros(n, bool)
    for known, i, kind, p in B["piv"]:
        (isH if kind == "H" else isL)[i] = True
    winH, winL, winH5, winL5 = (np.zeros(n, bool) for _ in range(4))
    for dk in range(4):
        winH[:n - dk] |= isH[dk:]; winL[:n - dk] |= isL[dk:]
    winH5[1:] = winH[1:] | isH[:-1]; winL5[1:] = winL[1:] | isL[:-1]
    race = np.zeros(n, int)
    for k in range(n - 11):
        for t in range(k + 1, k + 11):
            if c[t] > h[k] + 0.5 * atr[k]:
                race[k] = 1; break
            if c[t] < l[k] - 0.5 * atr[k]:
                race[k] = -1; break
    RU, RD = race == 1, race == -1
    seq = alternating(B["piv"])
    lastH, lastL = np.full(n, np.nan), np.full(n, np.nan)
    for known, i, kind, p in sorted(B["piv"]):
        (lastH if kind == "H" else lastL)[known:] = p
    LH, LL = shift(lastH, 1), shift(lastL, 1)

    if tf in ("daily", "1h", "15m"):
        # ---- Grimes
        ftt = valid & (h > LH) & (c < LH); ftb = valid & (l < LL) & (c > LL)
        judge(f"{tf} 4B.11 failure test same bar -> top", ftt, winH, valid, yr, claim="top")
        judge(f"{tf} 4B.11 failure test same bar -> bottom", ftb, winL, valid, yr, claim="bottom")
        ft2t = valid & (shift(c, 1) > LH) & (c < LH); ft2b = valid & (shift(c, 1) < LL) & (c > LL)
        judge(f"{tf} 4B.11 failure test next bar -> top (5-bar window)", ft2t, winH5, valid, yr, claim="top")
        judge(f"{tf} 4B.11 failure test next bar -> bottom (5-bar window)", ft2b, winL5, valid, yr, claim="bottom")
        sma = lambda x, k: pd.Series(x).rolling(k).mean().values
        fast = sma(c, 3) - sma(c, 10); slow = sma(fast, 16)
        ema = pd.Series(c).ewm(span=20, adjust=False).mean().values; up_b, lo_b = ema + 2.25 * atr, ema - 2.25 * atr
        freeU, freeD = l > up_b, h < lo_b; free = freeU | freeD
        q90 = pd.Series(fast).rolling(40).quantile(0.9).values; q10 = pd.Series(fast).rolling(40).quantile(0.1).values
        popU, popD = roll_any(fast >= q90, 10), roll_any(fast <= q10, 10)
        nofree = ~roll_any(free, 10)
        f1, f2, f3 = shift(fast, 1), shift(fast, 2), shift(fast, 3)
        hookU = (fast > f1) & (f1 < f2) & (f2 < f3); hookD = (fast < f1) & (f1 > f2) & (f2 > f3)
        s1, s2 = shift(slow, 1), shift(slow, 2); srise, sfall = slow > s1, slow < s1
        judge(f"{tf} 4B.12 impulse pullback MACD hook LONG", valid & popU & nofree & srise & hookU, RU, valid, yr, info=valid & srise & hookU, claim="trend up")
        judge(f"{tf} 4B.12 impulse pullback MACD hook SHORT", valid & popD & nofree & sfall & hookD, RD, valid, yr, info=valid & sfall & hookD, claim="trend down")
        turnU, turnD = roll_any((slow > s1) & (s1 <= s2), 10), roll_any((slow < s1) & (s1 >= s2), 10)
        judge(f"{tf} 4B.13 the Anti LONG", valid & turnU & srise & hookU, RU, valid, yr, info=valid & ~turnU & srise & hookU, claim="new trend up")
        judge(f"{tf} 4B.13 the Anti SHORT", valid & turnD & sfall & hookD, RD, valid, yr, info=valid & ~turnD & sfall & hookD, claim="new trend down")
        k2l, k2s, k2li, k2si = (np.zeros(n, bool) for _ in range(4))
        armU = armD = -999
        clean3 = ~roll_any(free, 3)
        closeU, closeD = c > up_b, c < lo_b
        for t in range(1, n):
            if closeU[t] and clean3[t]:
                armU = t
            if closeD[t] and clean3[t]:
                armD = t
            if 0 < t - armU <= 20 and l[t] <= ema[t]:
                k2l[t] = True; armU = -999
            if 0 < t - armD <= 20 and h[t] >= ema[t]:
                k2s[t] = True; armD = -999
        recentU, recentD = roll_any(closeU, 20), roll_any(closeD, 20)
        k2li = (l <= ema) & (shift(c, 1) > shift(ema, 1)) & ~recentU
        k2si = (h >= ema) & (shift(c, 1) < shift(ema, 1)) & ~recentD
        judge(f"{tf} 4B.15 Keltner close outside -> EMA pullback LONG", valid & k2l, RU, valid, yr, info=valid & k2li, claim="trend resumes up")
        judge(f"{tf} 4B.15 Keltner close outside -> EMA pullback SHORT", valid & k2s, RD, valid, yr, info=valid & k2si, claim="trend resumes down")
        pos = (c - l) / (h - l)
        cnt5U = pd.Series(freeU.astype(float)).rolling(5).sum().values; cnt5D = pd.Series(freeD.astype(float)).rolling(5).sum().values
        judge(f"{tf} 4B.16 buying climax -> up move does NOT continue", valid & (cnt5U >= 2) & (pos >= 0.8), ~RU, valid, yr, claim="no continuation")
        judge(f"{tf} 4B.16 selling climax -> down move does NOT continue", valid & (cnt5D >= 2) & (pos <= 0.2), ~RD, valid, yr, claim="no continuation")

    # ---- Bulkowski 2nd ed.
    rng = h - l; p90 = shift(pd.Series(rng).rolling(252).quantile(0.9).values, 1)
    pb, pbi, pt, pti = (np.zeros(n, bool) for _ in range(4))
    for k in range(260, n - 5):
        if not (rng[k] >= p90[k] and rng[k + 1] >= p90[k + 1]):
            continue
        if (min(h[k], h[k + 1]) - max(l[k], l[k + 1])) / max(rng[k], rng[k + 1]) < 0.65:
            continue
        top_, bot_ = max(h[k], h[k + 1]), min(l[k], l[k + 1])
        protB = max(l[k], l[k + 1]) < min(l[k - 1], l[k + 2]); protT = min(h[k], h[k + 1]) > max(h[k - 1], h[k + 2])
        for t in range(k + 2, k + 5):
            if c[t] > top_:
                pbi[t] = True; pb[t] |= protB; break
            if l[t] < bot_:
                break
        for t in range(k + 2, k + 5):
            if c[t] < bot_:
                pti[t] = True; pt[t] |= protT; break
            if h[t] > top_:
                break
    judge(f"{tf} 4B.31 pipe bottom", valid & pb, RU, valid, yr, info=valid & pbi, claim="trend up")
    judge(f"{tf} 4B.31 pipe top", valid & pt, RD, valid, yr, info=valid & pti, claim="trend down")
    if tf == "daily":
        it, ib = np.zeros(n, bool), np.zeros(n, bool)
        for k in range(1, n - 1):
            if l[k] > h[k - 1]:
                for j in range(k + 1, min(k + 11, n)):
                    if h[j] < l[k:j].min():
                        it[j] = True; break
            if h[k] < l[k - 1]:
                for j in range(k + 1, min(k + 11, n)):
                    if l[j] > h[k:j].max():
                        ib[j] = True; break
        judge("daily 4B.31 island top", valid & it, RD, valid, yr, claim="trend down")
        judge("daily 4B.31 island bottom", valid & ib, RU, valid, yr, claim="trend up")

    def flags(pole_atr, pole_max, fmin, fmax, retr):
        fu, fd = np.zeros(n, bool), np.zeros(n, bool)
        for t in range(260, n):
            for f in range(fmin, fmax + 1):
                k1 = t - f
                fl = slice(k1 + 1, t)
                if c[t] > h[k1] >= c[t - 1] and h[k1] >= h[fl].max():
                    k0 = k1 - np.arange(3, pole_max + 1); base = l[k0].min()
                    if (c[k1] - c[k0] >= pole_atr * atr[k0]).any() and l[fl].min() >= h[k1] - retr * (h[k1] - base):
                        fu[t] = True
                if c[t] < l[k1] <= c[t - 1] and l[k1] <= l[fl].min():
                    k0 = k1 - np.arange(3, pole_max + 1); top = h[k0].max()
                    if (c[k0] - c[k1] >= pole_atr * atr[k0]).any() and h[fl].max() <= l[k1] + retr * (top - l[k1]):
                        fd[t] = True
        return fu, fd
    hh15 = shift(pd.Series(h).rolling(15).max().values, 1); ll15 = shift(pd.Series(l).rolling(15).min().values, 1)
    brU = (c > hh15) & ~(shift(c, 1) > shift(hh15, 1)); brD = (c < ll15) & ~(shift(c, 1) < shift(ll15, 1))
    fu, fd = flags(2.5, 15, 3, 15, 0.5)
    judge(f"{tf} 4B.32 flag UP", valid & fu, RU, valid, yr, info=valid & brU, claim="trend up")
    judge(f"{tf} 4B.32 flag DOWN", valid & fd, RD, valid, yr, info=valid & brD, claim="trend down")
    hu, hd = flags(4.0, 20, 5, 25, 0.35)
    judge(f"{tf} 4B.32 high-and-tight flag UP", valid & hu, RU, valid, yr, info=valid & brU, claim="trend up")
    judge(f"{tf} 4B.32 high-and-tight flag DOWN", valid & hd, RD, valid, yr, info=valid & brD, claim="trend down")

    db, dt, hsb, hst, rcu, rcd, dtu, atd = (np.zeros(n, bool) for _ in range(8))

    def confirm(arr, start, level, void, up, cap=40):
        for t in range(start, min(start + cap, n)):
            if (up and c[t] < void) or ((not up) and c[t] > void):
                return
            if (up and c[t] > level) or ((not up) and c[t] < level):
                arr[t] = True; return
    for j in range(2, len(seq)):
        q1, pc_, q2 = seq[j - 2:j + 1]
        if q2[0] >= n:
            continue
        a2 = atr[q2[1]]
        if 10 <= q2[1] - q1[1] <= 45 and abs(q1[3] - q2[3]) <= 0.5 * a2:
            if q1[2] == "L" and pc_[3] - min(q1[3], q2[3]) >= 2 * a2:
                confirm(db, q2[0], pc_[3], min(q1[3], q2[3]), True)
            if q1[2] == "H" and max(q1[3], q2[3]) - pc_[3] >= 2 * a2:
                confirm(dt, q2[0], pc_[3], max(q1[3], q2[3]), False)
        if j >= 4:
            ls, n1, hd_, n2, rs = seq[j - 4:j + 1]
            a5 = atr[rs[1]]
            if ls[2] == "L" and hd_[3] < min(ls[3], rs[3]) and abs(ls[3] - rs[3]) <= a5:
                confirm(hsb, rs[0], max(n1[3], n2[3]), hd_[3], True)
            if ls[2] == "H" and hd_[3] > max(ls[3], rs[3]) and abs(ls[3] - rs[3]) <= a5:
                confirm(hst, rs[0], min(n1[3], n2[3]), hd_[3], False)
        if j >= 3:
            four = seq[j - 3:j + 1]; Hs = [p for p in four if p[2] == "H"]; Ls = [p for p in four if p[2] == "L"]
            a4 = atr[four[-1][1]]; s0 = four[-1][0]
            H1, H2, L1, L2 = Hs[0][3], Hs[1][3], Ls[0][3], Ls[1][3]
            if abs(H1 - H2) <= 0.5 * a4 and abs(L1 - L2) <= 0.5 * a4:
                top, bot = max(H1, H2), min(L1, L2)
                for t in range(s0, min(s0 + 40, n)):
                    if c[t] > top:
                        rcu[t] = True; break
                    if c[t] < bot:
                        rcd[t] = True; break
            if H2 < H1 - 0.5 * a4 and abs(L1 - L2) <= 0.5 * a4:
                confirm(dtu, s0, H2, -np.inf, True)
            if L2 > L1 + 0.5 * a4 and abs(H1 - H2) <= 0.5 * a4:
                confirm(atd, s0, L2, np.inf, False)
    plainU = (c > LH) & (shift(c, 1) <= shift(LH, 1)); plainD = (c < LL) & (shift(c, 1) >= shift(LL, 1))
    judge(f"{tf} 4B.33 double bottom confirmed", valid & db, RU, valid, yr, info=valid & plainU, claim="trend up")
    judge(f"{tf} 4B.33 double top confirmed", valid & dt, RD, valid, yr, info=valid & plainD, claim="trend down")
    judge(f"{tf} 4B.33 head-and-shoulders bottom confirmed", valid & hsb, RU, valid, yr, info=valid & plainU, claim="trend up")
    judge(f"{tf} 4B.33 head-and-shoulders top confirmed", valid & hst, RD, valid, yr, info=valid & plainD, claim="trend down")
    judge(f"{tf} 4B.34 rectangle break UP", valid & rcu, RU, valid, yr, info=valid & plainU, claim="trend up")
    judge(f"{tf} 4B.34 rectangle break DOWN", valid & rcd, RD, valid, yr, info=valid & plainD, claim="trend down")
    judge(f"{tf} 4B.34 descending triangle break UP", valid & dtu, RU, valid, yr, info=valid & plainU, claim="trend up")
    judge(f"{tf} 4B.34 ascending triangle break DOWN", valid & atd, RD, valid, yr, info=valid & plainD, claim="trend down")
    print(f"done {tf}", file=sys.stderr, flush=True)

R = pd.DataFrame(rows); R.to_csv(os.path.join(OUT, "layer4_identify_part5_v1.csv"), index=False)
lines = ["LAYER 4 IDENTIFICATION PART 5 - REST OF ROUND 2: GAPS, LETF FLOW, GRIMES, BULKOWSKI 2ND ED. (vs every bar / day; z >= 2 both halves)", ""]
for _, r in R.iterrows():
    inf = f" | [info] {100 * r.iD:.0f}/{100 * r.iC:.0f}%" if pd.notna(r.get("iD")) else ""
    hd = f"{100 * r.hD:.1f}" if pd.notna(r.hD) else "-"; hc = f"{100 * r.hC:.1f}" if pd.notna(r.hC) else "-"
    lines.append(f"{r['item']:60s} n {r.nD}/{r.nC} | hit {hd}/{hc}% vs base {100 * r.bD:.1f}/{100 * r.bC:.1f}% "
                 f"(z {r.zD:+.1f}/{r.zC:+.1f}) | years {r.years}{inf} -> {r.verdict}")
cnt = R.verdict.value_counts().to_dict()
lines.append(f"\nTOTAL: {cnt.get('PASS', 0)} PASS, {cnt.get('FAIL', 0)} FAIL, {cnt.get('TOO RARE', 0)} TOO RARE ({len(R)} items)")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "layer4_identify_part5_v1_report.txt"), "w", encoding="utf-8").write(txt)
