#!/usr/bin/env python3
"""PREREG_2026-12-03_n6-gate-trades-as-real-options_v1.md (`n6_option_reprice_train2_v1.py`): the 907 gate trades as real SPY options.
Descriptive, read-only. Only the trade days themselves are loaded; the last trade is 19 Nov 2025, so no reserved period is read."""
import datetime as dtm, glob, json, os, sys, time
import numpy as np
import pandas as pd
import pyarrow.dataset as pads

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import n6_inputs_lib as L

T0 = time.time(); P = lambda *a: print(*a, flush=True)  # noqa: E731
IN = os.path.join(L.MM, "in"); FEE = 1.40 / 100.0
T = pd.read_csv(os.path.join(HERE, "n6_out", "n6_gate_trades_v1.csv")); assert len(T) == 907 and int(T["date"].max()) <= 20251119
D = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); sym = D["dec_sym"].astype(int)
key = pd.Series(np.arange(len(dt)), index=pd.MultiIndex.from_arrays([sym, dt, tm])); ix = key.reindex(pd.MultiIndex.from_arrays([np.zeros(len(T), int), T["date"], T["tm"]])).to_numpy().astype(np.int64)
T["entm"] = D["dec_entm"].astype(np.int64)[ix]; T["exm"] = D["Y_exm"].astype(np.int64)[ix, T["action"].to_numpy()]; T["right"] = np.where(T["action"] == 1, "C", "P")
assert (T["entm"] > T["tm"]).all() and (T["exm"] > T["entm"]).all()
spy = L.load_rth("SPY", cols=("close",)); spy["di"] = L.date_int(spy["date"]); sc = spy.set_index(["di", "m"])["close"]
T["spy_in"] = sc.reindex(pd.MultiIndex.from_arrays([T["date"], T["entm"]])).to_numpy(); T["spy_out"] = sc.reindex(pd.MultiIndex.from_arrays([T["date"], T["exm"]])).to_numpy()
assert T["spy_in"].notna().all() and T["spy_out"].notna().all()
T["d"] = pd.to_datetime(T["date"].astype(str)).dt.date; days = sorted(T["d"].unique())

# expiries on file, by yearly file
DS = {y: pads.dataset(os.path.join(IN, "hf_spy_options", "hf_spy_options_%d.parquet" % y)) for y in (2022, 2023, 2024, 2025)}
import bisect, pyarrow.compute as pc
allexp = sorted({e for y in DS for e in pc.unique(DS[y].to_table(columns=["expiry"]).column("expiry")).to_pylist()})
T["expiry"] = [allexp[bisect.bisect_left(allexp, d)] for d in T["d"]]; T["dte"] = [(e - d).days for e, d in zip(T["expiry"], T["d"])]
P("[reprice] expiry used: same day %d trades, 1 day %d, 2-3 days %d, more %d [%.0fs]" % ((T["dte"] == 0).sum(), (T["dte"] == 1).sum(), ((T["dte"] >= 2) & (T["dte"] <= 3)).sum(), (T["dte"] > 3).sum(), time.time() - T0))


def day_bars(d, e):
    """Option trade bars of expiry e on New York day d: start minute as minutes after midnight, New York time."""
    tb = DS[e.year].to_table(columns=["ts", "right", "strike", "close", "volume"], filter=pads.field("expiry") == e).to_pandas()
    ny = tb["ts"].dt.tz_convert("America/New_York"); tb = tb[ny.dt.date == d].copy(); ny = ny[tb.index]
    tb["ms"] = (ny.dt.hour * 60 + ny.dt.minute).to_numpy(); return tb


cache = {}
def bars(d, e):
    if (d, e) not in cache: cache.clear(); cache[(d, e)] = day_bars(d, e)
    return cache[(d, e)]


def last_px(g, m_end):
    """Last trade-bar close of a contract for the SPY minute ending m_end (option start minute m_end - 1), or within 3 minutes before."""
    x = g[(g["ms"] <= m_end - 1) & (g["ms"] >= m_end - 4)]
    return (float(x.sort_values("ms")["close"].iloc[-1]), int(m_end - 1 - x["ms"].max())) if len(x) else (np.nan, -1)


# rule 2: the timing convention, measured on the first 40 trade days
cc = {0: [], 1: [], 2: []}
for d in days[:40]:
    e = allexp[bisect.bisect_left(allexp, d)]; b = bars(d, e); di = int(d.strftime("%Y%m%d")); s10 = float(sc.get((di, 600), np.nan))
    if not len(b) or s10 != s10: continue
    c = b[b["right"] == "C"]; k = c["strike"].unique(); k0 = k[np.argmin(np.abs(k - s10))]; o = c[c["strike"] == k0].set_index("ms")["close"].sort_index()
    for sh in cc:
        sp = pd.Series({m - sh: v for m, v in sc.xs(di, level=0).items()}); j = o.index.intersection(sp.index)
        if len(j) > 50: cc[sh].append(np.corrcoef(np.diff(o.loc[j].to_numpy()), np.diff(sp.loc[j].to_numpy()))[0, 1])
