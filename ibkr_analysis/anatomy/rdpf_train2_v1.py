#!/usr/bin/env python3
"""PREREG_2026-12-08_rsi-down-puts-review-checks_v1.md addition 1: 14:35 slot by Fed-decision day; filed puts by stretch and prior-day VIX. Description. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs8_train2_v1 as H
import re
RES = os.path.join(HERE, "rdpf_result_v1.json")
def st(X): return dict(n=int(len(X)), days=int(X.d.nunique()), mean=round(float(X.ITM.mean()), 2) if len(X) else None, win=round(float((X.ITM > 0).mean() * 100)) if len(X) else None, score=round(H.score(X.ITM.to_numpy(), X.d.to_numpy()), 2) if len(X) >= 20 else None, sum_pct_of_all=None)
if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    T = pd.read_csv(os.path.join(HERE, "rdp_trades_v1.csv")); P = T[np.isfinite(T.ITM)].copy(); tot = float(P.ITM.sum()); src = open(os.path.join(HERE, "s3_scorecard_train2_v1.py")).read(); a = src.index("FOMC = set("); fomc = set(int(x.replace("-", "")) for x in re.findall(r"\d{4}-\d{2}-\d{2}", src[a:src.index('""".split', a)])); assert len(fomc) >= 8; P["fomc"] = P.d.isin(fomc)
    P["stretch"] = np.select([P.d < 20190101, P.d < 20200101, P.d < 20210101, P.d < 20220501, P.d < 20230101, P.d < 20240101, P.d < 20250101, P.d < 20250501], ["2017-18", "2019", "2020", "Jan-Apr 2022", "May-Dec 2022", "2023", "2024", "2025 to April"], "2025 after April")
    def blk(X): o = st(X); o["sum_pct_of_all"] = round(float(X.ITM.sum()) / tot * 100); return o
    out = dict(fomc_calendar_years=sorted({d // 10000 for d in fomc}), slot_1435={"Fed-decision day": blk(P[(P.t == 875) & P.fomc]), "other days": blk(P[(P.t == 875) & ~P.fomc])}, all_slots={"Fed-decision day": blk(P[P.fomc]), "other days": blk(P[~P.fomc])},
               stretch={k: blk(g) for k, g in P.groupby("stretch", sort=False)}, vix={"above 20": blk(P[P.vix > 20]), "20 or below": blk(P[P.vix <= 20]), "no label": blk(P[~np.isfinite(P.vix)])},
               vix_x_inst={"%s, %s" % (i, "above 20" if h else "20 or below"): blk(g) for (i, h), g in P[np.isfinite(P.vix)].assign(h=lambda x: x.vix > 20).groupby(["inst", "h"])}, median_spy_ask=round(float(P.ITM_ask[P.inst == "SPY"].median()), 2))
    for k, v in out.items(): print(k, json.dumps(v))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
