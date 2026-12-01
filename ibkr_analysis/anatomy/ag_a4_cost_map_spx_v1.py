"""Cycle A4 (Part 2 — SPX 2024-25): Exact real-quote cost map on SPX 0DTE ATM and 0DTE 1-ITM (5 pts ITM)
(2024-01-02 .. 2025-10-31, 461 days; laptop CPU only — does NOT touch laptop GPU).
Design logged in CYCLE_LOG_0dte_v1.md BEFORE running (1 Dec 13:23 AEST).
Standing pricing rule:
  - Entry (BUY): require finite ask > 0 at e (fallback e+1, e+2); missing bid = $0 for mid.
  - Exit (SELL): at m_exit = min(m_fill + hold, 955) (fallback +1..+5); missing bid = $0.
  - Never drop a trade for missing bid. Every drop counted by exact cause.
"""
import glob
import json
import os
import numpy as np
import pandas as pd

AN = os.path.dirname(os.path.abspath(__file__))
SPXQ = os.path.join(os.path.dirname(AN), "paper_bots", "spx_quotes")
OUT_JSON = os.path.join(AN, "ag_a4_cost_map_spx_results.json")

ENTRIES = list(range(585, 931, 15))  # 09:45 .. 15:30 NY (24 marks)
HOLDS = [("5m", 5), ("15m", 15), ("30m", 30), ("60m", 60), ("to1555", 400)]
COMM_RT = 0.026  # $1.30/leg x 2 = $2.60 RT per contract = 0.026 SPX points


