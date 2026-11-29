"""TASK 3 shared core helpers (prefix ag_bot_).
Unified clean 1m SPY source (exact top of candle_shape_copy_v1.py: hf clean <2018-11-20, moomoo clamped >=2018-11-20).
Fast numpy-array bar aggregation (zero look-ahead), 78 causal inputs, note parsers, and ATM option pricer.
NEVER opens real-trade records, forbidden strategy files, blind key, or Claude's result files.
"""
import glob, json, math, os, sys
import numpy as np
import pandas as pd

AN = r"D:\0dte\ibkr_analysis\anatomy"
IB = r"D:\0dte\ibkr_analysis"
sys.path.insert(0, AN)
from spy_clean_wicks_v1 import clean  # noqa: E402

SPEC = ((1, 1, False, "1m"), (5, 3, False, "5m"), (15, 8, False, "15m"),
        (60, 30, False, "1h"), (240, 60, True, "4h"), (390, 200, True, "D"))

EDITED_SPX = {"s014", "s016", "s022", "s024", "s040", "s041"}

CLAUDE_COND_KEYS = [
    "wait", "confirm", "also hold", "can hold", "could hold", "or hold",
    "maybe hold", "hold is reasonable", "hold as well", "no clear sign",
    "unclear", "hard to say", "not sure", "??",
]

AG_COND_KEYS = [
    "wait", "confirm", "also hold", "alsp hold", "can hold", "could hold",
    "or hold", "maybe hold", "hold is reasonable", "hold as well",
    "no clear sign", "hard to say", "not sure", "??", "key is see", "to see if 1m",
]
AG_BREAK_HL_KEYS = [
    "higher high", "breaj previous high", "break previous high",
    "break previous low", "breaking high", "break lower", "break above", "break down",
]
AG_TIGHT_KEYS = [
    "30m for now", "30m hold", "sell 30m", "sell on 30m", "30m low",
    "5m to be safe", "may correct", "may retrace",
]
AG_ROOM_KEYS = ["give it time", "not be shaken out", "keep holding", "60m"]


def sma_cn(x, n):
    y = np.empty(len(x), float)
    p = math.nan
    for i, v in enumerate(x):
        if np.isfinite(v):
            p = v if not np.isfinite(p) else (v + (n - 1) * p) / n
        y[i] = p
    return y


