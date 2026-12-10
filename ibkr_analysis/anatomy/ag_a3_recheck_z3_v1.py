"""Cycle A3 (part 1): Missing-bid pricing re-check of Z3 day calendars (Nov 2025 - Oct 2026 SPY chain).
Compares 'as_filed' (zdte_z3_day_calendar_v1.py: requires finite bid AND ask on all legs)
vs 'fixed' (missing bid = $0; buy legs require finite ask > 0 only; sell legs treat missing bid as $0).
Counts and diagnoses every dropped trade.
Runs on train2 in ~/mm/ag_work:
  ~/mm/venv/bin/python -u ~/mm/ag_work/ag_a3_recheck_z3_v1.py
"""
import json
import os
import numpy as np
import pandas as pd
import pyarrow.dataset as ds
import pyarrow.compute as pc

MM = os.path.expanduser("~/mm")
CH = os.path.join(MM, "in", "owner_spy_chain_20251103_20261030")
OUT = os.path.join(MM, "ag_work")
os.makedirs(OUT, exist_ok=True)

COMM = 0.007  # $0.70/contract/leg
TOL = 2
ENTRIES = ["10:00", "12:00", "14:00"]
EXIT = "15:55"


def plus(hm, k):
    h, m = map(int, hm.split(":"))
    m += k
    return f"{h + m // 60:02d}:{m % 60:02d}"


STAMPS = sorted({plus(t, k) for t in ENTRIES + [EXIT] for k in range(TOL + 1)})


