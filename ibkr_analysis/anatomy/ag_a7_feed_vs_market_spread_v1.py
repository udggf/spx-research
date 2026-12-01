"""Cycle A7: Is the Jan -> Apr spread widening the market or the feed?
Compares Nov 2025 - Apr 2026 monthly (STRICTLY <= 2026-04-30):
  1. 1-second SPY feed (`cycle8_data.npz`): mean spread, median, %==1c, %>5c, median size, 1s sig,
     and 10-min mean spread at 10:00 / 12:00 / 14:00.
  2. ATM SPY 0DTE option bid-ask spread (`claude_cache_spy0dte`, read-only) at 10:00, 12:00, 14:00 NY:
     spread in cents/share and % of mid premium, plus ATM mid premium ($) and ATM straddle (% of SPY).
     Standing pricing rule: missing bid = $0, require finite ask > 0 & ask >= bid; every drop counted.
  3. SPY 1-minute realized volatility (`~/mm/in/moomoo/1m/SPY/2025-11..2026-04.parquet`, 09:45-15:45 NY):
     mean |1m return| (cents at $680 and % of index), RMS 1m return (cents), daily intraday RV (%/day).
Design logged in CYCLE_LOG_0dte_v1.md BEFORE running (1 Dec 15:41 AEST).
Runs on train2 CPU only (1 worker):
  ~/mm/venv/bin/python -u ~/mm/ag_work/ag_a7_feed_vs_market_spread_v1.py
"""
import glob, json, math, os
import numpy as np
import pandas as pd

MM = os.path.expanduser("~/mm")
NPZ_PATH = os.path.join(MM, "conf_v1", "cycle8_data.npz")
D0_DIR = os.path.join(MM, "conf_v1", "claude_cache_spy0dte")
M1_DIR = os.path.join(MM, "in", "moomoo", "1m", "SPY")
OUT_JSON = os.path.join(MM, "ag_work", "ag_a7_results.json")

MONTHS = ["2025-11", "2025-12", "2026-01", "2026-02", "2026-03", "2026-04"]
MARKS = [(600, "10:00"), (720, "12:00"), (840, "14:00")]


def load_opt_day(path):
    df = pd.read_parquet(path, columns=["minute", "right", "K", "bid", "ask"])
    if not len(df):
        return None
    out = {}
    for (r, k), g in df.groupby(["right", "K"], sort=False):
        ms = g["minute"].to_numpy(dtype=int)
        bs = g["bid"].to_numpy(dtype=float)
        aks = g["ask"].to_numpy(dtype=float)
        out[(r, float(k))] = {int(mi): (float(bi), float(ai)) for mi, bi, ai in zip(ms, bs, aks)}
    return out


def atm_spread_at(Q, e):
    """Select ATM strike by min |call_mid - put_mid| at minute e (fallback +1, +2).
    Standing pricing rule: missing bid -> 0.0; require finite ask > 0 and ask >= bid0.
    Returns dict or None (if no valid pair)."""
    ks = sorted({k for (r, k) in Q if r == "C" and ("P", k) in Q})
    best = None
    for k in ks:
        gc, gp = Q[("C", k)], Q[("P", k)]
        m_hit = next((e + dm for dm in (0, 1, 2) if (e + dm) in gc and (e + dm) in gp), None)
        if m_hit is None:
            continue
        cb, ca = gc[m_hit]
        pb, pa = gp[m_hit]
        if not (np.isfinite(ca) and ca > 0 and np.isfinite(pa) and pa > 0):
            continue
        cb_miss = not np.isfinite(cb)
        pb_miss = not np.isfinite(pb)
        cb0 = 0.0 if cb_miss else max(cb, 0.0)
        pb0 = 0.0 if pb_miss else max(pb, 0.0)
        if ca < cb0 or pa < pb0:
            continue
        cmid = 0.5 * (cb0 + ca)
        pmid = 0.5 * (pb0 + pa)
        if cmid <= 0 or pmid <= 0:
            continue
        diff = abs(cmid - pmid)
        if best is None or diff < best[0]:
            cspr = ca - cb0
            pspr = pa - pb0
            best = (diff, {
                "K": k, "m_hit": m_hit,
                "c_spr_c": cspr * 100.0, "p_spr_c": pspr * 100.0,
                "avg_spr_c": 0.5 * (cspr + pspr) * 100.0,
                "c_spr_pct": (cspr / cmid) * 100.0, "p_spr_pct": (pspr / pmid) * 100.0,
                "avg_spr_pct": 0.5 * (cspr / cmid + pspr / pmid) * 100.0,
                "avg_mid": 0.5 * (cmid + pmid),
                "straddle": cmid + pmid,
                "fwd": k + (cmid - pmid),
                "any_bid_miss": int(cb_miss or pb_miss),
                "any_bid_zero": int(cb0 == 0.0 or pb0 == 0.0),
            })
    return best[1] if best is not None else None


