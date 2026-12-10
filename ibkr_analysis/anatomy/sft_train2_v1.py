#!/usr/bin/env python3
"""PREREG_2026-12-07_scorecard-follow-through-gate_v1.md: the frozen S3 card traded once a day (first 2+ signal), held to 15:55, with six fixed gates.
Build 10 Jan 2022 - 19 Nov 2025; gates kept by a written rule; frozen; check on 2 Jan 2019 - 22 Dec 2020 in the same run. The votes come from
s3_scorecard_train2_v1.py unchanged (its functions are executed as written). Writes sft_result_v1.json (one read).
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sft_train2_v1.py"""
import glob, json, math, os, sys
import numpy as np, pandas as pd
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
assert os.environ.get("HOLDOUT_READ") != "1", "this script reads no reserved day"            # amendment 1
src = open(os.path.join(HERE, "s3_scorecard_train2_v1.py")).read().split('\nif MODE == "build":')[0]
sys.argv = [os.path.join(HERE, "s3_scorecard_train2_v1.py"), "sft"]; G = {"__file__": os.path.join(HERE, "s3_scorecard_train2_v1.py"), "__name__": "s3"}; exec(compile(src, "s3", "exec"), G)
H = G["H"]; MM = G["MM"]; COST = 9.0; kept_votes = json.load(open(os.path.join(HERE, "s3_frozen.json")))["kept"]; GATES = ["A", "B", "C", "D", "E", "F"]


