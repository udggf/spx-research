#!/usr/bin/env python3
"""PREREG_2026-12-07_stronger-votes-screen_v1.md: screen of the built TA / trend measures as yes / no states, traded once a day (first decision at
which the state holds, in at the next minute's close, out at 15:55), judged on the excess over the time-matched average move, in three periods.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I svs_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sfz_train2_v1 as Z
import sft_train2_v1 as S
G = S.G; RES = os.path.join(HERE, "svs_result_v1.json")
CTX = ["15-min Bollinger position", "30-min Bollinger position", "1-hour Bollinger position", "4-hour Bollinger position", "daily Bollinger position", "bigger charts stretched low", "bigger charts stretched high",
       "1-min slope", "5-min slope", "15-min slope", "30-min slope", "RSI 15-min", "RSI 1-hour", "RSI daily", "MACD 15-min", "MACD 1-hour", "speed 3 min", "acceleration",
       "1-min reversal candle up", "1-min reversal candle down", "15-min reversal candle up", "15-min reversal candle down", "1-hour reversal candle up", "1-hour reversal candle down",
       "failed pushes up", "failed pushes down", "holds the 1-min mid band", "holds the 5-min mid band", "daily EMA stack", "hourly average slope", "price against hourly average",
       "day push from the open", "day lower tail", "day upper tail", "4-hour push", "4-hour lower tail", "4-hour upper tail", "hourly turn", "NEW0 1-hour", "NEW0 4-hour",
       "distance to support", "distance to resistance", "band width", "VIX", "VIX 5-day change", "gap"]
M1 = ["1m body / range", "1m upper wick", "1m lower wick", "1m body size", "1m volume", "1-min Bollinger position", "100-min Bollinger position", "RSI(6) 1m", "MACD 1m", "price against VWAP", "price against 20-min average", "1m range"]
PERIODS = dict(build=(None, 20220110, 20251119, "2022-01", "2025-11", 20220103), check=(None, 20190102, 20201222, "2018-11", "2020-12", 20181101), early=("early", 20170103, 20181231, "2016-10", "2018-12", 20161003))


def load(kind, lo, hi, m0, m1, blo):
    old = (G["OLD"], G["MM"])
    if kind: G["OLD"], G["MM"] = Z.NPZ[kind], Z.ROOT[kind]
    try:
        dt, tm, X, X1 = G["rows_of"](G["OLD"], lo, hi, True); bars = G["load_bars"](m0, m1, blo, hi); V, _ = G["compute"](dt, tm, X, X1, bars)
    finally: G["OLD"], G["MM"] = old
    px = bars.set_index(["di", "m"])["close"]; ent = px.reindex(pd.MultiIndex.from_arrays([dt, tm + 1])).to_numpy(); ex = px.reindex(pd.MultiIndex.from_arrays([dt, np.full(len(dt), 955)])).to_numpy()
    rem = (ex / ent - 1.0) * 68000.0; ok = np.isfinite(rem) & (tm + 1 < 955) & (tm >= 585) & (tm <= 940)
    D = pd.DataFrame(dict(d=dt, t=tm, rem=rem))[ok].reset_index(drop=True); D["exc"] = D.rem - D.groupby("t").rem.transform("mean")
    F = np.column_stack([X[:, :46], X1[:, :12]]).astype(np.float64)[ok]; side, size = G["score_of"](V, S.kept_votes)
    Vd = {k: np.asarray(v, int)[ok] for k, v in V.items()}; Vd["CARD first 2+ signal"] = (np.asarray(side, int) * (np.asarray(size) >= 2))[ok]
    return D, F, Vd


def first(D, mask):
    """one trade a day: the first row of the day where the state holds"""
    x = D[mask]; return x.loc[x.groupby("d").t.idxmin()]


def stat(x): return dict(n=int(len(x)), mean=float(x.mean()) if len(x) else None)


if __name__ == "__main__":
    assert not os.path.exists(RES), "the screen has been run"
    P = {k: load(*v) for k, v in PERIODS.items()}; names = CTX + M1; Fb = P["build"][1]; rows = []
    def judge(name, state, masks):
        tr = {k: first(P[k][0], masks[k]) for k in P}; cells = {k: dict(stat(tr[k].exc), raw=float(tr[k].rem.mean()) if len(tr[k]) else None, median_t=int(tr[k].t.median()) if len(tr[k]) else None) for k in P}
        al = np.concatenate([tr[k].exc.to_numpy() for k in P]); t = float(al.mean() / (al.std(ddof=1) / np.sqrt(len(al)))) if len(al) > 10 else 0.0
        ms = [cells[k]["mean"] for k in P]; enough = all(cells[k]["n"] >= 40 for k in P); same = enough and (all(m > 0 for m in ms) or all(m < 0 for m in ms))
        word = ("PASS " if abs(t) >= 3.3 else "LEAN ") + ("up vote" if t > 0 else "down vote") if (same and abs(t) >= 2.5) else "-"
        rows.append(dict(measure=name, state=state, pooled_t=round(t, 2), pooled_mean_c=round(float(al.mean()), 1) if len(al) else None, same_sign=bool(same), word=word, **{k: {a: (round(b, 1) if isinstance(b, float) else b) for a, b in cells[k].items()} for k in P}))
    for j, nm in enumerate(names):
        col = Fb[:, j]; col = col[np.isfinite(col)]
        if len(np.unique(col)) > 6: lo, hi = np.quantile(col, [1 / 3, 2 / 3])
        else: lo, hi = 0.0, 0.0
        for state, f in (("HIGH", lambda a, hi=hi: a > hi), ("LOW", lambda a, lo=lo: a < lo)):
            masks = {k: f(P[k][1][:, j]) for k in P}
            if all(m.sum() >= 40 for m in masks.values()): judge(nm, state, masks)
    for nm in list(P["build"][2]):
        for state, sg in (("says up", 1), ("says down", -1)):
            masks = {k: P[k][2][nm] == sg for k in P}
            if all(m.sum() >= 40 for m in masks.values()): judge("VOTE " + nm if not nm.startswith("CARD") else nm, state, masks)
    R = pd.DataFrame(rows).sort_values("pooled_t", key=lambda s: -s.abs()).reset_index(drop=True)
    out = dict(states_tried=int(len(R)), passes=R[R.word.str.startswith("PASS")].to_dict("records"), leans=R[R.word.str.startswith("LEAN")].to_dict("records"), all=R.to_dict("records"))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    f = lambda r, k: "%s n %d exc %+.0f raw %+.0f" % (k, r[k]["n"], r[k]["mean"], r[k]["raw"])   # noqa: E731
    print("states tried", len(R), "| PASS", len(out["passes"]), "| LEAN", len(out["leans"]))
    for r in R.head(24).to_dict("records") + R[R.measure.str.startswith(("VOTE", "CARD"))].to_dict("records"): print("%-34s %-9s t %+5.2f pooled %+5.1fc | %s | %s | %s | %s" % (r["measure"][:34], r["state"], r["pooled_t"], r["pooled_mean_c"], f(r, "build"), f(r, "check"), f(r, "early"), r["word"]))