def load_raw(day, exps):
    pre = [f"SPY   {e[2:4]}{e[5:7]}{e[8:10]}" for e in exps]
    flt = pc.starts_with(ds.field("symbol"), pre[0])
    for p_ in pre[1:]:
        flt = flt | pc.starts_with(ds.field("symbol"), p_)
    q = (
        ds.dataset(os.path.join(CH, "options", f"{day}.parquet"))
        .to_table(columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"], filter=flt)
        .to_pandas()
    )
    ts = pd.to_datetime(q.ts_recv, utc=True).dt.tz_convert("America/New_York")
    q["hm"] = ts.dt.strftime("%H:%M")
    q = q[q.hm.isin(STAMPS)].copy()
    q["exp"] = "20" + q.symbol.str[6:8] + "-" + q.symbol.str[8:10] + "-" + q.symbol.str[10:12]
    q["right"] = q.symbol.str[12]
    q["K"] = q.symbol.str[13:21].astype(int) / 1000.0
    q = q[q.K % 1 == 0].copy()
    return q.drop_duplicates(["exp", "hm", "right", "K"])


def build_index(q, mode):
    if mode == "as_filed":
        ok = (
            q.bid_px_00.notna()
            & q.ask_px_00.notna()
            & (q.ask_px_00 > 0)
            & (q.bid_px_00 >= 0)
            & (q.bid_px_00 <= q.ask_px_00)
        )
        sub = q[ok].copy()
    else:
        # Standing rule: missing bid = $0; require finite ask > 0 (or finite bid >= 0 for sell-only)
        sub = q.copy()
        b = sub.bid_px_00.fillna(0.0).astype(float)
        a = sub.ask_px_00.astype(float)
        ok_both = a.notna() & (a > 0) & (b >= 0) & (b <= a)
        ok_bid_only = a.isna() & sub.bid_px_00.notna() & (b >= 0)
        sub = sub[ok_both | ok_bid_only].copy()
        sub["bid_px_00"] = sub["bid_px_00"].fillna(0.0).astype(float)
    return sub.set_index(["exp", "hm", "right", "K"])[["bid_px_00", "ask_px_00"]].sort_index()


def quote_leg(Q, exp, hm0, right, K, need_ask=True):
    for k in range(TOL + 1):
        key = (exp, plus(hm0, k), right, K)
        if key in Q.index:
            b, a = Q.loc[key].values
            b = float(b) if np.isfinite(b) else 0.0
            a = float(a) if np.isfinite(a) else np.nan
            if need_ask:
                if np.isfinite(a) and a > 0 and a >= b:
                    return b, a
            else:
                # sell leg: bid is 0 if missing; prefer row with valid ask if available, else bid
                if b >= 0 and (np.isnan(a) or a >= b):
                    return b, a
    return None


def parity(Q, exp, hm):
    try:
        c = Q.loc[(exp, hm, "C")]
        p = Q.loc[(exp, hm, "P")]
    except KeyError:
        return None
    # Use rows with finite ask > 0 for parity
    c = c[c.ask_px_00.notna() & (c.ask_px_00 > 0)]
    p = p[p.ask_px_00.notna() & (p.ask_px_00 > 0)]
    j = c.index.intersection(p.index)
    if not len(j):
        return None
    cm = (c.loc[j].bid_px_00.fillna(0.0) + c.loc[j].ask_px_00) / 2.0
    pm = (p.loc[j].bid_px_00.fillna(0.0) + p.loc[j].ask_px_00) / 2.0
    k0 = (cm - pm).abs().idxmin()
    return float(k0 + cm[k0] - pm[k0])


def mid_px(q):
    b, a = q
    if np.isfinite(a):
        return 0.5 * (b + a)
    return b


def stats(g, k, rng):
    if len(g) < 8:
        return None
    x = g[f"{k}_pnl"].dropna().values.astype(float)
    if len(x) < 8:
        return None
    bm = x[rng.integers(0, len(x), (4000, len(x)))].mean(1)
    h1 = g[g.day <= "2026-04-30"][f"{k}_pnl"].dropna().values
    h2 = g[g.day >= "2026-05-01"][f"{k}_pnl"].dropna().values
    wo2 = lambda v: float(np.sort(v)[:-2].mean()) if len(v) > 3 else float("nan")
    return dict(
        n=int(len(x)),
        mean=round(float(x.mean()), 2),
        mid=round(float(g[f"{k}_mid"].dropna().mean()), 2),
        win=round(100.0 * float((x > 0).mean()), 1),
        ret_pct=round(100.0 * float(g[f"{k}_ret"].dropna().mean()), 2),
        debit=round(100.0 * float(g[f"{k}_debit"].dropna().mean()), 1),
        b95=round(float(np.percentile(bm, 5)), 2),
        h1=round(float(h1.mean()), 2) if len(h1) else float("nan"),
        h2=round(float(h2.mean()), 2) if len(h2) else float("nan"),
        wo2_h1=round(wo2(h1), 2),
        wo2_h2=round(wo2(h2), 2),
        worst=round(float(x.min()), 1),
    )


def main():
    days = sorted(f[:10] for f in os.listdir(os.path.join(CH, "options")) if f.endswith(".parquet"))
    days = [d for d in days if d != "2026-10-30"]
    print(f"Z3 re-check: {len(days) - 1} day pairs ({days[0]}..{days[-2]})", flush=True)

    rows = {"as_filed": [], "fixed_4leg": [], "fixed_indep": []}
    drops = {
        m: {
            ent: dict(
                total=0, no_spot_ent=0, no_spot_exit=0,
                miss_d0=0, miss_n0=0, miss_d1_buy=0, miss_n1_sell=0, kept=0,
                dropped_moves=[], kept_moves=[],
            )
            for ent in ENTRIES
        }
        for m in ("as_filed", "fixed_4leg", "fixed_CC", "fixed_PC")
    }

    for i in range(len(days) - 1):
        D, N = days[i], days[i + 1]
        raw = load_raw(D, [D, N])
        Q_old = build_index(raw, "as_filed")
        Q_new = build_index(raw, "fixed")

        for ent in ENTRIES:
            S0_ref = parity(Q_new, D, ent)
            S1_ref = parity(Q_new, D, EXIT) or parity(Q_new, N, EXIT)
            mv_ref = abs(S1_ref / S0_ref - 1.0) * 100.0 if (S0_ref and S1_ref) else np.nan

            # 1) AS FILED (exact Z3 logic)
            drec = drops["as_filed"][ent]
            drec["total"] += 1
            S0 = parity(Q_old, D, ent)
            S1 = parity(Q_old, D, EXIT) or parity(Q_old, N, EXIT)
            if S0 is None:
                drec["no_spot_ent"] += 1
                if np.isfinite(mv_ref):
                    drec["dropped_moves"].append(mv_ref)
            else:
                K = float(round(S0))
                L = {}
                for lab, exp in (("d", D), ("n", N)):
                    for r in ("C", "P"):
                        L[(lab, r, 0)] = quote_leg(Q_old, exp, ent, r, K, need_ask=True)
                        L[(lab, r, 1)] = quote_leg(Q_old, exp, EXIT, r, K, need_ask=True)
                if S1 is None:
                    drec["no_spot_exit"] += 1
                    if np.isfinite(mv_ref):
                        drec["dropped_moves"].append(mv_ref)
                elif any(v is None for v in L.values()):
                    if L[("d", "C", 0)] is None or L[("d", "P", 0)] is None:
                        drec["miss_d0"] += 1
                    elif L[("n", "C", 0)] is None or L[("n", "P", 0)] is None:
                        drec["miss_n0"] += 1
                    elif L[("d", "C", 1)] is None or L[("d", "P", 1)] is None:
                        drec["miss_d1_buy"] += 1
                    else:
                        drec["miss_n1_sell"] += 1
                    if np.isfinite(mv_ref):
                        drec["dropped_moves"].append(mv_ref)
                else:
                    drec["kept"] += 1
                    if np.isfinite(mv_ref):
                        drec["kept_moves"].append(mv_ref)
                    row = dict(day=D, entry=ent, K=K, move=mv_ref)
                    for r, nm in (("C", "CC"), ("P", "PC")):
                        sd0, sd1, ln0, ln1 = L[("d", r, 0)], L[("d", r, 1)], L[("n", r, 0)], L[("n", r, 1)]
                        debit = ln0[1] - sd0[0]
                        val = ln1[0] - sd1[1]
                        dm = mid_px(ln0) - mid_px(sd0)
                        vm = mid_px(ln1) - mid_px(sd1)
                        row.update({
                            f"{nm}_debit": debit,
                            f"{nm}_pnl": (val - debit - 4 * COMM) * 100.0,
                            f"{nm}_ret": (val - debit - 4 * COMM) / debit if debit > 0.02 else np.nan,
                            f"{nm}_mid": (vm - dm) * 100.0,
                        })
                    row["DC_debit"] = row["CC_debit"] + row["PC_debit"]
                    row["DC_pnl"] = row["CC_pnl"] + row["PC_pnl"]
                    row["DC_mid"] = row["CC_mid"] + row["PC_mid"]
                    row["DC_ret"] = row["DC_pnl"] / 100.0 / row["DC_debit"] if row["DC_debit"] > 0.04 else np.nan
                    rows["as_filed"].append(row)

            # 2) FIXED (missing bid = $0; buy legs require ask > 0; sell legs treat missing bid = $0)
            drec4 = drops["fixed_4leg"][ent]
            drec4["total"] += 1
            if S0_ref is None:
                drec4["no_spot_ent"] += 1
                drops["fixed_CC"][ent]["total"] += 1
                drops["fixed_CC"][ent]["no_spot_ent"] += 1
                drops["fixed_PC"][ent]["total"] += 1
                drops["fixed_PC"][ent]["no_spot_ent"] += 1
                continue
            K = float(round(S0_ref))
            L2 = {}
            for r in ("C", "P"):
                # Entry: sell 0DTE (need bid>=0, missing=0), buy 1DTE (need ask>0)
                # Exit:  buy 0DTE (need ask>0), sell 1DTE (missing bid=0)
                L2[("d", r, 0)] = quote_leg(Q_new, D, ent, r, K, need_ask=False)
                L2[("n", r, 0)] = quote_leg(Q_new, N, ent, r, K, need_ask=True)
                L2[("d", r, 1)] = quote_leg(Q_new, D, EXIT, r, K, need_ask=True)
                L2[("n", r, 1)] = quote_leg(Q_new, N, EXIT, r, K, need_ask=False)

            # Independent CC and PC scoring
            ind_row = dict(day=D, entry=ent, K=K, move=mv_ref)
            ok_side = {}
            for r, nm in (("C", "CC"), ("P", "PC")):
                dr = drops[f"fixed_{nm}"][ent]
                dr["total"] += 1
                sd0, ln0, sd1, ln1 = L2[("d", r, 0)], L2[("n", r, 0)], L2[("d", r, 1)], L2[("n", r, 1)]
                if sd0 is None:
                    dr["miss_d0"] += 1
                    ok_side[nm] = False
                elif ln0 is None:
                    dr["miss_n0"] += 1
                    ok_side[nm] = False
                elif sd1 is None:
                    dr["miss_d1_buy"] += 1
                    ok_side[nm] = False
                elif ln1 is None:
                    dr["miss_n1_sell"] += 1
                    ok_side[nm] = False
                else:
                    dr["kept"] += 1
                    ok_side[nm] = True
                    debit = ln0[1] - sd0[0]
                    val = ln1[0] - sd1[1]
                    dm = mid_px(ln0) - mid_px(sd0)
                    vm = mid_px(ln1) - mid_px(sd1)
                    ind_row.update({
                        f"{nm}_debit": debit,
                        f"{nm}_pnl": (val - debit - 4 * COMM) * 100.0,
                        f"{nm}_ret": (val - debit - 4 * COMM) / debit if debit > 0.02 else np.nan,
                        f"{nm}_mid": (vm - dm) * 100.0,
                    })
                if not ok_side[nm] and np.isfinite(mv_ref):
                    dr["dropped_moves"].append(mv_ref)
                elif ok_side[nm] and np.isfinite(mv_ref):
                    dr["kept_moves"].append(mv_ref)

            if ok_side["CC"] or ok_side["PC"]:
                if ok_side["CC"] and ok_side["PC"]:
                    ind_row["DC_debit"] = ind_row["CC_debit"] + ind_row["PC_debit"]
                    ind_row["DC_pnl"] = ind_row["CC_pnl"] + ind_row["PC_pnl"]
                    ind_row["DC_mid"] = ind_row["CC_mid"] + ind_row["PC_mid"]
                    ind_row["DC_ret"] = ind_row["DC_pnl"] / 100.0 / ind_row["DC_debit"] if ind_row["DC_debit"] > 0.04 else np.nan
                    drec4["kept"] += 1
                    if np.isfinite(mv_ref):
                        drec4["kept_moves"].append(mv_ref)
                    rows["fixed_4leg"].append(ind_row.copy())
                else:
                    if L2[("d", "C", 0)] is None or L2[("d", "P", 0)] is None:
                        drec4["miss_d0"] += 1
                    elif L2[("n", "C", 0)] is None or L2[("n", "P", 0)] is None:
                        drec4["miss_n0"] += 1
                    elif L2[("d", "C", 1)] is None or L2[("d", "P", 1)] is None:
                        drec4["miss_d1_buy"] += 1
                    else:
                        drec4["miss_n1_sell"] += 1
                    if np.isfinite(mv_ref):
                        drec4["dropped_moves"].append(mv_ref)
                rows["fixed_indep"].append(ind_row)
            else:
                drec4["miss_d1_buy"] += 1
                if np.isfinite(mv_ref):
                    drec4["dropped_moves"].append(mv_ref)

        if (i + 1) % 60 == 0:
            print(f"  processed {i + 1}/{len(days) - 1} days...", flush=True)

    df_old = pd.DataFrame(rows["as_filed"])
    df_new4 = pd.DataFrame(rows["fixed_4leg"])
    df_ind = pd.DataFrame(rows["fixed_indep"])

    rng = np.random.default_rng(26)
    summary = {}
    print("\n================ Z3 RE-CHECK SUMMARY (Nov 2025 - Oct 2026) ================")
    for ent in ENTRIES:
        print(f"\n--- Entry {ent} -> Exit {EXIT} ---")
        for k, nm in (("CC", "Call Cal"), ("PC", "Put Cal"), ("DC", "Dbl Cal")):
            s_old = stats(df_old[df_old.entry == ent], k, rng)
            s_new4 = stats(df_new4[df_new4.entry == ent], k, rng)
            s_ind = stats(df_ind[df_ind.entry == ent], k, rng) if k != "DC" else s_new4
            summary[f"{ent}|{k}"] = dict(as_filed=s_old, fixed_4leg=s_new4, fixed_indep=s_ind)
            print(
                f"  {nm:8s} AS_FILED : n={s_old['n']:3d} | net ${s_old['mean']:+6.2f} ({s_old['ret_pct']:+5.2f}%) | "
                f"mid ${s_old['mid']:+6.2f} | win {s_old['win']:4.1f}% | b95 ${s_old['b95']:+6.2f} | H1/H2 {s_old['h1']:+.2f}/{s_old['h2']:+.2f}"
            )
            print(
                f"  {nm:8s} FIX_4LEG : n={s_new4['n']:3d} | net ${s_new4['mean']:+6.2f} ({s_new4['ret_pct']:+5.2f}%) | "
                f"mid ${s_new4['mid']:+6.2f} | win {s_new4['win']:4.1f}% | b95 ${s_new4['b95']:+6.2f} | H1/H2 {s_new4['h1']:+.2f}/{s_new4['h2']:+.2f}"
            )
            if k != "DC":
                print(
                    f"  {nm:8s} FIX_INDEP: n={s_ind['n']:3d} | net ${s_ind['mean']:+6.2f} ({s_ind['ret_pct']:+5.2f}%) | "
                    f"mid ${s_ind['mid']:+6.2f} | win {s_ind['win']:4.1f}% | b95 ${s_ind['b95']:+6.2f} | H1/H2 {s_ind['h1']:+.2f}/{s_ind['h2']:+.2f}"
                )
            # PnL of the trades recovered by fixing missing bid
            old_days = set(df_old[df_old.entry == ent].day)
            rec = df_new4[(df_new4.entry == ent) & (~df_new4.day.isin(old_days))]
            if len(rec):
                print(
                    f"           RECOVERED ({len(rec):2d} trades dropped as_filed): "
                    f"net ${rec[f'{k}_pnl'].mean():+6.2f}, mid ${rec[f'{k}_mid'].mean():+6.2f}, "
                    f"avg |SPY move| {rec.move.mean():.2f}% vs kept {df_old[df_old.entry==ent].move.mean():.2f}%"
                )

    print("\n================ DROP COUNTS ================")
    for mode in ("as_filed", "fixed_4leg", "fixed_CC", "fixed_PC"):
        print(f"Mode: {mode}")
        for ent in ENTRIES:
            d = drops[mode][ent]
            dm = float(np.mean(d["dropped_moves"])) if d["dropped_moves"] else float("nan")
            km = float(np.mean(d["kept_moves"])) if d["kept_moves"] else float("nan")
            n_drop = d["total"] - d["kept"]
            print(
                f"  {ent}: kept={d['kept']}/{d['total']} dropped={n_drop} "
                f"(no_spot_ent={d['no_spot_ent']}, no_spot_exit={d['no_spot_exit']}, "
                f"d0={d['miss_d0']}, n0={d['miss_n0']}, d1_buy={d['miss_d1_buy']}, n1_sell={d['miss_n1_sell']}) "
                f"| avg |move| dropped={dm:.2f}% vs kept={km:.2f}%"
            )

    out_json = os.path.join(OUT, "ag_a3_z3_recheck_results.json")
    # Convert numpy lists in drops for json
    drops_clean = {
        m: {
            ent: {k: (round(float(np.mean(v)), 3) if k.endswith("_moves") and v else (None if k.endswith("_moves") else v)) for k, v in d.items()}
            for ent, d in md.items()
        }
        for m, md in drops.items()
    }
    json.dump(dict(summary=summary, drops=drops_clean), open(out_json, "w"), indent=1)
    print(f"\nSaved {out_json}", flush=True)


if __name__ == "__main__":
    main()
