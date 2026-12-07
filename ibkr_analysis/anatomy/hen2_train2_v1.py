#!/usr/bin/env python3
"""PREREG_2026-12-08_hourly-entry-bid-then-buy_v1.md: bid 0.03% under for t+1..t+5, else buy at the close of t+6. Shares, three periods. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import hen_train2_v1 as E
import svs_train2_v1 as V
import svs8_train2_v1 as H
RES = os.path.join(HERE, "hen2_result_v1.json")
if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"; out = {}; ok = True
    for k, args in V.PERIODS.items():
        T = pd.read_csv(os.path.join(HERE, "hen_trades_%s_v1.csv" % k)); B = E.bars_of(args); d, t = T.d.to_numpy(), T.t.to_numpy(int)
        at = lambda col, mm: B[col].reindex(pd.MultiIndex.from_arrays([d, mm])).to_numpy(float)   # noqa: E731
        c0, c6, cx = at("close", t), at("close", t + 6), at("close", t + 61); f = (T.B_m > 0).to_numpy(); late = (cx / c6 - 1.0) * 68000.0
        assert np.allclose(T.B_rem[f], (cx[f] / (c0[f] * (1 - 0.0003)) - 1.0) * 68000.0, atol=1e-6), "parity with the entry test failed"
        new = np.where(f, T.B_rem, late) - H.COST; old = T.rem.to_numpy() - H.COST; g = np.isfinite(new); up = T.rem.to_numpy() > 0
        o = dict(n=int(len(T)), priced=int(g.sum()), at_once=round(float(old[g].mean()), 1), bid_then_buy=round(float(new[g].mean()), 1), diff=round(float((new - old)[g].mean()), 1), filled_pct=round(float(f.mean() * 100)),
                 filled_gain=round(float((new - old)[f & g].mean()), 1), unfilled_cost=round(float((new - old)[~f & g].mean()), 1), diff_up_hours=round(float((new - old)[g & up].mean()), 1), diff_down_hours=round(float((new - old)[g & ~up].mean()), 1),
                 money_a_year=[round(float(old[g].sum() / H.YEARS[k])), round(float(new[g].sum() / H.YEARS[k]))])
        ok &= o["diff"] >= 2.0; out[k] = o; print(k, json.dumps(o))
    out["READING"] = "BID THEN BUY WINS" if ok else "BUY AT ONCE STAYS"; json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444); print(out["READING"])
