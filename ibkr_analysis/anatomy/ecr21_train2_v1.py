#!/usr/bin/env python3
"""PREREG_2026-12-07_exhaustion-close-2021-read_v1.md: the frozen exhaustion close rule (calendar K) on the stretch it has never been run on:
23 Dec 2020 - 7 Jan 2022 (reserved, the owner's "Go" of 7 Dec 2026) and the 2022 days the rule could not trade while the 200-day average restarted.
Nothing reviewed is edited: the loader's day filter (holdout_2021.keep) is swapped in memory for the two runs and put back.
REHEARSAL=1 runs the same code on seen days only (hides 1 Jun 2018 - 15 Jun 2019 from the "old" run). HOLDOUT_READ=1 is the one read (write-once).
train2:  cd ~/mm/ag_work && REHEARSAL=1 nice -n 10 ~/mm/venv/bin/python -I ecr21_train2_v1.py"""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
REH, READ = os.environ.get("REHEARSAL") == "1", os.environ.get("HOLDOUT_READ") == "1"
assert REH != READ, "set exactly one of REHEARSAL=1 (seen days only) or HOLDOUT_READ=1 (the one read)"
OUTF = os.path.join(HERE, "ecr21_rehearsal_v1.json" if REH else "ecr21_result_v1.json")
assert REH or not os.path.exists(OUTF), "refused: the read has already been made (write-once)"
import holdout_2021 as HO
import ecrk_train2_v1 as K
from scipy import stats
X, G, S = K.X, K.G, K.S
HALF_NOT_LISTED = {20201224}                                                                            # review 2: a 13:00 close missing from hss.EARLY (it sat inside the dropped stretch)
KEEP0 = HO.keep; ints = lambda d: np.asarray(d).astype(np.int64)                                           # noqa: E731
if REH:
    G0, G1 = 20180601, 20190615
    keep_old = lambda d: KEEP0(d) & ~((ints(d) >= G0) & (ints(d) <= G1)); keep_new = KEEP0              # noqa: E731
else:
    G0, G1 = HO.PURGE_FIRST, HO.PURGE_LAST
    keep_old = KEEP0; keep_new = lambda d: (ints(d) < HO.Y2_PURGE_FIRST) & ~np.isin(ints(d), list(HALF_NOT_LISTED))                                 # noqa: E731  the second reserved year stays out


def set_calendar_K():
    """Calendar K exactly as ecrk_train2_v1.__main__ sets it (checked below against ecrk_result_v1.json)."""
    cpi, nfp = {K.ymd(s) for s in K.CPI.split(",")}, {K.ymd(s) for s in K.NFP.split(",")}; assert len(cpi) == 60 and len(nfp) == 60 and len(set(K.FED)) == 39
    mac_fed = {int(e["date"].replace("-", "")) for e in X.MAC if e["kind"] == "FOMC"}
    assert {d for d in mac_fed if d < 20260101} == {d for d in X.FOMC if d > 20210101} - {20250822}, "macro file Fed days 2021-2025 are not the scheduled list"
    for y in (2021, 2022):
        assert [sum(1 for e in X.MAC if e["kind"] == k and e["date"][:4] == str(y)) for k in ("FOMC", "CPI", "NFP")] == [8, 12, 12], y
    fedK = set(K.FED) | mac_fed; X.FOMC = fedK; X.MACRO = set(X.MACRO) | cpi | nfp; KIND = {}
    for d in fedK: KIND.setdefault(d, set()).add("FOMC")
    for e in X.MAC:
        if e["kind"] in ("CPI", "NFP"): KIND.setdefault(int(e["date"].replace("-", "")), set()).add(e["kind"])
    for d in cpi: KIND.setdefault(d, set()).add("CPI")
    for d in nfp: KIND.setdefault(d, set()).add("NFP")
    G.KIND = KIND; assert set(KIND) == X.FOMC | X.MACRO


def run_with(keep, f=None):
    HO.keep = keep
    try: return (f or K.core_of)()
    finally: HO.keep = KEEP0