cal = {sh: round(float(np.nanmean(v)), 3) for sh, v in cc.items()}; best = max(cal, key=cal.get)
P("[reprice] timing check: correlation of minute changes, option start minute against SPY end minute less 0 / 1 / 2: %s -> best shift %d" % (cal, best))
assert best == 1, "the option bars are not start-labelled as assumed: stopped"

rows = []
for d in days:
    td = T[T["d"] == d]; e = td["expiry"].iloc[0]; b = bars(d, e); qf = os.path.join(IN, "opra_0dte", "%s.parquet" % d.isoformat()); q = None
    if e == d and os.path.exists(qf):
        q = pd.read_parquet(qf, columns=["bid_px_00", "ask_px_00", "symbol"]).reset_index(); ny = pd.to_datetime(q["ts_recv"]).dt.tz_convert("America/New_York"); q["m"] = (ny.dt.hour * 60 + ny.dt.minute).to_numpy()
        body = q["symbol"].str.strip().str[-15:]; q["right"] = body.str[6]; q["strike"] = body.str[7:].astype(float) / 1000.0; q = q[(q["bid_px_00"] > 0) & (q["ask_px_00"] > q["bid_px_00"] - 1e-9)]
    for _, r in td.iterrows():
        rec = {"date": int(r["date"]), "tm": int(r["tm"]), "right": r["right"], "dte": int(r["dte"]), "spy_result_c": float(r["result_c"]), "u": float(r["u"]), "spy_in": float(r["spy_in"]), "priced": False}
        g = b[b["right"] == r["right"]]; near = g[(g["ms"] <= r["entm"] - 1) & (g["ms"] >= r["entm"] - 4)]
        if len(near):
            ks = near["strike"].unique(); K = float(ks[np.argmin(np.abs(ks - r["spy_in"]))]); gk = g[g["strike"] == K]; pin, lag_in = last_px(gk, r["entm"]); pout, lag_out = last_px(gk, r["exm"])
            rec.update(strike=K, opt_in=pin, opt_out=pout, lag_in=lag_in, lag_out=lag_out)
            if pin == pin and pout == pout and pin > 0:
                rec["priced"] = True; rec["A_usd"] = 100.0 * (pout - pin - FEE); rec["A_ret"] = 100.0 * (pout - pin - FEE) / pin
                if q is not None:
                    qk = q[(q["right"] == r["right"]) & (np.abs(q["strike"] - K) < 1e-6)]
                    qi = qk[(qk["m"] <= r["entm"]) & (qk["m"] >= r["entm"] - 3)].sort_values("m"); qo = qk[(qk["m"] <= r["exm"]) & (qk["m"] >= r["exm"] - 3)].sort_values("m")
                    if len(qi) and len(qo):
                        ask = float(qi["ask_px_00"].iloc[-1]); bid_in = float(qi["bid_px_00"].iloc[-1]); bid = float(qo["bid_px_00"].iloc[-1]); ask_out = float(qo["ask_px_00"].iloc[-1])
                        rec.update(quoted=True, ask_in=ask, bid_out=bid, spread_in=ask - bid_in, spread_out=ask_out - bid, B_usd=100.0 * (bid - ask - FEE), B_ret=100.0 * (bid - ask - FEE) / ask,
                                   mid_usd=100.0 * ((bid + ask_out) / 2 - (ask + bid_in) / 2 - FEE))
        rows.append(rec)
R = pd.DataFrame(rows); R.to_csv(os.path.join(HERE, "n6_out", "n6_option_reprice_trades_v1.csv"), index=False); R["year"] = R["date"] // 10000
P("[reprice] priced %d of %d trades [%.0fs]" % (int(R["priced"].sum()), len(R), time.time() - T0))


def cr1(v, g):
    v = np.asarray(v, float); s = pd.Series(v - v.mean()).groupby(np.asarray(g)).sum().to_numpy(); G = len(s)
    return float(np.sqrt((s ** 2).sum()) / len(v) * np.sqrt(G / max(G - 1, 1))) if G > 1 else float("nan")


def line(x, col, nm, out):
    v = x[col].to_numpy(float); u = x[col.replace("_ret", "_usd")].to_numpy(float) if col.endswith("_ret") else None; se = cr1(v, x["date"].to_numpy())
    out[nm] = {"trades": int(len(v)), "mean": round(float(v.mean()), 2), "se": round(se, 2), "t": round(float(v.mean() / se), 2) if se == se and se > 0 else None, "winners_pct": round(100 * float((v > 0).mean()), 1),
               "mean_usd_a_contract": None if u is None else round(float(u.mean()), 2), "se_usd": None if u is None else round(cr1(u, x["date"].to_numpy()), 2)}
    P("   %-44s trades %4d | return on premium %+6.2f%% +- %5.2f (t %s) | $ a contract %s | winners %4.1f%%" % (nm, len(v), v.mean(), se, out[nm]["t"], "n/a" if u is None else "%+7.2f +- %5.2f" % (u.mean(), out[nm]["se_usd"]), out[nm]["winners_pct"]))


