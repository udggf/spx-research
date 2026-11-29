"""Layer 4 identification part 4: Tharp (1998) and Bulkowski 3rd ed. (2021).
PREREG_2026-11-22_layer4-identification-tharp-bulkowski3-v1.md.
python -I layer4_identify_part4_v1.py <panel parquet> <out dir>"""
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
            mi = info & np.isin(yr, yrs); out[f"i{per}"] = hit[mi].mean() if mi.sum() else np.nan; out[f"in{per}"] = int(mi.sum())
    ys = [y for y in DES + CON if (sig & (yr == y)).sum() >= 5]
    good = sum(hit[sig & (yr == y)].mean() > hit[base_m & (yr == y)].mean() for y in ys)
    out["years"] = f"{good}/{len(ys)}"; rare = out["nD"] < 30 or out["nC"] < 30
    ok = (not rare) and all(out[f"h{p}"] > out[f"b{p}"] and out[f"z{p}"] >= 2 for p in "DC") and good >= 0.75 * max(len(ys), 1)
    out["verdict"] = "TOO RARE" if rare else ("PASS" if ok else "FAIL"); rows.append(out)


def wilder(x, p):
    return pd.Series(x).ewm(alpha=1 / p, adjust=False).mean().values


def rsi(c, p):
    d = np.diff(c, prepend=np.nan); u = wilder(np.nan_to_num(np.clip(d, 0, None)), p); dn = wilder(np.nan_to_num(np.clip(-d, 0, None)), p)
    return 100 * u / (u + dn)


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


def alternating(piv):
    """known-time ordered alternating pivots: list of (known, bar, kind, price), keeping the more extreme of two of a kind."""
    seq = []
    for p in sorted(piv):
        if seq and seq[-1][2] == p[2]:
            if (p[2] == "H" and p[3] > seq[-1][3]) or (p[2] == "L" and p[3] < seq[-1][3]):
                seq[-1] = p
            continue
        seq.append(p)
    return seq


def spans(lo, hi, vals):
    lo, hi = min(lo, hi), max(lo, hi)
    return any(lo <= v <= hi for v in vals)


CSET = (0.382, 0.5, 0.618, 0.707, 0.786, 0.886)
HARM = {"Bat": ((0.382, 0.5), (1.618, 2.0, 2.24, 2.618), 0.886), "Butterfly": ((0.786,), (1.618, 2.0, 2.24), 1.27),
        "Crab": ((0.382, 0.5, 0.618), (2.618, 3.14, 3.618), 1.618), "Gartley": ((0.618,), (1.13, 1.27, 1.41, 1.618), 0.786)}
ABCD_EXT = (1.13, 1.27, 1.41, 1.618, 2.0, 2.24, 2.618, 3.14)

