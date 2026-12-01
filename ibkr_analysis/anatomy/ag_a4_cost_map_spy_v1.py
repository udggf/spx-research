"""Cycle A4 (Part 1 — SPY): Exact real-quote cost map on SPY 0DTE ATM, 0DTE 1-ITM, and 1DTE ATM
(full year 2025-11-03 .. 2026-10-30, 249 days) + resolution of Cycle 9 (-4.4% vs -1.4%) gap.
Design logged in CYCLE_LOG_0dte_v1.md BEFORE running (1 Dec 13:23 AEST).
Standing pricing rule:
  - Entry (BUY): require finite ask > 0 at e (fallback e+1, e+2); missing bid = $0 for mid.
  - Exit (SELL): at m_exit = min(m_fill + hold, 955) (fallback +1, +2); missing bid = $0.
  - Never drop a trade for missing bid. Every drop counted by exact cause.
Runs on train2 in ~/mm/ag_work with <= 3 workers:
  ~/mm/venv/bin/python -u ~/mm/ag_work/ag_a4_cost_map_spy_v1.py
"""
import json
import os
import random
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd

MM = os.path.expanduser("~/mm")
D0_DIR = os.path.join(MM, "conf_v1", "claude_cache_spy0dte")
D1_DIR = os.path.join(MM, "conf_v1", "claude_cache_spy1dte")
OUT = os.path.join(MM, "ag_work")
os.makedirs(OUT, exist_ok=True)

ENTRIES = list(range(585, 931, 15))  # 09:45 .. 15:30 NY (24 marks)
HOLDS = [("5m", 5), ("15m", 15), ("30m", 30), ("60m", 60), ("to1555", 400)]
COMM_RT = 0.014  # $0.70/leg x 2 = $1.40 RT per contract = $0.014/share


def load_cache(path):
    if not os.path.exists(path):
        return None
    df = pd.read_parquet(path, columns=["minute", "right", "K", "bid", "ask"])
    if not len(df):
        return None
    max_m = int(df["minute"].max())
    out = {}
    for (r, k), g in df.groupby(["right", "K"], sort=False):
        ms = g["minute"].values.astype(int)
        bs = g["bid"].values.astype(float)
        aks = g["ask"].values.astype(float)
        out[(r, float(k))] = {int(mi): (float(bi), float(ai)) for mi, bi, ai in zip(ms, bs, aks)}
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
            best = (diff, float(k), float(k) + cm - pm, m_hit)
    return None if best is None else (best[1], best[2], best[3])


def price_one(Q, e, right, K, hold, max_m):
    g = Q.get((right, float(K)))
    if g is None:
        return None, "strike_missing"
    # Entry: buy at ask (e, e+1, e+2)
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

    # Exit: sell at bid (missing bid = $0). Match confluence_bench_v1: first minute >= m_tgt in index (or m_tgt..m_tgt+2)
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
        mid_in,
        a_in - b_in,
        (a_out - b_out) if np.isfinite(a_out) else np.nan,
        m1,
    ), "ok"


