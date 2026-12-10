#!/usr/bin/env python3
"""PREREG_2026-12-07_hourly-outside-votes_v1.md: hourly votes from outside SPY's own chart (nine measures, 36 tries), build and check periods. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore hov_train2_v1.py"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sft_train2_v1 as S
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H                                                       # reviewed: load(), score(), ALL, SLOTS, COST, YEARS
G = S.G; RES = os.path.join(HERE, "hov_result_v1.json"); MOO = os.path.join(os.path.expanduser("~"), "mm", "in", "moomoo", "1m"); PER = ("build", "check")
BIG = ("AAPL", "AMZN", "GOOGL", "META", "MSFT", "NVDA", "TSLA"); SYMS = ("QQQ", "IWM", "SMH", "HYG", "TLT", "UVXY") + BIG
NAMES = ["QQQ minus SPY, last hour", "IWM minus SPY, last hour", "QQQ minus SPY, since the open", "IWM minus SPY, since the open", "biggest 7 stocks minus SPY, last hour", "SMH minus SPY, last hour", "HYG, last hour", "TLT, last hour", "UVXY surprise, last hour"]


def grid(raw, days):
    """closes on the full minute grid of the decision days, a missing minute filled from the last close within 5 minutes; and the 09:30 open"""
    raw = raw[raw.di.isin(days) & (raw.m >= 571) & (raw.m <= 960)].drop_duplicates(["di", "m"]); HO.refuse(raw.di.to_numpy(), "outside-vote bars"); assert HO.keep(raw.di.to_numpy()).all()
    c = raw.set_index(["di", "m"]).close.astype(float).reindex(pd.MultiIndex.from_product([sorted(days), range(571, 961)], names=["di", "m"])); c = c.groupby(level=0).ffill(limit=5)
    return c, raw[raw.m == 571].set_index("di").open.astype(float)


def other(sym, m0, m1, days):
    fs = [f for f in sorted(glob.glob(os.path.join(MOO, sym, "*.parquet"))) if m0 <= os.path.basename(f)[:7] <= m1]
    raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "close"]) for f in fs], ignore_index=True); ts = pd.to_datetime(raw.time_key.astype(str))
    raw["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int64); return grid(raw, days)


def measures(D, args):
    kind, lo, hi, m0, m1, blo = args; assert kind is None; d, t = D.d.to_numpy(), D.t.to_numpy(); days = set(int(x) for x in np.unique(d))
    px = {"SPY": grid(G["load_bars"](m0, m1, blo, hi), days)}; px.update({s: other(s, m0, m1, days) for s in SYMS})
    at = lambda s, mm: px[s][0].reindex(pd.MultiIndex.from_arrays([d, mm])).to_numpy()   # noqa: E731
    h1 = {s: at(s, t) / at(s, t - 60) - 1.0 for s in px}; op = {s: at(s, t) / px[s][1].reindex(d).to_numpy() - 1.0 for s in ("SPY", "QQQ", "IWM")}
    return h1, op


if __name__ == "__main__":
    assert not os.path.exists(RES), "the outside-votes screen has been run"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    R8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); WU, WD = R8["weights_up"], R8["weights_down"]; P, NET = {}, {}
    for p in PER:
        D, F, Vd = H.load(*V.PERIODS[p]); NET[p] = sum(np.where(Vd[k] == 1, WU[k], np.where(Vd[k] == -1, -WD[k], 0.0)) for k in H.ALL); P[p] = [D, None]
        assert int((NET[p] >= 3 - 1e-9).sum()) == R8["card"][p]["3 | all"]["n"], ("parity with the filed card failed", p)   # before anything new is read
    HM = {p: measures(P[p][0], V.PERIODS[p]) for p in PER}; fin = np.isfinite(HM["build"][0]["UVXY"]) & np.isfinite(HM["build"][0]["SPY"]); b = float(np.polyfit(HM["build"][0]["SPY"][fin], HM["build"][0]["UVXY"][fin], 1)[0])
    for p in PER:
        h1, op = HM[p]; P[p][1] = np.column_stack([h1["QQQ"] - h1["SPY"], h1["IWM"] - h1["SPY"], op["QQQ"] - op["SPY"], op["IWM"] - op["SPY"], np.mean([h1[s] for s in BIG], axis=0) - h1["SPY"], h1["SMH"] - h1["SPY"], h1["HYG"], h1["TLT"], h1["UVXY"] - b * h1["SPY"]])
    out = dict(periods=list(PER), rows={p: int(len(P[p][0])) for p in PER}, uvxy_slope_build=round(b, 3), have_value_pct={p: {nm: round(float(np.isfinite(P[p][1][:, j]).mean() * 100), 1) for j, nm in enumerate(NAMES)} for p in PER},
               parity="3-point trade counts equal the filed card: %s" % {p: int((NET[p] >= 3 - 1e-9).sum()) for p in PER})

    def pool(masks, sign=1.0):
        xs = [P[p][0].exc.to_numpy()[masks[p]] * sign for p in PER]; ds = [P[p][0].d.to_numpy()[masks[p]] for p in PER]
        return dict(score=round(H.score(np.concatenate(xs), np.concatenate(ds)), 2), mean=round(float(np.concatenate(xs).mean()), 1), n=[int(len(x)) for x in xs], means=[round(float(x.mean()), 1) for x in xs])
    prev = {p: np.r_[False, (P[p][0].d.to_numpy()[1:] == P[p][0].d.to_numpy()[:-1]) & (P[p][0].t.to_numpy()[1:] - P[p][0].t.to_numpy()[:-1] == 60)] for p in PER}; rows, ST, CUTS = [], {}, {}
    for j, nm in enumerate(NAMES):
        col = P["build"][1][:, j]; lo, hi = np.quantile(col[np.isfinite(col)], [1 / 3, 2 / 3]); CUTS[nm] = [float(lo), float(hi)]
        for state, f in (("HIGH", lambda a, hi=hi: a > hi), ("LOW", lambda a, lo=lo: a < lo)):
            st = {p: f(P[p][1][:, j]) for p in PER}
            for form, masks in (("is", st), ("turns", {p: st[p] & prev[p] & ~np.r_[False, st[p][:-1]] for p in PER})):
                key = "%s | %s %s" % (nm, form, state)
                if not all(m.sum() >= 40 for m in masks.values()): rows.append(dict(measure=nm, state="%s %s" % (form, state), word="too few rows", n=[int(m.sum()) for m in masks.values()])); continue
                r = pool(masks); same = all(x > 0 for x in r["means"]) or all(x < 0 for x in r["means"]); ST[key] = masks
                rows.append(dict(measure=nm, state="%s %s" % (form, state), key=key, same_sign=bool(same), word=(("PASS" if abs(r["score"]) >= 3.3 else "LEAN") if (same and abs(r["score"]) >= 2.5) else "-"), **r))
    R = pd.DataFrame(rows); out["cuts_build"] = CUTS; out["screen"] = dict(tries=int((R.word != "too few rows").sum()), all=rows, passes=[r for r in rows if r["word"] == "PASS"], leans=[r for r in rows if r["word"] == "LEAN"])
    # step 2: the card with the passes added
    def card(net, p):
        D = P[p][0]; o = {}
        for bar in (3, 4):
            x = D[net >= bar - 1e-9]; o[str(bar)] = dict(n=int(len(x)), a_year=round(len(x) / H.YEARS[p], 1), after_cost=round(float(x.rem.mean() - H.COST), 1) if len(x) else None, right=round(float((x.rem > 0).mean() * 100)) if len(x) else None, money_a_year=round(float((x.rem - H.COST).sum() / H.YEARS[p])) if len(x) else 0)
        return o
    base = {p: card(NET[p], p) for p in PER}; out["card_frozen"] = base
    if out["screen"]["passes"]:
        N2 = {p: NET[p] + sum(np.where(ST[r["key"]][p], round(r["score"], 1), 0.0) for r in out["screen"]["passes"]) for p in PER}; v2 = {p: card(N2[p], p) for p in PER}; out["card_v2"] = v2
        out["READING"] = "BIGGER EDGE" if all(v2[p]["3"]["n"] and v2[p]["3"]["after_cost"] >= base[p]["3"]["after_cost"] + 2 and v2[p]["3"]["money_a_year"] >= base[p]["3"]["money_a_year"] for p in PER) else "VOTE PASSES, CARD NOT BETTER"
    else: out["READING"] = "NO NEW VOTE"
    # beside the verdict: the frozen card's 3-point trades by each measure's thirds
    split = {}
    for j, nm in enumerate(NAMES):
        lo, hi = CUTS[nm]; split[nm] = {}
        for p in PER:
            m = NET[p] >= 3 - 1e-9; a = P[p][1][:, j]; x = P[p][0].rem.to_numpy() - H.COST
            split[nm][p] = {lab: dict(n=int((m & mm).sum()), after_cost=round(float(x[m & mm].mean()), 1) if (m & mm).sum() else None) for lab, mm in (("LOW", a < lo), ("MID", (a >= lo) & (a <= hi)), ("HIGH", a > hi))}
    out["frozen_card_trades_by_thirds"] = split
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    print("rows", out["rows"], "| UVXY slope", out["uvxy_slope_build"], "|", out["parity"]); print("rows with a value %:", out["have_value_pct"])
    for r in sorted([r for r in rows if "score" in r], key=lambda r: -abs(r["score"])): print("  %-40s %-11s score %+5.2f means %s n %s %s" % (r["measure"][:40], r["state"], r["score"], r["means"], r["n"], r["word"] + (" *same sign" if r["same_sign"] else "")))
    print("tries", out["screen"]["tries"], "PASS", len(out["screen"]["passes"]), "LEAN", len(out["screen"]["leans"]), "| frozen card:", base, "| v2:", out.get("card_v2")); print("READING:", out["READING"])
    for nm in NAMES: print("  split %-40s %s" % (nm[:40], {p: {k: (v["n"], v["after_cost"]) for k, v in split[nm][p].items()} for p in PER}))