for tf in ("daily", "4h", "1h", "15m"):
    B = P.bars(tf); n = B["n"]; o, h, l, c, atr, yr = B["o"], B["h"], B["l"], B["c"], B["atr"], B["yr"]
    valid = np.arange(n) >= 210; valid[n - 12:] = False
    isH, isL = np.zeros(n, bool), np.zeros(n, bool)
    for known, i, kind, p in B["piv"]:
        (isH if kind == "H" else isL)[i] = True
    winH, winL = np.zeros(n, bool), np.zeros(n, bool)
    for dk in range(4):
        winH[:n - dk] |= isH[dk:]; winL[:n - dk] |= isL[dk:]
    up3, dn3 = c > shift(c, 3), c < shift(c, 3)
    race = np.zeros(n, int)
    for k in range(n - 11):
        for t in range(k + 1, k + 11):
            if c[t] > h[k] + 0.5 * atr[k]:
                race[k] = 1; break
            if c[t] < l[k] - 0.5 * atr[k]:
                race[k] = -1; break
    RU, RD = race == 1, race == -1
    sma = lambda k: pd.Series(c).rolling(k).mean().values
    s50, s200 = sma(50), sma(200)
    pc = shift(c, 1); tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc))); tr[0] = h[0] - l[0]
    atr10 = wilder(tr, 10)
    seq = alternating(B["piv"])

    # ================= Tharp (daily, 1h)
    if tf in ("daily", "1h"):
        rng = lambda k: pd.Series(h).rolling(k).max().values - pd.Series(l).rolling(k).min().values
        comp = pd.Series((rng(5) / rng(50) <= 0.60).astype(float)).rolling(5).max().values > 0
        bl, bs = (c > pc + 0.8 * atr10) & (c > s50), (c < pc - 0.8 * atr10) & (c < s50)
        judge(f"{tf} T1 compression + 0.8 ATR10 breakout LONG", valid & comp & bl, RU, valid, yr, info=valid & bl, claim="trend up")
        judge(f"{tf} T1 compression + 0.8 ATR10 breakout SHORT", valid & comp & bs, RD, valid, yr, info=valid & bs, claim="trend down")
        r14 = rsi(c, 14)
        lastH, lastL = np.full(n, np.nan), np.full(n, np.nan)
        for known, i, kind, p in sorted(B["piv"]):
            (lastH if kind == "H" else lastL)[known:] = p
        dipped = pd.Series((r14 < 40).astype(float)).rolling(10).max().values > 0
        popped = pd.Series((r14 > 60).astype(float)).rolling(10).max().values > 0
        xl = (c > lastH) & (shift(c, 1) <= shift(lastH, 1)) & (c > s200)
        xs = (c < lastL) & (shift(c, 1) >= shift(lastL, 1)) & (c < s200)
        judge(f"{tf} T4 trend retracement (RSI<40) LONG", valid & xl & dipped, RU, valid, yr, info=valid & xl, claim="trend resumes up")
        judge(f"{tf} T4 trend retracement (RSI>60) SHORT", valid & xs & popped, RD, valid, yr, info=valid & xs, claim="trend resumes down")
        # Kaufman AMA
        ch = np.abs(c - shift(c, 10)); vol = pd.Series(np.abs(np.diff(c, prepend=np.nan))).rolling(10).sum().values
        er = np.where(vol > 0, ch / vol, 0.0); sc = (er * (2 / 3 - 2 / 31) + 2 / 31) ** 2
        ama = np.full(n, np.nan); ama[10] = c[10]
        for t in range(11, n):
            ama[t] = ama[t - 1] + sc[t] * (c[t] - ama[t - 1])
        filt = 1.00 * pd.Series(np.diff(ama, prepend=np.nan)).rolling(20).std().values
        kl, ks = np.zeros(n, bool), np.zeros(n, bool); state, pk, tg = 0, np.nan, np.nan
        for t in range(31, n):
            a, f = ama[t], filt[t]
            if np.isnan(f):
                continue
            if state == 0:
                pk = tg = a; state = 2
            pk, tg = max(pk, a), min(tg, a)
            if state != -1 and a <= pk - f:
                ks[t] = True; state = -1; tg = a
            elif state != 1 and a >= tg + f:
                kl[t] = True; state = 1; pk = a
        judge(f"{tf} K1 Kaufman AMA turn LONG", valid & kl, RU, valid, yr, claim="trend up")
        judge(f"{tf} K1 Kaufman AMA turn SHORT", valid & ks, RD, valid, yr, claim="trend down")
        d10 = np.sign(c - shift(c, 10))
        judge(f"{tf} K2 ER10 > 0.60 UP", valid & (er > 0.60) & (d10 > 0), RU, valid, yr, info=valid & (d10 > 0), claim="trend up")
        judge(f"{tf} K2 ER10 > 0.60 DOWN", valid & (er > 0.60) & (d10 < 0), RD, valid, yr, info=valid & (d10 < 0), claim="trend down")
        upm, dnm = h - shift(h, 1), shift(l, 1) - l
        pdm = np.where((upm > dnm) & (upm > 0), upm, 0.0); mdm = np.where((dnm > upm) & (dnm > 0), dnm, 0.0)
        a18 = wilder(tr, 18); pdi, mdi = 100 * wilder(pdm, 18) / a18, 100 * wilder(mdm, 18) / a18
        dx = 100 * np.abs(pdi - mdi) / (pdi + mdi); adx = wilder(np.nan_to_num(dx), 18)
        t1l = (pdi > mdi) & (shift(pdi, 1) <= shift(mdi, 1)) & (h > shift(h, 1))
        t1s = (mdi > pdi) & (shift(mdi, 1) <= shift(pdi, 1)) & (l < shift(l, 1))
        surge = adx - shift(adx, 2) > 4; top10 = adx >= pd.Series(adx).rolling(10).max().values
        judge(f"{tf} K3.1 Wilder DI cross + break LONG", valid & t1l, RU, valid, yr, claim="trend up")
        judge(f"{tf} K3.1 Wilder DI cross + break SHORT", valid & t1s, RD, valid, yr, claim="trend down")
        judge(f"{tf} K3.2 ADX 2-bar surge > 4 LONG", valid & surge & (pdi > mdi), RU, valid, yr, claim="trend up")
        judge(f"{tf} K3.2 ADX 2-bar surge > 4 SHORT", valid & surge & (mdi > pdi), RD, valid, yr, claim="trend down")
        judge(f"{tf} K3.3 ADX 10-bar high LONG", valid & top10 & (pdi > mdi), RU, valid, yr, claim="trend up")
        judge(f"{tf} K3.3 ADX 10-bar high SHORT", valid & top10 & (mdi > pdi), RD, valid, yr, claim="trend down")
        fall, rise = adx < shift(adx, 1), adx > shift(adx, 1)
        judge(f"{tf} K4 RSI14<30 with ADX falling -> bottom", valid & (r14 < 30) & fall, winL, valid, yr, info=valid & (r14 < 30) & rise, claim="bottom")
        judge(f"{tf} K4 RSI14>70 with ADX falling -> top", valid & (r14 > 70) & fall, winH, valid, yr, info=valid & (r14 > 70) & rise, claim="top")
        V = (c - shift(c, 20)) / 20; A = (V - shift(V, 5)) / 5
        judge(f"{tf} V1a velocity retracement re-acceleration LONG", valid & (V > 0) & (shift(A, 1) < 0) & (A >= 0), RU, valid, yr, claim="trend resumes up")
        judge(f"{tf} V1a velocity retracement re-acceleration SHORT", valid & (V < 0) & (shift(A, 1) > 0) & (A <= 0), RD, valid, yr, claim="trend resumes down")
        judge(f"{tf} V1b velocity zero cross UP", valid & (V > 0) & (shift(V, 1) <= 0), RU, valid, yr, claim="trend begins up")
        judge(f"{tf} V1b velocity zero cross DOWN", valid & (V < 0) & (shift(V, 1) >= 0), RD, valid, yr, claim="trend begins down")
    if tf == "daily":
        rg = h - l; pos_o, pos_c = (o - l) / rg, (c - l) / rg
        tdu, tdd = (pos_o <= 0.2) & (pos_c >= 0.8), (pos_o >= 0.8) & (pos_c <= 0.2)
        no = np.r_[o[1:], np.nan]; nxu, nxd = no > c, no < c
        judge("daily T3a up trend day -> next open higher", valid & tdu, nxu, valid, yr, claim="next open up")
        judge("daily T3a down trend day -> next open lower", valid & tdd, nxd, valid, yr, claim="next open down")
        ftu = shift(tdu.astype(float), 1) > 0; ftd = shift(tdd.astype(float), 1) > 0
        judge("daily T3b follow-through fails after up day -> top", valid & ftu & (o > pc) & (c < pc), winH, valid, yr, info=valid & up3, claim="top")
        judge("daily T3b follow-through fails after down day -> bottom", valid & ftd & (o < pc) & (c > pc), winL, valid, yr, info=valid & dn3, claim="bottom")

    # ================= Bulkowski 3rd ed. (all timeframes)
    def harmonic(bull):
        """bull: X low, A high, B low, C high, D low. Bear mirrors through price negation."""
        hh, ll = (h, l) if bull else (-l, -h)
        K = ("L", "H") if bull else ("H", "L")
        sig = {k: np.zeros(n, bool) for k in list(HARM) + ["AB=CD"]}
        for j in range(3, len(seq)):
            X, Ap, Bp, Cp = seq[j - 3], seq[j - 2], seq[j - 1], seq[j]
            if X[2] != K[0]:
                continue
            x, a, b, cc = [(p[3] if bull else -p[3]) for p in (X, Ap, Bp, Cp)]
            bi, ci = Bp[1], Cp[1]
            # B retrace of XA on B's bar range; C retrace of AB on C's bar range
            rb = ((a - hh[bi]) / (a - x), (a - ll[bi]) / (a - x)) if a != x else (np.nan, np.nan)
            rc = ((ll[ci] - b) / (a - b), (hh[ci] - b) / (a - b)) if a != b else (np.nan, np.nan)
            if not spans(*rc, CSET) or not (a > x and a > b and cc > b):
                continue
            start = Cp[0]
            for name, (bset, cdset, dr) in HARM.items():
                if not spans(*rb, bset):
                    continue
                dpx = a - dr * (a - x)
                for t in range(start, min(start + 130, n)):
                    if t > start and hh[t] > cc:
                        break
                    if ll[t] <= dpx:
                        if spans((cc - hh[t]) / (cc - b), (cc - ll[t]) / (cc - b), cdset):
                            sig[name][t] = True
                        break
            # AB=CD on A, B, C (A high, B low, C high), D = first bar reaching the first allowed extension of CB
            first = cc - ABCD_EXT[0] * (cc - b)
            for t in range(start, min(start + 130, n)):
                if t > start and hh[t] > cc:
                    break
                if ll[t] <= first:
                    sig["AB=CD"][t] = True; break
        return sig

    for bull in (True, False):
        S = harmonic(bull); win, info3, side = (winL, dn3, "bullish -> bottom") if bull else (winH, up3, "bearish -> top")
        allh = np.zeros(n, bool)
        for k in HARM:
            allh |= S[k]
            judge(f"{tf} B1 {k} {side}", valid & S[k], win, valid, yr, info=valid & info3, claim=side.split(" -> ")[1])
        judge(f"{tf} B1 any XABCD harmonic {side}", valid & allh, win, valid, yr, info=valid & info3, claim=side.split(" -> ")[1])
        judge(f"{tf} B1 AB=CD (control) {side}", valid & S["AB=CD"], win, valid, yr, info=valid & info3, claim=side.split(" -> ")[1])

    # Wolfe wave
    wl, ws, alll, allh_ = np.zeros(n, bool), np.zeros(n, bool), np.zeros(n, bool), np.zeros(n, bool)
    for p in seq:
        if p[0] < n:
            (alll if p[2] == "L" else allh_)[p[0]] = True
    for j in range(4, len(seq)):
        p1, p2, p3, p4, p5 = seq[j - 4:j + 1]
        if p5[0] >= n:
            continue
        s13 = (p3[3] - p1[3]) / (p3[1] - p1[1]); s24 = (p4[3] - p2[3]) / (p4[1] - p2[1])
        if p1[2] == "L" and p3[3] < p1[3] and p4[3] < p2[3] and s24 < s13:
            wl[p5[0]] = True
        if p1[2] == "H" and p3[3] > p1[3] and p4[3] > p2[3] and s24 > s13:
            ws[p5[0]] = True
    judge(f"{tf} B2 bullish Wolfe wave", valid & wl, RU, valid, yr, info=valid & alll, claim="trend up")
    judge(f"{tf} B2 bearish Wolfe wave", valid & ws, RD, valid, yr, info=valid & allh_, claim="trend down")

    # Big W / Big M, V-bottom / V-top
    bw, bwi, bm, bmi = (np.zeros(n, bool) for _ in range(4))
    vb, vbi, vt, vti = (np.zeros(n, bool) for _ in range(4))
    for j in range(3, len(seq)):
        p0, q1, pc_, q2 = seq[j - 3:j + 1]
        ref = atr[q2[1]]; up_ = q1[2] == "L"
        lo2 = min(q1[3], q2[3]) if up_ else max(q1[3], q2[3])
        height = abs(pc_[3] - lo2)
        if abs(q1[3] - q2[3]) <= 0.5 * ref and height > 0:
            tall = abs(p0[3] - q1[3]) >= 1.0 * height
            for t in range(q2[0], min(q2[0] + 40, n)):
                if (up_ and c[t] < lo2) or ((not up_) and c[t] > lo2):
                    break
                if (up_ and c[t] > pc_[3]) or ((not up_) and c[t] < pc_[3]):
                    (bwi if up_ else bmi)[t] = True
                    if tall:
                        (bw if up_ else bm)[t] = True
                    break
    for j in range(1, len(seq)):
        a_, b_ = seq[j - 1], seq[j]
        leg = abs(a_[3] - b_[3]); dur = b_[1] - a_[1]
        if dur > 60 or b_[0] >= n:
            continue
        upv = b_[2] == "L"; lvl = b_[3] + 0.382 * leg if upv else b_[3] - 0.382 * leg
        big = leg >= 5 * atr[b_[1]]
        for t in range(b_[0], min(b_[0] + 40, n)):
            if (upv and l[t] < b_[3]) or ((not upv) and h[t] > b_[3]):
                break
            if (upv and c[t] >= lvl) or ((not upv) and c[t] <= lvl):
                (vbi if upv else vti)[t] = True
                if big:
                    (vb if upv else vt)[t] = True
                break
    judge(f"{tf} B3 Big W (tall launch)", valid & bw, RU, valid, yr, info=valid & bwi, claim="trend up")
    judge(f"{tf} B3 Big M (tall launch)", valid & bm, RD, valid, yr, info=valid & bmi, claim="trend down")
    judge(f"{tf} B4 V-bottom (leg >= 5 ATR, 38.2% back)", valid & vb, RU, valid, yr, info=valid & vbi, claim="trend up")
    judge(f"{tf} B4 V-top (leg >= 5 ATR, 38.2% back)", valid & vt, RD, valid, yr, info=valid & vti, claim="trend down")

    # Busted breakouts
    bl_, bs_, ol, os_ = (np.zeros(n, bool) for _ in range(4))
    for j in range(1, len(seq)):
        p_, q_ = seq[j - 1], seq[j]
        H_ = max(p_[3], q_[3]); L_ = min(p_[3], q_[3]); start = q_[0]
        end = seq[j + 1][0] if j + 1 < len(seq) else n
        brk = 0
        for t in range(start, min(end + 40, n)):
            if brk == 0:
                if t >= end:
                    break
                if c[t] < L_:
                    brk = -1; t0 = t; bullreg = c[t] > s200[t]
                elif c[t] > H_:
                    brk = 1; t0 = t; bullreg = c[t] > s200[t]
                    if bullreg:
                        ol[t] = True
                if brk == -1 and not bullreg:
                    os_[t] = True
                continue
            if t - t0 > 40:
                break
            if brk == -1:
                if l[t] < L_ - 2 * atr[t0]:
                    break
                if c[t] > H_:
                    if bullreg:
                        bl_[t] = True
                    break
            else:
                if h[t] > H_ + 2 * atr[t0]:
                    break
                if c[t] < L_:
                    if not bullreg:
                        bs_[t] = True
                    break
    judge(f"{tf} B5 busted DOWN breakout in bull regime -> long", valid & bl_, RU, valid, yr, info=valid & ol, claim="trend up")
    judge(f"{tf} B5 busted UP breakout in bear regime -> short", valid & bs_, RD, valid, yr, info=valid & os_, claim="trend down")