def reading(r):
    """The prereg's labels on unrounded values."""
    r = np.asarray(r, float); n = len(r)
    if n < 5: return "too few"
    m, w = r.mean(), (r > 0).mean(); sd = r.std(ddof=1); t = m / (sd / np.sqrt(n)) if sd > 0 else 0.0
    if w >= 0.65 and m >= 20 and t >= 2: return "CONFIRMS"
    if w >= 0.65 and m >= 20: return "IN LINE"
    if m <= 0 or w < 0.50: return "AGAINST"
    return "MIXED"


def block(T, core, lo, hi, seen):
    """Trades with signal day in [lo, hi] and the block's context."""
    days = ints(core["days"]); dc = core["C"][:, -1]; nxt = core["nxt"]; ip = {int(x): i for i, x in enumerate(days)}
    B = T[(T.d >= lo) & (T.d <= hi)]; el = [x for x in core["elig"] if lo <= x <= hi]; r = B.ret.to_numpy(dtype=float)
    o = dict(first_day=int(lo), last_day=int(hi), eligible_nights=len(el), raw_signals=sum(1 for x in core["raw"] if lo <= x <= hi), trades=X.st(r) | dict(n=int(len(B))), reading=reading(r))
    if len(B):
        b1 = np.array([dc[ip[x] + 1] / dc[ip[x]] - 1 for x in el if nxt[ip[x]]]) * 1e4
        o.update(per_252_eligible_nights=round(len(B) / (len(el) / 252.0), 1), mean_hold=round(float(B.hold.mean()), 2), bench_mean_bp=round(float(b1.mean()) * float(B.hold.mean()), 2),
                 by_year=X.by_year(B.d, B.ret), by_exit={k: [int(len(g)), round(float(g.ret.mean()), 1)] for k, g in B.groupby("how")},
                 above_200d=X.st(B[B.above].ret) | dict(n=int(B.above.sum())), vix28_leg=X.st(B[~B.above].ret) | dict(n=int((~B.above).sum())),
                 stretch_A=X.st(B[B.A].ret) | dict(n=int(B.A.sum())), stretch_B_only=X.st(B[~B.A].ret) | dict(n=int((~B.A).sum())))
        if len(r) >= 3:
            w = stats.ttest_ind(r, seen, equal_var=False); o["vs_seen_trades"] = dict(diff_bp=round(float(r.mean() - np.mean(seen)), 1), welch_t=round(float(w.statistic), 2))
    o["trade_list"] = B.round(1).to_dict("records")
    return o


