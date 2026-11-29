"""Location-gate check on the owner's real entries (PREREG_2026-11-29_location-gate-470_v1.md). Reuses Antigravity's Check 7 flag code.
py -3.14 -X utf8 location_gate_470_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AN)
import ag_nison_recheck_v1 as AG
core = AG.core
store = core.UnifiedSpyStore()


def point_outcomes(d, t):                                   # copied from ag_nison_recheck_v1.main (causal)
    cur = store.BY[d]; m_col = cur[:, 0].astype(int); c_col = cur[:, 4]
    idx0 = np.searchsorted(m_col, t - 1)
    if idx0 >= len(m_col) or m_col[idx0] != t - 1: return None
    p0 = float(c_col[idx0]); j = np.searchsorted(m_col, t + 59, side="right") - 1
    D40 = AG.get_finished_40(store, d, t, 390, 90); d_mid = float(np.mean(D40[-20:, 4])) if D40 is not None else p0
    return dict(px=p0, r60=(float(c_col[j]) / p0 - 1) * 100, d_bull=int(D40[-1, 4] > d_mid) if D40 is not None else 1)


cache = {}
def np_state(d, t, sgn):                                    # Antigravity's Check 7 block, verbatim logic
    oc = point_outcomes(d, t)
    if oc is None or d not in store.di: return None, None
    lows1h, highs1h, atr1h = AG.build_htf_levels(store, d, t); px = oc["px"]; nb_, nr_ = False, False
    for _, _, tag in AG.TFS_6:
        A40, sigs = AG.detect_cached(cache, store, d, t, tag)
        if A40 is None: continue
        nb = len(A40)
        for s in sigs:
            if s.bar_index < nb - 3 or not s.context_satisfied or s.direction not in ("bullish", "bearish"): continue
            if tag in ("5m", "15m", "1h") and AG.is_nison_proper_confirmed(A40, s):
                if s.direction == "bullish" and (oc["d_bull"] == 1 or AG.at_owner_level(px, "bullish", lows1h, highs1h, atr1h, 0.5)): nb_ = True
                elif s.direction == "bearish" and (oc["d_bull"] == 0 or AG.at_owner_level(px, "bearish", lows1h, highs1h, atr1h, 0.5)): nr_ = True
    for tag_s in ("5m", "15m"):
        As, _ = AG.detect_cached(cache, store, d, t, tag_s)
        if As is not None:
            b = As[-1]; rg_ = max(b[2] - b[3], 1e-9)
            if (b[4] > b[1] or (min(b[1], b[4]) - b[3]) / rg_ >= 0.35) and any(b[3] < lv < b[4] for lv in lows1h): nb_ = True
            if (b[4] < b[1] or (b[2] - max(b[1], b[4])) / rg_ >= 0.35) and any(b[4] < hv < b[2] for hv in highs1h): nr_ = True
    mine, opp = (nb_, nr_) if sgn > 0 else (nr_, nb_)
    st = "agrees" if mine and not opp else "disagrees" if opp and not mine else "none_or_mixed"
    return st, sgn * oc["r60"]


def table(df, title):
    print(f"\n=== {title}: n={len(df)}, days={df.date.nunique()}")
    for s in ("agrees", "disagrees", "none_or_mixed"):
        g = df[df.st == s]; print(f"  {s:14s} n={len(g):4d}  right way {g.win.mean():6.1%}  mean {g.r.mean():+.3f}%" if len(g) else f"  {s:14s} n=0")
    a = df[df.st != "none_or_mixed"]; b = df[df.st == "none_or_mixed"]
    diff = a.win.mean() - b.win.mean(); print(f"  ACTIVE n={len(a)} {a.win.mean():.1%} vs INACTIVE n={len(b)} {b.win.mean():.1%}  diff {100 * diff:+.1f} pts")
    rg = np.random.default_rng(20261129); act = (df.st != "none_or_mixed").values; w = df.win.values
    perm = np.array([w[p].mean() - w[~p].mean() for p in (rg.permutation(act) for _ in range(10000))]); pv = (perm >= diff).mean()
    days = df.date.unique(); g = {d: df.index[df.date == d].values for d in days}; boots = []
    for _ in range(5000):
        ix = np.concatenate([g[d] for d in rg.choice(days, len(days))]); s = df.loc[ix]
        aa, bb = s[s.st != "none_or_mixed"], s[s.st == "none_or_mixed"]
        if len(aa) and len(bb): boots.append(aa.win.mean() - bb.win.mean())
    print(f"  permutation p (one-sided) {pv:.3f} | day-bootstrap P(diff > 0) {np.mean(np.array(boots) > 0):.1%}")
    return diff, pv, a, b


# (A) reproduction on Antigravity's own Check 7 rows
C7 = pd.read_csv(os.path.join(AN, "ag_nison_alongside_v1.csv"))
fs = C7[C7.src.isin(["desk", "spx"]) & (~C7.edited)]
print("Antigravity's numbers (full-screen, ex-edited):", {s: (int((fs.np_state == s).sum()), round(fs[fs.np_state == s].spy_win.mean() * 100, 1)) for s in ("agrees", "disagrees", "none_or_mixed")})

# (B) the owner's real US-hours entries from the 470 set (dates / minute / direction only)
cs = open(os.path.join(AN, "candle_shape_copy_v1.py"), encoding="utf8").read()
G = {"__file__": os.path.join(AN, "x.py"), "__name__": "x"}
exec(cs.split("# ---- examples")[0], G); exec(cs.split("# ---- examples")[1].split("S, F = [], []")[0], G)
E = G["E"]; R = E[E.src != "desk"].reset_index(drop=True)
rows = []
for r in R.itertuples():
    st, rr = np_state(r.date, int(r.t), 1 if r.y == 1 else -1)
    if st is not None and np.isfinite(rr): rows.append(dict(date=r.date, t=int(r.t), st=st, r=rr, win=float(rr > 0)))
B = pd.DataFrame(rows)
diff, pv, a, b = table(B, "REAL ENTRIES (the test)")
ok = diff >= 0.10 and pv < 0.05 and all(B[B.st == s].win.mean() > b.win.mean() for s in ("agrees", "disagrees"))
print("\nRESULT:", "PASS" if ok else "FAIL", f"(flag active on {len(a) / len(B):.0%} of entries)")
B["year"] = B.date.str[:4]
for y, g in B.groupby("year"):
    aa, bb = g[g.st != "none_or_mixed"], g[g.st == "none_or_mixed"]
    print(f"  {y}: active n={len(aa)} {aa.win.mean() if len(aa) else float('nan'):.0%} | inactive n={len(bb)} {bb.win.mean() if len(bb) else float('nan'):.0%}")