R = pd.DataFrame(rows); R.to_csv(os.path.join(OUT, "layer4_identify_part4_v1.csv"), index=False)
lines = ["LAYER 4 IDENTIFICATION PART 4 - THARP (1998) AND BULKOWSKI 3RD ED. (2021) (vs every bar; z >= 2 both halves; design 2016-19 / confirm 2020-23)", ""]
for _, r in R.iterrows():
    inf = f" | [info] {100 * r.iD:.0f}/{100 * r.iC:.0f}%" if pd.notna(r.get("iD")) else ""
    hd = f"{100 * r.hD:.1f}" if pd.notna(r.hD) else "-"; hc = f"{100 * r.hC:.1f}" if pd.notna(r.hC) else "-"
    lines.append(f"{r['item']:58s} n {r.nD}/{r.nC} | hit {hd}/{hc}% vs every bar {100 * r.bD:.1f}/{100 * r.bC:.1f}% "
                 f"(z {r.zD:+.1f}/{r.zC:+.1f}) | years {r.years}{inf} -> {r.verdict}")
cnt = R.verdict.value_counts().to_dict()
lines.append(f"\nTOTAL: {cnt.get('PASS', 0)} PASS, {cnt.get('FAIL', 0)} FAIL, {cnt.get('TOO RARE', 0)} TOO RARE ({len(R)} items)")
lines.append("[info] = the prereg's comparison set (book ablation / pattern without the key condition / after a 3-bar move / ADX rising).")
lines.append("Not tested: TRIN / TICK (no breadth data), coin-flip and multi-horizon tests (benchmarks), Extended V, Diving Board, Cloudbank,")
lines.append("Pothole, Flat-top veto, Roof, Three Peaks, decay audit (see prereg).")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "layer4_identify_part4_v1_report.txt"), "w", encoding="utf-8").write(txt)
