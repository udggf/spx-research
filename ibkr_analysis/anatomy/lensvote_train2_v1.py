#!/usr/bin/env python3
"""PREREG_2026-12-08_lens-short-as-card-vote_v1.md. ONE run. Lens engine from rm_train2_v1; measure / judge / control from wv11_train2_v2.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore lensvote_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rm_train2_v1 as M
import svs_train2_v1 as V
import svs4_train2_v1 as W
import wv11_train2_v2 as WV
RES = os.path.join(HERE, "lensvote_result_v1.json")


def lens_state(X, ls, ss, at):
    """after each 60m bar closes: -1 while a Lens short (same-day form) is open, else 0; and whether a short setup fired on that bar"""
    o, h, l, c = (X[k].to_numpy(float) for k in "ohlc"); t_ = X.t.to_numpy(); last = X["last"].to_numpy(); n = len(X)
    side = 0; stop = t2 = 0.0; tb = -1; st = np.zeros(n, int); fired = np.zeros(n, bool)
    for i in range(n):
        if side != 0 and i > tb:
            if side == 1:
                if l[i] <= stop or h[i] >= t2: side = 0
            else:
                if h[i] >= stop or l[i] <= t2: side = 0
        can = not (t_[i] > M.LAST_ENTRY or last[i])
        for want, sg in ((1, ls[i]), (-1, ss[i])):
            if sg and side != want and can and np.isfinite(at[i]):
                side = want; ent = c[i]; risk = 1.5 * at[i]; stop = ent - want * risk; t2 = ent + want * 3.0 * risk; tb = i
                if want == -1: fired[i] = True
                break
        if last[i]: side = 0
        st[i] = -1 if side == -1 else 0
    return st, fired


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    keys, vals, fire = [], [], []
    for series in (("early", "check"), ("build",)):
        B = M.minute_series(series); X = M.resample(B, 60); ls, ss, at = M.sig_B(X, M.htf_bias(B, X)); st, fd = lens_state(X, ls, ss, at)
        keys.append(X.di.to_numpy().astype(np.int64) * 1000 + X.t.to_numpy()); vals.append(st); fire.append(fd)
    key = np.concatenate(keys); o_ = np.argsort(key, kind="stable"); key, val, fir = key[o_], np.concatenate(vals)[o_], np.concatenate(fire)[o_]
    R = pd.concat([WV.period(p) for p in WV.PER], ignore_index=True)
    q = R.d.to_numpy().astype(np.int64) * 1000 + R.t.to_numpy(); i = np.searchsorted(key, q, side="right") - 1
    same = (i >= 0) & (key[np.maximum(i, 0)] // 1000 == R.d.to_numpy())
    R["LS"] = np.where(same, val[np.maximum(i, 0)], 0); R["LF"] = np.where(same & fir[np.maximum(i, 0)], -1, 0)
    Rb = R[R.busy]
    def judge(col, side):
        b = WV.cell(Rb[Rb[col] == side], side); valid = b.get("score", 0) >= 2.5 and b.get("wrong_years", 9) <= 1
        ad = WV.cell(Rb[(Rb[col] == side) & (np.sign(Rb.net) != side)], side); adds = ad.get("score", 0) >= 1.5 and ad.get("exc", 0) > 0
        return dict(WORD="CANDIDATE" if (valid and adds) else "VALID, DOES NOT ADD" if valid else "NOT VALID", busy=b, busy_where_card_does_not_agree=ad, all_hours=WV.cell(R[R[col] == side], side))
    ctl = dict(N1_up=judge("N1", 1), N2_down=judge("N2", -1)); void = not (ctl["N2_down"]["WORD"] != "NOT VALID" and ctl["N1_up"]["all_hours"].get("score", 0) >= 2.5)
    out = {"Lens short open|down": judge("LS", -1), "Lens short fired on that bar|down (shown)": judge("LF", -1)}
    both = Rb[(Rb.LS == -1) & (Rb.N2 == -1)]; only = Rb[(Rb.LS == -1) & (Rb.N2 != -1)]
    res = dict(VOID=void, rows=int(len(R)), busy_rows=int(len(Rb)), days_with_vote=int(R[R.LS == -1].d.nunique()), controls=ctl, votes=out,
               split_vs_RSI_down=dict(with_RSI_down=WV.cell(both, -1), without_RSI_down=WV.cell(only, -1)), words={k: v["WORD"] for k, v in out.items()})
    json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    print("VOID", void, "rows", len(R), "busy", len(Rb), "days with vote", res["days_with_vote"])
    for k, v in {**{"CTL " + a: b for a, b in ctl.items()}, **out}.items():
        print(k, v["WORD"])
        for kk in ("busy", "busy_where_card_does_not_agree", "all_hours"): print("   ", kk, {a: b for a, b in v[kk].items() if a != "years"}, " ".join(f"{y}:{m:+.0f}({n_})" for y, (n_, m) in v[kk].get("years", {}).items()) if kk == "busy" else "")
    print("split vs RSI-down (busy):", {k: {a: b for a, b in v.items() if a != "years"} for k, v in res["split_vs_RSI_down"].items()})
