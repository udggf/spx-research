#!/usr/bin/env python3
"""PREREG_2026-12-06_fast-morning-continuation-2024-2025_v1.md: the fast-morning continuation rule (11:00, with the morning's move, 30 minutes) unchanged, on
2 Jan 2024 - 19 Nov 2025, priced on SPY option 1-minute TRADE bars at worst prices (entry at the bar's HIGH, exit at the bar's LOW). Option bars START-labelled
(bar sm covers sm..sm+1); SPY bars END-labelled. Writes ~/mm/ag_work/qms/fmc2223_tradebar_calib.json."""
import os, sys, json, time
import numpy as np, pandas as pd, pyarrow.dataset as pads
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import n6_inputs_lib as L
OUT = os.path.join(HERE, "qms"); os.makedirs(OUT, exist_ok=True); T0w = time.time(); P = lambda *a: print(*a, flush=True)  # noqa: E731
D0, D1, T, COMM = 20220110, 20231229, 660, 0.65
HALF = {20221125, 20230703, 20231124}
sp = L.load_rth("SPY", cols=("close",), first="2022-01", last="2023-12"); sp["di"] = L.date_int(sp["date"])
sp = sp[HO.keep(sp["di"].to_numpy()) & (sp["di"] <= D1)]; HO.refuse(sp["di"].to_numpy(), "fmc2425 bars")
DAYS = sorted(int(x) for x in sp["di"].unique()); DIX = {d: i for i, d in enumerate(DAYS)}
RAW = sp.pivot(index="di", columns="m", values="close").reindex(index=DAYS, columns=range(571, 961)).to_numpy(float)


def build_rvm(raw):                                                                               # as qms_train2_v2.py
    piv = pd.DataFrame(raw).ffill(axis=1).to_numpy(); lr2 = np.nan_to_num(np.diff(np.log(piv), axis=1) ** 2)
    return piv, np.concatenate([np.full((len(raw), 1), np.nan), np.sqrt(np.cumsum(lr2, axis=1))], axis=1)


PIV, RVM = build_rvm(RAW)


def state(d, piv, rvm):
    i = DIX[d]; j = T - 571
    if i < 20 or (pd.Timestamp(str(d)) - pd.Timestamp(str(DAYS[i - 20]))).days > 40: return None
    if not (np.isfinite(RAW[i, 0]) and np.isfinite(piv[i, j])): return None
    ref = np.nanmedian(rvm[i - 20:i, j]); x = rvm[i, j]
    if not (np.isfinite(ref) and ref > 0 and np.isfinite(x)): return None
    return "QUIET" if x <= 0.7 * ref else ("FAST" if x >= 1.5 * ref else "NORMAL")


def pick(g, spot):
    rec = g[(g["sm"] >= T - 10) & (g["sm"] <= T - 1)]; ks = np.sort(rec["strike"].unique())
    return None if not len(ks) else float(ks[int(np.argmin(np.abs(ks - spot)))])