if __name__ == "__main__":
    x = pd.read_csv(X.DIVP["SPY"]); yr = x.ex_date.astype(str).str[:4]; assert (yr == "2021").sum() == 4 and (yr == "2022").sum() == 4, "SPY dividends 2021-2022"
    set_calendar_K(); ref = json.load(open(os.path.join(HERE, "ecrk_result_v1.json")))
    is_K = lambda T: X.st(T.ret) == ref["frozen_rule_K"] and X.by_year(T.d, T.ret) == ref["frozen_rule_K_by_year"]      # noqa: E731
    c0 = run_with(keep_old); T0 = c0["T"]; c1 = run_with(keep_new); T1 = c1["T"]; assert HO.keep is KEEP0
    assert is_K(T1 if REH else T0), "self-check 1: the K result (76 trades) is not reproduced on the usual day filter"
    days = ints(c1["days"]); d0 = ints(c0["days"]); assert days.max() < HO.Y2_PURGE_FIRST and d0.max() < HO.Y2_PURGE_FIRST, "a day of the second reserved year was loaded"
    gap = np.diff(pd.to_datetime(pd.Series(days).astype(str)).to_numpy()).astype("timedelta64[D]").astype(int)
    assert REH or gap[days[1:] >= 20160104].max() <= 10, "self-check 2: the series is not continuous"
    assert not ((d0 >= G0) & (d0 <= G1)).any() and set(d0) <= set(days), "the old run saw the stretch"
    ses_in = [s for s in S.SES if G0 <= s <= G1 and s not in S.EARLY and s not in HALF_NOT_LISTED]; got = set(days[(days >= G0) & (days <= G1)].tolist()); missing = sorted(set(ses_in) - got)
    assert len(got) >= 0.97 * len(ses_in), ("self-check 2: sessions missing in the stretch", len(got), len(ses_in))
    E2 = min(x for x in c0["elig"] if x > G1)                                                              # the old run's first eligible day after the gap
    i_last = int(np.where(d0 < G0)[0].max()); safe = int(d0[i_last - 6])                                  # an old trade entered by `safe` has its 5-session exit window before the gap
    same = lambda a, b: a.d.tolist() == b.d.tolist() and a.x.tolist() == b.x.tolist() and np.allclose(a.ret, b.ret)    # noqa: E731
    assert same(T0[T0.d <= safe], T1[T1.d <= safe]), "self-check 3: trades before the stretch differ"
    A0, A1 = T0[T0.d >= E2], T1[T1.d >= E2]; common = sorted(set(zip(A0.d, A0.x)) & set(zip(A1.d, A1.x))); assert common, "self-check 4: no shared trade after the stretch"
    f = common[0][0]; assert same(A0[A0.d >= f], A1[A1.d >= f]), "self-check 4: trades after the first shared trade differ"
    seen = T0.ret.to_numpy(dtype=float); W1 = S.SES[S.SES.index(E2) - 1]
    assert all(np.isfinite(X.VIX.get(int(v), np.nan)) for v in days[(days >= d0[i_last]) & (days <= W1)]), "VIX missing on a new night"      # review 3
    Ta, Tb, _, _, _ = run_with(keep_new, lambda: K.cells(c1)); assert HO.keep is KEEP0                    # review 1: ecrg.loop asserts the day filter
    assert not REH or (len(Ta) == 11 and len(Tb) == 7), "rehearsal: the tag cells are not 11 and 7"
    P = json.load(open(os.path.join(X.H, "dipq", "plan.json"))); F1 = {int(v["date"].replace("-", "")) for v in P.values() if v["fund"] == "SPY"}
    new = T1[(T1.d >= G0) & (T1.d < E2)]
    out = dict(mode="REHEARSAL on seen days" if REH else "THE READ", stretch=[int(G0), int(G1)], old_first_eligible_day_after=int(E2), sessions_in_stretch=len(ses_in), sessions_loaded=len(got),
               sessions_missing=missing, self_checks="1-5 passed", seen_trades=X.st(seen),
               V_verdict=block(T1, c1, G0, G1, seen), W_info=block(T1, c1, S.NEXT_SES[max(s for s in S.SES if s <= G1)], W1, seen), V_plus_W_info=block(T1, c1, G0, W1, seen),
               join_before_info=dict(safe_day=safe, old=T0[(T0.d > safe) & (T0.d < G0)].round(1).to_dict("records"), new=T1[(T1.d > safe) & (T1.d < G0)].round(1).to_dict("records")),
               join_after_info=dict(first_shared_trade=int(f), old_before_it=A0[A0.d < f].round(1).to_dict("records"), new_before_it=A1[A1.d < f].round(1).to_dict("records")),
               new_trades_on_F1_days_info=dict(n=int(new.d.isin(F1).sum()), days=[int(v) for v in new.d[new.d.isin(F1)]], f1_days_in_new_nights=sum(1 for v in F1 if G0 <= v < E2)),
               tag_calm_downtrend_new_nights_info=X.st(Ta[(Ta.d >= G0) & (Ta.d < E2)].ret) | dict(trade_list=Ta[(Ta.d >= G0) & (Ta.d < E2)].round(1).to_dict("records")),
               tag_event_eve_new_nights_info=X.st(Tb[(Tb.d >= G0) & (Tb.d < E2)].ret) | dict(trade_list=Tb[(Tb.d >= G0) & (Tb.d < E2)].round(1).to_dict("records")))
    out["VERDICT"] = out["V_verdict"]["reading"]
    s = json.dumps(out, indent=1, default=float)                                                         # review 4: serialise first; "x" refuses an existing file
    with open(OUTF, "w" if REH else "x") as fh: fh.write(s)
    print(s)
