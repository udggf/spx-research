"""Cycle 5: the other side of cycle 4. Defined-risk premium SELLING, no margin beyond the wing width: an iron butterfly
(sell the ATM call and put at the bid, buy the call at K+w and the put at K-w at the ask). Real quotes, 5-minute grid.
SPX (tune): w = 10 points (always inside the downloaded strike range, so no range leak). SPY (confirm): w = $1; ENTRY prices only, no outcomes.
Exit: buy back the shorts at the ask, sell the wings at the bid (NaN bid = $0). Result = (credit - debit) as % of the capital at risk (w - credit).
  py -3.14 -X utf8 confluence_v5_ironfly_labels.py tune|confirm"""
import os, sys, numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AN)
import confluence_bench_v1 as B
mode = sys.argv[1]; t0, t1, src = B.PERIOD[mode]; W = 10.0 if src == "spx" else 1.0
F = pd.read_parquet(os.path.join(AN, "confluence_v1_feats.parquet"), columns=["date", "e"]); days = sorted(F[(F.date >= t0) & (F.date <= t1)].date.unique())
rows = []
for i, d in enumerate(days):
    QQ = B.day_quotes(d, src)
    if QQ is None:
        continue
    for e in range(585, 931, 5):
        K = B.atm(QQ, e)
        if K is None or ("C", K + W) not in QQ or ("P", K - W) not in QQ:
            continue
        sc, sp, lc, lp = QQ[("C", K)], QQ[("P", K)], QQ[("C", K + W)], QQ[("P", K - W)]
        t = next((m for m in (e, e + 1, e + 2) if all(m in q.index for q in (sc, sp, lc, lp))), None)
        if t is None:
            continue
        b = lambda q, m: float(np.nan_to_num(q.bid.at[m])); a = lambda q, m: float(q.ask.at[m])
        if not (np.isfinite(a(lc, t)) and np.isfinite(a(lp, t)) and b(sc, t) > 0 and b(sp, t) > 0):
            continue
        credit = b(sc, t) + b(sp, t) - a(lc, t) - a(lp, t); cmid = ((b(sc, t) + a(sc, t)) + (b(sp, t) + a(sp, t)) - (b(lc, t) + a(lc, t)) - (b(lp, t) + a(lp, t))) / 2
        if not (0 < credit < W):
            continue
        rec = dict(date=d, e=e, K=K, credit=credit, cmid=cmid, risk=W - credit)
        if mode == "tune":
            ix = sc.index.intersection(sp.index).intersection(lc.index).intersection(lp.index); ix = ix[ix > t].values
            def close_at(m):
                if not (np.isfinite(a(sc, m)) and np.isfinite(a(sp, m))): return None
                deb = a(sc, m) + a(sp, m) - b(lc, m) - b(lp, m)
                am = lambda q: (b(q, m) + (a(q, m) if np.isfinite(a(q, m)) else b(q, m))) / 2
                return deb, am(sc) + am(sp) - am(lc) - am(lp)
            for H, nm in ((30, "30"), (60, "60"), (400, "close")):
                j = np.searchsorted(ix, min(t + H, 955), side="right") - 1
                if j >= 0:
                    r = close_at(int(ix[j]))
                    if r: rec[f"ret_{nm}"] = (credit - r[0]) / (W - credit) * 100; rec[f"mid_{nm}"] = (cmid - r[1]) / (W - cmid) * 100; rec[f"xm_{nm}"] = int(ix[j])
            # managed version: take half the credit, or stop at a loss of 1x the credit, else out at the close
            for m in ix[ix <= 955]:
                r = close_at(int(m))
                if r is None: continue
                pnl = credit - r[0]
                if pnl >= 0.5 * credit or pnl <= -1.0 * credit or m >= 955 or m == ix[ix <= 955][-1]:
                    rec["ret_mgd"] = pnl / (W - credit) * 100; rec["xm_mgd"] = int(m); break
        rows.append(rec)
    if (i + 1) % 100 == 0:
        print(f"{i + 1}/{len(days)}", flush=True)
O = pd.DataFrame(rows); fn = f"confluence_v5_ironfly_{mode}.parquet"; O.to_parquet(os.path.join(AN, fn), index=False); print("saved", fn, len(O), O.date.nunique(), "days")
if mode == "tune":
    print({c: round(float(O[c].mean()), 2) for c in O.columns if c.startswith(("ret_", "mid_", "credit", "risk"))})
