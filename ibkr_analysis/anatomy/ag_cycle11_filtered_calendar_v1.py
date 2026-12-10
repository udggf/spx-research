"""Cycle 11 Stage 1: Quiet-Day & Confluence-Filtered 0DTE/1DTE SPY Day Calendars.
Pre-registration: PREREG_2026-12-01_cycle11-filtered-day-calendar_v1.md (filed 2026-12-01 10:37 AEST).
Data: TUNE HALF ONLY (2025-11-03 .. 2026-04-30, 123 days). May-Oct 2026 is NEVER touched.
  py -3.14 -X utf8 ag_cycle11_filtered_calendar_v1.py"""
import os, json
import numpy as np
import pandas as pd

AN = os.path.dirname(os.path.abspath(__file__))
C0 = os.path.join(AN, "claude_cache_spy0dte")
C1 = os.path.join(AN, "claude_cache_spy1dte")
COMM_TOT = 2.80  # $0.70/leg x 4 leg-trades per calendar

FOMC_TUNE = {"2025-12-10", "2026-01-28", "2026-03-18", "2026-04-29"}


def load_chain(folder, d):
    f = os.path.join(folder, f"{d}.parquet")
    if not os.path.exists(f):
        return None
    df = pd.read_parquet(f)
    return {k: g.set_index("minute")[["bid", "ask"]] for k, g in df.groupby(["right", "K"])}


def atm_strike(Q0, e):
    best, bk = 1e18, None
    for (r, k), g in Q0.items():
        if r != "C" or ("P", k) not in Q0:
            continue
        if e not in g.index or e not in Q0[("P", k)].index:
            continue
        ca, cb = g.ask.at[e], g.bid.at[e]
        pa, pb = Q0[("P", k)].ask.at[e], Q0[("P", k)].bid.at[e]
        if not (np.isfinite(ca) and ca > 0 and np.isfinite(pa) and pa > 0):
            continue
        dlt = abs((ca + np.nan_to_num(cb)) / 2 - (pa + np.nan_to_num(pb)) / 2)
        if dlt < best:
            best, bk = dlt, float(k)
    return bk


def quote_at(Q, right, K, m_target):
    g = Q.get((right, K))
    if g is None:
        return None
    for m in (m_target, m_target + 1, m_target + 2):
        if m in g.index:
            b, a = g.bid.at[m], g.ask.at[m]
            if np.isfinite(a) and a > 0 and np.isfinite(b) and b >= 0 and a >= b:
                return m, float(b), float(a)
    return None


def price_calendar(Q0, Q1, right, K, e_ent, exit_mode="close1555"):
    q0_in = quote_at(Q0, right, K, e_ent)
    q1_in = quote_at(Q1, right, K, e_ent)
    if q0_in is None or q1_in is None:
        return None
    m0_in, b0_in, a0_in = q0_in
    m1_in, b1_in, a1_in = q1_in
    debit = a1_in - b0_in
    mid_in = 0.5 * (a1_in + b1_in) - 0.5 * (a0_in + b0_in)
    if debit < 0.15 or mid_in <= 0.05:
        return None

    t_start = max(m0_in, m1_in)
    if exit_mode == "close1555":
        q0_ex = quote_at(Q0, right, K, 955)
        q1_ex = quote_at(Q1, right, K, 955)
        if q0_ex is None or q1_ex is None:
            return None
        _, b0_ex, a0_ex = q0_ex
        _, b1_ex, a1_ex = q1_ex
        val_ex = b1_ex - a0_ex
        mid_ex = 0.5 * (b1_ex + a1_ex) - 0.5 * (b0_ex + a0_ex)
    else:
        # +20% TP / -30% SL to 15:55
        g0, g1 = Q0.get((right, K)), Q1.get((right, K))
        ix = g0.index.intersection(g1.index)
        ix = ix[(ix > t_start) & (ix <= 955)]
        if not len(ix):
            return None
        val_ex, mid_ex = None, None
        for m in ix:
            b0, a0 = g0.bid.at[m], g0.ask.at[m]
            b1, a1 = g1.bid.at[m], g1.ask.at[m]
            if not (np.isfinite(a0) and a0 > 0 and np.isfinite(b1) and b1 >= 0):
                continue
            v = b1 - a0
            r_net = ((v - debit) * 100.0 - COMM_TOT) / (debit * 100.0)
            if r_net >= 0.20 or r_net <= -0.30 or m == ix[-1]:
                val_ex = float(v)
                b0c = float(b0) if np.isfinite(b0) else 0.0
                a1c = float(a1) if np.isfinite(a1) else float(b1)
                mid_ex = 0.5 * (float(b1) + a1c) - 0.5 * (b0c + float(a0))
                break
        if val_ex is None:
            return None

    usd = (val_ex - debit) * 100.0 - COMM_TOT
    usd_mid = (mid_ex - mid_in) * 100.0
    ret = usd / (debit * 100.0) * 100.0
    ret_mid = usd_mid / (mid_in * 100.0) * 100.0
    return dict(debit=debit * 100.0, usd=usd, usd_mid=usd_mid, ret=ret, ret_mid=ret_mid)


