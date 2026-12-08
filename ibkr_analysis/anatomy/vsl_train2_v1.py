#!/usr/bin/env python3
"""PREREG_2026-12-08_do-vote-scores-last_v1.md: per-vote next-hour result by year in busy hours; carry-over; VIX split. Description. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
import hbr_train2_v1 as R
RES = os.path.join(HERE, "vsl_result_v1.json"); SRC = ("early", "check", "build"); SPAN = dict(early=(20170103, 20181231), check=(20190102, 20201222), build=(20220110, 20251119)); YRS = (2017, 2018, 2019, 2020, 2022, 2023, 2024, 2025)

if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    rows = []
    for p in SRC:
        D, F, Vd = H.load(*V.PERIODS[p]); D = D.copy()
        for k in H.ALL: D["v_" + k] = np.asarray(Vd[k]).astype(int)
        lo, hi = SPAN[p]; D = D[(D.d >= lo) & (D.d <= hi)].reset_index(drop=True); rv = B.rv60_of(p, D); D = D[(rv > D.t.map(lambda s: B.CUT[s][1]).to_numpy()) & np.isfinite(D.exc.to_numpy())].reset_index(drop=True); rows.append(D)
    A = pd.concat(rows, ignore_index=True); HO.refuse(A.d.to_numpy(), "vote scores last"); A["y"] = A.d // 10000
    vx = pd.read_csv(os.path.join(os.path.expanduser("~"), "mm", "in", "cboe_vix_daily_pre20251103.csv")); vx.columns = [c.lower() for c in vx.columns]; vx["di"] = R.di_of(vx["date"]); vx = vx.sort_values("di"); A["vix"] = R.prior_flag(A.d.to_numpy(), vx.di.to_numpy(), vx.close.to_numpy(float))
    sides = {}
    for k in H.ALL:
        for nm, st, sg in (("up", 1, 1.0), ("down", -1, -1.0)):
            S = A[A["v_" + k] == st]
            if len(S) >= 20: sides["%s %s" % (k, nm)] = S.assign(x=S.exc * sg)
    out = dict(busy_rows=int(len(A)), sides={}, pairs=[], regime={}); TAB = {}
    for nm, S in sides.items():
        yr = {y: (int((S.y == y).sum()), round(float(S.x[S.y == y].mean()), 1) if (S.y == y).any() else None) for y in YRS}; cnt = [y for y in YRS if yr[y][0] >= 10]; right = sum(yr[y][1] > 0 for y in cnt)
        tag = "LASTING" if len(cnt) >= 6 and right >= len(cnt) - 1 else "FLIPS" if len(cnt) - right >= 3 else "-"; TAB[nm] = yr
        out["sides"][nm] = dict(n=int(len(S)), mean=round(float(S.x.mean()), 1), years=yr, counted=len(cnt), right=int(right), tag=tag); print("%-42s n %4d mean %+6.1f right %d/%d %-7s %s" % (nm, len(S), S.x.mean(), right, len(cnt), tag, [yr[y] for y in YRS]))
    def carry(look):
        res = []; 
        for i in range(look, len(YRS)):
            y1 = YRS[i]; prev = YRS[i - look:i]; a, b, w, fo, av = [], [], [], [], []
            for nm, S in sides.items():
                P = S[S.y.isin(prev)]; N = S[S.y == y1]
                if len(P) >= 10 * look and len(N) >= 10:
                    a.append(P.x.mean()); b.append(N.x.mean()); (fo if P.x.mean() > 0 else av).append(N.x.to_numpy())
            f = np.concatenate(fo) if fo else np.array([]); v = np.concatenate(av) if av else np.array([])
            res.append(dict(pair="%s>%d" % ("+".join(map(str, prev)), y1), sides=len(a), rank_corr=round(float(spearmanr(a, b)[0]), 2) if len(a) >= 4 else None, follow=(int(len(f)), round(float(f.mean()), 1) if len(f) else None), avoid=(int(len(v)), round(float(v.mean()), 1) if len(v) else None), _f=f, _v=v))
        F = np.concatenate([r["_f"] for r in res]); Vv = np.concatenate([r["_v"] for r in res]); wins = sum(1 for r in res if r["follow"][1] is not None and r["avoid"][1] is not None and r["follow"][1] > r["avoid"][1]); both = sum(1 for r in res if r["follow"][1] is not None and r["avoid"][1] is not None)
        for r in res: r.pop("_f"); r.pop("_v")
        return dict(pairs=res, mean_rank_corr=round(float(np.mean([r["rank_corr"] for r in res if r["rank_corr"] is not None])), 2), follow=(int(len(F)), round(float(F.mean()), 1)), avoid=(int(len(Vv)), round(float(Vv.mean()), 1) if len(Vv) else None), follow_wins=wins, pairs_with_both=both)
    for look in (1, 2):
        c = carry(look); out["carry_%d" % look] = c; print("CARRY look-back", look, "| mean rank corr", c["mean_rank_corr"], "| follow", c["follow"], "avoid", c["avoid"], "| follow wins", c["follow_wins"], "of", c["pairs_with_both"])
        for r in c["pairs"]: print("   ", r)
    c = out["carry_1"]; d = (c["follow"][1] - c["avoid"][1]) if c["avoid"][1] is not None else None; out["verdict"] = "SCORES CARRY OVER" if d is not None and d >= 20 and c["follow_wins"] >= 5 else "LAST YEAR DOES NOT TELL"; print("VERDICT", out["verdict"], "diff", d)
    for nm, S in sides.items():
        S = S[np.isfinite(S.vix)]; o = {}
        for blk, m in (("2017-20", S.y <= 2020), ("2022-25", S.y >= 2022)):
            hi = S[m & (S.vix > 20)]; lo = S[m & (S.vix <= 20)]; o[blk] = dict(hi=(int(len(hi)), round(float(hi.x.mean()), 1) if len(hi) else None), lo=(int(len(lo)), round(float(lo.x.mean()), 1) if len(lo) else None))
        def kind(b):
            h, l = b["hi"][1], b["lo"][1]
            if h is None or l is None or b["hi"][0] < 10 or b["lo"][0] < 10: return None
            if h > 0 and l < h / 3: return "fear"
            if l > 0 and h < l / 3: return "calm"
            return "-"
        ks = [kind(o[b]) for b in o]; o["tag"] = ("REGIME VOTE (%s)" % ks[0]) if ks[0] in ("fear", "calm") and ks[0] == ks[1] else "-"; out["regime"][nm] = o; print("VIX %-42s %s %s" % (nm, {b: (o[b]["hi"], o[b]["lo"]) for b in ("2017-20", "2022-25")}, o["tag"]))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
