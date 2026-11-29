"""TASK 2 (v3) PART 2: Optimise Exit on Real Option Quotes via Nested LOO.
Strictly conforms to ag_clone_prereg_v3.md.
Verifies exact reproduction of owner_calls_priced_v1.csv (<1e-6) before nested exit search.
Zero look-ahead; clean hf SPY + extract_quotes_v1.parquet only.
"""
import glob, json, math, os, sys
import numpy as np
import pandas as pd

AN = r"D:\0dte\ibkr_analysis\anatomy"
IB = r"D:\0dte\ibkr_analysis"
sys.path.insert(0, AN)
from ag_clone_part1_v3 import BarStore  # noqa: E402

SETTINGS = [
    # Family 1: Fixed time (4)
    "F1_fix05", "F1_fix15", "F1_fix30", "F1_fix60",
    # Family 2: Option-bid TP / SL, 60m cap (12)
    "F2_tp20_sl20", "F2_tp20_sl35", "F2_tp20_sl50",
    "F2_tp40_sl20", "F2_tp40_sl35", "F2_tp40_sl50",
    "F2_tp80_sl20", "F2_tp80_sl35", "F2_tp80_sl50",
    "F2_tp120_sl50", "F2_tp150_sl50", "F2_notp_sl50",
    # Family 3: Option-bid Trailing Give-Back, 60m cap (6)
    "F3_tr25_40", "F3_tr25_60", "F3_tr40_35", "F3_tr40_50", "F3_tr60_35", "F3_tr60_50",
    # Family 4: Owner's Clarified Rule 30m vs 60m (2)
    "F4a_claude_v2", "F4b_clarif_fixed",
    # Family 5: Clone's predicted horizon (1)
    "F5_clone_h",
    # Family 6: Underlying SPY thesis invalidation at 15m / 30m (1)
    "F6_spy_thesis",
]
assert len(SETTINGS) == 26


def bandpos_series(B):
    c = B.c.values
    m = pd.Series(c).rolling(20).mean().values[-1]
    s = pd.Series(c).rolling(20).std(ddof=0).values[-1]
    return float((c[-1] - m) / max(2.0 * s, 1e-9))


def compute_spy_signals(store: BarStore, d: str, t: int):
    # Precompute causal bp at t + 30m breakout flag + 15m/30m thesis checks strictly without look-ahead
    SPEC = ((1, 1, False), (5, 3, False), (15, 8, False), (60, 30, False), (240, 60, True), (390, 200, True))
    bp = [bandpos_series(store.bars(d, t, w, nd, fm)) for w, nd, fm in SPEC]

    day_df = store.BY[d]
    pre = day_df[day_df.m < t]
    nxt = day_df[(day_df.m >= t) & (day_df.m < t + 30)]
    pre_hi = float(pre.h.max())
    pre_lo = float(pre.l.min())
    brk_buy = bool((nxt.c > pre_hi).any()) if len(nxt) else False
    brk_sell = bool((nxt.c < pre_lo).any()) if len(nxt) else False

    # F6_spy_thesis checks at k=15 and k=30 (strictly finished bars ending <= t+k)
    c_t = float(pre.c.iloc[-1])
    inv = {}
    for k in (15, 30):
        b1_k = store.bars(d, t + k, 1, 1, False)
        c_k = float(b1_k.c.iloc[-1])
        b5_k = bandpos_series(store.bars(d, t + k, 5, 3, False))
        inv[(1, k)] = bool((c_k - c_t < 0.0) and (b5_k < -0.15))
        inv[(-1, k)] = bool((-(c_k - c_t) < 0.0) and (-b5_k < -0.15))

    return dict(bp=bp, brk_buy=brk_buy, brk_sell=brk_sell, inv=inv, c_t=c_t)


