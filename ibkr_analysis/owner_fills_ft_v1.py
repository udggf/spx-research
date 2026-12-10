"""His ~900 real fills graded two ways (Fable's free check, 6 Dec 2026): first touch at +-1 U from the fill, and his own exit rules. LOCAL ONLY:
his records never leave this laptop; only aggregates are printed. Entry price = SPY close of the fill minute (after the fill, fair).
py -3 -I -X utf8 owner_fills_ft_v1.py"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "owner_entry_edge_v2.py"), encoding="utf8").read()
exec(src[:src.index("def mv")])                                    # the audited loaders: M (SPY 1m, minute = clock start), T (rec, t, dr, quick, pnl, date, em)
M = M[(M.minute >= 570) & (M.minute < 960)].sort_values(["date", "minute"])
DAYS = {d: g.reset_index(drop=True) for d, g in M.groupby("date")}; DL = sorted(DAYS)
ALLC = M["close"].to_numpy(); KEY = {(d, mm): k for k, (d, mm) in enumerate(zip(M["date"], M["minute"]))}
s_ = pd.Series(ALLC); MID = s_.rolling(20, min_periods=20).mean().to_numpy(); SD = s_.rolling(20, min_periods=20).std(ddof=0).to_numpy()


def u_at(d, em):
    """Mean range of the completed 5m candles of the day before the fill (>= 3), else the previous day's mean 5m range."""
    g = DAYS[d]; b = g[g.minute < em - ((em - 570) % 5)]
    q = ((b.minute - 570) // 5); r = b.groupby(q).agg(h=("high", "max"), l=("low", "min"), n=("close", "size")); r = r[r.n == 5]
    if len(r) >= 3: return float((r.h - r.l).mean())
    i = DL.index(d)
    if i == 0: return np.nan
    p = DAYS[DL[i - 1]]; q = ((p.minute - 570) // 5); r = p.groupby(q).agg(h=("high", "max"), l=("low", "min")); return float((r.h - r.l).mean())


def swing_level(d, em, side, u):
    """Last confirmed 5m swing low (call) / high (put) before the fill, zigzag with minimum reversal u (the engine's rule)."""
    g = DAYS[d]; b = g[g.minute < em - ((em - 570) % 5)]; q = ((b.minute - 570) // 5)
    K = b.groupby(q).agg(h=("high", "max"), l=("low", "min")).to_numpy(); sw, dirn, eh, el = [], 0, None, None
    for h, l in K:
        if dirn == 0:
            eh = h if eh is None else max(eh, h); el = l if el is None else min(el, l)
            if eh - l >= u: sw.append(("H", eh)); dirn, el = -1, l
            elif h - el >= u: sw.append(("L", el)); dirn, eh = 1, h
        elif dirn == 1:
            if h > eh: eh = h
            elif eh - l >= u: sw.append(("H", eh)); dirn, el = -1, l
        else:
            if l < el: el = l
            elif h - el >= u: sw.append(("L", el)); dirn, eh = 1, h
    s = [x[1] for x in sw if x[0] == ("L" if side > 0 else "H")]; return s[-1] if s else None


def grade(d, em, side):
    if d not in DAYS: return None
    g = DAYS[d]; row = g[g.minute == em]
    if row.empty: return None
    e = float(row.close.iloc[0]); u = u_at(d, em)
    if not np.isfinite(u) or u <= 0: return None
    after = g[g.minute > em].reset_index(drop=True)
    if after.empty: return None
    up, dn = e + u, e - u; ft = 0
    for r in after.itertuples():
        a, b = r.high >= up, r.low <= dn
        if a and b: ft = 0; break
        if a or b: ft = 1 if (a == (side > 0)) else -1; break
    lvl = swing_level(d, em, side, u); o, h, l, c, mn = [after[x].to_numpy() for x in ("open", "high", "low", "close", "minute")]
    against = lambda k: side * (c[k] - o[k]) < 0
    solid = lambda k: against(k) and (((h[k] - max(o[k], c[k])) if side < 0 else (min(o[k], c[k]) - l[k])) < abs(c[k] - o[k]))
    def eng(k):
        if k < 1: return False
        return against(k) and side * (c[k - 1] - o[k - 1]) > 0 and max(o[k], c[k]) >= max(o[k - 1], c[k - 1]) and min(o[k], c[k]) <= min(o[k - 1], c[k - 1]) and abs(c[k] - o[k]) >= 2 * abs(c[k - 1] - o[k - 1])
    pct = None
    for k in range(len(after)):
        kk = KEY.get((d, int(mn[k]))); up_b = MID[kk] + 2 * SD[kk] if kk is not None else np.nan; dn_b = MID[kk] - 2 * SD[kk] if kk is not None else np.nan
        why = None
        if side * (c[k] - e) > 0:
            if (side > 0 and h[k] >= up_b) or (side < 0 and l[k] <= dn_b): why = "tp"
            elif (k >= 1 and against(k) and against(k - 1)) or eng(k): why = "rev"
        else:
            if (k >= 2 and solid(k) and solid(k - 1) and solid(k - 2)) or eng(k): why = "cut"
            elif lvl is not None and (int(mn[k]) - 570) % 5 == 4 and side * (c[k] - lvl) < 0: why = "swing"
        if why is None and k == len(after) - 1: why = "close"
        if why:
            px = o[k + 1] if k + 1 < len(after) else c[k]; pct = float(side * (px / e - 1) * 100); break
    return ft, pct


rows = []
for r in T.itertuples():
    out = grade(r.date, int(r.em), int(r.dr))
    if out: rows.append(dict(rec=r.rec, date=r.date, quick=r.quick, ft=out[0], pct=out[1]))
G = pd.DataFrame(rows)
for rec, g in [("all", G)] + list(G.groupby("rec")):
    rs = g[g.ft != 0]
    print(f"{rec:7s} trades {len(g):4d} | first touch his way {(rs.ft > 0).mean() * 100:5.1f}% of {len(rs)} resolved | his exits: mean {g.pct.mean():+.3f}% SPY, "
          f"winners {(g.pct > 0).mean() * 100:4.1f}%, total {g.pct.sum():+.2f}%")
for y, g in G.groupby(G.date.str[:4]):
    rs = g[g.ft != 0]; print(f"  {y}: n {len(g)}, first touch {(rs.ft > 0).mean() * 100:.1f}%, his-exit mean {g.pct.mean():+.3f}%")
