"""Cycle A1: Cash-settled SPX debit spread after a strong move from the open (2024-2025 SPX quotes).
Design logged in CYCLE_LOG_0dte_v1.md BEFORE running (1 Dec 13:04 AEST).
Standing pricing rule:
  - Bought leg (K_long): requires finite ask > 0 only (missing bid = $0 for mid).
  - Sold leg (K_short): missing bid = $0 (never drops a trade because bid is NaN).
  - Full crossing debit = ask(K_long) - bid(K_short) + $0.026 ($2.60/spread commission; $0 exit cost at 16:00 settlement).
  - Strikes strictly within <= 10 points of K_atm = round(F / 5) * 5 (zero range leak).
  - Runs on laptop CPU only (does NOT touch GPU or ~/mm/conf_v1 or Nov 2025 - Oct 2026).
"""
import glob
import json
import os
import numpy as np
import pandas as pd

AN = os.path.dirname(os.path.abspath(__file__))
SPXQ = os.path.join(os.path.dirname(AN), "paper_bots", "spx_quotes")
CLOSE_JSON = os.path.join(AN, "zdte_spx_out_v1", "spx_0dte_lasthour_plan_v1.json")
SPY_PARQ = os.path.join(AN, "ag_colab_chart_encoder_v1", "upload_to_colab", "spy_1m_clean_2016_2026.parquet")
F1_PARQ = os.path.join(AN, "confluence_v1_feats.parquet")
F2_PARQ = os.path.join(AN, "confluence_v2_bookfeats.parquet")
OUT_JSON = os.path.join(AN, "ag_a1_spx_debit_results_v1.json")

COMM = 0.013  # $1.30/contract/leg in SPX points (x100 = $1.30)
SCAN_MINS = list(range(630, 811, 15))  # 10:30 .. 13:30 NY every 15m (13 marks)
FIXED_CLOCKS = [630, 690, 780]         # 10:30, 11:30, 13:00 NY
ALL_CHECK_MINS = sorted(set(SCAN_MINS + FIXED_CLOCKS + [660]))  # +11:00 for random baseline


