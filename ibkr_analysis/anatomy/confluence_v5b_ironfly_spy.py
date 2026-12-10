"""Cycle 5b: defined-risk premium selling on the FULL SPY same-day chain (no strike-range leak; the SPX file only holds strikes near the day's range).
Iron butterfly: sell the ATM call and put at the bid, buy wings at K +- W at the ask. W = the straddle's mid price rounded to $1 ("wide", wings at
the break-evens) or half of it ("narrow"). Exit: buy the shorts back at the ask, sell the wings at the bid. A missing bid is valued at intrinsic
(so $0 only when out of the money); a missing ask at intrinsic + $0.10. Result = % of the capital at risk (W - credit); it can never be below -100%.
Halves: STRUCT-TUNE = 2025-11-03..2026-04-30, STRUCT-CONFIRM = 2026-05-01..2026-10-30 (saved to separate files; the second is not read until a rule is frozen).
  py -3.14 -X utf8 confluence_v5b_ironfly_spy.py"""
import os, sys, numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AN)
import confluence_bench_v1 as B
S = pd.read_parquet(os.path.join(AN, "ag_colab_chart_encoder_v1", "upload_to_colab", "spy_1m_clean_2016_2026.parquet"), columns=["date", "m", "c"])
S = S[(S.date >= "2025-11-03") & (S.date <= "2026-10-30")]; CL = {d: dict(zip(g.m.astype(int), g.c.astype(float))) for d, g in S.groupby("date")}
days = sorted(CL); rows = []
for i, d in enumerate(days):
    QQ = B.day_quotes(d, "spy")
    if QQ is None:
        continue
    px = CL[d]
    def val(right, K, m, side):          # side "bid" (what we receive when selling) or "ask" (what we pay)
        q = QQ[(right, K)]; s = px.get(m - 1, np.nan); intr = max(s - K, 0.0) if right == "C" else max(K - s, 0.0)
        if m not in q.index:
            return np.nan
        v = q.bid.at[m] if side == "bid" else q.ask.at[m]
        if np.isfinite(v) and v > 0:
            return float(v)
        return intr if side == "bid" else intr + 0.10
    for e in range(585, 931, 5):
        K = B.atm(QQ, e)
        if K is None:
            continue
        t = next((m for m in (e, e + 1, e + 2) if m in QQ[("C", K)].index and m in QQ[("P", K)].index), None)
        if t is None:
            continue
        sb = val("C", K, t, "bid") + val("P", K, t, "bid"); sa = val("C", K, t, "ask") + val("P", K, t, "ask"); smid = (sb + sa) / 2
        for nm, W in (("wide", max(1.0, round(smid))), ("narrow", max(1.0, round(smid / 2)))):
            if ("C", K + W) not in QQ or ("P", K - W) not in QQ or t not in QQ[("C", K + W)].index or t not in QQ[("P", K - W)].index:
                continue
            wa = val("C", K + W, t, "ask") + val("P", K - W, t, "ask"); credit = sb - wa
            if not (np.isfinite(credit) and 0.02 < credit < W):
                continue
            rec = dict(date=d, e=e, K=K, kind=nm, W=W, strad=smid, credit=credit, risk=W - credit)
            ix = QQ[("C", K)].index.intersection(QQ[("P", K)].index).intersection(QQ[("C", K + W)].index).intersection(QQ[("P", K - W)].index); ix = ix[ix > t].values
            def pnl_at(m):
                deb = val("C", K, m, "ask") + val("P", K, m, "ask") - val("C", K + W, m, "bid") - val("P", K - W, m, "bid")
                return credit - min(max(deb, 0.0), W) if np.isfinite(deb) else np.nan
            for H, tag in ((60, "60"), (400, "close")):
                j = np.searchsorted(ix, min(t + H, 955), side="right") - 1
                if j >= 0:
                    p = pnl_at(int(ix[j])); rec[f"ret_{tag}"] = p / (W - credit) * 100; rec[f"xm_{tag}"] = int(ix[j])
            lim = ix[ix <= 955]
            for m in lim:
                p = pnl_at(int(m))
                if not np.isfinite(p): continue
                if p >= 0.5 * credit or p <= -1.0 * credit or m == lim[-1]:
                    rec["ret_mgd"] = p / (W - credit) * 100; rec["xm_mgd"] = int(m); break
            rows.append(rec)
    if (i + 1) % 50 == 0:
        print(f"{i + 1}/{len(days)}", flush=True)
O = pd.DataFrame(rows); A = O[O.date <= "2026-04-30"]; Bh = O[O.date > "2026-04-30"]
A.to_parquet(os.path.join(AN, "confluence_v5b_ironfly_spy_TUNE.parquet"), index=False); Bh.to_parquet(os.path.join(AN, "confluence_v5b_ironfly_spy_CONFIRM_unread.parquet"), index=False)
print("saved", len(A), "tune rows /", A.date.nunique(), "days;", len(Bh), "confirm rows (not read)")
for k, g in A.groupby("kind"):
    print(k, {c: round(float(g[c].mean()), 2) for c in ("W", "credit", "risk", "ret_60", "ret_close", "ret_mgd")}, "min ret", round(float(g[["ret_60", "ret_close", "ret_mgd"]].min().min()), 1))
