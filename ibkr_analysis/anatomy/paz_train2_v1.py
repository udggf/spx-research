#!/usr/bin/env python3
"""PREREG_2026-12-08_price-action-zones-each-on-its-own_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore paz_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
RES = os.path.join(HERE, "paz_result_v1.json"); PER = ("early", "check", "build"); COST = 9.0; MAXLIVE = 140
SLOTS = {"BUY TJL1", "BUY TJL2", "SELL TJL1", "SELL TJL2", "SBR", "RBS", "DT", "DB", "BUY QML", "SELL QML", "ISS 4", "D-CHOCH SBR", "D-CHOCH RBS", "D-CHOCH DT", "D-CHOCH DB", "D-CHOCH QML"}
BEST = {3: "D-CHOCH SBR", 4: "D-CHOCH RBS", 5: "D-CHOCH DT", 6: "D-CHOCH DB", 7: "D-CHOCH QML"}


def ldir(kind, ishigh):
    if kind in (1, 2): return 1 if ishigh else -1
    if kind in (4, 6, 30, 31, 35): return 1
    if kind in (3, 5, 32, 33, 34): return -1
    if kind == 7: return -1 if ishigh else 1
    return 0


def structure(o, h, l, c):
    """the indicator's per-bar logic; returns first taps [(bar, label, side)]; bar t reads bars <= t only"""
    n = len(c); L = []; taps = []; trend = 0; phase = 1; rH = rL = CH = CL = tj1 = None; side = 0; since = False; qleft = None
    bu = dict(s=0); be = dict(s=0)

    def add(b, ishigh, txt, kind, t):
        bt, bb = max(o[b], c[b]), min(o[b], c[b]); pad = (bt - bb) * 0.01; top, bot = (h[b], bt - pad) if ishigh else (bb + pad, l[b]); d = ldir(kind, ishigh)
        L.append(dict(left=b, top=top, bot=bot, txt=txt, kind=kind, dir=d, tdir=(1 if txt.startswith("BUY") else -1) if kind in (1, 2) else d, born=t, ana=False, dead=False))

    def bull_start(t): bu.clear(); bu.update(s=1, baseL=l[t], baseLb=t, runH=h[t], runHb=t)
    def bear_start(t): be.clear(); be.update(s=1, baseH=h[t], baseHb=t, runL=l[t], runLb=t)

    for t in range(2, n):
        for lv in L:
            if not lv["ana"] and t > lv["born"] and h[t] >= lv["bot"] and l[t] <= lv["top"]:
                lv["ana"] = True
                if lv["txt"] in SLOTS and lv["tdir"]: taps.append((t, lv["txt"], lv["tdir"]))
        if rH is None or h[t] > rH[1]: rH = (t, h[t])
        if rL is None or l[t] < rL[1]: rL = (t, l[t])
        redP, greenP, redC, greenC = c[t - 1] < o[t - 1], c[t - 1] > o[t - 1], c[t] < o[t], c[t] > o[t]; bearSh = redP and redC and c[t] < l[t - 1]; bullSh = greenP and greenC and c[t] > h[t - 1]
        bearCh = trend == 1 and CL is not None and redP and c[t - 1] < CL[1] and c[t] < CL[1]; bullCh = trend == -1 and CH is not None and greenP and c[t - 1] > CH[1] and c[t] > CH[1]
        if bearCh or bullCh:
            dual = side == (-1 if bearCh else 1) and not since
            if tj1 is not None:
                for lv in reversed(L):
                    if not lv["dead"] and lv["kind"] == 1 and lv["left"] == tj1[0]: lv["dead"] = True; break
            if dual:
                born = next((lv["born"] for lv in reversed(L) if lv["kind"] == 7 and not lv["dead"] and lv["left"] == qleft), None) if qleft is not None else None
                if born is not None:
                    for lv in [x for x in L if 3 <= x["kind"] <= 7 and not x["dead"] and x["born"] == born]:
                        lv["dead"] = True; ex = next((x for x in reversed(L) if x["kind"] == 8 and not x["dead"] and x["left"] == lv["left"] and x["top"] == lv["top"] and x["bot"] == lv["bot"]), None)
                        if ex is not None: ex.update(born=t, ana=False, txt=BEST[lv["kind"]])
                        else: L.append(dict(left=lv["left"], top=lv["top"], bot=lv["bot"], txt=BEST[lv["kind"]], kind=8, dir=lv["dir"], tdir=lv["dir"], born=t, ana=False, dead=False))
                if bearCh: add(rH[0], True, "D-CHOCH DT", 5, t)
                else: add(rL[0], False, "D-CHOCH DB", 6, t)
            elif bearCh:
                add(CL[0], False, "SBR", 3, t)
                if tj1 is None or rH[0] != tj1[0]: add(rH[0], True, "DT", 5, t)
                if tj1 is not None: add(tj1[0], True, "SELL QML", 7, t); qleft = tj1[0]
            else:
                add(CH[0], True, "RBS", 4, t)
                if tj1 is None or rL[0] != tj1[0]: add(rL[0], False, "DB", 6, t)
                if tj1 is not None: add(tj1[0], False, "BUY QML", 7, t); qleft = tj1[0]
            if bearCh: trend = -1; CH = rH; side = 1; bull_start(t); be.clear(); be["s"] = 0
            else: trend = 1; CL = rL; side = -1; bear_start(t); bu.clear(); bu["s"] = 0
            phase = 1; rH = (t, h[t]); rL = (t, l[t]); since = False
        elif trend == 1 and phase == 2 and CH is not None and c[t] > CH[1]:
            CL = rL; tj1 = CH; add(CH[0], True, "BUY TJL1", 1, t); add(CL[0], False, "BUY TJL2", 2, t); since = True; phase = 1; rH = (t, h[t]); rL = (t, l[t]); bear_start(t); bu.clear(); bu["s"] = 0
        elif trend == -1 and phase == 2 and CL is not None and c[t] < CL[1]:
            CH = rH; tj1 = CL; add(CL[0], False, "SELL TJL1", 1, t); add(CH[0], True, "SELL TJL2", 2, t); since = True; phase = 1; rH = (t, h[t]); rL = (t, l[t]); bull_start(t); be.clear(); be["s"] = 0
        elif phase == 1:
            if trend != -1 and bearSh: CH = rH; trend = 1; phase = 2; rL = (t, l[t]) if l[t] < l[t - 1] else (t - 1, l[t - 1])
            elif trend != 1 and bullSh: CL = rL; trend = -1; phase = 2; rH = (t, h[t]) if h[t] > h[t - 1] else (t - 1, h[t - 1])
        # ISS machine, scenario 1: bull side
        s = bu["s"]
        if s >= 2 and c[t] < bu["baseL"]: bu.clear(); bu["s"] = 0
        elif s == 1:
            if bearSh and bu["runHb"] < t and bu["runHb"] != bu["baseLb"]: bu.update(s=2, i1=bu["runH"], i1b=bu["runHb"], i2=l[t], i2b=t)
            elif l[t] < bu["baseL"]: bu.update(baseL=l[t], baseLb=t, runH=h[t], runHb=t)
            elif h[t] > bu["runH"]: bu.update(runH=h[t], runHb=t)
        elif s == 2:
            if l[t] < bu["i2"]: bu.update(i2=l[t], i2b=t)
            if c[t] > bu["i1"]: bu.update(s=3, abH=h[t], abHb=t, abL=l[t], abLb=t)
        elif s == 3:
            if l[t] < bu["i2"]: bu.update(i2=l[t], i2b=t)
            if h[t] > bu["abH"]: bu.update(abH=h[t], abHb=t)
            if l[t] < bu["abL"]: bu.update(abL=l[t], abLb=t)
            if bearSh: bu.update(s=4, abL=l[t], abLb=t)
        elif s == 4:
            if l[t] < bu["abL"]: bu.update(abL=l[t], abLb=t)
            if bu["abL"] < bu["i2"]: a, b = bu["abL"], bu["abLb"]; bu.clear(); bu.update(s=1, baseL=a, baseLb=b, runH=h[t], runHb=t)
            elif c[t] > bu["abH"]:
                add(bu["i2b"], False, "ISS 2", 34, t); add(bu["abHb"], True, "ISS 3", 30, t); add(bu["abLb"], False, "ISS 4", 31, t)
                trend = 1; phase = 1; CH = (bu["abHb"], bu["abH"]); CL = (bu["abLb"], bu["abL"]); tj1 = CH; rH = (t, h[t]); rL = (t, l[t]); since = True; bu.clear(); bu["s"] = 0; bear_start(t)
        # bear side
        s = be["s"]
        if s >= 2 and c[t] > be["baseH"]: be.clear(); be["s"] = 0
        elif s == 1:
            if bullSh and be["runLb"] < t and be["runLb"] != be["baseHb"]: be.update(s=2, i1=be["runL"], i1b=be["runLb"], i2=h[t], i2b=t)
            elif h[t] > be["baseH"]: be.update(baseH=h[t], baseHb=t, runL=l[t], runLb=t)
            elif l[t] < be["runL"]: be.update(runL=l[t], runLb=t)
        elif s == 2:
            if h[t] > be["i2"]: be.update(i2=h[t], i2b=t)
            if c[t] < be["i1"]: be.update(s=3, abL=l[t], abLb=t, abH=h[t], abHb=t)
        elif s == 3:
            if h[t] > be["i2"]: be.update(i2=h[t], i2b=t)
            if l[t] < be["abL"]: be.update(abL=l[t], abLb=t)
            if h[t] > be["abH"]: be.update(abH=h[t], abHb=t)
            if bullSh: be.update(s=4, abH=h[t], abHb=t)
        elif s == 4:
            if h[t] > be["abH"]: be.update(abH=h[t], abHb=t)
            if be["abH"] > be["i2"]: a, b = be["abH"], be["abHb"]; be.clear(); be.update(s=1, baseH=a, baseHb=b, runL=l[t], runLb=t)
            elif c[t] < be["abL"]:
                add(be["i2b"], True, "ISS 2", 35, t); add(be["abLb"], False, "ISS 3", 32, t); add(be["abHb"], True, "ISS 4", 33, t)
                trend = -1; phase = 1; CL = (be["abLb"], be["abL"]); CH = (be["abHb"], be["abH"]); tj1 = CL; rH = (t, h[t]); rL = (t, l[t]); since = True; be.clear(); be["s"] = 0; bull_start(t)
        L = [x for x in L if not x["dead"]]
        if len(L) > MAXLIVE: L = L[-MAXLIVE:]
    return taps