def load_spx_day(path):
    q = pd.read_parquet(path, columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"])
    if not len(q):
        return None, 0
    t = q["ts_recv"].dt.tz_convert("America/New_York")
    m = (t.dt.hour * 60 + t.dt.minute).values.astype(int)
    max_m = int(m.max())
    sym = q["symbol"].astype(str)
    r = sym.str[12].values
    K = (sym.str[13:].astype(int).values // 1000).astype(int)
    df = pd.DataFrame({
        "r": r, "K": K, "m": m,
        "bid": q["bid_px_00"].values.astype(float),
        "ask": q["ask_px_00"].values.astype(float),
    }).groupby(["r", "K", "m"], sort=False).last()
    out = {}
    for (ri, ki), g in df.groupby(level=[0, 1], sort=False):
        ms = g.index.get_level_values(2).values
        bs = g["bid"].values
        aks = g["ask"].values
        out[(ri, int(ki))] = {int(mi): (float(bi), float(ai)) for mi, bi, ai in zip(ms, bs, aks)}
    return out, max_m


def atm_and_forward(Q, e):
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
        cb0 = cb if np.isfinite(cb) else 0.0
        pb0 = pb if np.isfinite(pb) else 0.0
        if ca < cb0 or pa < pb0:
            continue
        cm, pm = 0.5 * (cb0 + ca), 0.5 * (pb0 + pa)
        diff = abs(cm - pm)
        if best is None or diff < best[0]:
            best = (diff, int(k), float(k) + cm - pm, m_hit)
    return None if best is None else (best[1], best[2], best[3])


def price_one(Q, e, right, K, hold, max_m):
    g = Q.get((right, int(K)))
    if g is None:
        return None, "strike_missing"
    m0 = None
    for dm in (0, 1, 2):
        m = e + dm
        if m in g:
            b, a = g[m]
            b0 = b if np.isfinite(b) else 0.0
            if np.isfinite(a) and a > 0 and b0 >= 0 and a >= b0:
                m0, b_in, a_in = m, b0, a
                break
    if m0 is None:
        return None, "no_entry_ask"

    m_tgt = min(m0 + hold, 955)
    if max_m < m_tgt:
        return None, "early_close"

    m1 = None
    for dm in (0, 1, 2, 3, 4, 5):
        m = m_tgt + dm
        if m in g:
            b, a = g[m]
            b_out = b if np.isfinite(b) else 0.0
            a_out = a if (np.isfinite(a) and a > 0 and a >= b_out) else np.nan
            m1 = m
            break
    if m1 is None:
        return None, "no_exit_row"

    mid_in = 0.5 * (b_in + a_in)
    mid_out = 0.5 * (b_out + a_out) if np.isfinite(a_out) else b_out
    pnl_q = b_out - a_in
    pnl_all = pnl_q - COMM_RT
    pnl_mid = mid_out - mid_in
    return (
        pnl_q / a_in * 100.0,
        pnl_all / (a_in + 0.5 * COMM_RT) * 100.0,
        pnl_mid / mid_in * 100.0 if mid_in > 0 else np.nan,
        pnl_q,
        pnl_all,
        pnl_mid,
        a_in,
        a_in - b_in,
        m1,
    ), "ok"


def summarize_group(g):
    ok = g["dF"].notna() & g["dCdP"].notna() & (g["dF"].abs() > 0.5) & (g["dF"].abs() < 150.0)
    if ok.sum() >= 30:
        x = 2.0 * g.loc[ok, "dF"].values
        y = g.loc[ok, "dCdP"].values
        eff_delta = float(np.clip(np.dot(x, y) / np.dot(x, x), 0.25, 0.95))
    else:
        eff_delta = 0.50
    spot = float(g["F_in"].mean())
    ask_in = float(g["ask_in"].mean())
    ret_q = float(g["ret_q"].mean())
    ret_all = float(g["ret_all"].mean())
    ret_mid = float(g["ret_mid"].mean())
    pnl_q = float(g["pnl_q"].mean())      # SPX points (x100 = $/contract)
    pnl_all = float(g["pnl_all"].mean())
    pnl_mid = float(g["pnl_mid"].mean())
    be_q_pts = max(-pnl_q, 0.0) / eff_delta
    be_all_pts = max(-pnl_all, 0.0) / eff_delta
    be_q_pct = be_q_pts / spot * 100.0
    be_all_pct = be_all_pts / spot * 100.0
    goal3_all_pts = (0.03 * ask_in - pnl_all) / eff_delta
    goal3_all_pct = goal3_all_pts / spot * 100.0
    return dict(
        n_pairs=int(len(g)),
        days=int(g["date"].nunique()),
        ask_usd=round(ask_in * 100.0, 1),
        eff_delta=round(eff_delta, 3),
        ret_q=round(ret_q, 2),
        ret_mid=round(ret_mid, 2),
        ret_all=round(ret_all, 2),
        usd_q=round(pnl_q * 100.0, 1),
        usd_mid=round(pnl_mid * 100.0, 1),
        usd_all=round(pnl_all * 100.0, 1),
        spy_eq_c_q=round(pnl_q * 10.0, 2),     # 1/10th SPX in cents/SPY-share equivalent
        spy_eq_c_all=round(pnl_all * 10.0, 2),
        be_q_pct=round(be_q_pct, 4),
        be_all_pct=round(be_all_pct, 4),
        be_q_c680=round(be_q_pct / 100.0 * 680.0 * 100.0, 1),
        be_all_c680=round(be_all_pct / 100.0 * 680.0 * 100.0, 1),
        goal3_all_pct=round(goal3_all_pct, 4),
        goal3_all_c680=round(goal3_all_pct / 100.0 * 680.0 * 100.0, 1),
    )


def main():
    fs = sorted(glob.glob(os.path.join(SPXQ, "*.parquet")))
    days = [os.path.basename(f)[:-8] for f in fs]
    print(f"Cycle A4 SPX cost map: {len(days)} days ({days[0]}..{days[-1]}), laptop CPU", flush=True)

    rec, drops = [], []
    for i, f in enumerate(fs, 1):
        d = os.path.basename(f)[:-8]
        Q, max_m = load_spx_day(f)
        if Q is None:
            for cname in ("SPX_0DTE_ATM", "SPX_0DTE_1ITM"):
                for hname, _ in HOLDS:
                    for e in ENTRIES:
                        drops.append((d, cname, hname, e, "empty_file"))
            continue

        F_cache = {}
        def get_F(m):
            if m not in F_cache:
                af = atm_and_forward(Q, m)
                F_cache[m] = af[1] if af else np.nan
            return F_cache[m]

        for e in ENTRIES:
            af = atm_and_forward(Q, e)
            if af is None:
                for cname in ("SPX_0DTE_ATM", "SPX_0DTE_1ITM"):
                    for hname, _ in HOLDS:
                        drops.append((d, cname, hname, e, "no_atm"))
                continue
            K_atm, F_in, _ = af
            for cname, shift in (("SPX_0DTE_ATM", 0), ("SPX_0DTE_1ITM", 5)):
                kc = K_atm - shift
                kp = K_atm + shift
                for hname, hold in HOLDS:
                    rc, wc = price_one(Q, e, "C", kc, hold, max_m)
                    rp, wp = price_one(Q, e, "P", kp, hold, max_m)
                    if rc is None:
                        drops.append((d, cname, hname, e, f"C_{wc}"))
                    if rp is None:
                        drops.append((d, cname, hname, e, f"P_{wp}"))
                    if rc is not None and rp is not None:
                        m_ex = int(round(0.5 * (rc[8] + rp[8])))
                        F_out = get_F(m_ex)
                        dF = (F_out - F_in) if (np.isfinite(F_out) and np.isfinite(F_in)) else np.nan
                        rec.append((
                            d, cname, hname, e, F_in, dF,
                            0.5 * (rc[0] + rp[0]),
                            0.5 * (rc[1] + rp[1]),
                            0.5 * (rc[2] + rp[2]),
                            0.5 * (rc[3] + rp[3]),
                            0.5 * (rc[4] + rp[4]),
                            0.5 * (rc[5] + rp[5]),
                            0.5 * (rc[6] + rp[6]),
                            rc[5] - rp[5],
                        ))
        if i % 100 == 0 or i == len(fs):
            print(f"  done {i}/{len(fs)} days...", flush=True)

    cols = [
        "date", "contract", "hold", "e", "F_in", "dF",
        "ret_q", "ret_all", "ret_mid", "pnl_q", "pnl_all", "pnl_mid", "ask_in", "dCdP",
    ]
    DF = pd.DataFrame(rec, columns=cols)
    DR = pd.DataFrame(drops, columns=["date", "contract", "hold", "e", "reason"])

    summary = {"overall": {}, "years": {}, "by_tod": {}, "drops": {}}
    print("\n================ SPX 2024-25 COST MAP: CONTRACT x HOLD ================")
    for cname in ("SPX_0DTE_ATM", "SPX_0DTE_1ITM"):
        print(f"\n--- {cname} ---")
        for hname, _ in HOLDS:
            sub = DF[(DF["contract"] == cname) & (DF["hold"] == hname)]
            s = summarize_group(sub)
            y24 = summarize_group(sub[sub["date"] < "2025-01-01"])
            y25 = summarize_group(sub[sub["date"] >= "2025-01-01"])
            summary["overall"][f"{cname}|{hname}"] = s
            summary["years"][f"{cname}|{hname}"] = {"2024": y24, "2025": y25}
            print(
                f"  {hname:6s} | n={s['n_pairs']:5d} prem=${s['ask_usd']:6.1f} dlt={s['eff_delta']:.2f} | "
                f"quote={s['ret_q']:+6.2f}% (${s['usd_q']:+6.1f}, {s['spy_eq_c_q']:+5.2f}c/SPY) [mid {s['ret_mid']:+5.2f}%] | "
                f"all-in={s['ret_all']:+6.2f}% (${s['usd_all']:+6.1f}) | "
                f"BE quote={s['be_q_pct']:.4f}% ({s['be_q_c680']:4.1f}c) all-in={s['be_all_pct']:.4f}% ({s['be_all_c680']:4.1f}c) | "
                f"24/25={y24['ret_q']:+.2f}%/{y25['ret_q']:+.2f}%"
            )

    buckets = [
        ("09:45-10:30", 585, 630),
        ("10:45-12:00", 645, 720),
        ("12:15-14:00", 735, 840),
        ("14:15-15:30", 855, 930),
    ]
    print("\n================ SPX 2024-25 COST MAP BY TIME-OF-DAY (15m HOLD) ================")
    for cname in ("SPX_0DTE_ATM", "SPX_0DTE_1ITM"):
        print(f"\n--- {cname} (15m hold) ---")
        for bname, e0, e1 in buckets:
            sub = DF[(DF["contract"] == cname) & (DF["hold"] == "15m") & (DF["e"] >= e0) & (DF["e"] <= e1)]
            s = summarize_group(sub)
            summary["by_tod"][f"{cname}|15m|{bname}"] = s
            print(
                f"  {bname} | n={s['n_pairs']:4d} prem=${s['ask_usd']:6.1f} dlt={s['eff_delta']:.2f} | "
                f"quote={s['ret_q']:+6.2f}% (${s['usd_q']:+6.1f}) [mid {s['ret_mid']:+5.2f}%] | "
                f"all-in={s['ret_all']:+6.2f}% | BE quote={s['be_q_pct']:.4f}% ({s['be_q_c680']:4.1f}c) all-in={s['be_all_pct']:.4f}% ({s['be_all_c680']:4.1f}c)"
            )

    print("\n================ SPX DROP COUNTS ================")
    if len(DR):
        for (cname, hname), g in DR.groupby(["contract", "hold"]):
            vc = g["reason"].value_counts().to_dict()
            summary["drops"][f"{cname}|{hname}"] = vc
            print(f"  {cname:14s} {hname:6s}: total_leg_drops={len(g)} {vc}")
    else:
        print("  0 drops!")

    json.dump(summary, open(OUT_JSON, "w"), indent=1)
    print(f"\nSaved {OUT_JSON}", flush=True)


if __name__ == "__main__":
    main()