def eval_leg_all_settings(s_df, t, sig, sgn, clone_h):
    # s_df indexed by minute, sorted ascending, representing EITHER C (sgn=+1) or P (sgn=-1)
    if (t + 1) not in s_df.index:
        return None
    e = s_df.loc[t + 1]
    ask0, bid0 = float(e.ask), float(e.bid)
    if not (ask0 > 0.0 and bid0 >= 0.0):
        return None

    path = s_df[(s_df.index > t + 1) & (s_df.index <= t + 61) & (s_df.ask > 0)].copy()
    if len(path) == 0:
        return None

    def fixed_ret(h):
        x = s_df[(s_df.index <= t + 1 + h) & (s_df.ask > 0)]
        row = x.iloc[-1]
        return float((max(float(row.bid), 0.0) - ask0) / ask0 * 100.0), int(row.name - (t + 1))

    rets = {}
    exit_mins = {}
    for h_val, name in [(5, "F1_fix05"), (15, "F1_fix15"), (30, "F1_fix30"), (60, "F1_fix60")]:
        r, km = fixed_ret(h_val)
        rets[name], exit_mins[name] = r, km

    mins = path.index.to_numpy(int) - (t + 1)
    bids = np.maximum(path.bid.to_numpy(float), 0.0)
    bar_rets = (bids - ask0) / ask0 * 100.0

    # Family 2: TP / SL
    tp_sl_defs = {
        "F2_tp20_sl20": (20.0, -20.0), "F2_tp20_sl35": (20.0, -35.0), "F2_tp20_sl50": (20.0, -50.0),
        "F2_tp40_sl20": (40.0, -20.0), "F2_tp40_sl35": (40.0, -35.0), "F2_tp40_sl50": (40.0, -50.0),
        "F2_tp80_sl20": (80.0, -20.0), "F2_tp80_sl35": (80.0, -35.0), "F2_tp80_sl50": (80.0, -50.0),
        "F2_tp120_sl50": (120.0, -50.0), "F2_tp150_sl50": (150.0, -50.0), "F2_notp_sl50": (1e9, -50.0),
    }
    for name, (tp, sl) in tp_sl_defs.items():
        hit_i = None
        for idx, rr in enumerate(bar_rets):
            if rr >= tp or rr <= sl:
                hit_i = idx
                break
        if hit_i is not None:
            rets[name] = float(bar_rets[hit_i])
            exit_mins[name] = int(mins[hit_i])
        else:
            rets[name], exit_mins[name] = rets["F1_fix60"], exit_mins["F1_fix60"]

    # Family 3: Trailing Give-Back
    tr_defs = {
        "F3_tr25_40": (25.0, 0.40), "F3_tr25_60": (25.0, 0.60),
        "F3_tr40_35": (40.0, 0.35), "F3_tr40_50": (40.0, 0.50),
        "F3_tr60_35": (60.0, 0.35), "F3_tr60_50": (60.0, 0.50),
    }
    for name, (trig, gb) in tr_defs.items():
        peak = -1e9
        hit_i = None
        for idx, rr in enumerate(bar_rets):
            if rr > peak:
                peak = rr
            if peak >= trig and rr <= peak * (1.0 - gb):
                hit_i = idx
                break
        if hit_i is not None:
            rets[name] = float(bar_rets[hit_i])
            exit_mins[name] = int(mins[hit_i])
        else:
            rets[name], exit_mins[name] = rets["F1_fix60"], exit_mins["F1_fix60"]

    # Family 4: Owner's Clarified Rule (Claude bug vs Index-Fixed)
    bp = sig["bp"]
    brk = sig["brk_buy"] if sgn > 0 else sig["brk_sell"]
    room_v2 = (max(bp[4], bp[5]) > 0.8 if sgn > 0 else min(bp[4], bp[5]) < -0.8) and (bp[0] < 0 if sgn > 0 else bp[0] > 0)
    h4a = 60 if (room_v2 or brk) else 30
    rets["F4a_claude_v2"], exit_mins["F4a_claude_v2"] = fixed_ret(h4a)

    room_fix = (max(bp[0], bp[1]) > 0.8 if sgn > 0 else min(bp[0], bp[1]) < -0.8) and (bp[5] < 0 if sgn > 0 else bp[5] > 0)
    h4b = 60 if (room_fix or brk) else 30
    rets["F4b_clarif_fixed"], exit_mins["F4b_clarif_fixed"] = fixed_ret(h4b)

    # Family 5: Clone's predicted horizon
    rets["F5_clone_h"], exit_mins["F5_clone_h"] = fixed_ret(int(clone_h))

    # Family 6: Underlying SPY thesis invalidation
    if sig["inv"][(sgn, 15)]:
        h6 = 15
    elif sig["inv"][(sgn, 30)]:
        h6 = 30
    else:
        h6 = 60
    rets["F6_spy_thesis"], exit_mins["F6_spy_thesis"] = fixed_ret(h6)

    return dict(rets=rets, exit_mins=exit_mins, ask0=ask0)


