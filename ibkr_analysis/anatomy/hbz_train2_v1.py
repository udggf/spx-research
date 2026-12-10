#!/usr/bin/env python3
"""PREREG_2026-12-08_hourly-busy-hours-heldout_v1.md: the frozen card's trades on busy hours, 2017-18 and 2 Jan 2024 - 19 Nov 2025. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs8_train2_v1 as H
import svs_train2_v1 as V
import hen_train2_v1 as E
RES = os.path.join(HERE, "hbz_result_v1.json"); CUT = {int(k): v for k, v in json.load(open(os.path.join(HERE, "hbz_cuts_v1.json"))).items()}
SPAN = dict(early=(20170103, 20181231), late=(20240102, 20251119)); SRC = dict(early="early", late="build")


def rv60_of(p, T):
    b = E.bars_of(V.PERIODS[SRC[p]]).reset_index(); days = np.sort(T.d.unique()); b = b[b.di.isin(days)]
    C = b.pivot(index="di", columns="m", values="close").reindex(index=days, columns=range(571, 961)).ffill(axis=1, limit=5).to_numpy(float)
    lr = np.diff(np.log(C), axis=1, prepend=np.nan); lr[:, 0] = np.nan; di = np.searchsorted(days, T.d.to_numpy()); k = T.t.to_numpy() - 571
    return np.array([np.sqrt(np.nansum(lr[i, j - 59:j + 1] ** 2)) for i, j in zip(di, k)])


def cell(x):
    c = x[np.isfinite(x.ITM)]
    return dict(trades=int(len(x)), after_cost=round(float(x.net_c.mean()), 1) if len(x) else None, right_pct=round(float((x.rem > 0).mean() * 100)) if len(x) else None,
                call_n=int(len(c)), call_pct=round(float(c.ITM.mean()), 2) if len(c) else None, call_win_pct=round(float((c.ITM > 0).mean() * 100)) if len(c) else None)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    out = dict(periods={}, years={}); allT = []
    for p in ("early", "late"):
        lo, hi = SPAN[p]; T = pd.read_csv(os.path.join(HERE, "hen_trades_%s_v1.csv" % SRC[p]), usecols=["d", "t", "rem", "ITM"]); T = T[(T.d >= lo) & (T.d <= hi)].reset_index(drop=True)
        v = rv60_of(p, T); T["rv60"] = v; c1 = T.t.map(lambda s: CUT[s][0]).to_numpy(); c2 = T.t.map(lambda s: CUT[s][1]).to_numpy()
        T["third"] = np.where(v > c2, "BUSY", np.where(v < c1, "QUIET", "MID")); T["net_c"] = T.rem - H.COST; T["p"] = p; allT.append(T)
        out["periods"][p] = {th: cell(T[T.third == th]) for th in ("QUIET", "MID", "BUSY")}; out["periods"][p]["ALL"] = cell(T)
        out["periods"][p]["busy_minus_rest"] = round(float(T[T.third == "BUSY"].net_c.mean() - T[T.third != "BUSY"].net_c.mean()), 1) if (T.third == "BUSY").any() and (T.third != "BUSY").any() else None
        print(p, json.dumps(out["periods"][p]))
    A = pd.concat(allT, ignore_index=True); A["y"] = A.d // 10000
    for y, g in A.groupby("y"): out["years"][int(y)] = {th: cell(g[g.third == th]) for th in ("QUIET", "MID", "BUSY")}; print(y, json.dumps(out["years"][int(y)]))
    B = A[A.third == "BUSY"]; n = int(len(B)); sc = H.score(B.net_c.to_numpy(), B.d.to_numpy()); pos = [out["periods"][p]["BUSY"]["after_cost"] for p in ("early", "late")]; dif = [out["periods"][p]["busy_minus_rest"] for p in ("early", "late")]
    both = all(x is not None and x > 0 for x in pos); beat = all(x is not None and x > 0 for x in dif)
    word = "TOO FEW" if n < 20 else "PASS" if (both and beat and sc >= 2.0 and n >= 30) else "LEAN" if (both and sc >= 1.0) else "FAIL"
    out["pooled_busy"] = dict(trades=n, after_cost=round(float(B.net_c.mean()), 1) if n else None, score=round(sc, 2), days=int(B.d.nunique()), by_slot={int(s): cell(g) for s, g in B.groupby("t")}); out["word"] = word
    print(json.dumps(out["pooled_busy"])); print("WORD", word); json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444)