def eval_cal(df, label):
    if len(df) < 5:
        return dict(label=label, n=int(len(df)))
    u = df["usd"].values
    r = df["ret"].values
    um = df["usd_mid"].values
    rng = np.random.default_rng(11)
    idx = rng.integers(0, len(u), size=(4000, len(u)))
    b95_u = float(np.quantile(u[idx].mean(axis=1), 0.05))
    su = np.sort(u)
    wo3_u = float(su[:-3].mean()) if len(su) > 3 else float("nan")
    h1 = df[df.date < "2026-02-01"]
    h2 = df[df.date >= "2026-02-01"]
    h1_u = float(h1.usd.mean()) if len(h1) else float("nan")
    h2_u = float(h2.usd.mean()) if len(h2) else float("nan")
    return dict(
        label=label, n=int(len(df)), win=round(float((u > 0).mean() * 100), 1),
        debit=round(float(df.debit.mean()), 1),
        usd=round(float(u.mean()), 2), mid_usd=round(float(um.mean()), 2),
        ret=round(float(r.mean()), 2), b95_usd=round(b95_u, 2),
        wo3_usd=round(wo3_u, 2), h1_usd=round(h1_u, 2), h2_usd=round(h2_u, 2),
        tot_usd=round(float(u.sum()), 0),
    )


