"""Cycle 7: No-chase mid-limit entries & passive take-profit exits on 2023 SPY 0DTE real quotes + real trade prints.
Pre-registration: PREREG_2026-12-01_cycle7-nochase-midfill_v1.md (filed 2026-12-01 10:05 AEST).
Data: 2023 ONLY (246 days). Zero 2025-26 data touched.
  py -3.14 -X utf8 ag_cycle7_nochase_midfill_v1.py"""
import os, json, random
import numpy as np
import pandas as pd

AN = os.path.dirname(os.path.abspath(__file__))
OPTD = os.path.join(AN, "rev0_mm", "in", "opra_0dte")
TB_PATH = os.path.join(AN, "optB_out_v1", "zdte_v1", "z13_tradebars_0dte.parquet")
NS = 392  # minute indices 0..391 (09:30..16:01)


def load_opra_day(date):
    f = os.path.join(OPTD, f"{date}.parquet")
    if not os.path.exists(f):
        return None
    q = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"])
    if not len(q):
        return None
    ts = q.index.tz_convert("America/New_York")
    si = (ts.hour * 60 + ts.minute).values.astype(int) - 570
    sym = q["symbol"].astype(str)
    typ = np.where(sym.str[12].values == "C", 0, 1)
    k1000 = sym.str[13:21].astype(int).values
    ok = (si >= 0) & (si < NS) & (k1000 % 1000 == 0)
    if not ok.any():
        return None
    K = np.unique(k1000[ok] // 1000)
    ki = np.searchsorted(K, k1000[ok] // 1000)
    B = np.full((2, len(K), NS), np.nan)
    A = np.full((2, len(K), NS), np.nan)
    H = np.zeros((2, len(K), NS), dtype=bool)
    B[typ[ok], ki, si[ok]] = q["bid_px_00"].values[ok].astype(float)
    A[typ[ok], ki, si[ok]] = q["ask_px_00"].values[ok].astype(float)
    H[typ[ok], ki, si[ok]] = True
    return dict(K=K, B=B, A=A, H=H)


def atm_idx(Q, si):
    """Causal ATM strike index at minute si: min |call_mid - put_mid| among strikes with call & put ask > 0."""
    ca, cb = Q["A"][0, :, si], np.nan_to_num(Q["B"][0, :, si], nan=0.0)
    pa, pb = Q["A"][1, :, si], np.nan_to_num(Q["B"][1, :, si], nan=0.0)
    ok = np.isfinite(ca) & (ca > 0) & np.isfinite(pa) & (pa > 0)
    if not ok.any():
        return None
    dlt = np.where(ok, np.abs((ca + cb) / 2.0 - (pa + pb) / 2.0), 1e18)
    return int(np.argmin(dlt))


def sim_trade(Q, LO, HI, si, side, entry_mode, exit_mode, fill_proxy="strict"):
    """
    entry_mode: 'cross' | 'mid1' | 'mid2'
    exit_mode:  'plain15' | 'bid_tp' | 'passive_tp'
    fill_proxy: 'strict' | 'loose'
    Returns dict or None (if no quote or unfilled).
    """
    kx = atm_idx(Q, si)
    if kx is None:
        return None
    r = 0 if side > 0 else 1
    a0 = float(Q["A"][r, kx, si])
    b0 = float(np.nan_to_num(Q["B"][r, kx, si], nan=0.0))
    if not (np.isfinite(a0) and a0 > 0):
        return None
    spr = a0 - b0
    wide = spr >= 0.015  # >= 2 cents: room inside spread

    if entry_mode == "cross" or not wide:
        ent_px = a0
        start_s = si + 1
        filled = True
        saved_c = 0.0
    else:
        W = 1 if entry_mode == "mid1" else 2
        M = np.ceil(round((b0 + a0) / 2.0 * 100.0, 6)) / 100.0
        lo_win = LO[r, kx, si:min(si + W, 390)]
        lo = float(np.nanmin(lo_win)) if np.isfinite(lo_win).any() else np.nan
        thr = M - 0.01 + 1e-9 if fill_proxy == "strict" else M + 1e-9
        filled = bool(np.isfinite(lo) and lo <= thr)
        if not filled:
            return dict(filled=False, wide=wide, spr_c=spr * 100.0, a0=a0)
        ent_px = M
        start_s = si + W + 1  # strictly after fill window closes
        saved_c = (a0 - M) * 100.0

    # Walk exit quotes
    end_s = min(si + 15, 385)
    tp_px = np.floor(round(ent_px * 1.08 * 100.0, 6)) / 100.0
    tp_thr = tp_px + 0.01 - 1e-9 if fill_proxy == "strict" else tp_px - 1e-9

    # Available quote minutes in [start_s .. 385]
    avail = np.nonzero(Q["H"][r, kx, start_s:386])[0] + start_s
    if not len(avail):
        return None

    for s in avail:
        s = int(s)
        bid = float(np.nan_to_num(Q["B"][r, kx, s], nan=0.0))
        rb = bid / ent_px - 1.0
        why = None
        ex_px = bid

        if exit_mode == "plain15":
            if s >= end_s:
                why = "time"
        else:
            # Conservative ordering: check SL at end-of-minute bid FIRST
            if rb <= -0.11:
                why = "cut"
                ex_px = bid
            elif rb >= 0.08:
                why = "take_bid"
                ex_px = bid
            elif exit_mode == "passive_tp":
                # Check trade bar [s-1:00 .. s-1:59] strictly after entry
                hi = float(HI[r, kx, s - 1]) if (s - 1) < 390 else np.nan
                if np.isfinite(hi) and hi >= tp_thr:
                    why = "take_passive"
                    ex_px = tp_px
            if why is None and s >= end_s:
                why = "time"
                ex_px = bid

        if why is not None:
            ret = (ex_px / ent_px - 1.0) * 100.0
            ret_at_ask = (ex_px / a0 - 1.0) * 100.0
            return dict(filled=True, wide=wide, spr_c=spr * 100.0, saved_c=saved_c,
                        exit_s=s, ret=ret, ret_at_ask=ret_at_ask, why=why, ent_px=ent_px, a0=a0)
    return None


def tcl(T):
    if len(T) < 5 or T.date.nunique() < 2:
        return float("nan")
    mu = T.ret.mean()
    rs = T.groupby("date").ret.apply(lambda s: (s - mu).sum()).values
    G = len(rs)
    se = np.sqrt(G / (G - 1) * (rs ** 2).sum() / len(T) ** 2)
    return float(mu / se) if se > 0 else float("nan")


def summarize(T, label):
    if not len(T):
        return dict(label=label, n=0)
    r = np.sort(T.ret.values)
    h1 = T[T.date < "2023-07-01"].ret.mean()
    h2 = T[T.date >= "2023-07-01"].ret.mean()
    c_m = T[T.side > 0].ret.mean()
    p_m = T[T.side < 0].ret.mean()
    return dict(
        label=label, n=int(len(T)), days=int(T.date.nunique()),
        mean=round(float(T.ret.mean()), 2),
        wo3=round(float(r[:-3].mean()), 2) if len(r) > 3 else float("nan"),
        h1=round(float(h1), 2), h2=round(float(h2), 2),
        calls=round(float(c_m), 2), puts=round(float(p_m), 2),
        t=round(tcl(T), 2),
        wide_share=round(float(T.wide.mean() * 100), 1),
        saved_c=round(float(T.saved_c.mean()), 2),
        mean_at_ask=round(float(T.ret_at_ask.mean()), 2),
    )


def main():
    print("Loading 2023 trade bars & predictions...", flush=True)
    TB = pd.read_parquet(TB_PATH)
    TB = TB[TB.date.str.startswith("2023-")]
    TBG = {d: g for d, g in TB.groupby("date")}

    P1 = pd.read_parquet(os.path.join(AN, "confluence_v1_preds.parquet"))
    P1 = P1[P1.date.str.startswith("2023-")]
    P3 = pd.read_parquet(os.path.join(AN, "confluence_v3_preds.parquet"))
    P3 = P3[P3.date.str.startswith("2023-")]

    opra_days = {f[:-8] for f in os.listdir(OPTD) if f.startswith("2023-") and f.endswith(".parquet")}
    days = sorted(opra_days & set(TBG.keys()) & set(P1.date.unique()))
    print(f"2023 overlap days: {len(days)} ({days[0]}..{days[-1]})", flush=True)

    # Build the 3 pre-registered candidate books
    # 1. random (8 candidates/day, seed 0)
    rnd_rows = []
    for d in days:
        rg = random.Random(f"{d}-c7")
        for mm, sd in sorted((rg.randint(585, 930), rg.choice([1, -1])) for _ in range(8)):
            rnd_rows.append((d, mm, sd))
    books = {"random": pd.DataFrame(rnd_rows, columns=["date", "e", "side"])}

    # 2. v1_top5 (2023 top 5% per side)
    tc = P1["p_call_full"].quantile(0.95)
    tpv = P1["p_put_full"].quantile(0.95)
    pc, pp = P1["p_call_full"].values, P1["p_put_full"].values
    sel = (pc >= tc) | (pp >= tpv)
    side = np.where((pc - tc) >= (pp - tpv), 1, -1)
    books["v1_top5"] = pd.DataFrame(dict(date=P1.date.values[sel], e=P1.e.values[sel].astype(int), side=side[sel])).sort_values(["date", "e"])

    # 3. v3_q1 (transformer quick >= +1.0)
    sc3, sp3 = P3["s_cq"].values, P3["s_pq"].values
    sel3 = np.maximum(sc3, sp3) >= 1.0
    side3 = np.where(sc3 >= sp3, 1, -1)
    books["v3_q1"] = pd.DataFrame(dict(date=P3.date.values[sel3], e=P3.e.values[sel3].astype(int), side=side3[sel3])).sort_values(["date", "e"])

    # Pre-group books by date
    bg = {bn: {d: g for d, g in df.groupby("date")} for bn, df in books.items()}

    # Policies to run (every single one fixed in prereg)
    POLS = [
        # Part A: plain_15m
        ("plain15", "cross", "strict", "A_cross_plain15"),
        ("plain15", "mid1",  "strict", "A_mid1_strict_plain15"),
        ("plain15", "mid1",  "loose",  "A_mid1_loose_plain15"),
        ("plain15", "mid2",  "strict", "A_mid2_strict_plain15"),
        # Part B: quick_8_11_15m
        ("bid_tp",     "cross", "strict", "B_cross_bidTP"),
        ("passive_tp", "cross", "strict", "B_cross_passiveTP_strict"),
        ("passive_tp", "cross", "loose",  "B_cross_passiveTP_loose"),
        ("passive_tp", "mid1",  "strict", "B_mid1_passiveTP_strict"),
    ]

    # Collect trades & adverse-selection decomposition
    trades = {(bn, pname): [] for bn in books for _, _, _, pname in POLS}
    adverse = {bn: dict(all_c=[], fill_c=[], miss_c=[], fill_w=[], miss_w=[], total_sig=0, wide_sig=0, fill_sig=0, fill_wide=0) for bn in books}

    for di, d in enumerate(days):
        Q = load_opra_day(d)
        if Q is None:
            continue
        K = Q["K"]
        g_tb = TBG[d]
        g_tb = g_tb[g_tb.K.isin(K)]
        LO = np.full((2, len(K), 390), np.nan)
        HI = np.full((2, len(K), 390), np.nan)
        kk = np.searchsorted(K, g_tb.K.values)
        LO[g_tb.r.values, kk, g_tb.m.values] = g_tb.low.values
        HI[g_tb.r.values, kk, g_tb.m.values] = g_tb.high.values

        for bn in books:
            gdf = bg[bn].get(d)
            if gdf is None:
                continue
            es, sds = gdf.e.values, gdf.side.values

            # Run each policy sequentially (one position at a time)
            for ex_m, ent_m, fp, pname in POLS:
                busy = -1
                for e, sd in zip(es, sds):
                    si = int(e) - 570
                    if si <= busy or si < 15 or si > 360:
                        continue
                    res = sim_trade(Q, LO, HI, si, int(sd), ent_m, ex_m, fp)
                    if res is None or not res["filled"]:
                        continue
                    busy = res["exit_s"]
                    trades[(bn, pname)].append(dict(date=d, e=int(e), side=int(sd), **res))

            # Clean adverse-selection split on the exact CROSS_ALL non-overlapping signals (plain15)
            busy = -1
            ad = adverse[bn]
            for e, sd in zip(es, sds):
                si = int(e) - 570
                if si <= busy or si < 15 or si > 360:
                    continue
                rc = sim_trade(Q, LO, HI, si, int(sd), "cross", "plain15", "strict")
                if rc is None:
                    continue
                busy = rc["exit_s"]
                rm = sim_trade(Q, LO, HI, si, int(sd), "mid1", "plain15", "strict")
                ad["total_sig"] += 1
                ad["all_c"].append(rc["ret"])
                if rc["wide"]:
                    ad["wide_sig"] += 1
                if rm is not None and rm["filled"]:
                    ad["fill_sig"] += 1
                    ad["fill_c"].append(rc["ret"])
                    if rc["wide"]:
                        ad["fill_wide"] += 1
                        ad["fill_w"].append((rc["ret"], rm["ret"]))
                else:
                    ad["miss_c"].append(rc["ret"])
                    if rc["wide"]:
                        ad["miss_w"].append(rc["ret"])

    out_json = {}
    for bn in books:
        print(f"\n================ BOOK: {bn} ================")
        out_json[bn] = {}
        base_a = None
        base_b = None
        for _, _, _, pname in POLS:
            T = pd.DataFrame(trades[(bn, pname)])
            s = summarize(T, pname)
            out_json[bn][pname] = s
            if pname == "A_cross_plain15":
                base_a = s["mean"]
            if pname == "B_cross_bidTP":
                base_b = s["mean"]
            ref = base_a if pname.startswith("A_") else base_b
            diff = (s["mean"] - ref) if (s["n"] > 0 and ref is not None) else float("nan")
            print(f"  {pname:26s} | n={s['n']:4d} mean={s.get('mean', float('nan')):+6.2f}% (vs base {diff:+5.2f}) "
                  f"wo3={s.get('wo3', float('nan')):+6.2f}% H1/H2={s.get('h1', float('nan')):+5.2f}/{s.get('h2', float('nan')):+5.2f} "
                  f"C/P={s.get('calls', float('nan')):+5.2f}/{s.get('puts', float('nan')):+5.2f} t={s.get('t', float('nan')):+5.2f} "
                  f"wide={s.get('wide_share', 0):4.1f}% save={s.get('saved_c', 0):.2f}c")

        ad = adverse[bn]
        fill_rate = ad["fill_sig"] / max(ad["total_sig"], 1) * 100
        fill_rate_w = ad["fill_wide"] / max(ad["wide_sig"], 1) * 100
        fw_cross = float(np.mean([x[0] for x in ad["fill_w"]])) if ad["fill_w"] else float("nan")
        fw_mid = float(np.mean([x[1] for x in ad["fill_w"]])) if ad["fill_w"] else float("nan")
        mw_cross = float(np.mean(ad["miss_w"])) if ad["miss_w"] else float("nan")
        ad_summary = dict(
            total_sig=ad["total_sig"], fill_rate_all=round(fill_rate, 1),
            wide_sig=ad["wide_sig"], fill_rate_wide=round(fill_rate_w, 1),
            cross_all=round(float(np.mean(ad["all_c"])), 2),
            filled_at_ask=round(float(np.mean(ad["fill_c"])), 2) if ad["fill_c"] else float("nan"),
            missed_at_ask=round(float(np.mean(ad["miss_c"])), 2) if ad["miss_c"] else float("nan"),
            wide_filled_at_ask=round(fw_cross, 2),
            wide_filled_at_mid=round(fw_mid, 2),
            wide_missed_at_ask=round(mw_cross, 2),
            adverse_gap_wide=round(fw_cross - float(np.mean([x[0] for x in ad["fill_w"]] + ad["miss_w"])), 2) if ad["fill_w"] else float("nan"),
        )
        out_json[bn]["adverse_decomp"] = ad_summary
        print(f"  [Adverse-selection split on CROSS_ALL signals (plain_15m, strict W=1)]:")
        print(f"    All signals:  n={ad_summary['total_sig']} | fill={ad_summary['fill_rate_all']:.1f}% | cross_all={ad_summary['cross_all']:+.2f}% | filled_at_ask={ad_summary['filled_at_ask']:+.2f}% vs MISSED_at_ask={ad_summary['missed_at_ask']:+.2f}%")
        print(f"    Wide (>=2c):  n={ad_summary['wide_sig']} | fill={ad_summary['fill_rate_wide']:.1f}% | filled_at_ask={ad_summary['wide_filled_at_ask']:+.2f}% -> filled_at_MID={ad_summary['wide_filled_at_mid']:+.2f}% vs MISSED_at_ask={ad_summary['wide_missed_at_ask']:+.2f}%")

    with open(os.path.join(AN, "ag_cycle7_results_v1.json"), "w", encoding="utf8") as f:
        json.dump(out_json, f, indent=2)
    print("\nSaved ag_cycle7_results_v1.json", flush=True)


if __name__ == "__main__":
    main()