out = {"timing_check": cal, "priced": int(R["priced"].sum()), "not_priced": int((~R["priced"]).sum())}; Rp = R[R["priced"]].copy()
P("\n== not priced: %d trades; their SPY result %+.1f cents before cost (all trades: %+.1f; priced: %+.1f)" % ((~R["priced"]).sum(), R.loc[~R["priced"], "spy_result_c"].mean() if (~R["priced"]).any() else float("nan"), R["spy_result_c"].mean(), Rp["spy_result_c"].mean()))
P("   median premium paid $%.2f a share (%.2f%% of SPY); median hold %d minutes; expiry same day for %.0f%% of priced trades; entry price older than the entry minute on %.0f%%" % (
    Rp["opt_in"].median(), 100 * (Rp["opt_in"] / Rp["spy_in"]).median(), int((T["exm"] - T["entm"]).median()), 100 * (Rp["dte"] == 0).mean(), 100 * (Rp["lag_in"] > 0).mean()))
slope = float(np.polyfit(Rp["spy_result_c"] * Rp["spy_in"] / 680.0, 100.0 * (Rp["opt_out"] - Rp["opt_in"]), 1)[0])
out["option_cents_per_spy_cent"] = round(slope, 3); P("   one cent of SPY in the trade's favour was worth %.2f option cents on average (realised sensitivity)" % slope)
P("\n== A. at trade prices, fees charged, no spread added")
out["A"] = {}; line(Rp, "A_ret", "all priced trades", out["A"])
for y in (2022, 2023, 2024, 2025): line(Rp[Rp["year"] == y], "A_ret", "  %d" % y, out["A"])
for lo, hi, nm in ((0, 0.8, "  calm (volatility under 0.8)"), (0.8, 1.3, "  normal"), (1.3, 99, "  volatile (above 1.3)")): line(Rp[(Rp["u"] >= lo) & (Rp["u"] < hi)], "A_ret", nm, out["A"])
Q = Rp[Rp.get("quoted", False) == True].copy() if "quoted" in Rp else Rp.iloc[:0]  # noqa: E712
if len(Q) >= 20:
    P("\n== B. at bid and ask where quotes exist (2022-2023 same-day days): buy at the ask, sell at the bid, fees charged")
    out["B"] = {}; line(Q, "B_ret", "quoted trades, at bid and ask", out["B"]); line(Q, "A_ret", "the same trades at trade prices (A)", out["B"])
    cost = (Q["A_usd"] - Q["B_usd"]) / 100.0; sp = (Q["spread_in"] + Q["spread_out"]) / 2.0
    out["spread"] = {"median_quoted_spread_usd": round(float(sp.median()), 3), "mean_quoted_spread_usd": round(float(sp.mean()), 3), "median_round_trip_cost_vs_trade_prices_usd": round(float(cost.median()), 3), "mean_round_trip_cost_vs_trade_prices_usd": round(float(cost.mean()), 3),
                     "spread_pct_of_premium_median": round(100 * float((sp / Q["opt_in"]).median()), 2)}
    P("   quoted spread: median $%.3f, mean $%.3f a share (%.1f%% of the premium); round-trip cost against trade prices: median $%.3f, mean $%.3f" % (sp.median(), sp.mean(), 100 * (sp / Q["opt_in"]).median(), cost.median(), cost.mean()))
    med = float(cost.median()); Rp["C_usd"] = Rp["A_usd"] - 100.0 * med; Rp["C_ret"] = 100.0 * (Rp["opt_out"] - Rp["opt_in"] - FEE - med) / Rp["opt_in"]
    P("\n== C. ESTIMATE for all priced trades: A less the median measured round-trip cost of $%.3f a share" % med)
    out["C"] = {}; line(Rp, "C_ret", "all priced trades (estimate)", out["C"])
    for y in (2022, 2023, 2024, 2025): line(Rp[Rp["year"] == y], "C_ret", "  %d" % y, out["C"])
    eq = med / max(slope, 1e-6) * 100.0; out["cost_in_spy_cents_at_actual_price"] = round((med + FEE) / max(slope, 1e-6) * 100.0, 1)
    P("   the measured spread cost equals about %.1f cents of SPY move, %.1f with fees (the gate assumed 9 cents at a $680 SPY; the median SPY of these trades was $%.0f)" % (eq, out["cost_in_spy_cents_at_actual_price"], Rp["spy_in"].median()))
else:
    P("\n== B. fewer than 20 trades have quotes: no bid-ask result")
json.dump(out, open(os.path.join(HERE, "n6_out", "n6_option_reprice_results_v1.json"), "w"), indent=1, default=str)
P("REPRICE_END [%.0fs]" % (time.time() - T0))
