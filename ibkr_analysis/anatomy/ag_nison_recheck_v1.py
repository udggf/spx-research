"""TASK 4: Independent Recheck of Nison Candle-Pattern Work + 3 Pre-Registered Nison-Proper Tests.
Strictly conforms to ag_nison_prereg_v1.md.
Written and executed BEFORE viewing Claude's Nison code or result files.
Zero look-ahead; clean unified SPY; NaN option bid = $0.00; NEVER opens real-trade records or forbidden files.
"""
import json, math, os, sys
import numpy as np
import pandas as pd

AN = r"D:\0dte\ibkr_analysis\anatomy"
IB = r"D:\0dte\ibkr_analysis"
CM_DIR = r"C:\Users\ZheZheng Xin\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\rpm\b331ffcb\051d14be\plugin_01179tWxL8TwZa7MupTwaieP\skills\japanese-candlestick-agent\scripts"
sys.path.insert(0, AN)
sys.path.insert(0, CM_DIR)
import candle_metrics as cm  # noqa: E402
import ag_bot_core_v1 as core  # noqa: E402

TFS_6 = ((1, 1, "1m"), (5, 3, "5m"), (15, 8, "15m"), (60, 30, "1h"), (240, 60, "4h"), (390, 90, "D"))
TF_MAP = {tag: (w, nd) for w, nd, tag in TFS_6}
MARKS = list(range(600, 901, 30))  # 10:00 .. 15:00 ET (11 marks/day)


