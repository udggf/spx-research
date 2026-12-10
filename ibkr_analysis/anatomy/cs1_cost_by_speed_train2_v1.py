#!/usr/bin/env python3
"""PREREG CS1 (`cs1_cost_by_speed_train2_v1.py`): cost of a random-side at-the-money option trade against the size of the move,
by tenth of market speed (realised volatility of the last 30 one-minute SPY returns, ranked in the previous 60 trading days).
SPX (friend_spx, 3 Apr 2023 - 30 Apr 2026) and SPY (quote cache, 3 Nov 2025 - 30 Apr 2026). May-Oct 2026 is never loaded.
A measurement only: no model, no signal. Reads quote files and SPY bars; touches nothing of the forward books."""
import glob, json, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd

MM = os.path.expanduser("~/mm"); OUT = os.path.join(MM, "ag_work", "cs1"); os.makedirs(OUT, exist_ok=True)
LAST = "2026-04-30"
HOLDS = (15, 60)
COMM = {"SPX": 0.026, "SPY": 0.014}   # round trip, dollars a share of the option


def spy_bars():
    fs = [f for f in sorted(glob.glob(MM + "/in/moomoo/1m/SPY/*.parquet")) if "2023-01" <= os.path.basename(f)[:7] <= "2026-04"]
    raw = pd.concat([pd.read_parquet(f, columns=["time_key", "close"]) for f in fs], ignore_index=True)
    ts = pd.to_datetime(raw["time_key"].astype(str)); raw["date"] = ts.dt.strftime("%Y-%m-%d"); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(int)
    b = raw[(raw["m"] >= 571) & (raw["m"] <= 960) & (raw["date"] <= LAST)].drop_duplicates(["date", "m"]).sort_values(["date", "m"])
    return {d: g.set_index("m")["close"] for d, g in b.groupby("date")}