def sym_trim_mean(arr, k=2):
    a = np.sort(np.asarray(arr, float))
    if len(a) <= 2 * k:
        return float(a.mean())
    return float(a[k:-k].mean())


def nested_loo_analysis(R, R_call, R_put, own_hold_rets, set_name, seed=20261128):
    # R has shape (N, 26)
    N, S = R.shape
    tot = R.sum(0)
    chosen_idx = np.zeros(N, int)
    nested_rets = np.zeros(N, float)
    for i in range(N):
        loo_means = (tot - R[i]) / (N - 1)
        j = int(np.argmax(loo_means))
        chosen_idx[i] = j
        nested_rets[i] = R[i, j]

    # Single in-sample best (optimistic)
    ins_means = R.mean(0)
    j_best = int(np.argmax(ins_means))
    j_f60 = SETTINGS.index("F1_fix60")
    j_f30 = SETTINGS.index("F1_fix30")

    # Modal setting selected across nested LOO folds
    counts = np.bincount(chosen_idx, minlength=S)
    j_modal = int(np.argmax(counts))
    sel_freq = {SETTINGS[k]: int(counts[k]) for k in np.argsort(-counts) if counts[k] > 0}

    # 10,000 random-direction runs under:
    # (1) same per-trade stitched exit rule indices (or modal rule), AND
    # (2) full nested-LOO selection inside each random draw!
    rng = np.random.default_rng(seed)
    flips = rng.integers(0, 2, size=(10000, N)).astype(bool)
    # Using exact chosen stitched rule j for each trade:
    r_c_stitch = R_call[np.arange(N), chosen_idx]
    r_p_stitch = R_put[np.arange(N), chosen_idx]
    R_modal_rand = np.where(flips, r_c_stitch, r_p_stitch).mean(1)
    # Using fixed modal setting:
    R_fixed_modal_rand = np.where(flips, R_call[:, j_modal], R_put[:, j_modal]).mean(1)
    # Full nested LOO inside all 10,000 random runs (vectorized over M per draw - takes <0.5s!)
    R_nested_rand = np.empty(10000, float)
    for b in range(10000):
        fb = flips[b][:, None]
        M = np.where(fb, R_call, R_put)
        mtot = M.sum(0)[None, :] - M
        pick = np.argmax(mtot, axis=1)
        R_nested_rand[b] = M[np.arange(N), pick].mean()

    nest_mean = float(nested_rets.mean())
    nest_trim = sym_trim_mean(nested_rets, 2)
    f60_mean = float(R[:, j_f60].mean())
    own_mean = float(own_hold_rets.mean()) if own_hold_rets is not None else None

    p95_stitched = float(np.percentile(R_modal_rand, 95))
    beat_stitched = float(np.mean(R_modal_rand < nest_mean)) * 100.0
    p95_full_nest = float(np.percentile(R_nested_rand, 95))
    beat_full_nest = float(np.mean(R_nested_rand < nest_mean)) * 100.0

    beat_own = (nest_mean > own_mean) if own_mean is not None else True
    beat_f60 = nest_mean > f60_mean
    beat_rand95 = nest_mean > p95_stitched
    pos_trim = nest_trim > 0.0
    passed = bool(beat_own and beat_f60 and beat_rand95 and pos_trim)

    print(f"\n================ PART 2 RESULTS: {set_name} (N={N}) ================")
    if own_mean is not None:
        print(f"  Owner's own chosen holds : mean={own_mean:+6.2f}% | med={np.median(own_hold_rets):+6.2f}% | win={(own_hold_rets>0).mean():.1%} | trim2={sym_trim_mean(own_hold_rets,2):+6.2f}%")
    print(f"  Fixed 60m (F1_fix60)     : mean={f60_mean:+6.2f}% | med={np.median(R[:, j_f60]):+6.2f}% | win={(R[:, j_f60]>0).mean():.1%} | trim2={sym_trim_mean(R[:, j_f60],2):+6.2f}%")
    print(f"  Fixed 30m (F1_fix30)     : mean={R[:, j_f30].mean():+6.2f}% | med={np.median(R[:, j_f30]):+6.2f}% | win={(R[:, j_f30]>0).mean():.1%} | trim2={sym_trim_mean(R[:, j_f30],2):+6.2f}%")
    print(f"  In-sample BEST [OPTIMIST]: {SETTINGS[j_best]:16s} mean={ins_means[j_best]:+6.2f}% | med={np.median(R[:, j_best]):+6.2f}% | win={(R[:, j_best]>0).mean():.1%} | trim2={sym_trim_mean(R[:, j_best],2):+6.2f}%")
    print(f"  NESTED LOO (stitched OOS): mean={nest_mean:+6.2f}% | med={np.median(nested_rets):+6.2f}% | win={(nested_rets>0).mean():.1%} | sd={nested_rets.std(ddof=1):.1f}% | trim2={nest_trim:+6.2f}%")
    print(f"    Fold picks distribution: {sel_freq}")
    print(f"    Random-dir 10k (stitched exit): mean={R_modal_rand.mean():+6.2f}%, 95th={p95_stitched:+6.2f}% -> pct beaten={beat_stitched:.1f}%")
    print(f"    Random-dir 10k (full-nested)  : mean={R_nested_rand.mean():+6.2f}%, 95th={p95_full_nest:+6.2f}% -> pct beaten={beat_full_nest:.1f}%")
    print(f"    PASS checks: >own={beat_own}, >fix60={beat_f60}, >rand95={beat_rand95}, trim2>0={pos_trim} -> PASS={passed}")

    print("\n  All 26 Settings In-Sample Summary (reference only; ordered by mean):")
    order = np.argsort(-ins_means)
    for rank, k in enumerate(order, 1):
        arr = R[:, k]
        print(f"    {rank:2d}. {SETTINGS[k]:17s}: mean={arr.mean():+6.2f}% | med={np.median(arr):+6.2f}% | win={(arr>0).mean():4.0%} | trim2={sym_trim_mean(arr,2):+6.2f}% | sd={arr.std(ddof=1):5.1f}%")

    return {
        "N": int(N),
        "own_mean": round(own_mean, 2) if own_mean is not None else None,
        "own_trim2": round(sym_trim_mean(own_hold_rets, 2), 2) if own_hold_rets is not None else None,
        "fix60_mean": round(f60_mean, 2),
        "fix60_trim2": round(sym_trim_mean(R[:, j_f60], 2), 2),
        "fix30_mean": round(float(R[:, j_f30].mean()), 2),
        "insample_best_name": SETTINGS[j_best],
        "insample_best_mean": round(float(ins_means[j_best]), 2),
        "insample_best_trim2": round(sym_trim_mean(R[:, j_best], 2), 2),
        "nested_mean": round(nest_mean, 2),
        "nested_median": round(float(np.median(nested_rets)), 2),
        "nested_win_pct": round(float((nested_rets > 0).mean()) * 100, 1),
        "nested_sd": round(float(nested_rets.std(ddof=1)), 1),
        "nested_trim2": round(nest_trim, 2),
        "fold_picks": sel_freq,
        "modal_setting": SETTINGS[j_modal],
        "rand10k_stitched_95th": round(p95_stitched, 2),
        "rand10k_stitched_pct_beaten": round(beat_stitched, 1),
        "rand10k_fullnest_95th": round(p95_full_nest, 2),
        "rand10k_fullnest_pct_beaten": round(beat_full_nest, 1),
        "PASS": passed,
        "all26": {
            SETTINGS[k]: {
                "mean": round(float(R[:, k].mean()), 2),
                "med": round(float(np.median(R[:, k])), 2),
                "win": round(float((R[:, k] > 0).mean()) * 100, 1),
                "trim2": round(sym_trim_mean(R[:, k], 2), 2),
            }
            for k in range(S)
        },
    }, chosen_idx, nested_rets