class UnifiedSpyStore:
    """Fast numpy-backed unified clean 1m SPY store matching candle_shape_copy_v1.py."""

    def __init__(self):
        h = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_clean.parquet")
        ny = h.ts.dt.tz_convert("America/New_York")
        Hf = pd.DataFrame(dict(
            date=ny.dt.strftime("%Y-%m-%d"),
            m=ny.dt.hour * 60 + ny.dt.minute,
            o=h.open.values, h=h.high.values, l=h.low.values, c=h.close.values,
        ))
        MM = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(r"D:\0dte\market_data\moomoo\1m\SPY\*.parquet"))], ignore_index=True)
        tk = pd.to_datetime(MM.time_key) - pd.Timedelta(minutes=1)
        Mo = pd.DataFrame(dict(
            date=tk.dt.strftime("%Y-%m-%d"),
            m=tk.dt.hour * 60 + tk.dt.minute,
            o=MM.open.values, h=MM.high.values, l=MM.low.values, c=MM.close.values,
        )).drop_duplicates(["date", "m"])
        Mo = Mo[(Mo.m >= 570) & (Mo.m < 960)]
        Mo = clean(Mo[Mo.date >= "2018-11-20"])
        self.n_clamped = int(Mo.attrs.get("n_clamped", 0))
        X = pd.concat([Hf[(Hf.date < "2018-11-20") & (Hf.m >= 570) & (Hf.m < 960)], Mo], ignore_index=True)
        full = X.groupby("date").m.agg(["min", "max", "size"])
        full = full[(full["min"] == 570) & (full["max"] == 959) & (full["size"] >= 385)].index
        X = X[X.date.isin(full)].sort_values(["date", "m"]).reset_index(drop=True)
        self.days = sorted(X.date.unique())
        self.di = {d: i for i, d in enumerate(self.days)}
        # Store per-day numpy arrays of shape (L, 5): [m, o, h, l, c]
        self.BY = {}
        for d, g in X.groupby("date", sort=False):
            self.BY[d] = g[["m", "o", "h", "l", "c"]].to_numpy(float)
        self.AGG = {}

    @staticmethod
    def _agg_arr(arr, w):
        if len(arr) == 0 or w == 1:
            return arr
        b = ((arr[:, 0].astype(int) - 570) // w)
        # Group contiguous buckets cleanly
        ub, idx = np.unique(b, return_index=True)
        out = np.empty((len(ub), 5), float)
        for k in range(len(ub)):
            s = idx[k]
            e = idx[k + 1] if k + 1 < len(ub) else len(arr)
            chunk = arr[s:e]
            out[k, 0] = 570 + w * ub[k]
            out[k, 1] = chunk[0, 1]
            out[k, 2] = chunk[:, 2].max()
            out[k, 3] = chunk[:, 3].min()
            out[k, 4] = chunk[-1, 4]
        return out

    def day_arr(self, d, w):
        key = (d, w)
        if key not in self.AGG:
            self.AGG[key] = self._agg_arr(self.BY[d], w)
        return self.AGG[key]

    def bars_arr(self, d, t, w, nd, forming):
        """Returns numpy array (L, 5): [m, o, h, l, c] strictly causal at cutoff t."""
        i = self.di[d]
        parts = [self.day_arr(x, w) for x in self.days[max(0, i - nd):i]]
        cur = self.BY[d]
        cur = cur[cur[:, 0] < t]
        if len(cur) > 0:
            if w > 1:
                cur = self._agg_arr(cur, w)
                if not forming:
                    cur = cur[cur[:, 0] + w <= t]
            if len(cur) > 0:
                parts.append(cur)
        return np.vstack(parts)


def rolling_mean_std(c, win=20):
    s = pd.Series(c)
    return s.rolling(win).mean().to_numpy(float), s.rolling(win).std(ddof=0).to_numpy(float)


def extract_78_feats(store: UnifiedSpyStore, d: str, t: int):
    """Returns dict of 78 causal inputs:
    62 v1 summary + 10 copy_model_v2_rules + 2 fixed Clarification 5 room + 4 structure (eff_5m, eff_15m, tf_disp, abs_gap).
    """
    feats = {}
    bp_list = []
    tf_arrs = {}
    for w, nd, fm, tag in SPEC:
        A = store.bars_arr(d, t, w, nd, fm)
        tf_arrs[tag] = A
        o, hi, lo, c = A[:, 1], A[:, 2], A[:, 3], A[:, 4]
        mid, sd = rolling_mean_std(c, 20)
        w2 = max(2.0 * sd[-1], 1e-9)
        d_ = np.r_[np.nan, np.diff(c)]
        up = sma_cn(np.where(np.isfinite(d_), np.maximum(d_, 0.0), np.nan), 6)
        ab = np.maximum(sma_cn(np.abs(d_), 6), 1e-9)
        rsi = 100.0 * up / ab

        def rsv(n):
            L = pd.Series(lo).rolling(n).min().to_numpy(float)
            H = pd.Series(hi).rolling(n).max().to_numpy(float)
            return (c - L) / np.where(H > L, H - L, np.nan) * 100.0

        rg = max(hi[-1] - lo[-1], 1e-9)
        band = (c[-1] - mid[-1]) / w2
        bp_list.append(float(band) if np.isfinite(band) else 0.0)
        feats[f"{tag}_band"] = band
        feats[f"{tag}_slope"] = (mid[-1] - mid[-6]) / w2
        feats[f"{tag}_rsi"] = rsi[-1]
        feats[f"{tag}_n0s"] = sma_cn(sma_cn(rsv(8), 3), 3)[-1]
        feats[f"{tag}_n0m"] = sma_cn(rsv(21), 5)[-1]
        feats[f"{tag}_n0l"] = sma_cn(rsv(55), 5)[-1]
        feats[f"{tag}_body"] = (c[-1] - o[-1]) / rg
        feats[f"{tag}_uwick"] = (hi[-1] - max(o[-1], c[-1])) / rg
        feats[f"{tag}_lwick"] = (min(o[-1], c[-1]) - lo[-1]) / rg
        feats[f"{tag}_mom3"] = (c[-1] - c[-4]) / w2

    prevc = store.BY[store.days[store.di[d] - 1]][-1, 4]
    gap = (store.BY[d][0, 1] / prevc - 1.0) * 100.0
    feats["gap"] = gap
    feats["tod"] = float(t - 570)

    # 10 copy_model_v2_rules inputs
    A1 = tf_arrs["1m"]
    c1, hi1, lo1 = A1[:, 4], A1[:, 2], A1[:, 3]
    mid1, sd1 = rolling_mean_std(c1, 20)
    n_up_str = float(sum(x > 0.8 for x in bp_list))
    n_dn_str = float(sum(x < -0.8 for x in bp_list))

    def fail_mid(sign):
        k = len(c1)
        below = sign * (c1 - mid1) > 0
        for i in range(k - 10, k):
            if i >= 1 and below[i] and not below[i - 1]:
                after = range(i + 1, k)
                touched = any(
                    abs((hi1[j] if sign < 0 else lo1[j]) - mid1[j]) <= 0.1 * sd1[j]
                    or sign * ((hi1[j] if sign < 0 else lo1[j]) - mid1[j]) <= 0
                    for j in after
                )
                return float(int(touched and len(after) > 0 and all(below[j] for j in after)))
        return 0.0

    H_form = store.bars_arr(d, t, 60, 30, True)
    oo, hh, ll_, cc = H_form[:, 1], H_form[:, 2], H_form[:, 3], H_form[:, 4]
    flip_dn_1h = float(int(cc[-1] < oo[-1] and hh[-1] >= hh[-20:].max()))
    flip_up_1h = float(int(cc[-1] > oo[-1] and ll_[-1] <= ll_[-20:].min()))
    ll_stopped = float(int(lo1[-10:].min() > lo1[-20:-10].min()))
    hh_stopped = float(int(hi1[-10:].max() < hi1[-20:-10].max()))
    cur_pre = store.BY[d]
    cur_pre = cur_pre[cur_pre[:, 0] < t]
    early = cur_pre[cur_pre[:, 0] < t - 30]
    s1 = max(float(sd1[-1]), 1e-9)
    brk_hi = float((c1[-1] - early[:, 2].max()) / s1) if len(early) else 0.0
    brk_lo = float((early[:, 3].min() - c1[-1]) / s1) if len(early) else 0.0

    # +2 index-fixed Clarification 5 room inputs
    room_buy = float(int(max(bp_list[0], bp_list[1]) > 0.8 and bp_list[5] < 0.0))
    room_sell = float(int(min(bp_list[0], bp_list[1]) < -0.8 and bp_list[5] > 0.0))

    # +4 structure inputs
    def eff(A, n=12):
        cv = A[:, 4]
        if len(cv) <= n:
            return 0.0
        return float(abs(cv[-1] - cv[-1 - n]) / max(np.sum(np.abs(np.diff(cv[-1 - n:]))), 1e-9))

    feats.update(dict(
        n_up_str=n_up_str, n_dn_str=n_dn_str,
        fail_mid_dn=fail_mid(-1), fail_mid_up=fail_mid(1),
        flip_dn_1h=flip_dn_1h, flip_up_1h=flip_up_1h,
        ll_stopped=ll_stopped, hh_stopped=hh_stopped,
        brk_hi=brk_hi, brk_lo=brk_lo,
        room_buy=room_buy, room_sell=room_sell,
        eff_5m=eff(tf_arrs["5m"]), eff_15m=eff(tf_arrs["15m"]),
        tf_disp=float(np.std(bp_list)), abs_gap=abs(gap),
    ))
    return feats


def is_claude_conditional(note: str) -> bool:
    s = (note or "").lower()
    return any(k in s for k in CLAUDE_COND_KEYS)


def parse_ag_plan(dir_btn: str, horizon: int, note: str):
    """Pre-registered deterministic 3-part plan parser from ag_bot_prereg_v1.md."""
    s = (note or "").lower()
    # 1. Side (notes outrank button)
    if "for now will sell" in s:
        side = "sell"
    elif dir_btn == "hold" and any(k in s for k in ("would buy", "buy 60m", "buy 30m", "can enter buy")):
        side = "buy"
    elif dir_btn == "hold" and any(k in s for k in ("would sell", "sell 60m", "sell 30m", "would put")):
        side = "sell"
    else:
        side = "wait" if dir_btn == "hold" else dir_btn

    if side == "wait":
        return dict(side="wait", entry_mode="wait", confirm_type="none", exit_plan="wait")

    # 2. Entry mode
    if any(k in s for k in AG_COND_KEYS):
        entry_mode = "confirm_1m"
        confirm_type = "break_hl" if any(k in s for k in AG_BREAK_HL_KEYS) else "reclaim_mid"
    else:
        entry_mode = "now"
        confirm_type = "none"

    # 3. Exit plan
    if horizon in (5, 15) or any(k in s for k in AG_TIGHT_KEYS):
        exit_plan = "rev_tight"
    elif horizon == 30 and not any(k in s for k in AG_ROOM_KEYS):
        exit_plan = "rev_tight"
    else:
        exit_plan = "rev_room"

    return dict(side=side, entry_mode=entry_mode, confirm_type=confirm_type, exit_plan=exit_plan)


def load_all_moments():
    """Returns DataFrame of 96 full-screen moments (51 Desk m069-m119 + 45 SPX s000-s044) and 30 TB moments."""
    K_desk = json.load(open(os.path.join(IB, "paper_bots", "replay_desk_key_v1.json")))
    K_spx = json.load(open(os.path.join(IB, "paper_bots", "spx_desk_key_LOCAL_ONLY.json")))
    K_tb = json.load(open(os.path.join(IB, "paper_bots", "teachback_key_v1_LOCAL_ONLY.json")))

    rows = []
    for i in range(69, 120):
        mid = f"m{i:03d}"
        a = json.load(open(os.path.join(AN, "replay_desk_answers", "data", "users", "me", f"{mid}.json"), encoding="utf8"))
        plan = parse_ag_plan(a["dir"], int(a.get("horizon", 60)), a.get("note", ""))
        rows.append(dict(
            id=mid, src="desk", date=K_desk[mid]["date"], t=int(K_desk[mid]["t"]),
            dir=a["dir"], horizon=int(a.get("horizon", 60)), note=a.get("note", "") or "",
            edited=False, claude_cond=is_claude_conditional(a.get("note", "")),
            **plan,
        ))
    for i in range(45):
        mid = f"s{i:03d}"
        raw = json.load(open(os.path.join(AN, "spx_desk_answers", "data", "users", "me", f"{mid}.json"), encoding="utf8"))
        a = raw.get("data", raw)
        plan = parse_ag_plan(a["dir"], int(a.get("horizon", 60)), a.get("note", ""))
        rows.append(dict(
            id=mid, src="spx", date=K_spx[mid]["date"], t=int(K_spx[mid]["t"]),
            dir=a["dir"], horizon=int(a.get("horizon", 60)), note=a.get("note", "") or "",
            edited=(mid in EDITED_SPX), claude_cond=is_claude_conditional(a.get("note", "")),
            **plan,
        ))
    df_main = pd.DataFrame(rows)

    tb_rows = []
    for i in range(30):
        mid = f"t{i:03d}"
        a = json.load(open(os.path.join(AN, "teachback_answers", "data", "users", "me", f"{mid}.json"), encoding="utf8"))
        plan = parse_ag_plan(a["own"], 60, a.get("note", ""))
        tb_rows.append(dict(
            id=mid, src="tb", date=K_tb[mid]["date"], t=int(K_tb[mid]["t"]),
            dir=a["own"], horizon=0, note=a.get("note", "") or "",
            edited=False, claude_cond=is_claude_conditional(a.get("note", "")),
            **plan,
        ))
    df_tb = pd.DataFrame(tb_rows)
    return df_main, df_tb


def load_quotes_map():
    """Loads both extract_quotes_v2.parquet and extract_quotes_spxdesk_v1.parquet grouped by id."""
    q2 = pd.read_parquet(os.path.join(AN, "owner_calls_options", "extract_quotes_v2.parquet"))
    qs = pd.read_parquet(os.path.join(AN, "owner_calls_options", "extract_quotes_spxdesk_v1.parquet"))
    Q = pd.concat([q2, qs], ignore_index=True)
    return {mid: g for mid, g in Q.groupby("id", sort=False)}


def pick_atm_strike(q_id: pd.DataFrame, m_ent: int, spy_px_at_ent: float = None):
    q1 = q_id[q_id.minute == m_ent]
    if not len(q1):
        return None
    und = q_id.und.iloc[0]
    if und == "SPY":
        S0 = float(spy_px_at_ent) if spy_px_at_ent is not None else float(q_id.s0.iloc[0])
    else:
        c = q1[(q1.right == "C") & (q1.bid > 0)].set_index("K")
        p = q1[(q1.right == "P") & (q1.bid > 0)].set_index("K")
        j = pd.concat([((c.bid + c.ask) / 2).rename("C"), ((p.bid + p.ask) / 2).rename("P")], axis=1, join="inner").dropna()
        if not len(j):
            return None
        k0 = (j.C - j.P).abs().idxmin()
        S0 = float(k0 + j.loc[k0, "C"] - j.loc[k0, "P"])
    strikes = sorted(set(q1.K))
    if not strikes:
        return None
    return min(strikes, key=lambda k: abs(k - S0))


def price_trade_window(q_id: pd.DataFrame, m_ent: int, m_exit: int, right: str, strike=None, spy_px_at_ent=None):
    """Prices buying `right` at `m_ent` ask and exiting at latest valid quote <= `m_exit` bid."""
    if strike is None:
        strike = pick_atm_strike(q_id, m_ent, spy_px_at_ent)
    if strike is None:
        return None
    s = q_id[(q_id.right == right) & (q_id.K == strike)].set_index("minute").sort_index()
    if m_ent not in s.index:
        return None
    e = s.loc[m_ent]
    ask0 = float(e.ask) if np.isfinite(e.ask) else -1.0
    bid0 = float(e.bid) if np.isfinite(e.bid) else 0.0
    if not (ask0 > 0.0 and bid0 >= 0.0):
        return None
    x = s[(s.index <= m_exit) & (s.ask > 0)]
    if not len(x):
        return None
    xr = x.iloc[-1]
    bid1 = 0.0 if not np.isfinite(xr.bid) else max(float(xr.bid), 0.0)
    ret = (bid1 - ask0) / ask0 * 100.0
    return dict(ret=float(ret), ask0=ask0, bid1=bid1, exit_min=int(xr.name), held=int(xr.name - m_ent), strike=strike)


def compute_exit_minute(store: UnifiedSpyStore, d: str, t_start: int, sgn: int, mode: str, cap_min: int = 60, cap_abs: int = None):
    """Computes causal exit quote minute for a trade entered at quote t_start+1 (decision/confirm finished at t_start).
    Modes:
      - 'rev1m': Claude's written Clarif 2+5 rule (1m cross below mid & next close still below, OR forming 1h flip from 20h extreme).
      - 'rev1m_profit': 1m cross only arms after SPY moves >= +0.05% in favour OR >= 5m elapsed; 1h flip always active.
      - 'rev5m': finished 5m close crosses across 5m 20-bar middle line against trade, OR 1h flip.
      - 'rev2rej': 2 consecutive 1m rejection bars against trade after >= 5m (close opposite AND lower high for buy / higher low for sell), OR 1h flip.
      - 'clarif4b': Task 2 index-fixed F4b_clarif_fixed (30m vs 60m).
    Returns (exit_quote_min, reason).
    """
    m_ent = t_start + 1
    max_quote_min = min(cap_abs if cap_abs is not None else (m_ent + cap_min), 959)

    if mode == "clarif4b":
        # Check bp at t_start + breakout in [t_start, t_start+30)
        bp = []
        for w, nd, fm, _ in SPEC:
            A = store.bars_arr(d, t_start, w, nd, fm)
            mid, sd = rolling_mean_std(A[:, 4], 20)
            bp.append(float((A[-1, 4] - mid[-1]) / max(2.0 * sd[-1], 1e-9)))
        room = (max(bp[0], bp[1]) > 0.8 and bp[5] < 0.0) if sgn > 0 else (min(bp[0], bp[1]) < -0.8 and bp[5] > 0.0)
        cur = store.BY[d]
        pre = cur[cur[:, 0] < t_start]
        nxt = cur[(cur[:, 0] >= t_start) & (cur[:, 0] < t_start + 30)]
        brk = bool((nxt[:, 4] > pre[:, 2].max()).any()) if (sgn > 0 and len(nxt) and len(pre)) else (
            bool((nxt[:, 4] < pre[:, 3].min()).any()) if (sgn < 0 and len(nxt) and len(pre)) else False
        )
        h = 60 if (room or brk) else 30
        return min(m_ent + h, max_quote_min), ("clarif4b_60" if h == 60 else "clarif4b_30")

    # Prebuild full day's 1m + prior 1 day for 1m 20-bar rolling middle
    i_d = store.di[d]
    prev_1m = store.BY[store.days[i_d - 1]]
    today_1m = store.BY[d]
    all_1m = np.vstack([prev_1m, today_1m])
    c1_all = all_1m[:, 4]
    h1_all = all_1m[:, 2]
    l1_all = all_1m[:, 3]
    o1_all = all_1m[:, 1]
    mid1_all, _ = rolling_mean_std(c1_all, 20)
    off = len(prev_1m)
    m_today = today_1m[:, 0].astype(int)
    # Index mapping: minute m -> index in all_1m
    m_to_idx = {int(mv): off + idx for idx, mv in enumerate(m_today)}

    # Prior 30 days' finished 1h highs/lows for forming 1h flip check
    prev_1h = np.vstack([store.day_arr(x, 60) for x in store.days[max(0, i_d - 30):i_d]])
    today_1h_full = store.day_arr(d, 60)

    def check_1h_flip(bar_m: int) -> bool:
        # Forming 1h candle up to bar_m (inclusive, finishes at bar_m+1)
        b_start = 570 + 60 * ((bar_m - 570) // 60)
        sub = today_1m[(m_today >= b_start) & (m_today <= bar_m)]
        if len(sub) == 0:
            return False
        fo, fh, fl, fc = sub[0, 1], sub[:, 2].max(), sub[:, 3].min(), sub[-1, 4]
        earlier_today_1h = today_1h_full[today_1h_full[:, 0] < b_start]
        hist_1h = np.vstack([prev_1h, earlier_today_1h]) if len(earlier_today_1h) else prev_1h
        last19_hi = hist_1h[-19:, 2].max()
        last19_lo = hist_1h[-19:, 3].min()
        if sgn > 0:
            return bool(fc < fo and fh >= last19_hi)
        else:
            return bool(fc > fo and fl <= last19_lo)

    # Prebuild 5m bars for rev5m
    if mode == "rev5m":
        prev_5m = np.vstack([store.day_arr(x, 5) for x in store.days[max(0, i_d - 3):i_d]])
        t5 = store.day_arr(d, 5)
        all_5m = np.vstack([prev_5m, t5])
        mid5_all, _ = rolling_mean_std(all_5m[:, 4], 20)
        off5 = len(prev_5m)
        end5_to_idx = {int(t5[k, 0]) + 5: off5 + k for k in range(len(t5))}

    # Entry reference SPY close (last bar finished before t_start: m = t_start - 1)
    idx_ref = m_to_idx.get(t_start - 1, off)
    px_ref = c1_all[idx_ref]
    in_profit = False
    rej_streak = 0

    # Walk finished 1m bars starting at bar_m = t_start (which closes at t_start+1; next quote is bar_m+2)
    # Note: first candle strictly AFTER entry fill at t_start+1 finishes at bar_m+1 >= t_start+2 -> bar_m >= t_start+1,
    # while for Claude's rule watching from t_start, any trigger finishing at bar_m+1 exits at max(m_ent+1, bar_m+2).
    for bar_m in range(t_start, min(max_quote_min - 1, 959)):
        idx = m_to_idx.get(bar_m)
        if idx is None or idx < 21:
            continue
        elapsed = (bar_m + 1) - t_start  # minutes since decision t_start when bar_m finishes
        spy_mv = sgn * (c1_all[idx] / px_ref - 1.0) * 100.0
        if spy_mv >= 0.05:
            in_profit = True

        # (b) 1h candle flip check (for all reversal modes)
        if bar_m >= t_start + 1 and check_1h_flip(bar_m):
            return min(max(m_ent + 1, bar_m + 2), max_quote_min), "1h_flip"

        if mode in ("rev1m", "rev1m_profit"):
            armed = True if mode == "rev1m" else (in_profit or elapsed >= 5)
            # Need bar_m-1 to be the cross bar, and bar_m to be the confirmation ("next 1m close still below")
            if armed and bar_m >= t_start + 1:
                # Cross at idx-1 (prev idx-2 was on right side, idx-1 crossed against), confirmed at idx (still against)
                was_ok = (sgn * (c1_all[idx - 2] - mid1_all[idx - 2])) > 0
                crossed = (sgn * (c1_all[idx - 1] - mid1_all[idx - 1])) < 0
                still_bad = (sgn * (c1_all[idx] - mid1_all[idx])) < 0
                if was_ok and crossed and still_bad:
                    return min(max(m_ent + 1, bar_m + 2), max_quote_min), "1m_mid2"

        elif mode == "rev5m":
            fin_t = bar_m + 1
            if fin_t in end5_to_idx and bar_m >= t_start + 1:
                i5 = end5_to_idx[fin_t]
                if np.isfinite(mid5_all[i5]) and (sgn * (all_5m[i5, 4] - mid5_all[i5])) < 0:
                    return min(max(m_ent + 1, fin_t + 1), max_quote_min), "5m_mid"

        elif mode == "rev2rej":
            if elapsed >= 5:
                opp_body = (sgn * (c1_all[idx] - o1_all[idx])) < 0
                opp_ext = (h1_all[idx] < h1_all[idx - 1]) if sgn > 0 else (l1_all[idx] > l1_all[idx - 1])
                if opp_body and opp_ext:
                    rej_streak += 1
                else:
                    rej_streak = 0
                if rej_streak >= 2:
                    return min(max(m_ent + 1, bar_m + 2), max_quote_min), "2rej"

    return max_quote_min, "cap"


def find_confirm_1m_entry(store: UnifiedSpyStore, d: str, t: int, sgn: int, confirm_type: str = "claude"):
    """Watches finished 1m bars in [t, t+15).
    confirm_type:
      - 'claude': close > prev_high AND close > 1m_mid (mirror for sell).
      - 'break_hl': close > prev_high (buy) / close < prev_low (sell).
      - 'reclaim_mid': close > 1m_mid AND green body (buy) / mirror sell.
    Returns (t_confirm_end, spy_close_at_confirm) where bar m ends at t_confirm_end = m+1 (entry quote = t_confirm_end + 1),
    or (None, None) if unconfirmed within 15 min.
    """
    i_d = store.di[d]
    prev_1m = store.BY[store.days[i_d - 1]]
    today_1m = store.BY[d]
    all_1m = np.vstack([prev_1m, today_1m])
    mid1, _ = rolling_mean_std(all_1m[:, 4], 20)
    off = len(prev_1m)
    m_to_idx = {int(mv): off + idx for idx, mv in enumerate(today_1m[:, 0].astype(int))}
    for bar_m in range(t, min(t + 15, 955)):
        idx = m_to_idx.get(bar_m)
        if idx is None or idx < 21:
            continue
        c_cur, o_cur = all_1m[idx, 4], all_1m[idx, 1]
        h_prev, l_prev = all_1m[idx - 1, 2], all_1m[idx - 1, 3]
        m_cur = mid1[idx]
        if confirm_type == "claude":
            ok = (c_cur > h_prev and c_cur > m_cur) if sgn > 0 else (c_cur < l_prev and c_cur < m_cur)
        elif confirm_type == "break_hl":
            ok = (c_cur > h_prev) if sgn > 0 else (c_cur < l_prev)
        else:  # reclaim_mid
            ok = (c_cur > m_cur and c_cur > o_cur) if sgn > 0 else (c_cur < m_cur and c_cur < o_cur)
        if ok:
            return bar_m + 1, float(c_cur)
    return None, None


def sym_trim(arr, k=2):
    a = np.sort(np.asarray(arr, float))
    if len(a) <= 2 * k:
        return float(a.mean()) if len(a) else float("nan")
    return float(a[k:-k].mean())


def cohen_kappa(y_true, y_pred, classes):
    po = float(np.mean(y_true == y_pred))
    pe = sum(float(np.mean(y_true == c)) * float(np.mean(y_pred == c)) for c in classes)
    return 0.0 if (1.0 - pe < 1e-9) else float((po - pe) / (1.0 - pe))