def load_other(tk, m0, m1, d_lo, d_hi):
    fs = [f for f in sorted(glob.glob(MM + "/in/moomoo/1m/%s/*.parquet" % tk)) if m0 <= os.path.basename(f)[:7] <= m1]
    raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "close"]) for f in fs], ignore_index=True)
    ts = pd.to_datetime(raw["time_key"].astype(str)); raw["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int64)
    raw = raw[(raw["di"] >= d_lo) & (raw["di"] <= d_hi) & (raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["di", "m"]).sort_values(["di", "m"]); H.refuse(raw["di"].to_numpy(), "SFT %s bars" % tk)
    return raw[raw["m"] == 571].set_index("di")["open"].to_dict(), raw.set_index(["di", "m"])["close"].to_dict()


def trades(lo, hi, m0, m1, blo):
    dt, tm, X, X1 = G["rows_of"](G["OLD"], lo, hi, True); bars = G["load_bars"](m0, m1, blo, hi)
    V, F = G["compute"](dt, tm, X, X1, bars); side, size = G["score_of"](V, kept_votes)
    dd = bars.groupby("di", sort=True).agg(h=("high", "max"), l=("low", "min")).reset_index(); Hh, Ll, days = dd["h"].to_numpy(), dd["l"].to_numpy(), dd["di"].to_numpy(); rg = Hh - Ll; contr = {}
    r2 = np.full(len(dd), np.nan); r3 = np.full(len(dd), np.nan)                          # the breakout vote's contraction day, copied from s3 compute()
    for i in range(2, len(dd)):
        r2[i] = max(Hh[i - 1:i + 1]) - min(Ll[i - 1:i + 1]); r3[i] = max(Hh[i - 2:i + 1]) - min(Ll[i - 2:i + 1])
    for i in range(24, len(dd)):
        if (pd.Timestamp(str(days[i])) - pd.Timestamp(str(days[i - 24]))).days > 60: continue
        pv = i - 1; contr[int(days[i])] = bool(rg[pv] < rg[pv - 3:pv].min() or rg[pv] < rg[pv - 6:pv].min() or r2[pv] < np.nanmin(r2[pv - 20:pv]) or r3[pv] < np.nanmin(r3[pv - 20:pv]))
    oth = {tk: load_other(tk, m0, m1, blo, hi) for tk in ("QQQ", "IWM")}; rows = []; skipped = dict(no_open_bar=0, no_entry_bar=0, no_1555=0, no_contraction_history=0, other_market_missing=0)
    for d, g in bars.groupby("di", sort=True):
        d = int(d); idx = np.where((dt == d) & (size >= 2))[0]
        if not len(idx): continue
        i = idx[np.argmin(tm[idx])]; t0 = int(tm[i]); s = int(side[i]); m = g["m"].to_numpy(); o, h, l, c, v = (g[k].to_numpy(np.float64) for k in ("open", "high", "low", "close", "volume"))
        pos = lambda mm: (int(np.searchsorted(m, mm)) if (np.searchsorted(m, mm) < len(m) and m[np.searchsorted(m, mm)] == mm) else -1)   # noqa: E731
        if m[0] != 571: skipped["no_open_bar"] += 1; continue                                  # amendment 1: gate A needs the real 09:31 open
        p, pe, pc = pos(t0), pos(t0 + 1), pos(955)
        if p < 0 or pe < 0: skipped["no_entry_bar"] += 1; continue
        if pc < 0 or pc <= pe: skipped["no_1555"] += 1; continue
        if d not in contr: skipped["no_contraction_history"] += 1; continue
        e = c[pe]; cents = lambda px: (px / e - 1.0) * 68000.0 * s   # noqa: E731
        p60 = pos(t0 + 61); r60 = cents(c[p60]) if p60 > 0 else np.nan
        opp = np.where((dt == d) & (size >= 2) & (side == -s) & (tm > t0))[0]; pf = pos(int(tm[opp].min()) + 1) if len(opp) else -1; rf = cents(c[pf]) if (pf > 0 and pf < pc) else cents(c[pc])
        sofar = c[p] - o[0]; hs, ls = h[:p + 1].max(), l[:p + 1].min(); cv = np.cumsum(v[:p + 1]); vw = np.where(cv > 0, np.cumsum((h[:p + 1] + l[:p + 1] + c[:p + 1]) / 3.0 * v[:p + 1]) / np.maximum(cv, 1.0), c[:p + 1])
        sg = np.sign(c[:p + 1] - vw); sg = sg[sg != 0]; crosses = int((sg[1:] != sg[:-1]).sum()) if len(sg) > 1 else 0
        om = [(oth[tk][1].get((d, t0)), oth[tk][0].get(d)) for tk in ("QQQ", "IWM")]
        if any(a is None or b is None for a, b in om): skipped["other_market_missing"] += 1; continue
        rows.append(dict(d=d, t0=t0, s=s, rc=cents(c[pc]), r60=r60, rf=rf, A=bool(np.sign(sofar) == s), B=bool(abs(sofar) >= 0.5 * max(hs - ls, 1e-9)), C=bool((c[p] - vw[p]) * s > 0 and crosses <= 2),
                         D=bool(contr[d]), E=bool(all(np.sign(a - b) == s for a, b in om)), F=bool(t0 < 720)))
    T = pd.DataFrame(rows); T = T[np.isfinite(T.rc)].reset_index(drop=True); return T, skipped


def st(a, cost=0.0):
    a = np.asarray(a, float); a = a[np.isfinite(a)] - cost
    if len(a) < 3: return dict(n=int(len(a)))
    return dict(n=int(len(a)), mean=round(float(a.mean()), 2), t=round(float(a.mean() / (a.std(ddof=1) / np.sqrt(len(a)))), 2), win=round(float((a > 0).mean() * 100), 1), mean_raw=float(a.mean()), t_raw=float(a.mean() / (a.std(ddof=1) / np.sqrt(len(a)))))


def block(T, mask=None):
    T = T if mask is None else T[mask]; yr = T.d // 10000
    return dict(to_1555=st(T.rc), to_1555_after_cost=st(T.rc, COST), sixty_min_after_cost=st(T.r60, COST), until_flip_after_cost=st(T.rf, COST), median_abs_move_c=round(float(T.rc.abs().median()), 1) if len(T) else None,
                calls_after_cost=st(T.rc[T.s > 0], COST), puts_after_cost=st(T.rc[T.s < 0], COST), mean_winner_c=round(float(T.rc[T.rc > 0].mean()), 1) if (T.rc > 0).any() else None, calls_pct=round(float((T.s > 0).mean() * 100), 1) if len(T) else None,
                by_year_after_cost={int(a): st(T.rc[yr == a], COST) for a in np.unique(yr)}, trades_a_year=round(len(T) / max(len(np.unique(yr)), 1), 1))


if __name__ == "__main__":
    assert not os.path.exists(os.path.join(HERE, "sft_result_v1.json")), "one read: the result file exists"
    TB, skB = trades(20220110, 20251119, "2022-01", "2025-11", 20220103); yrB = TB.d // 10000
    out = dict(build=dict(days_traded=int(len(TB)), skipped=skB, ungated=block(TB), gates={}), cost_c=COST); keptg = []
    for gname in GATES:
        a, b = TB.rc[TB[gname]].to_numpy(), TB.rc[~TB[gname]].to_numpy(); w = float(stats.ttest_ind(a, b, equal_var=False).statistic) if min(len(a), len(b)) >= 10 else float("nan")
        yd = {int(y_): float(TB.rc[TB[gname] & (yrB == y_)].mean() - TB.rc[~TB[gname] & (yrB == y_)].mean()) for y_ in np.unique(yrB) if (TB[gname] & (yrB == y_)).sum() >= 5 and (~TB[gname] & (yrB == y_)).sum() >= 5}
        ok = bool(np.isfinite(w) and w >= 1.5 and sum(v > 0 for v in yd.values()) >= 3)
        if ok: keptg.append(gname)
        out["build"]["gates"][gname] = dict(pass_n=int(len(a)), pass_mean=round(float(a.mean()), 2) if len(a) else None, fail_n=int(len(b)), fail_mean=round(float(b.mean()), 2) if len(b) else None, welch_t=round(w, 2), diff_by_year={k: round(v, 1) for k, v in yd.items()}, kept=ok)
    need = math.ceil(len(keptg) / 2) if keptg else 0; out["frozen"] = dict(kept_gates=keptg, need_at_least=need)
    if not keptg:
        out["VERDICT"] = "NO GATE FOUND"
    else:
        out["build"]["gated"] = block(TB, TB[keptg].sum(axis=1) >= need)
        TC, skC = trades(20190102, 20201222, "2018-11", "2020-12", 20181101); mk = TC[keptg].sum(axis=1) >= need
        out["check_2019_2020"] = dict(days_traded=int(len(TC)), skipped=skC, ungated=block(TC), gated=block(TC, mk), each_gate={g_: [int(TC[g_].sum()), round(float(TC.rc[TC[g_]].mean()), 2) if TC[g_].any() else None, round(float(TC.rc[~TC[g_]].mean()), 2) if (~TC[g_]).any() else None] for g_ in GATES})
        out["check_2019_2020"]["gated_vs_rejected_welch_t_info"] = round(float(stats.ttest_ind(TC.rc[mk], TC.rc[~mk], equal_var=False).statistic), 2) if (mk.sum() >= 10 and (~mk).sum() >= 10) else None
        gc, uc = out["check_2019_2020"]["gated"]["to_1555_after_cost"], out["check_2019_2020"]["ungated"]["to_1555_after_cost"]
        out["VERDICT"] = "HOLDS" if (gc.get("n", 0) >= 60 and gc["mean_raw"] > 0 and gc["t_raw"] >= 1.5 and gc["mean_raw"] > uc["mean_raw"]) else "DOES NOT HOLD"
    s_ = json.dumps(out, indent=1, default=float)
    with open(os.path.join(HERE, "sft_result_v1.json"), "x") as fh: fh.write(s_)
    print(s_)