DS = {y: pads.dataset(os.path.join(L.MM, "in", "hf_spy_options", f"hf_spy_options_{y}.parquet")) for y in (2022, 2023)}
rows, gaps, la_bad, rng = [], {}, 0, np.random.default_rng(13)
def gap(k): gaps[k] = gaps.get(k, 0) + 1
for d in DAYS:
    if d < D0 or d in HALF: continue
    i = DIX[d]; st = state(d, PIV, RVM)
    if st not in ("FAST", "NORMAL"): gap("no_or_quiet_state"); continue
    spot, base = PIV[i, T - 571], PIV[i, 0]
    if spot == base: gap("no_direction"); continue
    raw2 = RAW.copy(); raw2[i, T - 571 + 1:] = rng.uniform(1, 999, 390 - (T - 571 + 1)); raw2[i + 1:] = rng.uniform(1, 999, raw2[i + 1:].shape)
    p2, r2 = build_rvm(raw2); la_bad += int(state(d, p2, r2) != st or p2[i, T - 571] != spot or p2[i, 0] != base)
    side = 1 if spot > base else -1; R = "C" if side > 0 else "P"; dd = pd.Timestamp(str(d)).date()
    tb = DS[dd.year].to_table(columns=["ts", "right", "strike", "high", "low"], filter=(pads.field("expiry") == dd) & (pads.field("right") == R)).to_pandas()
    if not len(tb): gap("no_same_day_contracts"); continue
    ny = tb["ts"].dt.tz_convert("America/New_York"); tb = tb[(ny.dt.date == dd).to_numpy()].copy(); ny = ny[tb.index]
    tb["sm"] = (ny.dt.hour * 60 + ny.dt.minute).to_numpy(); tb = tb[tb["sm"] <= 959].sort_values("sm", kind="stable")
    K = pick(tb, spot)
    fake = pd.DataFrame({"right": R, "strike": [spot + 0.01] * 3, "sm": [T, T + 1, T + 30], "high": 1.0, "low": 1.0}); la_bad += int(pick(pd.concat([tb, fake]), spot) != K)
    if K is None: gap("no_strike"); continue
    c = tb[tb["strike"] == K]; assert not c["sm"].duplicated().any(), "two bars in one minute"; e = c[(c["sm"] >= T + 1) & (c["sm"] <= T + 5)]
    if not len(e): gap("no_entry_print"); continue
    esm = int(e["sm"].iloc[0]); ask = float(e["high"].iloc[0]); x = c[(c["sm"] >= esm + 30) & (c["sm"] <= esm + 45)]
    cost = 100.0 * ask + COMM
    if not len(x): gap("exit_gap"); rows.append(dict(date=d, state=st, side=side, cost=cost, usd=-cost, dropped=True)); continue
    sale = float(x["low"].iloc[0]); usd = 100.0 * (sale - ask) - COMM - (COMM if sale > 0 else 0.0)
    rows.append(dict(date=d, state=st, side=side, cost=cost, usd=usd, dropped=False, entry=ask, sale=sale, strike=K, spot=spot))
assert la_bad == 0, f"look-ahead test failed {la_bad}"
X = pd.DataFrame(rows); X.to_csv(os.path.join(OUT, "fmc2223_tradebar_calib.csv"), index=False)
P(f"[fmc2425] trades {int((~X['dropped']).sum())} (+{int(X['dropped'].sum())} dropped) on {X['date'].nunique()} days; gaps {gaps}; look-ahead 0 [{time.time() - T0w:.0f}s]")


def cs(x0, n=4000, seed=95):
    x = x0[~x0["dropped"]]
    if len(x) < 5: return {"days": int(len(x))}
    g = x.groupby("date"); u = g["usd"].sum(); c_ = g["cost"].sum(); i_ = np.random.default_rng(seed).integers(0, len(u), (n, len(u)))
    bb = u.to_numpy()[i_].sum(1) / c_.to_numpy()[i_].sum(1)
    return {"days": int(len(u)), "ret_per_dollar": float(u.sum() / c_.sum()), "lo95": float(np.percentile(bb, 2.5)), "hi95": float(np.percentile(bb, 97.5)),
            "win_pct": float((x["usd"] > 0).mean() * 100), "dropped": int(x0["dropped"].sum()), "ret_if_dropped_were_0": float(x0["usd"].sum() / x0["cost"].sum())}


F, N = X[X["state"] == "FAST"], X[X["state"] == "NORMAL"]
out = {"gaps": gaps, "FAST": cs(F), "NORMAL_control": cs(N), "FAST_by_year": {str(y): cs(g) for y, g in F.groupby(F["date"] // 10000)},
       "FAST_by_side": {("calls" if s > 0 else "puts"): cs(g) for s, g in F.groupby("side")}}
out["FAST_by_year_side"] = {f"{y}_{'calls' if s > 0 else 'puts'}": cs(g) for (y, s), g in F.groupby([F["date"] // 10000, "side"])}
def _draw(x, seed):
    x = x[~x["dropped"]]; g = x.groupby("date"); u, c_ = g["usd"].sum().to_numpy(), g["cost"].sum().to_numpy(); i_ = np.random.default_rng(seed).integers(0, len(u), (4000, len(u)))
    return u[i_].sum(1) / c_[i_].sum(1)
dd_ = _draw(F, 96) - _draw(N, 97); out["FAST_minus_NORMAL"] = {"diff": out["FAST"]["ret_per_dollar"] - out["NORMAL_control"]["ret_per_dollar"], "lo95": float(np.percentile(dd_, 2.5)), "hi95": float(np.percentile(dd_, 97.5))}
f = out["FAST"]; out["PASS"] = bool(f.get("ret_per_dollar", -1) > 0 and f.get("lo95", -1) > 0)
json.dump(out, open(os.path.join(OUT, "fmc2223_tradebar_calib.json"), "w"), indent=1, default=float); P("FMC2425_END")
