"""Cycle 4: the SIZE of the move against the option's price. Real long-straddle outcomes (buy the ATM call and put at the ask, sell both at the bid)
on the 5-minute grid. tune = SPX quotes 2024-01-02..2025-10-31 (outcomes); confirm = SPY quotes (ENTRY prices only, no outcomes).
  py -3.14 -X utf8 confluence_v4_straddle_labels.py tune|confirm"""
import os, sys, numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AN)
import confluence_bench_v1 as B
mode = sys.argv[1]; t0, t1, src = B.PERIOD[mode]
F = pd.read_parquet(os.path.join(AN, "confluence_v1_feats.parquet"), columns=["date", "e"]); days = sorted(F[(F.date >= t0) & (F.date <= t1)].date.unique())
rows = []
for i, d in enumerate(days):
    QQ = B.day_quotes(d, src)
    if QQ is None:
        continue
    for e in range(585, 931, 5):
        K = B.atm(QQ, e)
        if K is None:
            continue
        qc, qp = QQ[("C", K)], QQ[("P", K)]
        t = next((m for m in (e, e + 1, e + 2) if m in qc.index and m in qp.index and qc.ask.at[m] > 0 and qp.ask.at[m] > 0), None)
        if t is None:
            continue
        cost = float(qc.ask.at[t] + qp.ask.at[t]); mid0 = cost / 2 + float(np.nan_to_num(qc.bid.at[t]) + np.nan_to_num(qp.bid.at[t])) / 2
        rec = dict(date=d, e=e, K=K, cost=cost, mid0=mid0)
        if mode == "tune":
            ix = qc.index.intersection(qp.index); ix = ix[ix > t]
            if len(ix):
                vb = np.nan_to_num(qc.bid.reindex(ix).to_numpy()) + np.nan_to_num(qp.bid.reindex(ix).to_numpy())
                va = qc.ask.reindex(ix).to_numpy() + qp.ask.reindex(ix).to_numpy(); vm = (vb + np.where(np.isfinite(va), va, vb)) / 2
                for H in (15, 30, 60, 400):
                    j = np.searchsorted(ix.values, min(t + H, 955), side="right") - 1
                    if j >= 0:
                        nm = "close" if H == 400 else str(H); rec[f"ret_{nm}"] = (vb[j] / cost - 1) * 100; rec[f"mid_{nm}"] = (vm[j] / mid0 - 1) * 100; rec[f"xm_{nm}"] = int(ix.values[j])
                # take-profit version: out at +15% (bid) within 60 min, else at 60 min
                w = ix.values <= min(t + 60, 955); r = vb[w] / cost - 1; hit = np.nonzero(r >= 0.15)[0]
                if w.any():
                    j = hit[0] if len(hit) else np.nonzero(w)[0][-1]; rec["ret_tp15"] = (vb[j] / cost - 1) * 100; rec["xm_tp15"] = int(ix.values[j])
        rows.append(rec)
    if (i + 1) % 100 == 0:
        print(f"{i + 1}/{len(days)}", flush=True)
O = pd.DataFrame(rows); fn = f"confluence_v4_straddle_{mode}.parquet"; O.to_parquet(os.path.join(AN, fn), index=False); print("saved", fn, len(O), O.date.nunique(), "days")
if mode == "tune":
    print({c: round(float(O[c].mean()), 2) for c in O.columns if c.startswith(("ret_", "mid_"))})