def norm_cdf(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def two_sided_binom_p(k, n, p0):
    # Normal-approx continuity-corrected two-sided p-value (exact-order accurate for n>=40)
    if n <= 0:
        return 1.0
    mu = n * p0
    sd = math.sqrt(max(n * p0 * (1.0 - p0), 1e-12))
    z = (abs(k - mu) - 0.5) / sd if abs(k - mu) > 0.5 else 0.0
    return float(min(1.0, max(1e-15, 2.0 * (1.0 - norm_cdf(z)))))


def bh_fdr(pvals, q=0.10):
    m = len(pvals)
    if m == 0:
        return np.zeros(0, dtype=bool), np.zeros(0, float)
    order = np.argsort(pvals)
    p_sorted = np.asarray(pvals, float)[order]
    thresh = q * (np.arange(1, m + 1) / m)
    passed_idx = np.where(p_sorted <= thresh)[0]
    sig = np.zeros(m, dtype=bool)
    if len(passed_idx):
        kmax = int(passed_idx[-1])
        sig[order[:kmax + 1]] = True
    # Also compute BH-adjusted q-values
    q_sorted = np.minimum.accumulate((p_sorted * m / np.arange(1, m + 1))[::-1])[::-1]
    q_vals = np.empty(m, float)
    q_vals[order] = np.minimum(q_sorted, 1.0)
    return sig, q_vals


def arr_to_cm_bars(arr40):
    return [
        cm.Bar(index=i, timestamp=str(int(arr40[i, 0])), open=float(arr40[i, 1]),
               high=float(arr40[i, 2]), low=float(arr40[i, 3]), close=float(arr40[i, 4]))
        for i in range(len(arr40))
    ]


def get_finished_40(store: core.UnifiedSpyStore, d: str, t: int, w: int, nd: int):
    A = store.bars_arr(d, t, w, nd, forming=False)
    if len(A) < 25:
        return None
    return A[-40:]


def detect_cached(cache: dict, store: core.UnifiedSpyStore, d: str, t: int, tag: str):
    w, nd = TF_MAP[tag]
    # Exact deduplication key: D never changes intra-day; 4h only changes at t>=810; 1h changes at 630,690,750,810,870
    if tag == "D":
        ckey = (d, "D", 0)
    elif tag == "4h":
        ckey = (d, "4h", 1 if t >= 810 else 0)
    elif tag == "1h":
        ckey = (d, "1h", (t - 570) // 60)
    else:
        ckey = (d, tag, t)
    if ckey not in cache:
        A = get_finished_40(store, d, t, w, nd)
        if A is None:
            cache[ckey] = (None, [])
        else:
            bars = arr_to_cm_bars(A)
            ctx = cm.Context(bars, dict(cm.DEFAULTS))
            sigs = cm.detect(bars, ctx)
            cache[ckey] = (A, sigs)
    return cache[ckey]


def build_owner_levels(store: core.UnifiedSpyStore, d: str, t: int):
    """Independent causal implementation of 'his levels' from PREREG:
    - Yesterday's low / high
    - 15m swing lows / highs over prior 8 days + finished today (< t) with tail >= 40% OR tested >= 2x within 0.25*ATR15
    Returns (lows_list, highs_list, atr15).
    """
    i_d = store.di[d]
    yday = store.BY[store.days[i_d - 1]]
    lows = [float(yday[:, 3].min())]
    highs = [float(yday[:, 2].max())]

    A15 = store.bars_arr(d, t, 15, 8, forming=False)
    if len(A15) < 10:
        return lows, highs, 1.0
    o, h, l, c = A15[:, 1], A15[:, 2], A15[:, 3], A15[:, 4]
    atr15 = float(np.mean(h[-14:] - l[-14:])) if len(A15) >= 14 else float(np.mean(h - l))
    atr15 = max(atr15, 1e-6)

    # Local 3-bar swing points strictly among finished bars (last bar len-1 cannot be a 3-bar swing yet)
    sw_lo, sw_hi = [], []
    for k in range(1, len(A15) - 1):
        rg = max(h[k] - l[k], 1e-9)
        lwick = (min(o[k], c[k]) - l[k]) / rg
        uwick = (h[k] - max(o[k], c[k])) / rg
        if l[k] <= l[k - 1] and l[k] <= l[k + 1]:
            sw_lo.append((float(l[k]), lwick >= 0.40))
        if h[k] >= h[k - 1] and h[k] >= h[k + 1]:
            sw_hi.append((float(h[k]), uwick >= 0.40))

    tol = 0.25 * atr15
    for val, has_tail in sw_lo:
        if has_tail or sum(abs(val - v2) <= tol for v2, _ in sw_lo) >= 2:
            lows.append(val)
    for val, has_tail in sw_hi:
        if has_tail or sum(abs(val - v2) <= tol for v2, _ in sw_hi) >= 2:
            highs.append(val)
    return lows, highs, atr15


def build_htf_levels(store: core.UnifiedSpyStore, d: str, t: int):
    """Higher-timeframe (1h / 4h) major levels for Check #6 Test N2 & N3:
    Yesterday H/L + 20-day finished 1h swing highs/lows with tail >= 40% or tested >= 2x within 0.25*ATR1h.
    """
    i_d = store.di[d]
    yday = store.BY[store.days[i_d - 1]]
    lows = [float(yday[:, 3].min())]
    highs = [float(yday[:, 2].max())]
    A1h = store.bars_arr(d, t, 60, 20, forming=False)
    if len(A1h) < 10:
        return lows, highs, 1.0
    o, h, l, c = A1h[:, 1], A1h[:, 2], A1h[:, 3], A1h[:, 4]
    atr1h = max(float(np.mean(h[-14:] - l[-14:])), 1e-6)
    sw_lo, sw_hi = [], []
    for k in range(1, len(A1h) - 1):
        rg = max(h[k] - l[k], 1e-9)
        lwick = (min(o[k], c[k]) - l[k]) / rg
        uwick = (h[k] - max(o[k], c[k])) / rg
        if l[k] <= l[k - 1] and l[k] <= l[k + 1]:
            sw_lo.append((float(l[k]), lwick >= 0.40))
        if h[k] >= h[k - 1] and h[k] >= h[k + 1]:
            sw_hi.append((float(h[k]), uwick >= 0.40))
    tol = 0.25 * atr1h
    for val, has_tail in sw_lo:
        if has_tail or sum(abs(val - v2) <= tol for v2, _ in sw_lo) >= 2:
            lows.append(val)
    for val, has_tail in sw_hi:
        if has_tail or sum(abs(val - v2) <= tol for v2, _ in sw_hi) >= 2:
            highs.append(val)
    return lows, highs, atr1h


def at_owner_level(px: float, direction: str, lows, highs, atr: float, mult: float = 1.0) -> bool:
    if direction == "bullish":
        # Bullish within mult*ATR of a major low below (or just pierced slightly)
        return any(-0.25 * atr <= (px - lv) <= mult * atr for lv in lows)
    else:
        return any(-0.25 * atr <= (hv - px) <= mult * atr for hv in highs)


def is_nison_proper_confirmed(A40, sig: cm.Signal) -> bool:
    """Checks Nison's exact freshness + confirmation + non-invalidation rules:
    - Excludes false piercing_pattern where bar.open >= prev.close (bug in candle_metrics.py line 596).
    - If status=='confirmed': fresh on last bar (bar_index == n-1) OR bar_index == n-2 and NOT invalidated by bar n-1.
    - If status=='awaiting_confirmation': bar_index == n-2 AND bar n-1 closes confirming (above body_high for bull, below body_low for bear).
    - Never closed beyond invalidation_price after formation.
    """
    n = len(A40)
    i = sig.bar_index
    if i < n - 2:
        return False
    if sig.name == "piercing_pattern" and i >= 1:
        if A40[i, 1] >= A40[i - 1, 4]:  # failed open < prev_close!
            return False
    # Check non-invalidation on any bar after i
    inv = sig.invalidation_price
    if inv is not None and i + 1 < n:
        for j in range(i + 1, n):
            cj = A40[j, 4]
            if sig.direction == "bullish" and cj < inv:
                return False
            if sig.direction == "bearish" and cj > inv:
                return False
    if sig.status == "confirmed":
        return i in (n - 1, n - 2)
    # awaiting_confirmation: must have bar n-1 confirming bar n-2
    if i == n - 2:
        b_hi = max(A40[i, 1], A40[i, 4])
        b_lo = min(A40[i, 1], A40[i, 4])
        c_next = A40[n - 1, 4]
        return (c_next > b_hi) if sig.direction == "bullish" else (c_next < b_lo)
    return False


def day_clustered_z_test(df_sig, val_col):
    """Day-clustered mean & two-sided p-value for excess follow indicator (val_col)."""
    if len(df_sig) == 0:
        return 0.0, 1.0, 0, 1.0
    by_day = df_sig.groupby("date")[val_col].agg(["mean", "count"])
    n_days = len(by_day)
    # Weighted mean across all points = raw mean; clustered variance via cluster totals
    # Standard Liang-Zeger / sandwich SE for mean of clustered binary/excess observations:
    mu = float(df_sig[val_col].mean())
    N = len(df_sig)
    # Cluster sum of residuals (x_ij - mu)
    res_sum = df_sig.groupby("date")[val_col].apply(lambda s: float((s - mu).sum())).to_numpy(float)
    if n_days <= 1:
        return mu, 1.0, n_days, 1.0
    var_mu = (n_days / (n_days - 1.0)) * float(np.sum(res_sum ** 2)) / (N ** 2)
    se_cl = math.sqrt(max(var_mu, 1e-12))
    se_naive = float(df_sig[val_col].std(ddof=1)) / math.sqrt(N) if N > 1 else se_cl
    vif = (se_cl / max(se_naive, 1e-12)) ** 2
    z = mu / se_cl
    p = float(min(1.0, max(1e-15, 2.0 * (1.0 - norm_cdf(abs(z))))))
    return mu, p, n_days, vif


def day_block_bootstrap(df_sig, val_col, n_boot=10000, seed=20261128):
    if len(df_sig) == 0:
        return 0.0
    g = df_sig.groupby("date")[val_col].agg(["sum", "count"])
    sums = g["sum"].to_numpy(float)
    cnts = g["count"].to_numpy(float)
    nd = len(sums)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, nd, size=(n_boot, nd))
    means = sums[idx].sum(1) / np.maximum(cnts[idx].sum(1), 1.0)
    return float((means > 0.0).mean()) * 100.0


def ols_day_trend_control(pts_df, sig_mask, y_col):
    """Check #3 baseline B3: OLS y_follow ~ 1 + sig + prior_1h_ret + prior_day_ret with day-clustered SE on sig."""
    X = np.column_stack([
        np.ones(len(pts_df)),
        sig_mask.astype(float),
        pts_df["prev_1h"].to_numpy(float),
        pts_df["prev_day"].to_numpy(float),
    ])
    y = pts_df[y_col].to_numpy(float)
    ok = np.isfinite(y) & np.isfinite(X).all(1)
    X, y = X[ok], y[ok]
    dates = pts_df.loc[ok, "date"].values
    XtX_inv = np.linalg.pinv(X.T @ X)
    beta = XtX_inv @ (X.T @ y)
    e = y - X @ beta
    # Day-clustered sandwich covariance
    df_e = pd.DataFrame({"d": dates})
    meat = np.zeros((4, 4))
    for _, idx in df_e.groupby("d").groups.items():
        ii = np.asarray(idx, int)
        s = X[ii].T @ e[ii]
        meat += np.outer(s, s)
    G = df_e["d"].nunique()
    cov = (G / max(G - 1, 1)) * (XtX_inv @ meat @ XtX_inv)
    se_b1 = math.sqrt(max(cov[1, 1], 1e-12))
    z = float(beta[1] / se_b1)
    p = float(min(1.0, max(1e-15, 2.0 * (1.0 - norm_cdf(abs(z))))))
    return float(beta[1]), p


def main():
    store = core.UnifiedSpyStore()
    K_desk = json.load(open(os.path.join(IB, "paper_bots", "replay_desk_key_v1.json")))
    K_spx = json.load(open(os.path.join(IB, "paper_bots", "spx_desk_key_LOCAL_ONLY.json")))
    K_tb = json.load(open(os.path.join(IB, "paper_bots", "teachback_key_v1_LOCAL_ONLY.json")))

    excl_dates = (
        {v["date"] for v in K_desk.values()}
        | {v["date"] for v in K_spx.values()}
        | {v["date"] for v in K_tb.values()}
    )
    print(f"Unified clean SPY days: {len(store.days)} | excluded desk/tb/spx dates: {len(excl_dates)}")

    # Helper to compute causal outcomes + controls at (d, t)
    def point_outcomes(d, t):
        i_d = store.di[d]
        cur = store.BY[d]
        m_col = cur[:, 0].astype(int)
        c_col = cur[:, 4]
        idx0 = np.searchsorted(m_col, t - 1)
        if idx0 >= len(m_col) or m_col[idx0] != t - 1:
            return None
        p0 = float(c_col[idx0])
        def ret_at(m_target):
            j = np.searchsorted(m_col, m_target, side="right") - 1
            if j < 0:
                return np.nan
            return (float(c_col[j]) / p0 - 1.0) * 100.0
        r15 = ret_at(t + 14)
        r60 = ret_at(t + 59)
        r_eod = ret_at(954)  # 15:55 close
        # Controls (strictly causal < t)
        j_prev1h = max(0, idx0 - 60)
        prev_1h = (p0 / float(c_col[j_prev1h]) - 1.0) * 100.0
        yday = store.BY[store.days[i_d - 1]]
        prev_day = (float(yday[-1, 4]) / float(yday[0, 1]) - 1.0) * 100.0
        # Daily trend regime (strictly prior finished D candles: last D close vs 20-day mid)
        D40 = get_finished_40(store, d, t, 390, 90)
        d_mid = float(np.mean(D40[-20:, 4])) if D40 is not None else p0
        d_bull = int(D40[-1, 4] > d_mid) if D40 is not None else 1
        return dict(px=p0, r15=r15, r60=r60, r_eod=r_eod, prev_1h=prev_1h, prev_day=prev_day, d_bull=d_bull)

    # ================= PART A: 957-DAY SCREEN (2022-01-01..2026-11-25) + CHECKS 1-6 =================
    cand_days = [d for d in store.days if "2022-01-01" <= d <= "2026-11-25" and d not in excl_dates and store.di[d] >= 100]
    rng_split = np.random.default_rng(20261129)
    perm_days = rng_split.permutation(cand_days)
    half_n = len(perm_days) // 2
    find_days = set(perm_days[:half_n])
    conf_days = set(perm_days[half_n:])
    print(f"\n[2022-2026 Screen] Eligible days={len(cand_days)} (FIND={len(find_days)}, CONFIRM={len(conf_days)})")

    det_cache = {}
    pts_rows = []
    sig_rows = []
    n6_rows = []  # Check #6: N1, N2, N3
    piercing_audit = dict(total=0, open_lt_close=0, open_lt_low=0)
    hand_audit = {"umbrella_star": [], "two_bar": [], "three_bar": [], "window_cont": []}
    fam_map = {
        "hammer": "umbrella_star", "hanging_man": "umbrella_star", "shooting_star": "umbrella_star", "inverted_hammer": "umbrella_star",
        "bullish_engulfing": "two_bar", "bearish_engulfing": "two_bar", "piercing_pattern": "two_bar", "dark_cloud_cover": "two_bar", "harami": "two_bar",
        "morning_star": "three_bar", "evening_star": "three_bar", "three_black_crows": "three_bar", "three_white_soldiers": "three_bar",
        "rising_window": "window_cont", "falling_window": "window_cont", "rising_three_methods": "window_cont", "falling_three_methods": "window_cont",
    }

    for d in cand_days:
        split = "FIND" if d in find_days else "CONFIRM"
        for t in MARKS:
            oc = point_outcomes(d, t)
            if oc is None or not (np.isfinite(oc["r15"]) and np.isfinite(oc["r60"])):
                continue
            pt_idx = len(pts_rows)
            pts_rows.append(dict(pt_idx=pt_idx, date=d, t=t, split=split, **oc))
            lows15, highs15, atr15 = build_owner_levels(store, d, t)
            lows1h, highs1h, atr1h = build_htf_levels(store, d, t)
            px = oc["px"]

            n1_bull, n1_bear = False, False
            n2_bull, n2_bear = False, False

            for w, nd, tag in TFS_6:
                A40, sigs = detect_cached(det_cache, store, d, t, tag)
                if A40 is None:
                    continue
                n_b = len(A40)
                seen_cell = set()
                for s in sigs:
                    if s.bar_index < n_b - 3 or not s.context_satisfied or s.direction not in ("bullish", "bearish"):
                        continue
                    if s.name == "piercing_pattern" and s.bar_index >= 1:
                        piercing_audit["total"] += 1
                        if A40[s.bar_index, 1] < A40[s.bar_index - 1, 4]:
                            piercing_audit["open_lt_close"] += 1
                        if A40[s.bar_index, 1] < A40[s.bar_index - 1, 3]:
                            piercing_audit["open_lt_low"] += 1

                    # Collect 5 hand-audit examples per family (strictly from FIND to inspect)
                    fm = fam_map.get(s.name)
                    if fm and len(hand_audit[fm]) < 5 and split == "FIND":
                        b = A40[s.bar_index]
                        hand_audit[fm].append(dict(
                            date=d, t=t, tf=tag, name=s.name, dir=s.direction, status=s.status,
                            bar_idx=s.bar_index, bar_m=int(b[0]), o=round(b[1], 2), h=round(b[2], 2),
                            l=round(b[3], 2), c=round(b[4], 2),
                        ))

                    key = (s.name, s.direction, tag)
                    if key in seen_cell:
                        continue
                    seen_cell.add(key)
                    at_lvl = at_owner_level(px, s.direction, lows15, highs15, atr15, 1.0)
                    sig_rows.append(dict(
                        pt_idx=pt_idx, date=d, t=t, split=split,
                        pattern=s.name, direction=s.direction, tf=tag, at_lvl=at_lvl,
                        is_win=(s.name in ("rising_window", "falling_window")),
                        r15=oc["r15"], r60=oc["r60"], r_eod=oc["r_eod"],
                    ))

                    # Check #6 N1: fresh + confirmed + non-invalidated + Daily trend aligned on 5m/15m/1h
                    if tag in ("5m", "15m", "1h") and is_nison_proper_confirmed(A40, s):
                        if s.direction == "bullish" and oc["d_bull"] == 1:
                            n1_bull = True
                        elif s.direction == "bearish" and oc["d_bull"] == 0:
                            n1_bear = True
                        # N2 part a: confirmed signal at HTF 1h/4h level
                        if at_owner_level(px, s.direction, lows1h, highs1h, atr1h, 0.5):
                            if s.direction == "bullish":
                                n2_bull = True
                            else:
                                n2_bear = True

                # N2 part b: Nison candle cluster (>=2 long rejection tails >=40% in last 5 finished bars of 15m/1h) at HTF level
                if tag in ("15m", "1h") and len(A40) >= 5:
                    last5 = A40[-5:]
                    rg5 = np.maximum(last5[:, 2] - last5[:, 3], 1e-9)
                    lw5 = (np.minimum(last5[:, 1], last5[:, 4]) - last5[:, 3]) / rg5
                    uw5 = (last5[:, 2] - np.maximum(last5[:, 1], last5[:, 4])) / rg5
                    if (lw5 >= 0.40).sum() >= 2 and at_owner_level(px, "bullish", lows1h, highs1h, atr1h, 0.5):
                        n2_bull = True
                    if (uw5 >= 0.40).sum() >= 2 and at_owner_level(px, "bearish", lows1h, highs1h, atr1h, 0.5):
                        n2_bear = True

            # Check #6 N3: Wyckoff/Nison Spring & Upthrust on 15m or 5m finished bar against HTF/15m major levels
            n3_bull, n3_bear = False, False
            for tag_s in ("5m", "15m"):
                As, _ = detect_cached(det_cache, store, d, t, tag_s)
                if As is None:
                    continue
                b = As[-1]
                o_, h_, l_, c_ = b[1], b[2], b[3], b[4]
                rg_ = max(h_ - l_, 1e-9)
                lw_ = (min(o_, c_) - l_) / rg_
                uw_ = (h_ - max(o_, c_)) / rg_
                if (c_ > o_ or lw_ >= 0.35) and any(l_ < lv < c_ for lv in lows1h):
                    n3_bull = True
                if (c_ < o_ or uw_ >= 0.35) and any(c_ < hv < h_ for hv in highs1h):
                    n3_bear = True

            for mname, bf, brf in [("N1_FreshConfTrend", n1_bull, n1_bear), ("N2_HTFLevelCluster", n2_bull, n2_bear), ("N3_SpringUpthrust", n3_bull, n3_bear)]:
                if bf and not brf:
                    n6_rows.append(dict(pt_idx=pt_idx, date=d, t=t, split=split, method=mname, direction="bullish", r60=oc["r60"], r_eod=oc["r_eod"]))
                elif brf and not bf:
                    n6_rows.append(dict(pt_idx=pt_idx, date=d, t=t, split=split, method=mname, direction="bearish", r60=oc["r60"], r_eod=oc["r_eod"]))

    PTS = pd.DataFrame(pts_rows)
    SIG = pd.DataFrame(sig_rows)
    N6 = pd.DataFrame(n6_rows)
    print(f"Points={len(PTS)} | Raw signals={len(SIG)} (windows={int(SIG.is_win.sum())})")
    print(f"Piercing_pattern bug audit in candle_metrics.py: total={piercing_audit['total']} | open<prev_close={piercing_audit['open_lt_close']} ({piercing_audit['open_lt_close']/max(piercing_audit['total'],1):.1%}) | true open<prev_low={piercing_audit['open_lt_low']} ({piercing_audit['open_lt_low']/max(piercing_audit['total'],1):.1%})")

    print("\n--- Check #1: Hand Audit (5 Detected Patterns per Family) ---")
    for fam, lst in hand_audit.items():
        print(f"  [{fam}]:")
        for ex in lst[:3]:
            print(f"    {ex['date']} t={ex['t']} {ex['tf']:3s} {ex['name']:20s} ({ex['dir']}, {ex['status']}) bar={ex['bar_idx']}(m={ex['bar_m']}) OHLC={ex['o']}/{ex['h']}/{ex['l']}/{ex['c']}")

    # Compute FIND baselines: B1 (half-wide) & B2 (TOD-matched)
    PTS_F = PTS[PTS.split == "FIND"].copy()
    PTS_C = PTS[PTS.split == "CONFIRM"].copy()
    base_half = {
        ("FIND", "15", "bullish"): float((PTS_F.r15 > 0).mean()),
        ("FIND", "15", "bearish"): float((PTS_F.r15 < 0).mean()),
        ("FIND", "60", "bullish"): float((PTS_F.r60 > 0).mean()),
        ("FIND", "60", "bearish"): float((PTS_F.r60 < 0).mean()),
        ("FIND", "eod", "bullish"): float((PTS_F.r_eod > 0).mean()),
        ("FIND", "eod", "bearish"): float((PTS_F.r_eod < 0).mean()),
        ("CONFIRM", "60", "bullish"): float((PTS_C.r60 > 0).mean()),
        ("CONFIRM", "60", "bearish"): float((PTS_C.r60 < 0).mean()),
        ("CONFIRM", "eod", "bullish"): float((PTS_C.r_eod > 0).mean()),
        ("CONFIRM", "eod", "bearish"): float((PTS_C.r_eod < 0).mean()),
    }
    base_tod = {}
    for sp, dfp in [("FIND", PTS_F), ("CONFIRM", PTS_C)]:
        for tv, g in dfp.groupby("t"):
            base_tod[(sp, tv, "15", "bullish")] = float((g.r15 > 0).mean())
            base_tod[(sp, tv, "15", "bearish")] = float((g.r15 < 0).mean())
            base_tod[(sp, tv, "60", "bullish")] = float((g.r60 > 0).mean())
            base_tod[(sp, tv, "60", "bearish")] = float((g.r60 < 0).mean())
            base_tod[(sp, tv, "eod", "bullish")] = float((g.r_eod > 0).mean())
            base_tod[(sp, tv, "eod", "bearish")] = float((g.r_eod < 0).mean())

    # Screen all FIND cells (Checks 3 & 4)
    SIG_F = SIG[SIG.split == "FIND"].copy()
    cells = []
    for (pat, dr, tf), g_all in SIG_F.groupby(["pattern", "direction", "tf"]):
        for loc_name, g in [("anywhere", g_all), ("at_level", g_all[g_all.at_lvl])]:
            n_c = len(g)
            if n_c < 40:
                continue
            for hz, col in [("15", "r15"), ("60", "r60")]:
                foll = (g[col] > 0).to_numpy(float) if dr == "bullish" else (g[col] < 0).to_numpy(float)
                b1 = base_half[("FIND", hz, dr)]
                b2_arr = np.array([base_tod[("FIND", int(tv), hz, dr)] for tv in g.t.values])
                eff_b1 = float(foll.mean() - b1)
                eff_b2 = float(np.mean(foll - b2_arr))
                p_binom = two_sided_binom_p(int(foll.sum()), n_c, b1)
                g_tmp = pd.DataFrame({"date": g.date.values, "ex_b1": foll - b1, "ex_b2": foll - b2_arr})
                _, p_cl_b1, nd_c, vif = day_clustered_z_test(g_tmp, "ex_b1")
                _, p_cl_b2, _, _ = day_clustered_z_test(g_tmp, "ex_b2")
                cells.append(dict(
                    pattern=pat, direction=dr, tf=tf, loc=loc_name, hz=hz, n=n_c, n_days=nd_c,
                    is_win=bool(g.is_win.iloc[0]), follow=round(float(foll.mean()) * 100, 2),
                    eff_b1=round(eff_b1 * 100, 2), eff_b2=round(eff_b2 * 100, 2),
                    p_binom=p_binom, p_cl_b1=p_cl_b1, p_cl_b2=p_cl_b2, vif=round(vif, 2),
                ))
    CDF = pd.DataFrame(cells)
    CDF["bh_binom"], CDF["q_binom"] = bh_fdr(CDF.p_binom.values, 0.10)
    CDF["bh_cl_b1"], CDF["q_cl_b1"] = bh_fdr(CDF.p_cl_b1.values, 0.10)
    CDF["bh_cl_b2"], CDF["q_cl_b2"] = bh_fdr(CDF.p_cl_b2.values, 0.10)
    # Also check WITHOUT windows
    nowin = CDF[~CDF.is_win].copy()
    nowin["bh_binom_nw"], _ = bh_fdr(nowin.p_binom.values, 0.10)
    nowin["bh_cl_b2_nw"], _ = bh_fdr(nowin.p_cl_b2.values, 0.10)

    print(f"\n================ CHECKS 3 & 4: FIND SCREEN (cells={len(CDF)}, non-window={len(nowin)}) ================")
    print(f"  BH 10% survivors (ALL cells): naive binom={int(CDF.bh_binom.sum())} (min p={CDF.p_binom.min():.5f}) | day-clustered B1={int(CDF.bh_cl_b1.sum())} (min p={CDF.p_cl_b1.min():.5f}) | day-clustered TOD B2={int(CDF.bh_cl_b2.sum())} (min p={CDF.p_cl_b2.min():.5f})")
    print(f"  BH 10% survivors (NO windows): naive binom={int(nowin.bh_binom_nw.sum())} | day-clustered TOD B2={int(nowin.bh_cl_b2_nw.sum())}")
    print(f"  Positive-effect >=+5% cells: {int((CDF.eff_b1>=5).sum())} (B1) / {int((CDF.eff_b2>=5).sum())} (TOD B2) | Median day-clustering VIF={CDF.vif.median():.2f} (mean={CDF.vif.mean():.2f})")
    print("  Top 6 cells by day-clustered TOD p-value (FIND):")
    print(CDF.sort_values("p_cl_b2").head(6)[["pattern", "direction", "tf", "loc", "hz", "n", "eff_b1", "eff_b2", "p_binom", "p_cl_b2", "vif"]].to_string(index=False))

    # Check #3 baseline B3 (OLS with day-trend control) on top 3 positive cells in FIND
    top3_pos = CDF[CDF.eff_b2 > 0].sort_values("p_cl_b2").head(3)
    print("\n  Check #3 (B3 OLS with prior-1h + prior-day trend control on top 3 positive FIND cells):")
    PTS_F_idx = PTS_F.reset_index(drop=True)
    pt_pos_map = {int(pid): idx for idx, pid in enumerate(PTS_F_idx.pt_idx.values)}
    for r in top3_pos.itertuples():
        g = SIG_F[(SIG_F.pattern == r.pattern) & (SIG_F.direction == r.direction) & (SIG_F.tf == r.tf)]
        if r.loc == "at_level":
            g = g[g.at_lvl]
        sm = np.zeros(len(PTS_F_idx), bool)
        for pid in g.pt_idx.values:
            if int(pid) in pt_pos_map:
                sm[pt_pos_map[int(pid)]] = True
        ycol = "r15" if r.hz == "15" else "r60"
        PTS_F_idx["_foll"] = (PTS_F_idx[ycol] > 0).astype(float) if r.direction == "bullish" else (PTS_F_idx[ycol] < 0).astype(float)
        b1_ols, p_ols = ols_day_trend_control(PTS_F_idx, sm, "_foll")
        print(f"    {r.pattern:18s} {r.direction:7s} {r.tf:3s} {r.loc:8s} {r.hz}m: B1={r.eff_b1:+.2f}% | TOD B2={r.eff_b2:+.2f}% | OLS_trend={b1_ols*100:+.2f}% (cl_p={p_ols:.4f})")

    # ================= CHECK #5: POWER ANALYSIS =================
    med_vif = float(CDF.vif.median())
    z_bh400 = 3.662  # two-sided alpha = 0.10 / 400 = 0.00025
    z_foc6 = 2.394   # two-sided alpha = 0.10 / 6 = 0.0167
    z80 = 0.8416
    print(f"\n================ CHECK #5: POWER ANALYSIS (empirical median VIF={med_vif:.2f}) ================")
    power_tbl = []
    for n_ex in (40, 100, 250, 500, 1000):
        mde_naive = (z_bh400 + z80) * math.sqrt(0.25 / n_ex) * 100.0
        mde_cl = (z_bh400 + z80) * math.sqrt(0.25 * med_vif / n_ex) * 100.0
        mde_foc = (z_foc6 + z80) * math.sqrt(0.25 * med_vif / n_ex) * 100.0
        power_tbl.append(dict(n=n_ex, mde_bh400_naive=round(mde_naive, 1), mde_bh400_clust=round(mde_cl, 1), mde_focused6_clust=round(mde_foc, 1)))
        print(f"  n={n_ex:4d}: MDE (80% pwr, BH 400 naive)={mde_naive:5.1f} pts | BH 400 clustered={mde_cl:5.1f} pts | Focused 6-test clustered={mde_foc:5.1f} pts")

    # ================= CHECK #6: 3 PRE-REGISTERED NISON-PROPER TESTS (FIND -> CONFIRM) =================
    print("\n================ CHECK #6: 3 PRE-REGISTERED NISON-PROPER TESTS (FIND -> CONFIRM) ================")
    n6_summary = {}
    for mname in ("N1_FreshConfTrend", "N2_HTFLevelCluster", "N3_SpringUpthrust"):
        n6_summary[mname] = {}
        for hz, col in [("60", "r60"), ("eod", "r_eod")]:
            res_sp = {}
            for sp in ("FIND", "CONFIRM"):
                sub = N6[(N6.method == mname) & (N6.split == sp)]
                if len(sub) == 0:
                    res_sp[sp] = dict(n=0)
                    continue
                foll = np.where(sub.direction.values == "bullish", sub[col].values > 0, sub[col].values < 0).astype(float)
                sgn_ret = np.where(sub.direction.values == "bullish", sub[col].values, -sub[col].values)
                b2_arr = np.array([base_tod[(sp, int(tv), hz, dr)] for tv, dr in zip(sub.t.values, sub.direction.values)])
                tmp = pd.DataFrame({"date": sub.date.values, "ex": foll - b2_arr, "ret": sgn_ret})
                mu_ex, p_cl, nd_c, vif = day_clustered_z_test(tmp, "ex")
                boot_pct = day_block_bootstrap(tmp, "ex")
                res_sp[sp] = dict(
                    n=int(len(sub)), n_days=int(nd_c), follow=round(float(foll.mean()) * 100, 2),
                    eff_tod=round(mu_ex * 100, 2), mean_ret=round(float(sgn_ret.mean()), 4),
                    p_cl=round(p_cl, 4), boot_gt0=round(boot_pct, 1),
                )
            f_ok = (res_sp["FIND"].get("n", 0) >= 40 and res_sp["FIND"].get("eff_tod", -99) >= 3.0 and res_sp["FIND"].get("p_cl", 1) < 0.05)
            c_ok = (res_sp["CONFIRM"].get("n", 0) >= 40 and res_sp["CONFIRM"].get("eff_tod", -99) >= 2.0 and res_sp["CONFIRM"].get("boot_gt0", 0) >= 95.0)
            n6_summary[mname][hz] = dict(FIND=res_sp["FIND"], CONFIRM=res_sp["CONFIRM"], PASS=bool(f_ok and c_ok))
            print(f"  {mname:19s} ({hz:3s}): FIND n={res_sp['FIND'].get('n',0):4d} eff={res_sp['FIND'].get('eff_tod',0):+5.2f}% ret={res_sp['FIND'].get('mean_ret',0):+.4f}% p={res_sp['FIND'].get('p_cl',1):.4f} | "
                  f"CONF n={res_sp['CONFIRM'].get('n',0):4d} eff={res_sp['CONFIRM'].get('eff_tod',0):+5.2f}% ret={res_sp['CONFIRM'].get('mean_ret',0):+.4f}% boot={res_sp['CONFIRM'].get('boot_gt0',0):5.1f}% | PASS={bool(f_ok and c_ok)}")

    # ================= PART B: STANDOUTS 600-DAY INDEPENDENT REPLICATION =================
    print("\n================ STANDOUTS 600-DAY REPLICATION (2016-2026, seed=20261128) ================")
    pool_16 = [d for d in store.days if "2016-01-01" <= d <= "2026-11-25" and d not in excl_dates and store.di[d] >= 100]
    rng600 = np.random.default_rng(20261128)
    days600 = sorted(rng600.choice(pool_16, size=min(600, len(pool_16)), replace=False).tolist())
    st_pts, st_pierce_raw, st_pierce_true, st_harami = [], [], [], []
    for d in days600:
        for t in MARKS:
            oc = point_outcomes(d, t)
            if oc is None or not np.isfinite(oc["r60"]):
                continue
            up = float(oc["r60"] > 0)
            st_pts.append((d, t, up, oc["r60"]))
            got_pr, got_pt, got_bh = False, False, False
            for tag in ("1m", "15m", "1h", "4h"):
                A40, sigs = detect_cached(det_cache, store, d, t, tag)
                if A40 is None:
                    continue
                n_b = len(A40)
                for s in sigs:
                    if s.bar_index < n_b - 3 or not s.context_satisfied:
                        continue
                    if s.name == "piercing_pattern":
                        got_pr = True
                        if s.bar_index >= 1 and A40[s.bar_index, 1] < A40[s.bar_index - 1, 4]:
                            got_pt = True
                    elif s.name == "harami" and s.direction == "bullish":
                        got_bh = True
            if got_pr: st_pierce_raw.append((d, t, up, oc["r60"]))
            if got_pt: st_pierce_true.append((d, t, up, oc["r60"]))
            if got_bh: st_harami.append((d, t, up, oc["r60"]))
    st_base = float(np.mean([x[2] for x in st_pts]))
    standouts_summary = dict(n_pts=len(st_pts), base_up=round(st_base * 100, 2))
    print(f"  600-day fresh points={len(st_pts)} | Base up={st_base*100:.2f}%")
    for name, lst in [("Piercing (raw candle_metrics)", st_pierce_raw), ("Piercing (true open<prev_close)", st_pierce_true), ("Bullish Harami", st_harami)]:
        df_s = pd.DataFrame(lst, columns=["date", "t", "up", "r60"])
        if len(df_s):
            df_s["ex"] = df_s["up"] - st_base
            boot = day_block_bootstrap(df_s, "ex")
            standouts_summary[name] = dict(n=len(df_s), up=round(df_s.up.mean() * 100, 2), diff=round((df_s.up.mean() - st_base) * 100, 2), boot_gt0=round(boot, 1))
            print(f"  {name:32s}: n={len(df_s):4d} | up={df_s.up.mean()*100:5.2f}% ({(df_s.up.mean()-st_base)*100:+5.2f} pts) | mean={df_s.r60.mean():+.4f}% | boot>0={boot:.1f}%")

    # ================= CHECK #7: ALONGSIDE HIS STRATEGY (CLEAN ANSWERED CALLS ONLY, NO REAL-TRADE FILES!) =================
    print("\n================ CHECK #7: ALONGSIDE HIS STRATEGY (CLEAN DESK + TB CALLS, NaN bid=$0) ================")
    df_main, df_tb = core.load_all_moments()
    # Add early m000-m068 as extra clean desk slice
    early_rows = []
    for i in range(69):
        mid = f"m{i:03d}"
        a = json.load(open(os.path.join(AN, "replay_desk_answers", "data", "users", "me", f"{mid}.json"), encoding="utf8"))
        early_rows.append(dict(id=mid, src="desk_early", date=K_desk[mid]["date"], t=int(K_desk[mid]["t"]),
                               dir=a["dir"], horizon=int(a.get("horizon", 60)), edited=False))
    df_ans = pd.concat([
        df_main[["id", "src", "date", "t", "dir", "horizon", "edited"]],
        pd.DataFrame(early_rows),
        df_tb[["id", "src", "date", "t", "dir", "horizon", "edited"]],
    ], ignore_index=True)
    Qmap = core.load_quotes_map()

    c7_rows = []
    for r in df_ans.itertuples():
        if r.dir not in ("buy", "sell"):
            continue
        oc = point_outcomes(r.date, int(r.t))
        if oc is None or not np.isfinite(oc["r60"]):
            continue
        sgn = 1 if r.dir == "buy" else -1
        spy60 = sgn * oc["r60"]
        lows15, highs15, atr15 = build_owner_levels(store, r.date, int(r.t))
        lows1h, highs1h, atr1h = build_htf_levels(store, r.date, int(r.t))
        px = oc["px"]

        # Check (a) Claude-style Nison at owner level (any pattern in last 3 finished bars)
        lvl_bull, lvl_bear = False, False
        # Check (b) Nison-Proper (N1 fresh confirmed trend-aligned OR N2 HTF level/cluster OR N3 Spring/Upthrust)
        np_bull, np_bear = False, False
        for _, _, tag in TFS_6:
            A40, sigs = detect_cached(det_cache, store, r.date, int(r.t), tag)
            if A40 is None:
                continue
            nb = len(A40)
            for s in sigs:
                if s.bar_index < nb - 3 or not s.context_satisfied or s.direction not in ("bullish", "bearish"):
                    continue
                if at_owner_level(px, s.direction, lows15, highs15, atr15, 1.0):
                    if s.direction == "bullish": lvl_bull = True
                    else: lvl_bear = True
                if tag in ("5m", "15m", "1h") and is_nison_proper_confirmed(A40, s):
                    if s.direction == "bullish" and (oc["d_bull"] == 1 or at_owner_level(px, "bullish", lows1h, highs1h, atr1h, 0.5)):
                        np_bull = True
                    elif s.direction == "bearish" and (oc["d_bull"] == 0 or at_owner_level(px, "bearish", lows1h, highs1h, atr1h, 0.5)):
                        np_bear = True
        for tag_s in ("5m", "15m"):
            As, _ = detect_cached(det_cache, store, r.date, int(r.t), tag_s)
            if As is not None:
                b = As[-1]; rg_ = max(b[2] - b[3], 1e-9)
                if (b[4] > b[1] or (min(b[1], b[4]) - b[3]) / rg_ >= 0.35) and any(b[3] < lv < b[4] for lv in lows1h):
                    np_bull = True
                if (b[4] < b[1] or (b[2] - max(b[1], b[4])) / rg_ >= 0.35) and any(b[4] < hv < b[2] for hv in highs1h):
                    np_bear = True

        def state(b_flag, br_flag):
            mine = b_flag if sgn > 0 else br_flag
            opp = br_flag if sgn > 0 else b_flag
            if mine and not opp: return "agrees"
            if opp and not mine: return "disagrees"
            return "none_or_mixed"

        # Option pricing on full-screen Desk + SPX moments (NaN bid = $0.00)
        opt_own, opt_f60 = np.nan, np.nan
        if r.src in ("desk", "spx") and r.id in Qmap:
            q = Qmap[r.id]
            st0 = core.pick_atm_strike(q, int(r.t) + 1)
            if st0 is not None:
                rt = "C" if sgn > 0 else "P"
                po = core.price_trade_window(q, int(r.t) + 1, min(int(r.t) + 1 + int(r.horizon), 959), rt, st0)
                pf = core.price_trade_window(q, int(r.t) + 1, min(int(r.t) + 61, 959), rt, st0)
                if po is not None: opt_own = po["ret"]
                if pf is not None: opt_f60 = pf["ret"]

        c7_rows.append(dict(
            id=r.id, src=r.src, edited=r.edited, dir=r.dir, spy60=spy60, spy_win=float(spy60 > 0),
            opt_own=opt_own, opt_f60=opt_f60,
            lvl_state=state(lvl_bull, lvl_bear),
            np_state=state(np_bull, np_bear),
        ))
    C7 = pd.DataFrame(c7_rows)
    c7_summary = {}
    for slice_name, sub in [
        ("Full-Screen ALL (m069-119 + s000-044)", C7[C7.src.isin(["desk", "spx"])]),
        ("Full-Screen EX-EDITED", C7[C7.src.isin(["desk", "spx"]) & (~C7.edited)]),
        ("All Clean Desk+TB (195 moments)", C7),
    ]:
        print(f"\n  [{slice_name}] trades={len(sub)} (priced={int(sub.opt_own.notna().sum())}):")
        c7_summary[slice_name] = {}
        for col_st, label_st in [("lvl_state", "Claude Nison-at-level"), ("np_state", "Nison-Proper (N1/N2/N3)")]:
            c7_summary[slice_name][label_st] = {}
            for st_val in ("agrees", "none_or_mixed", "disagrees"):
                g = sub[sub[col_st] == st_val]
                gp = g.dropna(subset=["opt_own"])
                rec = dict(
                    n=len(g), spy_win=round(float(g.spy_win.mean()) * 100, 1) if len(g) else None,
                    spy_mean=round(float(g.spy60.mean()), 4) if len(g) else None,
                    n_opt=len(gp),
                    opt_own=round(float(gp.opt_own.mean()), 2) if len(gp) else None,
                    opt_f60=round(float(gp.opt_f60.mean()), 2) if len(gp) else None,
                )
                c7_summary[slice_name][label_st][st_val] = rec
                print(f"    {label_st:24s} | {st_val:13s}: n={rec['n']:3d} SPY_win={str(rec['spy_win']):>5s}% mean={str(rec['spy_mean']):>8s}% | opt(n={rec['n_opt']:2d}) own={str(rec['opt_own']):>6s}% f60={str(rec['opt_f60']):>6s}%")

    CDF.to_csv(os.path.join(AN, "ag_nison_find_v1.csv"), index=False)
    C7.to_csv(os.path.join(AN, "ag_nison_alongside_v1.csv"), index=False)
    json.dump(dict(
        piercing_audit=piercing_audit,
        hand_audit=hand_audit,
        find_counts=dict(
            n_days=len(cand_days), n_find=len(find_days), n_conf=len(conf_days),
            cells_all=len(CDF), cells_nowin=len(nowin),
            bh_binom_all=int(CDF.bh_binom.sum()), bh_cl_b1_all=int(CDF.bh_cl_b1.sum()), bh_cl_b2_all=int(CDF.bh_cl_b2.sum()),
            bh_cl_b2_nowin=int(nowin.bh_cl_b2_nw.sum()),
            med_vif=round(med_vif, 2),
        ),
        power=power_tbl,
        check6_nison_proper=n6_summary,
        standouts600=standouts_summary,
        check7_alongside=c7_summary,
    ), open(os.path.join(AN, "ag_nison_results_v1.json"), "w", encoding="utf8"), indent=2)
    print("\nSaved ag_nison_find_v1.csv, ag_nison_alongside_v1.csv, and ag_nison_results_v1.json.")


if __name__ == "__main__":
    main()
