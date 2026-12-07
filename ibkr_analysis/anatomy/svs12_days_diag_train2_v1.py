#!/usr/bin/env python3
"""Description only (no verdict): trading days a year of Trading Model V1, the daily (hold-to-close) cards and the hourly card, alone and together.
A trading day = a day on which a new trade is opened (Model V1: its signal day, bought at 16:01). train2: ... -I -B -W ignore svs12_days_diag_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); H0 = os.path.expanduser("~")
import sfz_train2_v1 as Z
import sft_train2_v1 as S
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs6_train2_v1 as L
import svs8_train2_v1 as H
G = S.G; iso = lambda d: "%s-%s-%s" % (str(d)[:4], str(d)[4:6], str(d)[6:8]) if "-" not in str(d) else str(d)   # noqa: E731
if __name__ == "__main__":
    P = json.load(open(os.path.join(H0, "dipq", "plan.json"))); F1 = {v["date"] for v in P.values() if v["fund"] == "SPY"}
    S1 = set(json.load(open(os.path.join(H0, "mm", "conf_v1", "setup1_call_result_v1.json")))["signal_days"]); EC = {iso(t["d"]) for t in json.load(open(os.path.join(HERE, "ecr_result_v1.json")))["trade_list"]}; MV = F1 | S1 | EC
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    R8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); WU, WD = R8["weights_up"], R8["weights_down"]; out = {}
    for k, args in V.PERIODS.items():
        kind, lo_, hi_, m0, m1, blo = args; D, F, Vd = H.load(*args); D = D.copy(); D["net"] = sum(np.where(Vd[v] == 1, WU[v], np.where(Vd[v] == -1, -WD[v], 0.0)) for v in H.ALL); D["ds"] = D.d.map(iso)
        days = sorted(D.ds.unique()); lo, hi = ("2022-05-02", "2025-11-18") if k == "build" else (days[0], days[-1]); win = [d for d in days if lo <= d <= hi]; yrs = len(win) / 252.0; inw = lambda s: {d for d in s if lo <= d <= hi}   # noqa: E731
        hourly = inw(set(D.ds[D.net >= 3 - 1e-9])); htr = int(((D.net >= 3 - 1e-9) & (D.ds >= lo) & (D.ds <= hi)).sum())
        _, tr = W.period(*args); c1 = tr["v1"]; card1 = inw(set(c1.d[c1.s > 0].map(iso)))
        old = (G["OLD"], G["MM"], S.MM)
        if kind: G["OLD"], G["MM"], S.MM = Z.NPZ[kind], Z.ROOT[kind], Z.ROOT[kind]
        try:
            G["compute"] = L.comp_w(2.5); S.kept_votes = L.ALL; Tr, _ = S.trades(lo_, hi_, m0, m1, blo)
        finally: G["compute"] = W.ORIG; S.kept_votes = W.OLD_VOTES; G["OLD"], G["MM"], S.MM = old
        Tr = Tr[Z.f3(Tr) & (Tr.s > 0)]; cardw = inw(set(Tr.d.map(iso))); mv = inw(MV)
        A = lambda s: round(len(s) / yrs, 1)   # noqa: E731
        out[k] = dict(window=[lo, hi], sessions=len(win), years=round(yrs, 2), a_year=dict(
            model_v1=A(mv), daily_card_weighted_2_5=A(cardw), daily_card_five_votes=A(card1), hourly_card_3=A(hourly), hourly_trades=round(htr / yrs, 1),
            new_days_daily_weighted=A(cardw - mv), new_days_daily_five_votes=A(card1 - mv), new_days_hourly=A(hourly - mv),
            v1_plus_daily_weighted=A(mv | cardw), v1_plus_daily_five_votes=A(mv | card1), v1_plus_hourly=A(mv | hourly), v1_plus_daily_weighted_plus_hourly=A(mv | cardw | hourly), v1_plus_daily_five_plus_hourly=A(mv | card1 | hourly),
            daily_weighted_and_hourly_same_day=A(cardw & hourly), daily_five_and_hourly_same_day=A(card1 & hourly)),
            counts=dict(model_v1=len(mv), daily_weighted=len(cardw), daily_five=len(card1), hourly=len(hourly), daily_weighted_on_v1_day=len(cardw & mv), daily_five_on_v1_day=len(card1 & mv), hourly_on_v1_day=len(hourly & mv)))
        print(k, json.dumps(out[k]))
    json.dump(out, open(os.path.join(HERE, "svs12_days_diag_v1.json"), "w"), indent=1)