def process_day(d):
    rec = []
    drops = []
    c9_audit = {"0dte_seed0": [], "1dte_seed0": [], "0dte_200": None, "1dte_200": None}

    q0_pack = load_cache(os.path.join(D0_DIR, f"{d}.parquet"))
    q1_pack = load_cache(os.path.join(D1_DIR, f"{d}.parquet"))

    # Precompute forward F at every needed minute on 0DTE (fallback 1DTE) for empirical delta
    Q0, max0 = q0_pack if q0_pack else (None, 0)
    Q1, max1 = q1_pack if q1_pack else (None, 0)

    F_cache = {}
    def get_F(m):
        if m not in F_cache:
            af = atm_and_forward(Q0, m) if Q0 else None
            if af is None and Q1:
                af = atm_and_forward(Q1, m)
            F_cache[m] = af[1] if af else np.nan
        return F_cache[m]

    specs = [
        ("SPY_0DTE_ATM", Q0, max0, 0.0),
        ("SPY_0DTE_1ITM", Q0, max0, 1.0),
        ("SPY_1DTE_ATM", Q1, max1, 0.0),
    ]

    for cname, Q, max_m, itm_shift in specs:
        if Q is None:
            for e in ENTRIES:
                for hname, _ in HOLDS:
                    drops.append((d, cname, hname, e, "no_day_file"))
            continue
        for e in ENTRIES:
            af = atm_and_forward(Q, e)
            if af is None:
                for hname, _ in HOLDS:
                    drops.append((d, cname, hname, e, "no_atm"))
                continue
            K_atm, F_in, m_atm = af
            kc = K_atm - itm_shift
            kp = K_atm + itm_shift
            for hname, hold in HOLDS:
                rc, wc = price_one(Q, e, "C", kc, hold, max_m)
                rp, wp = price_one(Q, e, "P", kp, hold, max_m)
                if rc is None:
                    drops.append((d, cname, hname, e, f"C_{wc}"))
                if rp is None:
                    drops.append((d, cname, hname, e, f"P_{wp}"))
                if rc is not None and rp is not None:
                    m_ex = int(round(0.5 * (rc[10] + rp[10])))
                    F_out = get_F(m_ex)
                    dF = (F_out - F_in) if (np.isfinite(F_out) and np.isfinite(F_in)) else np.nan
                    # Empirical delta proxy: (dCall_mid - dPut_mid) / (2 * dF) when |dF| >= 0.25
                    dC_mid, dP_mid = rc[5], rp[5]
                    rec.append((
                        d, cname, hname, e, F_in, dF,
                        0.5 * (rc[0] + rp[0]),   # ret_q (%)
                        0.5 * (rc[1] + rp[1]),   # ret_all (%)
                        0.5 * (rc[2] + rp[2]),   # ret_mid (%)
                        0.5 * (rc[3] + rp[3]),   # pnl_q ($/sh)
                        0.5 * (rc[4] + rp[4]),   # pnl_all ($/sh)
                        0.5 * (rc[5] + rp[5]),   # pnl_mid ($/sh)
                        0.5 * (rc[6] + rp[6]),   # ask_in ($/sh)
                        0.5 * (rc[8] + rp[8]),   # spr_in ($/sh)
                        0.5 * (rc[9] + rp[9]) if (np.isfinite(rc[9]) and np.isfinite(rp[9])) else np.nan,
                        rc[0], rp[0],            # call_ret_q, put_ret_q
                        dC_mid - dP_mid,         # for regression delta
                    ))

    # Cycle 9 (-4.4% vs -1.4%) exact reproduction on Nov 2025 - Apr 2026 ONLY
    if "2025-11-03" <= d <= "2026-04-30":
        for tag, Q, max_m in (("0dte", Q0, max0), ("1dte", Q1, max1)):
            if Q is None:
                continue
            seed_sums = np.zeros(200)
            seed_cnts = np.zeros(200, dtype=int)
            atm_memo = {}
            px_memo = {}
            def get_ret(mm, sd):
                if (mm, sd) not in px_memo:
                    if mm not in atm_memo:
                        af = atm_and_forward(Q, mm)
                        atm_memo[mm] = af[0] if af else None
                    K = atm_memo[mm]
                    if K is None:
                        px_memo[(mm, sd)] = None
                    else:
                        r, _ = price_one(Q, mm, "C" if sd > 0 else "P", K, 15, max_m)
                        px_memo[(mm, sd)] = (r[0], r[2], r[10]) if r is not None else None
                return px_memo[(mm, sd)]

            for s_id in range(200):
                rnd = random.Random(f"{d}-{s_id}")
                k = rnd.choice([1, 2])
                picks = sorted((rnd.randint(585, 930), rnd.choice([1, -1])) for _ in range(k))
                busy = -1
                for mm, sd in picks:
                    if mm <= busy:
                        continue
                    out_r = get_ret(mm, sd)
                    if out_r is None:
                        continue
                    ret_q, ret_mid, exit_m = out_r
                    busy = exit_m
                    seed_sums[s_id] += ret_q
                    seed_cnts[s_id] += 1
                    if s_id == 0:
                        c9_audit[f"{tag}_seed0"].append((d, mm, sd, ret_q, ret_mid))
            c9_audit[f"{tag}_200"] = (seed_sums, seed_cnts)

    return rec, drops, c9_audit