def main():
    # 1. FEED STATS FROM cycle8_data.npz (STRICTLY <= 2026-04-30)
    Z = np.load(NPZ_PATH, allow_pickle=False)
    dates_all = np.array([str(x) for x in Z["dates"]])
    keep_idx = np.nonzero(dates_all <= "2026-04-30")[0]
    dates = dates_all[keep_idx]
    assert max(dates) <= "2026-04-30", "SEAL BREACH!"

    dbid = Z["dbid"][keep_idx].astype(np.int64)
    sprc = Z["sprc"][keep_idx].astype(np.int64)
    bs_raw = Z["bs"][keep_idx].astype(np.float64)
    az_raw = Z["az"][keep_idx].astype(np.float64)
    bid_raw = np.cumsum(dbid, axis=1) / 100.0
    mid_raw = bid_raw + 0.5 * (sprc / 100.0)
    D, S = bid_raw.shape

    r1 = np.diff(mid_raw, axis=1, prepend=mid_raw[:, :1])
    c1 = np.cumsum(r1, axis=1)
    c2 = np.cumsum(r1 ** 2, axis=1)
    W = 300
    m1 = (c1 - np.pad(c1, ((0, 0), (W, 0)))[:, :S]) / W
    m2 = (c2 - np.pad(c2, ((0, 0), (W, 0)))[:, :S]) / W
    sig = np.maximum(np.sqrt(np.maximum(m2 - m1 ** 2, 0.0)), 0.004)

    feed_by_m = {}
    for ym in MONTHS:
        idxs = [i for i, d in enumerate(dates) if d.startswith(ym)]
        sc = sprc[idxs, 900:22500]  # 09:45..15:45
        b_s = bs_raw[idxs, 900:22500]
        a_s = az_raw[idxs, 900:22500]
        sg = sig[idxs, 900:22500] * 100.0  # cents/s
        # Feed spread at 10:00 (s=1800), 12:00 (s=9000), 14:00 (s=16200), 10-min trailing mean
        m_sprs = {}
        for e_m, lbl in MARKS:
            s_m = (e_m - 570) * 60
            m_sprs[lbl] = float(sprc[idxs, s_m - 599:s_m + 1].mean())
        feed_by_m[ym] = {
            "days": len(idxs),
            "mean_spr_c": float(sc.mean()),
            "med_spr_c": float(np.median(sc)),
            "pct_1c": float((sc == 1).mean() * 100.0),
            "pct_gt5c": float((sc > 5).mean() * 100.0),
            "med_depth": float(0.5 * (np.median(b_s) + np.median(a_s))),
            "sig_1s_c": float(sg.mean()),
            "marks_spr_c": m_sprs,
        }

    # 2. ATM SPY 0DTE OPTION SPREADS FROM claude_cache_spy0dte (STRICTLY <= 2026-04-30)
    opt_rows = []
    opt_drops = {"missing_file": 0, "no_valid_atm_mark": 0, "bid_missing_set0": 0, "bid_zero": 0}
    opt_by_m = {}
    for ym in MONTHS:
        m_dates = [d for d in dates if d.startswith(ym)]
        for d in m_dates:
            p = os.path.join(D0_DIR, f"{d}.parquet")
            if not os.path.exists(p):
                opt_drops["missing_file"] += 1
                continue
            Q = load_opt_day(p)
            if Q is None:
                opt_drops["missing_file"] += 1
                continue
            for e_m, lbl in MARKS:
                info = atm_spread_at(Q, e_m)
                if info is None:
                    opt_drops["no_valid_atm_mark"] += 1
                    continue
                opt_drops["bid_missing_set0"] += info["any_bid_miss"]
                opt_drops["bid_zero"] += info["any_bid_zero"]
                info["date"] = d
                info["ym"] = ym
                info["mark"] = lbl
                info["straddle_pct"] = (info["straddle"] / info["fwd"]) * 100.0
                opt_rows.append(info)

    odf = pd.DataFrame(opt_rows)
    assert odf["date"].max() <= "2026-04-30"

    for ym in MONTHS:
        g = odf[odf["ym"] == ym]
        per_mark = {}
        for _, lbl in MARKS:
            gm = g[g["mark"] == lbl]
            per_mark[lbl] = {
                "n": int(len(gm)),
                "spr_c": float(gm["avg_spr_c"].mean()),
                "med_spr_c": float(gm["avg_spr_c"].median()),
                "spr_pct": float(gm["avg_spr_pct"].mean()),
                "mid": float(gm["avg_mid"].mean()),
                "straddle_pct": float(gm["straddle_pct"].mean()),
            }
        opt_by_m[ym] = {
            "n_marks": int(len(g)),
            "days": int(g["date"].nunique()),
            "pooled_spr_c": float(g["avg_spr_c"].mean()),
            "pooled_med_spr_c": float(g["avg_spr_c"].median()),
            "pooled_spr_pct": float(g["avg_spr_pct"].mean()),
            "pooled_mid": float(g["avg_mid"].mean()),
            "per_mark": per_mark,
        }

    # 3. SPY 1-MINUTE REALIZED VOLATILITY FROM moomoo 1m PARQUETS (ONLY 2025-11 .. 2026-04!)
    vol_by_m = {}
    for ym in MONTHS:
        p = os.path.join(M1_DIR, f"{ym}.parquet")
        assert os.path.exists(p), f"Missing {p}"
        mdf = pd.read_parquet(p, columns=["time_key", "close"])
        ts = pd.to_datetime(mdf["time_key"])
        mdf["date"] = ts.dt.strftime("%Y-%m-%d")
        assert mdf["date"].max() <= "2026-04-30", "SEAL BREACH!"
        mdf["min_of_day"] = ts.dt.hour * 60 + ts.dt.minute
        # Filter to exact same 09:45..15:45 NY window (and also check full RTH 09:31..16:00)
        rth = mdf[(mdf["min_of_day"] >= 585) & (mdf["min_of_day"] <= 945)].sort_values(["date", "min_of_day"]).copy()
        rth["ret"] = rth.groupby("date")["close"].pct_change()
        rth_v = rth.dropna(subset=["ret"])
        abs_c = rth_v["ret"].abs() * 68000.0  # cents at $680
        rms_c = float(np.sqrt((rth_v["ret"] ** 2).mean()) * 68000.0)
        day_rv = rth_v.groupby("date")["ret"].apply(lambda s: float(np.sqrt((s ** 2).sum()) * 100.0))  # %/day

        # Full RTH 09:31..16:00 check
        rth_full = mdf[(mdf["min_of_day"] >= 571) & (mdf["min_of_day"] <= 960)].sort_values(["date", "min_of_day"]).copy()
        rth_full["ret"] = rth_full.groupby("date")["close"].pct_change()
        rth_fv = rth_full.dropna(subset=["ret"])
        day_rv_full = rth_fv.groupby("date")["ret"].apply(lambda s: float(np.sqrt((s ** 2).sum()) * 100.0))

        vol_by_m[ym] = {
            "days": int(day_rv.shape[0]),
            "n_1m_bars": int(len(rth_v)),
            "mean_abs_1m_c": float(abs_c.mean()),
            "mean_abs_1m_pct": float(rth_v["ret"].abs().mean() * 100.0),
            "rms_1m_c": rms_c,
            "day_rv_0945_1545_pct": float(day_rv.mean()),
            "day_rv_full_rth_pct": float(day_rv_full.mean()),
        }

    # PRINT CLEAN DIAGNOSTIC TABLES
    print("=== CYCLE A7: FEED SPREAD vs ATM 0DTE OPTION SPREAD vs SPY 1-MINUTE REALIZED VOL (Nov 2025 - Apr 2026) ===\n")
    print(f"Option mark drops: {opt_drops}\n")

    print("1) SIDE-BY-SIDE MONTHLY SUMMARY:")
    hdr = (f"{'Month':7s} | {'Feed spr':>8s} {'==1c':>6s} {'Depth':>5s} {'1s sig':>7s} | "
           f"{'Opt spr':>8s} {'Opt %pm':>7s} {'Opt mid':>7s} | "
           f"{'|1m| c':>7s} {'RMS1m':>6s} {'DayRV%':>6s}")
    print(hdr)
    print("-" * len(hdr))
    for ym in MONTHS:
        f = feed_by_m[ym]; o = opt_by_m[ym]; v = vol_by_m[ym]
        print(f"{ym:7s} | {f['mean_spr_c']:6.2f}c {f['pct_1c']:5.1f}% {f['med_depth']:5.0f} {f['sig_1s_c']:5.2f}c | "
              f"{o['pooled_spr_c']:6.2f}c {o['pooled_spr_pct']:6.2f}% ${o['pooled_mid']:5.2f} | "
              f"{v['mean_abs_1m_c']:5.2f}c {v['rms_1m_c']:5.1f}c {v['day_rv_0945_1545_pct']:5.2f}%")

    # Ratios: Apr/Jan and (Mar-Apr)/(Dec-Feb)
    f_jan, f_apr = feed_by_m["2026-01"], feed_by_m["2026-04"]
    o_jan, o_apr = opt_by_m["2026-01"], opt_by_m["2026-04"]
    v_jan, v_apr = vol_by_m["2026-01"], vol_by_m["2026-04"]
    ratios_apr_jan = {
        "feed_mean_spr": f_apr["mean_spr_c"] / f_jan["mean_spr_c"],
        "feed_pct_1c": f_apr["pct_1c"] / f_jan["pct_1c"],
        "feed_depth": f_apr["med_depth"] / f_jan["med_depth"],
        "feed_1s_sig": f_apr["sig_1s_c"] / f_jan["sig_1s_c"],
        "opt_spr_c": o_apr["pooled_spr_c"] / o_jan["pooled_spr_c"],
        "opt_spr_pct": o_apr["pooled_spr_pct"] / o_jan["pooled_spr_pct"],
        "opt_mid": o_apr["pooled_mid"] / o_jan["pooled_mid"],
        "vol_abs_1m": v_apr["mean_abs_1m_c"] / v_jan["mean_abs_1m_c"],
        "vol_rms_1m": v_apr["rms_1m_c"] / v_jan["rms_1m_c"],
        "vol_day_rv": v_apr["day_rv_0945_1545_pct"] / v_jan["day_rv_0945_1545_pct"],
    }
    print("\n2) KEY RATIO: APRIL 2026 / JANUARY 2026:")
    for k, val in ratios_apr_jan.items():
        print(f"  {k:16s}: {val:.2f}x")

    print("\n3) ATM 0DTE OPTION SPREAD BY CLOCK TIME (10:00 / 12:00 / 14:00 NY) vs FEED 10m SPREAD:")
    for ym in MONTHS:
        o = opt_by_m[ym]["per_mark"]
        fm = feed_by_m[ym]["marks_spr_c"]
        parts = []
        for _, lbl in MARKS:
            om = o[lbl]
            parts.append(f"{lbl}: opt={om['spr_c']:.2f}c ({om['spr_pct']:.2f}%, mid=${om['mid']:.2f}, strad={om['straddle_pct']:.2f}%) | feed={fm[lbl]:.2f}c")
        print(f"  {ym} | " + " || ".join(parts))

    out = {
        "feed_by_month": feed_by_m,
        "opt_by_month": opt_by_m,
        "opt_drops": opt_drops,
        "vol_by_month": vol_by_m,
        "ratios_apr_over_jan": ratios_apr_jan,
    }
    with open(OUT_JSON, "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved {OUT_JSON}")


if __name__ == "__main__":
    main()