def chain(und, day):
    """{dte: DataFrame indexed by (cp, K, minute) with bid, ask} for the same-day and the next expiry."""
    if und == "SPX":
        d = pd.read_parquet(os.path.join(MM, "gex", "friend_spx", day + ".cbbo.parquet"), columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"])
        s = d["symbol"].astype(str); d["exp"] = s.str[6:12]; d["cp"] = s.str[12]; d["K"] = s.str[13:21].astype(np.int64) / 1000.0
        t = d["ts_recv"].dt.tz_convert("America/New_York"); d["minute"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
        d = d.rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"})
        today = day[2:4] + day[5:7] + day[8:10]; exps = sorted(d["exp"].unique()); out = {}
        if today in exps: out[0] = d[d["exp"] == today]
        later = [e for e in exps if e > today]
        if later: out[1] = d[d["exp"] == later[0]]
    else:
        out = {}
        for dte, sub in ((0, "claude_cache_spy0dte"), (1, "claude_cache_spy1dte")):
            p = os.path.join(MM, "conf_v1", sub, day + ".parquet")
            if os.path.exists(p):
                out[dte] = pd.read_parquet(p, columns=["minute", "right", "K", "bid", "ask"]).rename(columns={"right": "cp"})
    return {k: v[["cp", "K", "minute", "bid", "ask"]].astype({"bid": float, "ask": float}).drop_duplicates(["cp", "K", "minute"]).set_index(["cp", "K", "minute"]).sort_index() for k, v in out.items()}


def one_day(args):
    und, day, px = args
    rows = []
    try:
        ch = chain(und, day)
    except Exception as e:
        return [("ERR", und, day, str(e)[:80])]
    lr = np.log(px).diff()
    for dte, q in ch.items():
        for e in range(585, 941, 5):
            if e not in px.index or e - 30 not in px.index: continue
            rv = float(np.sqrt((lr.loc[e - 29:e] ** 2).sum()))
            try:
                c_e = q.xs(("C", e), level=("cp", "minute")); p_e = q.xs(("P", e), level=("cp", "minute"))
            except KeyError:
                continue
            j = c_e.join(p_e, lsuffix="_c", rsuffix="_p", how="inner")
            j = j[(j["bid_c"] > 0) & (j["bid_p"] > 0) & (j["ask_c"] >= j["bid_c"]) & (j["ask_p"] >= j["bid_p"])]
            if not len(j): continue
            k = (((j["bid_c"] + j["ask_c"]) - (j["bid_p"] + j["ask_p"])).abs()).idxmin()
            r = j.loc[k]; S = float(k + (r["bid_c"] + r["ask_c"]) / 2 - (r["bid_p"] + r["ask_p"]) / 2)
            ask_in = 0.5 * (r["ask_c"] + r["ask_p"]); hs_in = 0.25 * ((r["ask_c"] - r["bid_c"]) + (r["ask_p"] - r["bid_p"]))
            for H in HOLDS:
                x = e + H
                if x > 955 or x not in px.index or (H == 60 and e > 900): continue
                try:
                    cx = q.loc[("C", k, x)]; pxq = q.loc[("P", k, x)]
                except KeyError:
                    continue
                bc = cx["bid"] if np.isfinite(cx["bid"]) else 0.0; bp = pxq["bid"] if np.isfinite(pxq["bid"]) else 0.0
                mid_out = 0.25 * ((bc + cx["ask"]) + (bp + pxq["ask"])) if np.isfinite(cx["ask"]) and np.isfinite(pxq["ask"]) else np.nan
                pnl_q = 0.5 * (bc + bp) - ask_in                          # random side, quotes crossed, dollars a share
                hs_out = (mid_out - 0.5 * (bc + bp)) if np.isfinite(mid_out) else np.nan
                rows.append((und, day, dte, e, H, rv, S, ask_in, pnl_q, hs_in, hs_out, abs(float(px.loc[x]) / float(px.loc[e]) - 1.0)))
    return rows


def main():
    bars = spy_bars()
    spx_days = sorted(os.path.basename(f)[:10] for f in glob.glob(MM + "/gex/friend_spx/*.cbbo.parquet"))
    spy_days = sorted(os.path.basename(f)[:10] for f in glob.glob(MM + "/conf_v1/claude_cache_spy0dte/*.parquet"))
    jobs = [("SPX", d, bars[d]) for d in spx_days if "2023-04-03" <= d <= LAST and d in bars] + [("SPY", d, bars[d]) for d in spy_days if d <= LAST and d in bars]
    assert all(j[1] <= LAST for j in jobs)
    print("days: SPX %d, SPY %d" % (sum(j[0] == "SPX" for j in jobs), sum(j[0] == "SPY" for j in jobs)), flush=True)
    rows, errs = [], []
    with ProcessPoolExecutor(max_workers=3) as ex:
        for i, r in enumerate(ex.map(one_day, jobs, chunksize=4)):
            for x in r:
                (errs if x[0] == "ERR" else rows).append(x)
            if i % 150 == 0: print("  day", i, "rows", len(rows), flush=True)
    R = pd.DataFrame(rows, columns=["und", "date", "dte", "e", "H", "rv", "S", "ask_in", "pnl_q", "hs_in", "hs_out", "absmove"])
    R.to_parquet(os.path.join(OUT, "cs1_rows.parquet"), index=False)
    # market-speed tenth: rank of rv among all clock points of the previous 60 trading days (one value per date and minute)
    sp = R.drop_duplicates(["date", "e"])[["date", "e", "rv"]].sort_values(["date", "e"]); days = sorted(sp["date"].unique()); by = {d: g["rv"].to_numpy() for d, g in sp.groupby("date")}
    tenth = {}
    for i, d in enumerate(days):
        if i < 20: continue
        ref = np.sort(np.concatenate([by[x] for x in days[max(0, i - 60):i]]))
        for e, v in zip(sp.loc[sp["date"] == d, "e"], by[d]):
            tenth[(d, int(e))] = int(min(9, np.searchsorted(ref, v) * 10 // len(ref))) + 1
    R["tenth"] = [tenth.get((d, int(e))) for d, e in zip(R["date"], R["e"])]
    R = R.dropna(subset=["tenth"]).copy(); R["tenth"] = R["tenth"].astype(int)
    vx = pd.read_csv(MM + "/oos/VIX_History_ext.csv"); vx["date"] = pd.to_datetime(vx["DATE"], format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
    vx = vx.sort_values("date").drop_duplicates("date").set_index("date")["CLOSE"]; prev = vx.shift(1)
    rk = prev.rolling(250, min_periods=120).apply(lambda w: (w[:-1] < w[-1]).mean(), raw=True)
    R["vix_tenth"] = R["date"].map(lambda d: (int(min(9, rk.get(d) * 10)) + 1) if d in rk.index and np.isfinite(rk.get(d)) else np.nan)
    comm = R["und"].map(COMM)
    to_c = 68000.0 / R["S"]                                    # dollars a share of the option -> cents of the underlying at a $680 price
    R["cost_c"] = (-(R["pnl_q"]) + comm) * to_c / 0.5          # all-in loss of the random side, at a delta of 0.5
    R["spread_c"] = (R["hs_in"] + R["hs_out"]) * to_c / 0.5
    R["comm_c"] = comm * to_c / 0.5
    R["move_c"] = R["absmove"] * 68000.0
    R["prem_pct"] = (R["hs_in"] + R["hs_out"].fillna(R["hs_in"])) * 2 / R["ask_in"] * 100

    def cell(g):
        c = float(g["cost_c"].mean()); mv = float(g["move_c"].mean())
        return {"n": int(len(g)), "premium_usd": round(float(g["ask_in"].mean()) * 100, 0), "cost_c": round(c, 2), "spread_c": round(float(g["spread_c"].mean()), 2), "comm_c": round(float(g["comm_c"].mean()), 2),
                "move_c": round(mv, 1), "cost_over_move": round(c / mv, 3), "breakeven_hit_pct": round(50 + 100 * c / (2 * mv), 2), "before_1030_pct": round(100 * float((g["e"] < 630).mean()), 0)}

    out = {"errors": len(errs), "rows": int(len(R))}
    for und in ("SPX", "SPY"):
        for dte in (0, 1):
            for H in HOLDS:
                g = R[(R["und"] == und) & (R["dte"] == dte) & (R["H"] == H)]
                if len(g) < 500: continue
                key = "%s_%dDTE_%dm" % (und, dte, H)
                o = {"all": cell(g), "by_speed_tenth": {str(t): cell(x) for t, x in g.groupby("tenth")}, "by_vix_tenth": {str(int(t)): cell(x) for t, x in g.dropna(subset=["vix_tenth"]).groupby("vix_tenth")}}
                if und == "SPX":
                    hv = {}
                    for nm, x in (("Apr2023_Sep2024", g[g["date"] < "2024-10-01"]), ("Oct2024_Apr2026", g[g["date"] >= "2024-10-01"])):
                        hv[nm] = {"all": cell(x), "fastest_tenth": cell(x[x["tenth"] == 10]), "slowest_tenth": cell(x[x["tenth"] == 1])}
                        hv[nm]["fastest_minus_all_points"] = round(hv[nm]["fastest_tenth"]["breakeven_hit_pct"] - hv[nm]["all"]["breakeven_hit_pct"], 2)
                    o["halves"] = hv
                out[key] = o
    p = out.get("SPX_0DTE_15m", {}).get("halves")
    if p:
        d = [v["fastest_minus_all_points"] for v in p.values()]
        out["reading_SPX_0DTE_15m"] = "LEVER" if all(x <= -3.0 for x in d) else ("WEAK LEVER" if all(x <= -1.5 for x in d) else "NO LEVER")
        out["reading_detail"] = d
    json.dump(out, open(os.path.join(OUT, "cs1_results_v1.json"), "w"), indent=1)
    for key in ("SPX_0DTE_15m", "SPX_0DTE_60m", "SPX_1DTE_15m", "SPX_1DTE_60m", "SPY_0DTE_15m", "SPY_1DTE_15m"):
        if key not in out: continue
        print("==", key, "| all:", out[key]["all"])
        for t in sorted(out[key]["by_speed_tenth"], key=int):
            v = out[key]["by_speed_tenth"][t]
            print("   speed tenth %2s: n %6d | cost %6.2fc (spread %5.2f, commission %4.2f) | move %6.1fc | cost / move %.3f | break-even hit rate %.2f%% | before 10:30 %3.0f%%" % (
                t, v["n"], v["cost_c"], v["spread_c"], v["comm_c"], v["move_c"], v["cost_over_move"], v["breakeven_hit_pct"], v["before_1030_pct"]))
    print("READING (SPX same-day, 15 minutes):", out.get("reading_SPX_0DTE_15m"), out.get("reading_detail"), "| halves:", json.dumps(p)[:900] if p else None)
    print("errors:", len(errs), errs[:3])


if __name__ == "__main__":
    main()