def main():
    # STRICTLY TUNE HALF: 2025-11-03 .. 2026-04-30 ONLY!
    days = sorted(f[:-8] for f in os.listdir(C0) if f.endswith(".parquet") and "2025-11-03" <= f[:-8] <= "2026-04-30")
    print(f"Cycle 11 TUNE half ONLY: {len(days)} days ({days[0]}..{days[-1]})", flush=True)

    # Load Cycle 3 s_mv and compute 2023-ONLY thresholds per entry minute!
    P3 = pd.read_parquet(os.path.join(AN, "confluence_v3_preds.parquet"), columns=["date", "e", "s_mv"])
    smv_thr = {}
    for e in (600, 720, 840):
        s23 = P3[(P3.date >= "2023-01-01") & (P3.date <= "2023-12-31") & (P3.e == e)].s_mv
        smv_thr[e] = (float(s23.quantile(0.50)), float(s23.quantile(0.35)))
    print("2023 s_mv (q50, q35) thresholds:", smv_thr, flush=True)
    smv_map = P3[(P3.date >= "2025-11-03") & (P3.date <= "2026-04-30") & (P3.e.isin([600, 720, 840]))].set_index(["date", "e"])["s_mv"].to_dict()

    # Load intraday SPY GEX (TUNE half only)
    G = pd.read_parquet(os.path.join(AN, "ag_rows_spy_gex.parquet"))
    G = G[(G.date >= "2025-11-03") & (G.date <= "2026-04-30") & (G.minute.isin([600, 720, 840]))]
    gex_map = G.set_index(["date", "minute"])[["S", "GEX", "FLIP", "PIN", "PINK"]].to_dict("index")

    # Load causal multi-TA + book confluence (TUNE half only)
    f1c = ["date", "e", "T_agree", "T_15m_stack", "T_1h_stack", "T_D_body", "T_4h_body",
           "A_15m_macd", "A_1h_macd", "A_15m_bb", "A_5m_bb", "L_rng_adr"]
    F1 = pd.read_parquet(os.path.join(AN, "confluence_v1_feats.parquet"), columns=f1c)
    F1 = F1[(F1.date >= "2025-11-03") & (F1.date <= "2026-04-30") & (F1.e.isin([600, 720, 840]))]
    f2c = ["date", "e", "M_15m_ma_align", "M_5m_ma_align", "M_15m_ema_net", "N_15m_bull", "N_15m_bear", "C_D_wide"]
    F2 = pd.read_parquet(os.path.join(AN, "confluence_v2_bookfeats.parquet"), columns=f2c)
    F2 = F2[(F2.date >= "2025-11-03") & (F2.date <= "2026-04-30") & (F2.e.isin([600, 720, 840]))]
    FM = F1.merge(F2, on=["date", "e"], how="left")
    trend_sig = (FM["T_agree"] + FM["T_15m_stack"] + FM["T_1h_stack"] + np.sign(FM["T_D_body"]) + np.sign(FM["T_4h_body"])) / 5.0
    ta_sig = (np.sign(FM["A_15m_macd"]) + np.sign(FM["A_1h_macd"]) + np.sign(FM["A_15m_bb"]) + np.sign(FM["A_5m_bb"])) / 4.0
    pat_sig = (FM["M_15m_ma_align"] + FM["M_5m_ma_align"] + np.sign(FM["M_15m_ema_net"]) + np.sign(FM["N_15m_bull"] - FM["N_15m_bear"])) / 4.0
    FM["conf_score"] = (trend_sig + ta_sig + pat_sig) / 3.0
    fm_map = FM.set_index(["date", "e"])[["conf_score", "A_15m_bb", "L_rng_adr", "C_D_wide"]].to_dict("index")

    rows = []
    for d in days:
        if d in FOMC_TUNE:
            continue
        Q0 = load_chain(C0, d)
        Q1 = load_chain(C1, d)
        if Q0 is None or Q1 is None:
            continue
        for e in (600, 720, 840):
            K_atm = atm_strike(Q0, e)
            if K_atm is None:
                continue
            gm = gex_map.get((d, e), {})
            fm = fm_map.get((d, e), {})
            smv = smv_map.get((d, e), np.nan)
            q50, q35 = smv_thr[e]
            gex_val = gm.get("GEX", np.nan)
            pink = gm.get("PINK", np.nan)
            spot = gm.get("S", K_atm)
            conf = fm.get("conf_score", np.nan)
            calm = bool(
                np.isfinite(fm.get("A_15m_bb", np.nan)) and abs(fm["A_15m_bb"]) < 1.0
                and np.isfinite(fm.get("L_rng_adr", np.nan)) and fm["L_rng_adr"] < 1.0
                and fm.get("C_D_wide", 0) == 0
            )
            meta = dict(
                date=d, e=e, K_atm=K_atm, gex_pos=bool(np.isfinite(gex_val) and gex_val > 0),
                smv_q50=bool(np.isfinite(smv) and smv <= q50),
                smv_q35=bool(np.isfinite(smv) and smv <= q35),
                calm=calm, conf=conf,
                pin_near=bool(np.isfinite(pink) and abs(pink - spot) <= 2.0),
            )

            # 4 structures x 2 exit modes (+ 1-min delay check on close1555)
            structs = [("CALL_ATM", "C", K_atm), ("PUT_ATM", "P", K_atm)]
            if meta["pin_near"]:
                structs.append(("PIN_CAL", "C", float(round(pink))))
            if np.isfinite(conf):
                if conf >= 0.15:
                    structs.append(("TREND_CAL", "C", K_atm + 1.0))
                elif conf <= -0.15:
                    structs.append(("TREND_CAL", "P", K_atm - 1.0))
                else:
                    structs.append(("TREND_CAL", "C", K_atm))

            for sname, rt, K in structs:
                for exm in ("close1555", "mgd_20_30"):
                    res = price_calendar(Q0, Q1, rt, K, e, exit_mode=exm)
                    if res is not None:
                        rows.append(dict(**meta, struct=sname, exm=exm, delay=0, **res))
                # Also price 1-min delayed entry (e+1) on close1555
                res1 = price_calendar(Q0, Q1, rt, K, e + 1, exit_mode="close1555")
                if res1 is not None:
                    rows.append(dict(**meta, struct=sname, exm="close1555", delay=1, **res1))

    DF = pd.DataFrame(rows)
    out = {}
    for e, elab in ((600, "10:00"), (720, "12:00"), (840, "14:00")):
        print(f"\n==================== ENTRY {elab} NY (close 15:55, FULL CROSSING + $2.80 FEE) ====================")
        D = DF[(DF.e == e) & (DF.exm == "close1555") & (DF.delay == 0)]
        D1 = DF[(DF.e == e) & (DF.exm == "close1555") & (DF.delay == 1)]
        out[elab] = []
        for sname in ("CALL_ATM", "PUT_ATM", "PIN_CAL", "TREND_CAL"):
            Ds = D[D.struct == sname]
            Ds1 = D1[D1.struct == sname]
            filters = [
                ("BASE_ALL",         np.ones(len(Ds), bool)),
                ("GEX_POS",          Ds.gex_pos.values),
                ("SMV_Q50",          Ds.smv_q50.values),
                ("SMV_Q35",          Ds.smv_q35.values),
                ("GEX+SMV50",        (Ds.gex_pos & Ds.smv_q50).values),
                ("QUIET_CONFLUENCE", (Ds.gex_pos & Ds.smv_q50 & Ds.calm).values),
            ]
            for fnm, msk in filters:
                sub = Ds[msk]
                s = eval_cal(sub, f"{sname:9s} {fnm}")
                # Check 1-min delay on same dates
                sub1 = Ds1[Ds1.date.isin(set(sub.date))]
                s["d1_usd"] = round(float(sub1.usd.mean()), 2) if len(sub1) else float("nan")
                out[elab].append(s)
                if fnm in ("BASE_ALL", "GEX_POS", "GEX+SMV50", "QUIET_CONFLUENCE") or (s.get("n", 0) >= 20 and s.get("usd", -99) > 3.0):
                    print(f"  {s['label']:27s} | n={s['n']:3d} win={s.get('win',0):4.1f}% deb=${s.get('debit',0):5.1f} | "
                          f"net=${s.get('usd',0):+6.2f} ({s.get('ret',0):+5.1f}%) [mid ${s.get('mid_usd',0):+6.2f}] | "
                          f"b95=${s.get('b95_usd',0):+6.2f} wo3=${s.get('wo3_usd',0):+6.2f} H1/H2={s.get('h1_usd',0):+5.1f}/{s.get('h2_usd',0):+5.1f} | d1=${s['d1_usd']:+5.1f}")

    # Also print mgd_20_30 summary for CALL_ATM at 10:00 and 12:00
    print("\n==================== DIAGNOSTIC: MANAGED +20%/-30% EXIT (CALL_ATM) ====================")
    for e, elab in ((600, "10:00"), (720, "12:00")):
        Ds = DF[(DF.e == e) & (DF.exm == "mgd_20_30") & (DF.delay == 0) & (DF.struct == "CALL_ATM")]
        for fnm, msk in (("BASE_ALL", np.ones(len(Ds), bool)), ("GEX_POS", Ds.gex_pos.values), ("GEX+SMV50", (Ds.gex_pos & Ds.smv_q50).values)):
            s = eval_cal(Ds[msk], f"MGD {elab} {fnm}")
            print(f"  {s['label']:27s} | n={s['n']:3d} win={s.get('win',0):4.1f}% net=${s.get('usd',0):+6.2f} ({s.get('ret',0):+5.1f}%) b95=${s.get('b95_usd',0):+6.2f} H1/H2={s.get('h1_usd',0):+5.1f}/{s.get('h2_usd',0):+5.1f}")

    with open(os.path.join(AN, "ag_cycle11_tune_results_v1.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("\nSaved ag_cycle11_tune_results_v1.json", flush=True)


if __name__ == "__main__":
    main()