def load_spx_day(path):
    q = pd.read_parquet(path, columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"])
    if not len(q):
        return None
    t = q["ts_recv"].dt.tz_convert("America/New_York")
    m = (t.dt.hour * 60 + t.dt.minute).values.astype(int)
    sym = q["symbol"].astype(str)
    r = sym.str[12].values
    K = (sym.str[13:].astype(int).values // 1000).astype(int)
    df = pd.DataFrame({
        "r": r, "K": K, "m": m,
        "bid": q["bid_px_00"].values.astype(float),
        "ask": q["ask_px_00"].values.astype(float),
    })
    # Keep last quote per (r, K, m)
    df = df.groupby(["r", "K", "m"], sort=False).last()
    # Build fast dict: (r, K) -> dict(m -> (bid, ask))
    out = {}
    for (ri, ki), g in df.groupby(level=[0, 1], sort=False):
        ms = g.index.get_level_values(2).values
        bs = g["bid"].values
        aks = g["ask"].values
        out[(ri, int(ki))] = {int(mi): (float(bi), float(ai)) for mi, bi, ai in zip(ms, bs, aks)}
    return out


def quote_buy(Q, right, K, m0):
    """Buy leg: require finite ask > 0 only; missing bid = $0."""
    g = Q.get((right, int(K)))
    if g is None:
        return None, "strike_missing"
    for dm in (0, 1, 2):
        m = m0 + dm
        if m in g:
            b, a = g[m]
            b0 = b if np.isfinite(b) else 0.0
            if np.isfinite(a) and a > 0 and b0 >= 0 and a >= b0:
                return (b0, a, m), ("ok" if dm == 0 else f"ok_delay{dm}")
    return None, "no_ask"


def quote_sell(Q, right, K, m0):
    """Sell leg: missing bid = $0; valid if finite ask > 0 or finite bid >= 0."""
    g = Q.get((right, int(K)))
    if g is None:
        return None, "strike_missing"
    for dm in (0, 1, 2):
        m = m0 + dm
        if m in g:
            b, a = g[m]
            b0 = b if np.isfinite(b) else 0.0
            if np.isfinite(a) and a > 0 and b0 >= 0 and a >= b0:
                return (b0, a, m), ("ok" if dm == 0 else f"ok_delay{dm}")
            if np.isnan(a) and np.isfinite(b) and b >= 0:
                return (float(b), np.nan, m), ("ok" if dm == 0 else f"ok_delay{dm}")
    return None, "no_sell_quote"


def get_atm_forward(Q, m0):
    """Put-call parity forward F and nearest 5-pt K_atm at minute m0 (fallback m0+1, m0+2)."""
    ks = sorted({k for (r, k) in Q if r == "C" and ("P", k) in Q})
    best = None
    for k in ks:
        gc, gp = Q[("C", k)], Q[("P", k)]
        m_hit = next((m0 + dm for dm in (0, 1, 2) if (m0 + dm) in gc and (m0 + dm) in gp), None)
        if m_hit is None:
            continue
        cb, ca = gc[m_hit]
        pb, pa = gp[m_hit]
        if not (np.isfinite(ca) and ca > 0 and np.isfinite(pa) and pa > 0):
            continue
        cb0 = cb if np.isfinite(cb) else 0.0
        pb0 = pb if np.isfinite(pb) else 0.0
        if ca < cb0 or pa < pb0:
            continue
        cm, pm = 0.5 * (cb0 + ca), 0.5 * (pb0 + pa)
        diff = abs(cm - pm)
        if best is None or diff < best[0]:
            best = (diff, float(k) + cm - pm, int(round((float(k) + cm - pm) / 5.0) * 5))
    return None if best is None else (best[1], best[2])


def price_structure(Q, m_fill, close_px, side, struct):
    """
    side: +1 (bullish -> calls) or -1 (bearish -> puts)
    struct:
      'ATM_W10'    : Long K_atm / Short K_atm + 10*side
      'ATM_W5'     : Long K_atm / Short K_atm + 5*side
      'OTM5_W5'    : Long K_atm + 5*side / Short K_atm + 10*side
      'SINGLE_ATM' : Long K_atm only
    """
    af = get_atm_forward(Q, m_fill)
    if af is None:
        return None, "no_atm"
    F, K_atm = af
    right = "C" if side > 0 else "P"

    if struct == "SINGLE_ATM":
        ql, why = quote_buy(Q, right, K_atm, m_fill)
        if ql is None:
            return None, f"long_{why}"
        debit = ql[1] + COMM
        debit_mid = 0.5 * (ql[0] + ql[1])
        if debit <= 0.10:
            return None, "debit_oob"
        payoff = max(close_px - K_atm, 0.0) if side > 0 else max(K_atm - close_px, 0.0)
        pnl = payoff - debit
        pnl_mid = payoff - debit_mid
        return dict(
            F=F, K_long=K_atm, K_short=None, W=None,
            debit=debit, debit_mid=debit_mid, payoff=payoff,
            pnl_pts=pnl, ret_pct=pnl / debit * 100.0,
            ret_mid=pnl_mid / debit_mid * 100.0 if debit_mid > 0.05 else np.nan,
            usd=pnl * 100.0, usd_mid=pnl_mid * 100.0,
        ), "ok"

    if struct == "ATM_W10":
        K_long, K_short, W = K_atm, K_atm + 10 * side, 10.0
    elif struct == "ATM_W5":
        K_long, K_short, W = K_atm, K_atm + 5 * side, 5.0
    elif struct == "OTM5_W5":
        K_long, K_short, W = K_atm + 5 * side, K_atm + 10 * side, 5.0
    else:
        raise ValueError(struct)

    ql, wl = quote_buy(Q, right, K_long, m_fill)
    if ql is None:
        return None, f"long_{wl}"
    qs, ws = quote_sell(Q, right, K_short, m_fill)
    if qs is None:
        return None, f"short_{ws}"

    debit = ql[1] - qs[0] + 2.0 * COMM
    s_mid = 0.5 * (qs[0] + qs[1]) if np.isfinite(qs[1]) else qs[0]
    debit_mid = 0.5 * (ql[0] + ql[1]) - s_mid
    if not (0.10 < debit < W - 0.10):
        return None, "debit_oob"

    if side > 0:
        payoff = max(close_px - K_long, 0.0) - max(close_px - K_short, 0.0)
    else:
        payoff = max(K_long - close_px, 0.0) - max(K_short - close_px, 0.0)
    pnl = payoff - debit
    pnl_mid = payoff - debit_mid
    return dict(
        F=F, K_long=K_long, K_short=K_short, W=W,
        debit=debit, debit_mid=debit_mid, payoff=payoff,
        pnl_pts=pnl, ret_pct=pnl / debit * 100.0,
        ret_mid=pnl_mid / debit_mid * 100.0 if debit_mid > 0.05 else np.nan,
        usd=pnl * 100.0, usd_mid=pnl_mid * 100.0,
    ), "ok"


def summarize(rows_w, rows_a, label):
    if len(rows_w) < 5:
        return dict(label=label, n=len(rows_w))
    df = pd.DataFrame(rows_w)
    r = df["ret_pct"].values
    u = df["usd"].values
    yrs = df["year"].values
    rng = np.random.default_rng(11)
    idx = rng.integers(0, len(r), size=(4000, len(r)))
    b95 = float(np.quantile(r[idx].mean(axis=1), 0.05))
    sd = float(r.std(ddof=1))
    tstat = float(r.mean() / (sd / np.sqrt(len(r)))) if sd > 0 else float("nan")
    wo3 = float(np.sort(r)[:-3].mean()) if len(r) > 5 else float("nan")
    y24 = df[yrs == 2024]["ret_pct"]
    y25 = df[yrs == 2025]["ret_pct"]
    calls = df[df["side"] > 0]["ret_pct"]
    puts = df[df["side"] < 0]["ret_pct"]
    cum = np.cumsum(u)
    mdd = float((cum - np.maximum.accumulate(np.r_[0.0, cum])[1:]).min())

    # Paired WITH - AGAINST gap on matching dates
    gap_mean, gap_t, agn_mean = float("nan"), float("nan"), float("nan")
    if len(rows_a) >= 5:
        dfa = pd.DataFrame(rows_a)
        agn_mean = float(dfa["ret_pct"].mean())
        mrg = df[["date", "ret_pct"]].merge(dfa[["date", "ret_pct"]], on="date", suffixes=("_w", "_a"))
        if len(mrg) >= 5:
            diff = mrg["ret_pct_w"].values - mrg["ret_pct_a"].values
            gap_mean = float(diff.mean())
            dsd = float(diff.std(ddof=1))
            gap_t = float(gap_mean / (dsd / np.sqrt(len(diff)))) if dsd > 0 else float("nan")

    return dict(
        label=label,
        n=int(len(df)), n24=int(len(y24)), n25=int(len(y25)),
        win=round(float((r > 0).mean() * 100.0), 1),
        mean=round(float(r.mean()), 2),
        mid=round(float(df["ret_mid"].dropna().mean()), 2),
        t=round(tstat, 2),
        b95=round(b95, 2),
        wo3=round(wo3, 2),
        y24=round(float(y24.mean()), 2) if len(y24) else float("nan"),
        y25=round(float(y25.mean()), 2) if len(y25) else float("nan"),
        calls=round(float(calls.mean()), 2) if len(calls) else float("nan"),
        puts=round(float(puts.mean()), 2) if len(puts) else float("nan"),
        n_calls=int(len(calls)), n_puts=int(len(puts)),
        debit_usd=round(float(df["debit"].mean() * 100.0), 0),
        usd_mean=round(float(u.mean()), 1),
        usd_tot=round(float(u.sum()), 0),
        mdd_usd=round(mdd, 0),
        agn=round(agn_mean, 2),
        gap=round(gap_mean, 2),
        gap_t=round(gap_t, 2),
    )


def main():
    print("Loading official SPX closes, SPY 1m bars, and causal confluence features (2024-01-02 .. 2025-10-31)...", flush=True)
    close_map = json.load(open(CLOSE_JSON))["spx_close"]
    fs = sorted(glob.glob(os.path.join(SPXQ, "*.parquet")))
    all_days = [os.path.basename(f)[:-8] for f in fs]
    no_close_days = [d for d in all_days if d not in close_map]
    days = [d for d in all_days if d in close_map]
    print(f"SPX quote files: {len(all_days)} ({all_days[0]}..{all_days[-1]}) | valid close: {len(days)} | excluded half-days: {no_close_days}", flush=True)

    # SPY 1m bars (strictly <= 2025-10-31)
    S = pd.read_parquet(SPY_PARQ)
    S = S[(S["date"] >= "2024-01-02") & (S["date"] <= "2025-10-31")].copy()
    open_map = S[S["m"] == 570].set_index("date")["o"].to_dict()
    # Bar m closes at minute e = m + 1; so at decision minute e, the last closed bar is m = e - 1
    S["e"] = S["m"] + 1
    spy_c = S.set_index(["date", "e"])["c"].to_dict()
    spy_close_day = S[S["m"] == 959].set_index("date")["c"].to_dict()

    # Exact Cycle 10 causal multi-TA + trend + pattern confluence score
    f1_cols = ["date", "e", "T_agree", "T_15m_stack", "T_1h_stack", "T_D_body", "T_4h_body",
               "A_15m_macd", "A_1h_macd", "A_15m_bb", "A_5m_bb"]
    F1 = pd.read_parquet(F1_PARQ, columns=f1_cols)
    F1 = F1[(F1["date"] >= "2024-01-02") & (F1["date"] <= "2025-10-31") & (F1["e"].isin(ALL_CHECK_MINS))].copy()
    f2_cols = ["date", "e", "M_15m_ma_align", "M_5m_ma_align", "M_15m_ema_net", "N_15m_bull", "N_15m_bear"]
    F2 = pd.read_parquet(F2_PARQ, columns=f2_cols)
    F2 = F2[(F2["date"] >= "2024-01-02") & (F2["date"] <= "2025-10-31") & (F2["e"].isin(ALL_CHECK_MINS))].copy()
    FM = F1.merge(F2, on=["date", "e"], how="left")
    trend_sig = (FM["T_agree"] + FM["T_15m_stack"] + FM["T_1h_stack"] + np.sign(FM["T_D_body"]) + np.sign(FM["T_4h_body"])) / 5.0
    ta_sig = (np.sign(FM["A_15m_macd"]) + np.sign(FM["A_1h_macd"]) + np.sign(FM["A_15m_bb"]) + np.sign(FM["A_5m_bb"])) / 4.0
    pat_sig = (FM["M_15m_ma_align"] + FM["M_5m_ma_align"] + np.sign(FM["M_15m_ema_net"]) + np.sign(FM["N_15m_bull"] - FM["N_15m_bear"])) / 4.0
    FM["conf_score"] = (trend_sig + ta_sig + pat_sig) / 3.0
    conf_map = FM.set_index(["date", "e"])["conf_score"].to_dict()

    # Define signal rules: (name, mode, thr_pct, need_conf, fixed_min_or_None)
    RULES = [
        ("A1_PRIMARY_CONF050", "first", 0.50, True,  None),
        ("RAW_050",            "first", 0.50, False, None),
        ("CONF_035",           "first", 0.35, True,  None),
        ("CONF_075",           "first", 0.75, True,  None),
        ("CLK_1030_CONF050",   "clock", 0.50, True,  630),
        ("CLK_1130_CONF050",   "clock", 0.50, True,  690),
        ("CLK_1300_CONF050",   "clock", 0.50, True,  780),
        ("ALL_DAYS_1100_RAND", "rand",  0.00, False, 660),
    ]
    STRUCTS = ["ATM_W10", "ATM_W5", "OTM5_W5", "SINGLE_ATM"]

    # Determine which (rule, struct) pairs to compute:
    # Primary + all 4 structures on A1_PRIMARY, RAW_050, CONF_035, CONF_075; ATM_W10 on fixed clocks + random baseline
    PAIRS = []
    for rname, _, _, _, _ in RULES:
        if rname in ("A1_PRIMARY_CONF050", "RAW_050", "CONF_035", "CONF_075"):
            for st in STRUCTS:
                PAIRS.append((rname, st))
        else:
            PAIRS.append((rname, "ATM_W10"))

    res_w = {p: [] for p in PAIRS}
    res_a = {p: [] for p in PAIRS}
    drops = {p: dict(triggered=0, kept=0, reasons={}, drop_ret=[], keep_ret=[]) for p in PAIRS}
    rng_side = np.random.default_rng(42)
    rand_sides = {d: int(rng_side.choice([-1, 1])) for d in days}

    for idx_d, d in enumerate(days):
        if d not in open_map:
            continue
        o_px = float(open_map[d])
        close_px = float(close_map[d])
        yr = int(d[:4])

        # Determine triggered (e_dec, side) for each rule BEFORE loading quotes
        trigs = {}
        for rname, mode, thr, need_c, fmin in RULES:
            if mode == "rand":
                trigs[rname] = (fmin, rand_sides[d], 0.0)
                continue
            cand_mins = SCAN_MINS if mode == "first" else [fmin]
            hit = None
            for e in cand_mins:
                c_px = spy_c.get((d, e))
                if c_px is None:
                    continue
                mv = (c_px / o_px - 1.0) * 100.0
                if abs(mv) < thr:
                    continue
                side = 1 if mv > 0 else -1
                if need_c:
                    cs = conf_map.get((d, e), np.nan)
                    if not (np.isfinite(cs) and side * cs >= 0.25):
                        continue
                hit = (e, side, mv)
                break
            if hit is not None:
                trigs[rname] = hit

        if not trigs:
            continue

        Q = load_spx_day(os.path.join(SPXQ, f"{d}.parquet"))
        if Q is None:
            for rname in trigs:
                for p in PAIRS:
                    if p[0] == rname:
                        drops[p]["triggered"] += 1
                        drops[p]["reasons"]["empty_quote_file"] = drops[p]["reasons"].get("empty_quote_file", 0) + 1
            continue

        for rname, st in PAIRS:
            if rname not in trigs:
                continue
            e_dec, side, mv_open = trigs[rname]
            m_fill = e_dec + 1  # 1-minute delay
            dr = drops[(rname, st)]
            dr["triggered"] += 1

            # Subsequent SPY return to close (for dropped vs kept diagnostic)
            c_ent = spy_c.get((d, e_dec), np.nan)
            c_cls = spy_close_day.get(d, np.nan)
            fwd_signed = side * (c_cls / c_ent - 1.0) * 100.0 if (np.isfinite(c_ent) and np.isfinite(c_cls)) else np.nan

            tw, why_w = price_structure(Q, m_fill, close_px, side, st)
            if tw is None:
                dr["reasons"][why_w] = dr["reasons"].get(why_w, 0) + 1
                if np.isfinite(fwd_signed):
                    dr["drop_ret"].append(fwd_signed)
            else:
                dr["kept"] += 1
                if np.isfinite(fwd_signed):
                    dr["keep_ret"].append(fwd_signed)
                tw.update(date=d, year=yr, e_dec=e_dec, m_fill=m_fill, side=side, mv_open=mv_open, fwd_spy=fwd_signed)
                res_w[(rname, st)].append(tw)

            ta, _ = price_structure(Q, m_fill, close_px, -side, st)
            if ta is not None:
                ta.update(date=d, year=yr, e_dec=e_dec, m_fill=m_fill, side=-side)
                res_a[(rname, st)].append(ta)

        if (idx_d + 1) % 100 == 0:
            print(f"  processed {idx_d + 1}/{len(days)} days...", flush=True)

    print("\n================ CYCLE A1 RESULTS (SPX 2024-01-02 .. 2025-10-31, CASH-SETTLED 16:00) ================")
    print("All figures are % of debit (full crossing + $2.60/spread comm; $0 exit spread/comm).")
    all_summaries = {}
    for rname, st in PAIRS:
        key = f"{rname}|{st}"
        s = summarize(res_w[(rname, st)], res_a[(rname, st)], key)
        dr = drops[(rname, st)]
        s["triggered"] = dr["triggered"]
        s["dropped"] = dr["triggered"] - dr["kept"]
        s["drop_reasons"] = dr["reasons"]
        s["drop_fwd_spy"] = round(float(np.mean(dr["drop_ret"])), 3) if dr["drop_ret"] else None
        s["keep_fwd_spy"] = round(float(np.mean(dr["keep_ret"])), 3) if dr["keep_ret"] else None
        all_summaries[key] = s
        tag = " <<< PRIMARY" if key == "A1_PRIMARY_CONF050|ATM_W10" else ""
        if s["n"] >= 5:
            print(
                f"{key:29s} | n={s['n']:3d}/{dr['triggered']:3d} (drop={s['dropped']:2d}) | "
                f"win={s['win']:4.1f}% | net={s['mean']:+6.2f}% (mid {s['mid']:+6.2f}%) | "
                f"t={s['t']:+5.2f} b95={s['b95']:+6.2f}% wo3={s['wo3']:+6.2f}% | "
                f"24/25={s['y24']:+5.1f}/{s['y25']:+5.1f} | C/P={s['calls']:+5.1f}/{s['puts']:+5.1f} | "
                f"AGN={s['agn']:+6.2f}% gap={s['gap']:+6.2f} (t={s['gap_t']:+5.2f}) | "
                f"deb=${s['debit_usd']:.0f} $/tr=${s['usd_mean']:+.1f} tot=${s['usd_tot']:+.0f}{tag}"
            )
            if s["dropped"] > 0:
                print(
                    f"   drops: {dr['reasons']} | avg signed fwd SPY: dropped={s['drop_fwd_spy']}% vs kept={s['keep_fwd_spy']}%"
                )

    # Check PASS bar explicitly on PRIMARY
    p = all_summaries["A1_PRIMARY_CONF050|ATM_W10"]
    checks = {
        "n>=60 (and >=25/yr)": p["n"] >= 60 and p["n24"] >= 25 and p["n25"] >= 25,
        "net_mean > 0%": p["mean"] > 0,
        "both 2024 & 2025 > 0%": p["y24"] > 0 and p["y25"] > 0,
        "wo3 > 0%": p["wo3"] > 0,
        "b95 > 0% and t >= 2.0": p["b95"] > 0 and p["t"] >= 2.0,
        "gap > 0% and gap_t >= 2.0": p["gap"] > 0 and p["gap_t"] >= 2.0,
    }
    passed = all(checks.values())
    print("\n================ A1 PRIMARY PASS-BAR CHECK ================")
    for k, v in checks.items():
        print(f"  {k:28s}: {'PASS' if v else 'FAIL'}")
    print(f"OVERALL A1 PRIMARY VERDICT: {'LEAD (send for Claude audit)' if passed else 'FAIL / CLOSED'}")

    # Also save primary trades CSV for auditability
    pd.DataFrame(res_w[("A1_PRIMARY_CONF050", "ATM_W10")]).to_csv(
        os.path.join(AN, "ag_a1_primary_trades_v1.csv"), index=False
    )
    json.dump(dict(summaries=all_summaries, primary_checks=checks, primary_passed=passed, excluded_half_days=no_close_days), open(OUT_JSON, "w"), indent=1)
    print(f"Saved {OUT_JSON}", flush=True)


if __name__ == "__main__":
    main()