def period(p):
    import svs_train2_v1 as V
    import hen_train2_v1 as E
    b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[(b.m >= 571) & (b.m <= 960)].sort_values(["di", "m"]).reset_index(drop=True); days = np.sort(b.di.unique()); b["dx"] = np.searchsorted(days, b.di.to_numpy())
    F = dict(key=(b.dx * 1000 + b.m).to_numpy(), O=b.open.to_numpy(float), H=b.high.to_numpy(float), L=b.low.to_numpy(float), C=b.close.to_numpy(float), days=days); out = []
    for tf in (5, 15):
        g = b.assign(k=(b.m - 571) // tf).groupby(["dx", "k"], sort=True); X = g.agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), m=("m", "max")).reset_index()
        o, h, l, c = (X[k].to_numpy(float) for k in "ohlc"); pc = np.r_[np.nan, c[:-1]]; tr = np.fmax(h - l, np.fmax(np.abs(h - pc), np.abs(l - pc))); atr = pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().to_numpy()
        for t, txt, sd in structure(o, h, l, c):
            if t < 300: continue
            for form in "AB":
                for flip in (1, -1):
                    r = trade(F, int(X.dx[t]), int(X.m[t]), sd * flip, h[t], l[t], atr[t], form)
                    if r is not None: out.append((p, tf, form, flip, txt, "buy" if sd > 0 else "sell", int(days[X.dx[t]]), r[0], r[1]))
    return out


def trade(F, dx, m, sd, hi, lo, A, form):
    if form == "B" and not (575 <= m <= 900): return None
    i0 = int(np.searchsorted(F["key"], dx * 1000 + m + 1))
    if i0 >= len(F["key"]) or F["key"][i0] // 1000 != dx: return None
    e = F["C"][i0]; stop = lo - A if sd > 0 else hi + A; tgt = e + sd * 3 * A
    if (sd > 0 and e <= stop) or (sd < 0 and e >= stop): return None
    i1 = int(np.searchsorted(F["key"], (dx + 6) * 1000)) if form == "A" else int(np.searchsorted(F["key"], dx * 1000 + 955, side="right"))
    if i1 <= i0 + 1: return None
    H, L, O = F["H"][i0 + 1:i1], F["L"][i0 + 1:i1], F["O"][i0 + 1:i1]; sh = (L <= stop) if sd > 0 else (H >= stop); th = (H >= tgt) if sd > 0 else (L <= tgt); hit = sh | th
    if not hit.any(): return sd * (F["C"][i1 - 1] / e - 1) * 68000.0, 0
    j = int(hit.argmax())
    if sh[j]: px = min(O[j], stop) if sd > 0 else max(O[j], stop); return sd * (px / e - 1) * 68000.0, -1
    return sd * (tgt / e - 1) * 68000.0, 1


def cell(T, score):
    if not len(T): return dict(n=0, WORD="TOO FEW")
    y = T.rem.to_numpy() - COST; per = {p: (round(float(y[(T.p == p).to_numpy()].mean()), 1) if (T.p == p).any() else None) for p in PER}; sc = float(score(y, T.d.to_numpy())) if len(T) >= 20 else 0.0; pos = all(v is not None and v > 0 for v in per.values())
    word = "TOO FEW" if len(T) < 60 else "PASS" if (pos and sc >= 2.5) else "LEAN" if (pos and sc >= 1.5) else "NO"
    return dict(n=int(len(T)), after=round(float(y.mean()), 1), pct=round(float(y.mean()) / 680, 3), target=round(float((T.res == 1).mean() * 100)), stop=round(float((T.res == -1).mean() * 100)), score=round(sc, 2), per=per, WORD=word)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    import svs8_train2_v1 as H8
    T = pd.DataFrame([r for p in PER for r in period(p)], columns=["p", "tf", "form", "flip", "txt", "side", "d", "rem", "res"]); out = {}; ctl = {}
    for (tf, form, txt, side), g in T[T.flip == 1].groupby(["tf", "form", "txt", "side"]): out[f"{txt}|{side}|{tf}m|{form}"] = cell(g, H8.score)
    for (tf, form, txt, side), g in T[T.flip == -1].groupby(["tf", "form", "txt", "side"]): ctl[f"{txt}|{side}|{tf}m|{form}"] = cell(g, H8.score)
    pooled = {f"{tf}m|{form}|{'as coded' if fl == 1 else 'flipped'}": cell(g, H8.score) for (tf, form, fl), g in T.groupby(["tf", "form", "flip"])}; words = {}
    for k, v in out.items(): words.setdefault(v["WORD"], []).append(k)
    res = dict(tries=len(out), counts={k: len(v) for k, v in words.items()}, PASS=words.get("PASS", []), LEAN=words.get("LEAN", []), flipped_PASS=[k for k, v in ctl.items() if v["WORD"] == "PASS"], pooled=pooled, cells=out, flipped=ctl)
    json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    print("tries", len(out), res["counts"]); print("PASS", res["PASS"]); print("LEAN", res["LEAN"]); print("flipped PASS", res["flipped_PASS"])
    for k, v in pooled.items(): print("POOLED", k, v)
    for k, v in sorted(out.items(), key=lambda kv: -(kv[1].get("score") or -9)): print(k, v.get("n"), v.get("after"), v.get("target"), v.get("stop"), v.get("score"), v.get("per"), v["WORD"], "| flipped:", ctl.get(k, {}).get("after"), ctl.get(k, {}).get("score"))