def main():
    K_desk = json.load(open(os.path.join(IB, "paper_bots", "replay_desk_key_v1.json")))
    P_orig = pd.read_csv(os.path.join(AN, "owner_calls_options", "owner_calls_priced_v1.csv"))
    P_orig_map = P_orig.set_index("id").to_dict("index")
    P1 = pd.read_csv(os.path.join(AN, "ag_clone_part1_preds_v3.csv"))
    Q = pd.read_parquet(os.path.join(AN, "owner_calls_options", "extract_quotes_v1.parquet"))

    h = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_clean.parquet")
    ny = h.ts.dt.tz_convert("America/New_York")
    Hf = pd.DataFrame(dict(date=ny.dt.strftime("%Y-%m-%d"), m=ny.dt.hour * 60 + ny.dt.minute,
                           o=h.open.values, h=h.high.values, l=h.low.values, c=h.close.values))
    store = BarStore(Hf)

    # Precompute option call & put exit paths for all quoted m069-m119 moments
    moment_data = {}
    repro_errs = []
    for r in P1.itertuples():
        mid = r.id
        q = Q[Q.id == mid]
        if not len(q):
            continue
        t = int(r.t)
        d = r.date
        q1 = q[q.minute == t + 1]
        if not len(q1):
            continue
        und = q.und.iloc[0]
        if und == "SPY":
            S0 = float(q.s0.iloc[0])
        else:
            c = q1[(q1.right == "C") & (q1.bid > 0)].set_index("K")
            p = q1[(q1.right == "P") & (q1.bid > 0)].set_index("K")
            j = pd.concat([((c.bid + c.ask) / 2).rename("C"), ((p.bid + p.ask) / 2).rename("P")], axis=1, join="inner").dropna()
            if not len(j):
                continue
            k0 = (j.C - j.P).abs().idxmin()
            S0 = float(k0 + j.loc[k0, "C"] - j.loc[k0, "P"])
        strikes = sorted(set(q1.K))
        if not strikes:
            continue
        kk = min(strikes, key=lambda k: abs(k - S0))
        sig = compute_spy_signals(store, d, t)
        sC = q[(q.right == "C") & (q.K == kk)].set_index("minute").sort_index()
        sP = q[(q.right == "P") & (q.K == kk)].set_index("minute").sort_index()
        resC = eval_leg_all_settings(sC, t, sig, +1, r.l2_h)
        resP = eval_leg_all_settings(sP, t, sig, -1, r.l2_h)
        if resC is None or resP is None:
            continue

        # Check exact reproduction against owner_calls_priced_v1.csv when owner traded
        if r.true_dir in ("buy", "sell"):
            own_leg = resC if r.true_dir == "buy" else resP
            h_map = {5: "F1_fix05", 15: "F1_fix15", 30: "F1_fix30", 60: "F1_fix60"}
            repro_ret = own_leg["rets"][h_map[int(r.true_h)]]
            if mid in P_orig_map:
                err = abs(repro_ret - P_orig_map[mid]["own"])
                repro_errs.append((mid, err, repro_ret, P_orig_map[mid]["own"]))

        moment_data[mid] = dict(row=r, und=und, strike=kk, C=resC, P=resP)

    max_err = max(e[1] for e in repro_errs) if repro_errs else 999.0
    print(f"Reproduction check on owner m069-m119 calls: matched={len(repro_errs)}/{sum(P_orig.late)} | max abs diff={max_err:.2e}")
    assert len(repro_errs) == 36 and max_err < 1e-6, f"Reproduction mismatch! count={len(repro_errs)}, max_err={max_err}"

    # Build Set (a): Owner's priced Buy/Sell calls in m069-m119
    a_ids = [mid for mid, md in sorted(moment_data.items()) if md["row"].true_dir in ("buy", "sell")]
    Ra = np.array([[moment_data[mid]["C" if moment_data[mid]["row"].true_dir == "buy" else "P"]["rets"][s] for s in SETTINGS] for mid in a_ids])
    Ra_C = np.array([[moment_data[mid]["C"]["rets"][s] for s in SETTINGS] for mid in a_ids])
    Ra_P = np.array([[moment_data[mid]["P"]["rets"][s] for s in SETTINGS] for mid in a_ids])
    own_a = np.array([P_orig_map[mid]["own"] for mid in a_ids], float)

    # Build Set (b): Primary clone's (Logit-2Stage Desk 51 LOO) priced Buy/Sell calls in m069-m119
    b_ids = [mid for mid, md in sorted(moment_data.items()) if md["row"].l2_dir in ("buy", "sell")]
    Rb = np.array([[moment_data[mid]["C" if moment_data[mid]["row"].l2_dir == "buy" else "P"]["rets"][s] for s in SETTINGS] for mid in b_ids])
    Rb_C = np.array([[moment_data[mid]["C"]["rets"][s] for s in SETTINGS] for mid in b_ids])
    Rb_P = np.array([[moment_data[mid]["P"]["rets"][s] for s in SETTINGS] for mid in b_ids])

    res_a, pick_a, nest_a = nested_loo_analysis(Ra, Ra_C, Ra_P, own_a, "Set (a): Owner's m069-m119 Calls")
    res_b, pick_b, nest_b = nested_loo_analysis(Rb, Rb_C, Rb_P, None, "Set (b): Primary Clone LOO Calls")

    # Manual 5-trade verification printout
    print("\n--- Manual 5-Trade Quote & Exit Verification (Set a, first 5) ---")
    for idx_m, mid in enumerate(a_ids[:5]):
        md = moment_data[mid]
        r = md["row"]
        leg = md["C"] if r.true_dir == "buy" else md["P"]
        sname = SETTINGS[pick_a[idx_m]]
        print(f"  {mid} ({r.date} t={r.t} {r.true_dir} {md['und']} K={md['strike']} ask0={leg['ask0']:.2f}): "
              f"own_h={r.true_h}m ret={own_a[idx_m]:+.1f}% | fix60={leg['rets']['F1_fix60']:+.1f}% | "
              f"nest_pick={sname} @+{leg['exit_mins'][sname]}m ret={nest_a[idx_m]:+.1f}% | F4b={leg['rets']['F4b_clarif_fixed']:+.1f}%")

    # Save CSV + JSON summary
    rows_csv = []
    pick_a_map = {mid: (SETTINGS[pick_a[i]], nest_a[i]) for i, mid in enumerate(a_ids)}
    pick_b_map = {mid: (SETTINGS[pick_b[i]], nest_b[i]) for i, mid in enumerate(b_ids)}
    for mid, md in sorted(moment_data.items()):
        r = md["row"]
        d_rec = dict(
            id=mid, date=r.date, t=r.t, und=md["und"], strike=md["strike"],
            true_dir=r.true_dir, true_h=r.true_h, clone_dir=r.l2_dir, clone_h=r.l2_h,
            own_ret=P_orig_map[mid]["own"] if mid in P_orig_map else np.nan,
            set_a_nest_pick=pick_a_map[mid][0] if mid in pick_a_map else "",
            set_a_nest_ret=pick_a_map[mid][1] if mid in pick_a_map else np.nan,
            set_b_nest_pick=pick_b_map[mid][0] if mid in pick_b_map else "",
            set_b_nest_ret=pick_b_map[mid][1] if mid in pick_b_map else np.nan,
        )
        if mid in pick_a_map:
            leg_a = md["C"] if r.true_dir == "buy" else md["P"]
            for s in SETTINGS:
                d_rec[f"a_{s}"] = round(leg_a["rets"][s], 3)
        if mid in pick_b_map:
            leg_b = md["C"] if r.l2_dir == "buy" else md["P"]
            for s in SETTINGS:
                d_rec[f"b_{s}"] = round(leg_b["rets"][s], 3)
        rows_csv.append(d_rec)

    pd.DataFrame(rows_csv).to_csv(os.path.join(AN, "ag_clone_part2_exits_v3.csv"), index=False)
    json.dump({"set_a_owner": res_a, "set_b_clone": res_b},
              open(os.path.join(AN, "ag_clone_part2_summary_v3.json"), "w", encoding="utf8"), indent=2)
    print("\nSaved ag_clone_part2_exits_v3.csv and ag_clone_part2_summary_v3.json.")


if __name__ == "__main__":
    main()
