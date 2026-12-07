#!/usr/bin/env python3
"""PREREG_2026-12-07_exhaustion-close-knowable-calendar_v1.md: the frozen exhaustion close rule and the two removed-night cells with calendar K (scheduled Fed
days only; CPI / jobs dates 2016-2020 added). Reuses ecrx_train2_v1.py and ecrg_train2_v1.py (both reviewed); only their calendars are replaced.
Writes ecrk_result_v1.json.   train2:  cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I ecrk_train2_v1.py"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ecrx_train2_v1 as X
import ecrg_train2_v1 as G
S = X.S
# BLS archive pages bls.gov/bls/news-release/cpi.htm and empsit.htm, release files 2016-2020 (mmddyyyy), read 7 Dec 2026
CPI = "12102020,11122020,10132020,09112020,08122020,07142020,06102020,05122020,04102020,03112020,02132020,01142020,12112019,11132019,10102019,09122019,08132019,07112019,06122019,05102019,04102019,03122019,02132019,01112019,12122018,11142018,10112018,09132018,08102018,07122018,06122018,05102018,04112018,03132018,02142018,01122018,12132017,11152017,10132017,09142017,08112017,07142017,06142017,05122017,04142017,03152017,02152017,01182017,12152016,11172016,10182016,09162016,08162016,07152016,06162016,05172016,04142016,03162016,02192016,01202016"
NFP = "12042020,11062020,10022020,09042020,08072020,07022020,06052020,05082020,04032020,03062020,02072020,01102020,12062019,11012019,10042019,09062019,08022019,07052019,06072019,05032019,04052019,03082019,02012019,01042019,12072018,11022018,10052018,09072018,08032018,07062018,06012018,05042018,04062018,03092018,02022018,01052018,12082017,11032017,10062017,09012017,08042017,07072017,06022017,05052017,04072017,03102017,02032017,01062017,12022016,11042016,10072016,09022016,08052016,07082016,06032016,05062016,04012016,03042016,02052016,01082016"
# federalreserve.gov/monetarypolicy/fomchistorical2016..2020.htm, scheduled meetings only, last day (yyyymmdd), read 7 Dec 2026; 17-18 Mar 2020 was cancelled on 15 Mar
FED = [20160127, 20160316, 20160427, 20160615, 20160727, 20160921, 20161102, 20161214, 20170201, 20170315, 20170503, 20170614, 20170726, 20170920, 20171101, 20171213,
       20180131, 20180321, 20180502, 20180613, 20180801, 20180926, 20181108, 20181219, 20190130, 20190320, 20190501, 20190619, 20190731, 20190918, 20191030, 20191211,
       20200129, 20200429, 20200610, 20200729, 20200916, 20201105, 20201216]
ymd = lambda s: int(s[4:] + s[:4])                                                                       # noqa: E731  mmddyyyy -> yyyymmdd


def cells(core):
    """The two removed-night cells exactly as ecrg_train2_v1.__main__ builds them, on the calendars currently set in X and G."""
    pos = {x: i for i, x in enumerate(S.SES)}; ses = S.SES; nx = lambda x, q: ses[pos[x] + q] if x in pos and pos[x] + q < len(ses) else None      # noqa: E731
    P = json.load(open(os.path.join(X.H, "dipq", "plan.json"))); F1 = {int(v["date"].replace("-", "")) for v in P.values() if v["fund"] == "SPY"}
    S1 = {int(x.replace("-", "")) for x in json.load(open(os.path.join(X.H, "mm", "conf_v1", "setup1_call_result_v1.json")))["signal_days"]}; Ts = core["T"]
    b_open = {ses[i] for t in Ts.itertuples() for i in range(pos[t.d], pos[t.x])}; b_raw_prev = {nx(x, 1) for x in core["raw"]} - {None}
    b_v1 = ({nx(x, 0) for x in F1 | S1} - {None}) | ({nx(x, 1) for x in F1 | S1} - {None}); blocked = b_open | b_raw_prev | b_v1
    Ta, ia = G.loop(core, blocked, "calm_down", "frozen"); Tb, ib = G.loop(core, blocked, "frozen", "eve"); yrs = X.years_of(core["elig"], pos)
    assert set(Tb.d) <= core["raw"] and not set(Ta.d) & core["raw"] and not set(Tb.d) & set(Ts.d)          # review 3: ecrg's own check
    return Ta, Tb, G.block(Ta, yrs, core["bench1"], ia), G.block(Tb, yrs, core["bench1"], ib), yrs


def core_of():
    days, O, Hh, L, C = S.load_min("SPY"); core = X.run("SPY"); core.update(O=O, Hh=Hh, L=L); assert (core["days"] == days).all(); return core


if __name__ == "__main__":
    c0 = core_of(); T0 = c0["T"]; Ta0, Tb0, _, _, _ = cells(c0); assert len(T0) == 79 and len(Ta0) == 11 and len(Tb0) == 5, "self-check on the old calendars failed"
    cpi, nfp = {ymd(s) for s in CPI.split(",")}, {ymd(s) for s in NFP.split(",")}; assert len(cpi) == 60 and len(nfp) == 60 and len(FED) == 39 and len(set(FED)) == 39
    mac_fed = {int(e["date"].replace("-", "")) for e in X.MAC if e["kind"] == "FOMC"}; assert all(sum(1 for d in mac_fed if d // 10000 == y) == 8 for y in range(2021, 2026))
    assert min(mac_fed) > 20210101 and max(FED) < 20210101
    assert all(sum(1 for d in s_ if d // 10000 == y) == 12 for s_ in (cpi, nfp) for y in range(2016, 2021)) and [sum(1 for d in FED if d // 10000 == y) for y in range(2016, 2021)] == [8, 8, 8, 8, 7]
    # review 1: the 2021-2025 Fed days of the macro file must be the old official list less the one notation vote (22 Aug 2025); a count of 8 a year would not prove it
    assert {d for d in mac_fed if d < 20260101} == {d for d in X.FOMC if d > 20210101} - {20250822}, "macro file Fed days 2021-2025 are not the scheduled list"
    fedK = set(FED) | mac_fed; old_fed = set(X.FOMC); dropped_fed = sorted(d for d in old_fed - fedK if d <= X.HI); new_fed = sorted(d for d in fedK - old_fed if d <= X.HI)
    old_all = old_fed | set(X.MACRO)
    X.FOMC = fedK; X.MACRO = set(X.MACRO) | cpi | nfp; KIND = {}
    for d in fedK: KIND.setdefault(d, set()).add("FOMC")
    for e in X.MAC:
        if e["kind"] in ("CPI", "NFP"): KIND.setdefault(int(e["date"].replace("-", "")), set()).add(e["kind"])
    for d in cpi: KIND.setdefault(d, set()).add("CPI")
    for d in nfp: KIND.setdefault(d, set()).add("NFP")
    G.KIND = KIND; assert set(KIND) == X.FOMC | X.MACRO
    assert dropped_fed == [20191011, 20200323, 20200331, 20200827, 20250822] and new_fed == [], (dropped_fed, new_fed)      # review 1: anything else = stop
    c1 = core_of(); T1 = c1["T"]; Ta, Tb, ba, bb, yrs = cells(c1); d1, r1 = T1.d.to_numpy(dtype=np.int64), T1.ret.to_numpy(dtype=float)
    Tk, _ = G.loop(c1, set(), "frozen", "frozen"); assert Tk.d.tolist() == T1.d.tolist() and np.allclose(Tk.ret, T1.ret), "run and loop disagree under K"    # review 3
    nxs = lambda d: S.NEXT_SES.get(int(d))                                                               # noqa: E731
    left = T0[~T0.d.isin(T1.d)]; came = T1[~T1.d.isin(T0.d)]
    out = dict(self_check="old calendars: 79 frozen trades, 11 calm-downtrend, 5 event-eve", years=round(yrs, 2), fed_dates_dropped_from_the_old_list=dropped_fed,
               fed_dates_new_to_the_list=new_fed, cpi_jobs_dates_added_2016_2020=len(cpi | nfp),
               frozen_rule_old=X.st(T0.ret), frozen_rule_K=X.st(T1.ret), frozen_rule_K_by_year=X.by_year(T1.d, T1.ret), frozen_rule_K_per_year=round(len(T1) / yrs, 1), frozen_rule_old_per_year_same_basis=round(len(T0) / yrs, 1),
               macro_file_cpi_jobs_sep_nov_2025=sorted((e["date"], e["kind"]) for e in X.MAC if e["kind"] in ("CPI", "NFP") and "2025-09-01" <= e["date"] <= "2025-11-20"),
               STANDS=X.bars(d1, r1, 0.65),
               trades_that_leave=[dict(d=int(t.d), ret=round(float(t.ret), 1), next_session=int(nxs(t.d)), event="+".join(sorted(KIND.get(nxs(t.d), set()))) or "none: displaced by a trade open under K")
                                  for t in left.itertuples()],
               trades_that_enter=[dict(d=int(t.d), ret=round(float(t.ret), 1), next_session=int(nxs(t.d)), next_was_on_old_list=bool(nxs(t.d) in old_all)) for t in came.itertuples()],
               leave=X.st(left.ret) | dict(n=int(len(left))), enter=X.st(came.ret) | dict(n=int(len(came))),
               b_event_eve_K=bb, a_calm_downtrend_K_info=ba, b_verdict=("too few" if len(Tb) < 10 else ("PASS" if bb["PASS"] else "FAIL")),
               b_by_event={k: [int(len(g)), round(float(g.ret.mean()), 1)] for k, g in Tb.groupby("ev")} if len(Tb) else {},
               trade_list_b=Tb.round(1).to_dict("records"), trade_list_a=Ta.round(1).to_dict("records"))
    json.dump(out, open(os.path.join(X.HERE, "ecrk_result_v1.json"), "w"), indent=1, default=float)
    print(json.dumps({k: v for k, v in out.items() if k != "trade_list_a"}, indent=1, default=float))