def summarize_group(g):
    # Empirical effective delta via OLS slope of (dC_mid - dP_mid) on (2 * dF)
    ok = g["dF"].notna() & g["dCdP"].notna() & (g["dF"].abs() > 0.05) & (g["dF"].abs() < 15.0)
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
    pnl_q = float(g["pnl_q"].mean())      # $/share
    pnl_all = float(g["pnl_all"].mean())  # $/share
    pnl_mid = float(g["pnl_mid"].mean())  # $/share
    # Break-even SPY move (% of index and cents on $680 SPY)
    be_q_sh = max(-pnl_q, 0.0) / eff_delta
    be_all_sh = max(-pnl_all, 0.0) / eff_delta
    be_q_pct = be_q_sh / spot * 100.0
    be_all_pct = be_all_sh / spot * 100.0
    goal3_all_sh = (0.03 * ask_in - pnl_all) / eff_delta
    goal3_all_pct = goal3_all_sh / spot * 100.0
    return dict(
        n_pairs=int(len(g)),
        days=int(g["date"].nunique()),
        ask_usd=round(ask_in * 100.0, 1),
        eff_delta=round(eff_delta, 3),
        ret_q=round(ret_q, 2),
        ret_mid=round(ret_mid, 2),
        ret_all=round(ret_all, 2),
        cents_q=round(pnl_q * 100.0, 2),       # cents/share == $/contract!
        cents_mid=round(pnl_mid * 100.0, 2),
        cents_all=round(pnl_all * 100.0, 2),
        spr_in_c=round(float(g["spr_in"].mean() * 100.0), 2),
        be_q_pct=round(be_q_pct, 4),
        be_all_pct=round(be_all_pct, 4),
        be_q_c680=round(be_q_pct / 100.0 * 680.0 * 100.0, 1),
        be_all_c680=round(be_all_pct / 100.0 * 680.0 * 100.0, 1),
        goal3_all_pct=round(goal3_all_pct, 4),
        goal3_all_c680=round(goal3_all_pct / 100.0 * 680.0 * 100.0, 1),
    )


def main():
    days = sorted(f[:-8] for f in os.listdir(D0_DIR) if f.endswith(".parquet"))
    print(f"Cycle A4 SPY cost map: {len(days)} days ({days[0]}..{days[-1]}), 3 workers", flush=True)

    all_rec, all_drops = [], []
    s0_0, s0_1 = [], []
    sums_0, cnts_0 = np.zeros(200), np.zeros(200, dtype=int)
    sums_1, cnts_1 = np.zeros(200), np.zeros(200, dtype=int)

    with ProcessPoolExecutor(max_workers=3) as ex:
        for i, (rec, drp, c9) in enumerate(ex.map(process_day, days), 1):
            all_rec.extend(rec)
            all_drops.extend(drp)
            s0_0.extend(c9["0dte_seed0"])
            s0_1.extend(c9["1dte_seed0"])
            if c9["0dte_200"] is not None:
                sums_0 += c9["0dte_200"][0]
                cnts_0 += c9["0dte_200"][1]
            if c9["1dte_200"] is not None:
                sums_1 += c9["1dte_200"][0]
                cnts_1 += c9["1dte_200"][1]
            if i % 60 == 0 or i == len(days):
                print(f"  done {i}/{len(days)} days...", flush=True)

    cols = [
        "date", "contract", "hold", "e", "F_in", "dF",
        "ret_q", "ret_all", "ret_mid", "pnl_q", "pnl_all", "pnl_mid",
        "ask_in", "spr_in", "spr_out", "call_ret_q", "put_ret_q", "dCdP",
    ]
    DF = pd.DataFrame(all_rec, columns=cols)
    DR = pd.DataFrame(all_drops, columns=["date", "contract", "hold", "e", "reason"])

    # 1. Overall table: Contract x Hold (Full Year + H1 Nov-Apr vs H2 May-Oct)
    print("\n================ SPY COST MAP: CONTRACT x HOLD (FULL YEAR 249 DAYS) ================")
    print("Note: cents/share == $/contract on SPY (100 shares). Break-even = index move in % (and cents on $680 SPY).")
    summary = {"overall": {}, "halves": {}, "by_tod": {}, "by_15m_15mhold": {}, "drops": {}, "c9_audit": {}}

    for cname in ("SPY_0DTE_ATM", "SPY_0DTE_1ITM", "SPY_1DTE_ATM"):
        print(f"\n--- {cname} ---")
        for hname, _ in HOLDS:
            sub = DF[(DF["contract"] == cname) & (DF["hold"] == hname)]
            s = summarize_group(sub)
            h1 = summarize_group(sub[sub["date"] <= "2026-04-30"])
            h2 = summarize_group(sub[sub["date"] >= "2026-05-01"])
            summary["overall"][f"{cname}|{hname}"] = s
            summary["halves"][f"{cname}|{hname}"] = {"Nov_Apr": h1, "May_Oct": h2}
            print(
                f"  {hname:6s} | n={s['n_pairs']:4d} prem=${s['ask_usd']:5.1f} dlt={s['eff_delta']:.2f} | "
                f"quote={s['ret_q']:+6.2f}% ({s['cents_q']:+5.2f}c/sh) [mid {s['ret_mid']:+5.2f}%] | "
                f"all-in={s['ret_all']:+6.2f}% ({s['cents_all']:+5.2f}c/sh) | "
                f"BE quote={s['be_q_pct']:.4f}% ({s['be_q_c680']:4.1f}c) all-in={s['be_all_pct']:.4f}% ({s['be_all_c680']:4.1f}c) | "
                f"goal+3%={s['goal3_all_pct']:.4f}% ({s['goal3_all_c680']:4.1f}c) | "
                f"H1/H2={h1['ret_q']:+.2f}%/{h2['ret_q']:+.2f}%"
            )

    # 2. Time-of-day buckets for 15m and 5m and 60m holds
    buckets = [
        ("09:45-10:30", 585, 630),
        ("10:45-12:00", 645, 720),
        ("12:15-14:00", 735, 840),
        ("14:15-15:30", 855, 930),
    ]
    print("\n================ SPY COST MAP BY TIME-OF-DAY BUCKET (15m HOLD) ================")
    for cname in ("SPY_0DTE_ATM", "SPY_0DTE_1ITM", "SPY_1DTE_ATM"):
        print(f"\n--- {cname} (15m hold) ---")
        for bname, e0, e1 in buckets:
            sub = DF[(DF["contract"] == cname) & (DF["hold"] == "15m") & (DF["e"] >= e0) & (DF["e"] <= e1)]
            s = summarize_group(sub)
            summary["by_tod"][f"{cname}|15m|{bname}"] = s
            print(
                f"  {bname} | n={s['n_pairs']:4d} prem=${s['ask_usd']:5.1f} dlt={s['eff_delta']:.2f} | "
                f"quote={s['ret_q']:+6.2f}% ({s['cents_q']:+5.2f}c) [mid {s['ret_mid']:+5.2f}%] | "
                f"all-in={s['ret_all']:+6.2f}% ({s['cents_all']:+5.2f}c) | "
                f"BE quote={s['be_q_pct']:.4f}% ({s['be_q_c680']:4.1f}c) all-in={s['be_all_pct']:.4f}% ({s['be_all_c680']:4.1f}c)"
            )

    # Also store all 24 15-minute marks for 15m hold in JSON and print summary for 0DTE ATM
    print("\n================ SPY 0DTE ATM — 15m HOLD BY ENTRY MARK (09:45..15:30) ================")
    for e in ENTRIES:
        hh, mm = divmod(e, 60)
        sub = DF[(DF["contract"] == "SPY_0DTE_ATM") & (DF["hold"] == "15m") & (DF["e"] == e)]
        s = summarize_group(sub)
        summary["by_15m_15mhold"][f"{hh:02d}:{mm:02d}"] = s
        print(
            f"  {hh:02d}:{mm:02d} | prem=${s['ask_usd']:5.1f} | quote={s['ret_q']:+6.2f}% ({s['cents_q']:+5.2f}c) "
            f"[mid {s['ret_mid']:+5.2f}%] | all-in={s['ret_all']:+6.2f}% | BE_q={s['be_q_c680']:4.1f}c BE_all={s['be_all_c680']:4.1f}c"
        )

    # 3. Drop counts
    print("\n================ SPY DROP COUNTS ================")
    if len(DR):
        for (cname, hname), g in DR.groupby(["contract", "hold"]):
            vc = g["reason"].value_counts().to_dict()
            summary["drops"][f"{cname}|{hname}"] = vc
            print(f"  {cname:14s} {hname:6s}: total_leg_drops={len(g)} {vc}")
    else:
        print("  0 drops!")

    # 4. Cycle 9 (-4.4% vs -1.4%) discrepancy resolution
    print("\n================ CYCLE 9 (-4.4% vs -1.4%) DISCREPANCY AUDIT (Nov 2025 - Apr 2026) ================")
    for tag, s0, sm, cn, cname in (("0DTE", s0_0, sums_0, cnts_0, "SPY_0DTE_ATM"), ("1DTE", s0_1, sums_1, cnts_1, "SPY_1DTE_ATM")):
        means = sm / np.maximum(cn, 1)
        df0 = pd.DataFrame(s0, columns=["date", "e", "side", "ret_q", "ret_mid"])
        m_seed0 = float(df0["ret_q"].mean())
        sd_seed0 = float(df0["ret_q"].std(ddof=1))
        se_seed0 = sd_seed0 / np.sqrt(len(df0))
        pct_le = float((means <= m_seed0).mean() * 100.0)
        grid_h1 = DF[(DF["contract"] == cname) & (DF["hold"] == "15m") & (DF["date"] <= "2026-04-30")]
        grid_marapr = grid_h1[grid_h1["date"] >= "2026-03-01"]
        late_share_s0 = float((df0["e"] >= 855).mean() * 100.0)
        audit_d = dict(
            seed0_n=int(len(df0)),
            seed0_mean=round(m_seed0, 2),
            seed0_mid=round(float(df0["ret_mid"].mean()), 2),
            seed0_se=round(se_seed0, 2),
            seeds200_mean=round(float(means.mean()), 2),
            seeds200_sd=round(float(means.std(ddof=1)), 2),
            seeds200_min=round(float(means.min()), 2),
            seeds200_max=round(float(means.max()), 2),
            seed0_percentile=round(pct_le, 1),
            grid_NovApr_mean=round(float(grid_h1["ret_q"].mean()), 2),
            grid_MarApr_mean=round(float(grid_marapr["ret_q"].mean()), 2),
            seed0_late1415_share=round(late_share_s0, 1),
        )
        summary["c9_audit"][tag] = audit_d
        print(
            f"  {tag}: seed=0 n={audit_d['seed0_n']} mean={audit_d['seed0_mean']:+.2f}% (SE={audit_d['seed0_se']:.2f}%, mid={audit_d['seed0_mid']:+.2f}%) | "
            f"200-seed mean={audit_d['seeds200_mean']:+.2f}% (SD across seeds={audit_d['seeds200_sd']:.2f}%, range [{audit_d['seeds200_min']:+.2f}%, {audit_d['seeds200_max']:+.2f}%], seed0 pctile={audit_d['seed0_percentile']:.1f}%) | "
            f"exact grid Nov-Apr={audit_d['grid_NovApr_mean']:+.2f}%, Mar-Apr={audit_d['grid_MarApr_mean']:+.2f}%"
        )

    out_path = os.path.join(OUT, "ag_a4_cost_map_spy_results.json")
    json.dump(summary, open(out_path, "w"), indent=1)
    print(f"\nSaved {out_path}", flush=True)


if __name__ == "__main__":
    main()
