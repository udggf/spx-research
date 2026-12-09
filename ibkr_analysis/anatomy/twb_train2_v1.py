#!/usr/bin/env python3
"""PREREG_2026-12-10_trend-workbench-chan-method_v1.md (the trend-workbench Chan method on SPY 5m / 15m / 1h).
Modes: selftest | power | rehearse | run.   `run` is ONE run: it refuses if twb_result_v1.json exists; the result is made read-only.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore twb_train2_v1.py <mode>
  selftest : the port's fixture tests (twb_port_v1) + checks of this script's bars, adjacency, outcome and plan-exit code.
  power    : train years ONLY (2016 / 2018 / 2020 / 2023): call counts, missing values, and the power line by simulation.
  rehearse : made-up minute data only: two random walks (must not PASS) and a planted continuation (must PASS), and a causality check
             (calls made while the data was being generated = calls made on the finished data).
  run      : all open years (train 2016 / 2018 / 2020 / 2023, judged 2017 / 2019 / 2022); never 2021, 2024, 2025 or 20 Nov 2025 on."""
import bisect, datetime as dt, json, math, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import twb_port_v1 as TP

RES = os.path.join(HERE, "twb_result_v1.json"); POW = os.path.join(HERE, "twb_power_v1.json"); REH = os.path.join(HERE, "twb_rehearsal_v1.json")
TRAIN = ["2016", "2018", "2020", "2023"]; JUDGED = ["2017", "2019", "2022"]
WINDOW = 800                         # the workbench's default candle request (getCandles requestedLimit = 800), primary and higher alike
H12 = 12                             # DIRECTION_HORIZON
LENS = (5, 15, 60)
HIGHER_OF = {5: 15, 15: 60, 60: 240}   # higherInterval('us'): 5m -> 15m, 15m -> 1h, 1h -> 4h
NAME = {5: "5m", 15: "15m", 60: "1h", 240: "4h"}
LAST_ANCHOR_EMIN = {5: 950, 15: 945, 60: 930}   # reading 2 / 3 decision closes: 5m 09:35-15:50, 15m 09:45-15:45, 1h 10:30-15:30
EDGE_BP = {5: 3.4, 15: 7.0, 60: 41.0}           # smallest edge worth having per call, 2 x (0.8 + 0.9 x hours held), see the rules file
NSHUF = 2000; SEED = 1210
K_READS = 6; ALPHA = 0.05 / K_READS             # 3 bar lengths x (reading 2, reading 3)
Z_ALPHA = 2.3940                                # one-sided normal quantile at 0.05 / 6
MIN_YEAR_CALLS = 100                            # a year with fewer calls (plans: entries) is "not scored"
SLIP = 0.01                                     # dollars a share, each way
CAP_MIN = 384                                   # minute index of the 15:54 bar: its close is the 15:55 close


# ------------------------------------------------------------------ bars
def slots_of(m, S):
    if m == 240:                                               # equityFourHourWindows('us'): 240 traded minutes, then the rest
        return [(0, min(240, S))] + ([(240, S)] if S > 240 else [])
    return [(s, min(s + m, S)) for s in range(0, S, m)]


def make_bar(a, s0, s1):
    O, Hh, Ll, C, V = a[0, s0:s1], a[1, s0:s1], a[2, s0:s1], a[3, s0:s1], a[4, s0:s1]
    fo, fc = np.isfinite(O), np.isfinite(C)
    if not fc.any() or not fo.any() or not np.isfinite(Hh).any() or not np.isfinite(Ll).any():
        return None
    o, c, h, l, v = float(O[fo][0]), float(C[fc][-1]), float(np.nanmax(Hh)), float(np.nanmin(Ll)), float(np.nansum(V))
    if not (l > 0 and h >= max(o, c) and l <= min(o, c) and v >= 0):
        return None
    return o, h, l, c, v


class Series:
    """One bar length, start-labelled, regular session; history carried across sessions, restarted after a break of more than
    4 calendar days (the 2021 hole). Index = position in the series, used as both 'index' and 'time' in the port."""

    def __init__(self, m):
        self.m = m; self.n = 0; self.dropped = 0
        for k in ("day", "dord", "smin", "emin", "slot", "nsl", "seg", "seg_start", "key", "o", "h", "l", "c", "v", "BT", "hlast"):
            setattr(self, k, [])
        self.slotidx = {}

    def add(self, di, dord, seg, k, nsl, s0, s1, bar, H=None):
        if bar is None:
            self.dropped += 1; return None
        o, h, l, c, v = bar; t = self.n
        self.day.append(di); self.dord.append(dord); self.smin.append(570 + s0); self.emin.append(570 + s1); self.slot.append(k); self.nsl.append(nsl)
        ss = t if (t == 0 or self.seg[-1] != seg) else self.seg_start[-1]
        self.seg.append(seg); self.seg_start.append(ss); self.key.append(dord * 1440 + 570 + s1)
        self.o.append(o); self.h.append(h); self.l.append(l); self.c.append(c); self.v.append(v); self.BT.append((t, t, o, h, l, c, v))
        self.slotidx.setdefault(570 + s0, []).append(t)
        self.hlast.append(bisect.bisect_right(H.key, self.key[-1]) - 1 if H is not None else -1)
        self.n += 1
        return t

    def adjacent(self, i, j):                                  # breakoutBarContinuity for US intraday, on our day list
        if i < 0 or j >= self.n or self.seg[i] != self.seg[j]:
            return False
        if self.day[i] == self.day[j]:
            return self.slot[j] == self.slot[i] + 1
        return self.day[j] == self.day[i] + 1 and self.slot[i] == self.nsl[i] - 1 and self.slot[j] == 0


def day_meta(D):
    seg = -1; prev = None; out = []
    for di, d in enumerate(D):
        o = dt.date.fromisoformat(d["date"][:10]).toordinal()
        if prev is None or o - prev > 4:
            seg += 1
        prev = o; out.append((o, seg, 210 if d["half"] else 390))
    return out


def build_series(D, m, H=None):
    S_ = Series(m); meta = day_meta(D)
    for di, d in enumerate(D):
        dord, seg, S = meta[di]; sl = slots_of(m, S)
        for k, (s0, s1) in enumerate(sl):
            S_.add(di, dord, seg, k, len(sl), s0, s1, make_bar(d["a"], s0, s1), H)
    return S_


def close_at(a, T):                                            # close of the 1-minute bar ending at clock minute T (rb1_train2_v1)
    return a[3, T - 571]


# ------------------------------------------------------------------ the call at one bar close
def elapsed_trading_minutes(fo, fm, to, tm):                   # confluence.ts elapsedTradingMinutes (weekdays; holidays not removed)
    if to < fo or to - fo > 370:
        return math.inf
    tot = 0
    for o in range(fo, to + 1):
        if dt.date.fromordinal(o).weekday() >= 5:
            continue
        lo = fm if o == fo else 0; hi = tm if o == to else 1440
        tot += max(0, min(hi, 960) - max(lo, 570))
    return tot


G = {}


def decide(P, H, t, cache):
    """The workbench's call at the close of primary bar t, from bars <= t only. Returns a record tuple."""
    w0 = max(P.seg_start[t], t - WINDOW + 1)
    win = P.BT[w0:t + 1]
    s = TP.core(win)
    hm = H.m; j = P.hlast[t]
    if j >= 0 and H.seg[j] == P.seg[t]:
        h0 = max(H.seg_start[j], j - WINDOW + 1); nh = j - h0 + 1
        stale = elapsed_trading_minutes(H.dord[j], H.emin[j] + 15, P.dord[t], P.emin[t] + 15) > 2 * hm   # 15-min feed delay on both sides
        if nh >= 35 and not stale:
            if j not in cache:
                cache[j] = TP.higher_structural_direction(H.BT[h0:j + 1])
        higher = TP.evaluate_higher(nh, H.key[j], P.key[t], stale, lambda: cache[j], NAME[hm])
    else:
        higher = TP.evaluate_higher(0, None, P.key[t], False, None, NAME[hm])
    macd = TP.evaluate_macd_confluence(s["macd"], P.c[t])
    idx = P.slotidx.get(P.smin[t], [])
    pos = bisect.bisect_left(idx, t); lo = bisect.bisect_left(idx, w0)
    hist = [P.v[i] for i in idx[max(lo, pos - 20):pos]]
    vol = TP.evaluate_relative_volume(P.v[t], P.o[t], P.c[t], hist, True)
    s["confluence"] = dict(asOf=P.key[t], higher=higher, expectedInterval=NAME[hm],
                           long=TP.assess_confluence_side("long", macd, vol, higher), short=TP.assess_confluence_side("short", macd, vol, higher))
    f = TP.build_forecast(win, s, P.key[t], True)
    d = {"long": 1, "short": -1}.get(f["direction"], 0)
    ready = 1 if f["status"] == "ready" else 0
    mode = {"structure": 1, "volatility": 2}.get(f["mode"], 0)
    veto = 1 if "confluence-opposed" in f["reasonCodes"] else 0
    if d:
        p = f["long"] if d > 0 else f["short"]
        plan = (p["zoneLow"], p["zoneHigh"], p["triggerPrice"], p["invalidationPrice"], p["targets"][0]["price"], p["targets"][1]["price"],
                1 if p["triggerRule"].startswith("touch") else 0)
    else:
        plan = (np.nan,) * 6 + (0,)
    return (t, ready, d, f["score"], mode, veto, higher["status"] == "ready", (f["buffer"] or np.nan)) + plan


REC_COLS = ["t", "ready", "dir", "score", "mode", "veto", "higher_ready", "vol", "zl", "zh", "trig", "inv", "t1", "t2", "touch"]


def _worker(ts):
    cache = {}
    return [decide(G["P"], G["H"], t, cache) for t in ts]


def decide_all(P, H, ts, procs=8):
    G["P"], G["H"] = P, H
    if procs <= 1 or len(ts) < 2000:
        rows = _worker(ts)
    else:
        import multiprocessing as mp
        chunks = [list(c) for c in np.array_split(np.array(ts), procs * 4) if len(c)]
        with mp.get_context("fork").Pool(procs) as pool:
            parts = pool.map(_worker, chunks)
        rows = sorted([r for p in parts for r in p])
    R = np.array(rows, dtype=float)
    return {c: R[:, i] for i, c in enumerate(REC_COLS)}


# ------------------------------------------------------------------ statistics
def week_of(date):
    y, w, _ = dt.date.fromisoformat(date[:10]).isocalendar(); return y * 100 + w


def clustered(x, g):
    x = np.asarray(x, float); g = np.asarray(g)
    n = len(x)
    if n < 2:
        return (float(x.mean()) if n else np.nan), np.nan
    m = x.mean(); u, inv = np.unique(g, return_inverse=True); G_ = len(u)
    if G_ < 2:
        return float(m), np.nan
    s = np.bincount(inv, weights=x - m)
    return float(m), float(np.sqrt(G_ / (G_ - 1) * (s ** 2).sum()) / n)


def norm_sf(z):
    return 0.5 * math.erfc(z / math.sqrt(2))


def word(p, hi, edge, mean):
    if not np.isfinite(hi):
        return "NOT RESOLVED"
    if hi < edge:
        return "FAIL"
    if p <= ALPHA and mean > 0:
        return "PASS"
    return "NOT RESOLVED"


# ------------------------------------------------------------------ reading 1: the workbench's own 12-bar check
def reading1(D, P, rec, years):
    books = {k: TP.new_book() for k in ["train", "judged"] + years}
    up = {k: [0, 0] for k in books}
    adj = P.adjacent
    for i in range(len(rec["t"])):
        t = int(rec["t"][i])
        if not rec["ready"][i] or D[P.day[t]]["half"]:
            continue
        y = D[P.day[t]]["y"]; split = "train" if y in TRAIN else "judged" if y in JUDGED else None
        if split is None:
            continue
        pred = {1: "long", -1: "short", 0: "neutral"}[int(rec["dir"][i])]
        base = TP.scorecard_baseline(P.c, t, adj)
        out = TP.scorecard_outcome(P.o, P.c, t, t + 1, adj, P.n)
        if out is None:
            continue
        row = dict(status="gap") if out[0] == "gap" else dict(status="matured", outcome=out[1], firstTime=out[2], endTime=out[3])
        row.update(prediction=pred, baseline=base)
        for k in (split, y):
            TP.tally(books[k], row)
            if row["status"] == "matured" and pred != "neutral":
                up[k][0] += row["outcome"] == "long"; up[k][1] += 1
    out = {}
    for k, b in books.items():
        iv = TP.paired_direction_interval(b)
        out[k] = dict(matured=b["matured"], gap=b["gap"], abstained=b["abstained"], calls=b["calls"],
                      hit=round(b["hits"] / b["calls"], 4) if b["calls"] else None,
                      always_up_hit=round(up[k][0] / up[k][1], 4) if up[k][1] else None,
                      pairs=b["pairs"], paired_hit=round(b["pairedHits"] / b["pairs"], 4) if b["pairs"] else None,
                      baseline_hit=round(b["baselineHits"] / b["pairs"], 4) if b["pairs"] else None,
                      separate_pairs=b["separatePairs"], wins_only=b["winsOnly"], losses_only=b["lossesOnly"],
                      paired_interval_pts=[round(iv[0], 2), round(iv[1], 2)] if iv else None)
    return out


# ------------------------------------------------------------------ reading 2: mean signed move per call vs whole-day shuffle
def matrices(D, P, rec, m):
    """rows = non-half decision days in the series, columns = anchor slots. S = call sign, R = move to the 12th bar in bp."""
    nslot = len([s for s in slots_of(m, 390) if 570 + s[1] <= LAST_ANCHOR_EMIN[m]])
    tix = {int(t): i for i, t in enumerate(rec["t"])}
    days = sorted({P.day[t] for t in range(P.n) if not D[P.day[t]]["half"]})
    row_of = {d: r for r, d in enumerate(days)}
    S = np.zeros((len(days), nslot)); R = np.full((len(days), nslot), np.nan)
    for t in range(P.n):
        d = P.day[t]
        if d not in row_of or P.slot[t] >= nslot:
            continue
        r, k = row_of[d], P.slot[t]
        i = tix.get(t)
        if i is not None and rec["ready"][i]:
            S[r, k] = rec["dir"][i]
        if m in (5, 15):
            T = P.emin[t]; c1 = close_at(D[d]["a"], min(T + H12 * m, 955))
            if np.isfinite(c1):
                R[r, k] = (c1 / P.c[t] - 1) * 1e4
        else:
            if t + H12 < P.n and all(P.adjacent(t + q - 1, t + q) for q in range(1, H12 + 1)):
                R[r, k] = (P.c[t + H12] / P.c[t] - 1) * 1e4
    ys = np.array([D[d]["y"] for d in days]); dates = [D[d]["date"] for d in days]
    return S, R, ys, dates


def shuffle_stat(S, R, ys, weeks, keep_years, nshuf, rng, edge):
    sel = np.isin(ys, keep_years)
    S, R, ys, weeks = S[sel], R[sel], ys[sel], weeks[sel]
    mask = (S != 0) & np.isfinite(R)
    n = int(mask.sum())
    if n == 0:
        return dict(calls=0)
    x = (S * R)[mask]; wk = np.repeat(weeks[:, None], S.shape[1], 1)[mask]
    obs, se = clustered(x, wk)
    blocks = [np.where(ys == y)[0] for y in keep_years]
    sh = np.empty(nshuf); shy = {y: np.empty(nshuf) for y in keep_years}
    Rz = np.where(np.isfinite(R), R, 0.0); F = np.isfinite(R).astype(float); Sabs = (S != 0).astype(float)
    for b in range(nshuf):
        perm = np.arange(len(ys))
        for bl in blocks:
            perm[bl] = bl[rng.permutation(len(bl))]
        num = (S * Rz[perm]).sum(1); den = (Sabs * F[perm]).sum(1)
        sh[b] = num.sum() / max(den.sum(), 1)
        for y, bl in zip(keep_years, blocks):
            shy[y][b] = num[bl].sum() / max(den[bl].sum(), 1)
    p = (1 + int((sh >= obs).sum())) / (1 + nshuf)
    exc = obs - float(sh.mean()); lo, hi = exc - 1.96 * se, exc + 1.96 * se
    au = float(R[mask].mean())
    yrs = {}
    tot_ex = 0.0
    for y in keep_years:
        my = mask & (ys == y)[:, None]; ny = int(my.sum())
        if ny == 0:
            yrs[y] = dict(calls=0); continue
        xm = float((S * R)[my].mean()); ex_y = xm - float(shy[y].mean())
        yrs[y] = dict(calls=ny, scored=ny >= MIN_YEAR_CALLS, mean_bp=round(xm, 3), shuffle_bp=round(float(shy[y].mean()), 3),
                      excess_bp=round(ex_y, 3), always_up_bp=round(float(R[my].mean()), 3), sum_excess=ex_y * ny)
        tot_ex += ex_y * ny
    flag = bool(tot_ex > 0 and any(v.get("sum_excess", 0) > 0.5 * tot_ex for v in yrs.values()))
    for v in yrs.values():
        v.pop("sum_excess", None)
    up = mask & (S > 0); dn = mask & (S < 0)
    return dict(calls=n, coverage=round(n / max(int(np.isfinite(R).sum()), 1), 4), up_share=round(float(up.sum()) / n, 4),
                mean_bp=round(obs, 3), shuffle_mean_bp=round(float(sh.mean()), 3), shuffle_sd_bp=round(float(sh.std()), 3),
                excess_bp=round(exc, 3), se_week_bp=round(se, 3), lo95=round(lo, 3), hi95=round(hi, 3), p_one_sided=round(p, 5),
                always_up_bp=round(au, 3), excess_vs_always_up_bp=round(obs - au, 3), hit=round(float((x > 0).mean()), 4),
                up_calls_bp=round(float((S * R)[up].mean()), 3) if up.any() else None, down_calls_bp=round(float((S * R)[dn].mean()), 3) if dn.any() else None,
                one_year_carries_over_half=flag, years=yrs, edge_bp=edge, WORD=word(p, hi, edge, exc))


# ------------------------------------------------------------------ reading 3: the plans, on 1-minute bars
def simulate_exit(D, d0, i0, side, entry, inv, t1, t2, cap_day, cap_min):
    """From the entry minute (day d0, minute index i0, filled at entry) to the cap minute's close. Per minute: gap stop at the open,
    then stop, then target 2 (stop first when both touch). Target 1 'before the stop' is noted only in a minute without a stop touch.
    Returns (exit_price, reason, exit_day, exit_min, t1_first)."""
    buy = side > 0; t1_first = False; d = d0; i = i0
    while True:
        a = D[d]["a"]; last = cap_min if d == cap_day else (209 if D[d]["half"] else 389)
        while i <= last:
            o, h, l, c = a[0, i], a[1, i], a[2, i], a[3, i]
            if np.isfinite(o) and np.isfinite(h) and np.isfinite(l) and np.isfinite(c):
                if i != i0 or d != d0:
                    if (o <= inv) if buy else (o >= inv):
                        return o, "gap-stop", d, i, t1_first
                if (l <= inv) if buy else (h >= inv):
                    return inv, "stop", d, i, t1_first
                if (h >= t2) if buy else (l <= t2):
                    return t2, "target2", d, i, True if not t1_first else t1_first
                if (h >= t1) if buy else (l <= t1):
                    t1_first = True
            i += 1
        if d == cap_day:
            cc = D[d]["a"][3, cap_min]
            if not np.isfinite(cc):
                k = cap_min
                while k > 0 and not np.isfinite(D[d]["a"][3, k]):
                    k -= 1
                cc = D[d]["a"][3, k]
            return cc, "time", d, cap_min, t1_first
        d += 1; i = 0


def plans(D, P, rec, m, meta):
    """Every call in the reading-2 anchor set freezes the plan of its own side (freezeValidationForecast). Returns rows."""
    rows = []
    last_trig_emin = 950 if m == 5 else 945
    for i in range(len(rec["t"])):
        t = int(rec["t"][i]); dd = int(rec["dir"][i])
        if not rec["ready"][i] or dd == 0 or D[P.day[t]]["half"] or P.emin[t] > LAST_ANCHOR_EMIN[m]:
            continue
        y = D[P.day[t]]["y"]
        plan = dict(side="long" if dd > 0 else "short", zoneLow=rec["zl"][i], zoneHigh=rec["zh"][i], triggerPrice=rec["trig"][i],
                    invalidationPrice=rec["inv"][i], targets=[dict(price=rec["t1"][i]), dict(price=rec["t2"][i])],
                    triggerRule="touch-then" if rec["touch"][i] else "close")
        later = []; q = t
        while len(later) < H12 and q + 1 < P.n and P.adjacent(q, q + 1):
            q += 1
            if m in (5, 15) and (P.day[q] != P.day[t] or P.emin[q] > last_trig_emin):
                break
            later.append(q)
        status, k = TP.plan_confirmation(plan, P.c[t], [(P.h[x], P.l[x], P.c[x]) for x in later])
        row = dict(t=t, y=y, date=D[P.day[t]]["date"], side=dd, status=status)
        if status == "untriggered" and len(later) < H12:
            row["status"] = "window-end" if (q + 1 < P.n and P.adjacent(q, q + 1)) or m in (5, 15) else "data-gap"
        if status != "triggered":
            rows.append(row); continue
        tb = later[k]
        if not (tb + 1 < P.n and P.adjacent(tb, tb + 1)):
            row["status"] = "no-next-bar"; rows.append(row); continue
        nb = tb + 1; d0 = P.day[nb]; i0 = P.smin[nb] - 570
        if m in (5, 15) and (d0 != P.day[t] or i0 >= CAP_MIN):
            row["status"] = "no-entry-before-1555"; rows.append(row); continue
        o = D[d0]["a"][0, i0]
        if not np.isfinite(o):
            row["status"] = "data-gap"; rows.append(row); continue
        entry = o + dd * SLIP
        if entry < plan["zoneLow"] or entry > plan["zoneHigh"]:
            row["status"] = "skipped-entry"; rows.append(row); continue
        if m in (5, 15):
            cap_day = d0
        else:                                                   # the session after the entry session (a 1-day option, out by 15:55)
            cap_day = d0 + 1
            if cap_day >= len(D) or meta[cap_day][1] != meta[d0][1] or meta[cap_day][0] - meta[d0][0] > 4:
                row["status"] = "data-gap"; rows.append(row); continue
        cap_min = (204 if D[cap_day]["half"] else CAP_MIN)                 # review D1: 12:55 on half days, as rb1
        inv, t1, t2 = plan["invalidationPrice"], plan["targets"][0]["price"], plan["targets"][1]["price"]
        px, why, de, ie, t1f = simulate_exit(D, d0, i0, dd, entry, inv, t1, t2, cap_day, cap_min)
        ex = px - dd * SLIP
        risk = abs(entry - inv)
        hours = ((ie + 1 - i0) / 60.0) if de == d0 else ((210 if D[d0]["half"] else 390) - i0 + ie + 1) / 60.0 + 6.5
        risk_bp = risk / entry * 1e4
        row.update(status="closed", entry=entry, exit=ex, why=why, R=dd * (ex - entry) / risk, t1_first=bool(t1f),
                   hours=hours, risk_bp=risk_bp, cost_R=2 * (0.8 + 0.9 * hours) / risk_bp,
                   entry_key=meta[d0][0] * 1440 + i0, exit_key=meta[de][0] * 1440 + ie + 1, week=week_of(D[d0]["date"]))
        rows.append(row)
    return rows


def single_position(rows):
    """enforceSinglePosition: by entry time, then publication; a plan entering while another is open is rejected."""
    entered = sorted([r for r in rows if r["status"] == "closed"], key=lambda r: (r["entry_key"], r["t"]))
    busy = -math.inf; keep = []
    for r in entered:
        if r["entry_key"] < busy:
            continue
        busy = r["exit_key"]; keep.append(r)
    return keep


def plan_stats(rows, keep_years, edge=None):
    X = [r for r in rows if r["y"] in keep_years]
    if not X:
        return dict(n=0)
    R = np.array([r["R"] for r in X]); wk = np.array([r["week"] for r in X])
    m, se = clustered(R, wk)
    p = norm_sf(m / se) if se and se > 0 else np.nan
    e = float(np.mean([r["cost_R"] for r in X])) if edge is None else edge
    lo, hi = m - 1.96 * se, m + 1.96 * se
    return dict(n=len(X), mean_R=round(m, 4), se_week=round(se, 4), lo95=round(lo, 4), hi95=round(hi, 4), p_one_sided=round(p, 5),
                t1_before_stop=round(float(np.mean([r["t1_first"] for r in X])), 4),
                target2=round(float(np.mean([r["why"] == "target2" for r in X])), 4), stop=round(float(np.mean([r["why"] in ("stop", "gap-stop") for r in X])), 4),
                time_exit=round(float(np.mean([r["why"] == "time" for r in X])), 4), hit=round(float((R > 0).mean()), 4),
                cents=round(float(np.mean([r["side"] * (r["exit"] - r["entry"]) * 100 for r in X])), 2),
                hours=round(float(np.mean([r["hours"] for r in X])), 3), risk_bp_median=round(float(np.median([r["risk_bp"] for r in X])), 2),
                edge_R=round(e, 4), WORD=word(p, hi, e, m))


def reading3(rows, years):
    kept = single_position(rows)
    st = {}
    for r in rows:
        if r["y"] in years:
            st[r["status"]] = st.get(r["status"], 0) + 1
    out = dict(statuses_all_years=st)
    for split, ys in (("train", TRAIN), ("judged", JUDGED)):
        ys = [y for y in ys if y in years]
        o = plan_stats(kept, ys)
        if o.get("n"):
            o["years"] = {y: dict(plan_stats(kept, [y], o["edge_R"]), scored=sum(r["y"] == y for r in kept) >= MIN_YEAR_CALLS) for y in ys}
            for y in ys:
                o["years"][y].pop("WORD", None)
            o["long"] = plan_stats([r for r in kept if r["side"] > 0], ys, o["edge_R"]); o["long"].pop("WORD", None)
            o["short"] = plan_stats([r for r in kept if r["side"] < 0], ys, o["edge_R"]); o["short"].pop("WORD", None)
            ac = plan_stats([r for r in rows if r["status"] == "closed"], ys, o["edge_R"]); ac.pop("WORD", None)
            o["all_candidates_no_single_position"] = ac
        out[split] = o
    return out


# ------------------------------------------------------------------ the whole engine on one data set
def engine(D, years, label, procs=8, keep_rec=False):
    t0 = time.time()
    meta = day_meta(D)
    S240 = build_series(D, 240); S60 = build_series(D, 60, S240); S15 = build_series(D, 15, S60); S5 = build_series(D, 5, S15)
    ser = {5: S5, 15: S15, 60: S60, 240: S240}
    out = dict(label=label, days=len(D), half_days=int(sum(d["half"] for d in D)), dropped_bars={NAME[k]: v.dropped for k, v in ser.items()}, by_bar={})
    recs = {}
    for m in LENS:
        P, H = ser[m], ser[HIGHER_OF[m]]
        ts = list(range(P.n))
        rec = decide_all(P, H, ts, procs); recs[m] = rec
        nh = np.array([not D[P.day[int(t)]]["half"] for t in rec["t"]])
        cnt = dict(decisions=int(nh.sum()), ready=int(rec["ready"][nh].sum()), long=int(((rec["dir"] > 0) & nh).sum()), short=int(((rec["dir"] < 0) & nh).sum()),
                   structure_mode=int(((rec["mode"] == 1) & nh).sum()), vetoed=int(((rec["veto"] == 1) & nh).sum()), higher_ready=int(((rec["higher_ready"] == 1) & nh).sum()),
                   score_quantiles=[float(q) for q in np.percentile(rec["score"][nh], [5, 25, 50, 75, 95])] if nh.any() else None)
        S, R, ys, dates = matrices(D, P, rec, m)
        weeks = np.array([week_of(x) for x in dates])
        rng = np.random.default_rng(SEED + m)
        r2 = {}
        for split, yy in (("train", [y for y in TRAIN if y in years]), ("judged", [y for y in JUDGED if y in years])):
            r2[split] = shuffle_stat(S, R, ys, weeks, yy, NSHUF, rng, EDGE_BP[m]) if yy else dict(calls=0)
        rows = plans(D, P, rec, m, meta)
        out["by_bar"][NAME[m]] = dict(counts=cnt, reading1_own_check=reading1(D, P, rec, years), reading2_signed_move=r2,
                                      reading3_plans=reading3(rows, years), seconds=round(time.time() - t0, 1))
        print(label, NAME[m], "done", round(time.time() - t0, 1), "s", flush=True)
    if keep_rec:
        return out, recs, ser
    return out


# ------------------------------------------------------------------ made-up data
def synth_days(nday, seed, plant_bp=0.0, plant_m=None, sig=0.0003):
    """Contiguous weekdays from 4 Jan 2016, nday per year label. Minute log-returns N(0, sig); overnight N(0, 0.004). With a plant,
    every minute after a call of the planted bar length drifts plant_bp in the call's direction until the next bar close (the calls
    are made online, from the data generated so far, by the same decide() the engine uses)."""
    rng = np.random.default_rng(seed); labels = ["2016", "2017", "2018", "2019", "2020", "2022", "2023"]
    dates = []; d = dt.date(2016, 1, 4)
    while len(dates) < nday * len(labels):
        if d.weekday() < 5:
            dates.append(d)
        d += dt.timedelta(days=1)
    D = []; p = 200.0
    online = None; call = 0
    if plant_m:
        ser = {mm: Series(mm) for mm in (plant_m, HIGHER_OF[plant_m])}
        P, H = ser[plant_m], ser[HIGHER_OF[plant_m]]
        ends = {mm: {s1: (kk, s0, s1) for kk, (s0, s1) in enumerate(slots_of(mm, 390))} for mm in ser}
        nsl = {mm: len(slots_of(mm, 390)) for mm in ser}
        online = []; cache = {}
    for k, day in enumerate(dates):
        a = np.full((5, 390), np.nan); p *= math.exp(rng.normal(0, 0.004))
        D.append(dict(date=day.isoformat(), y=labels[k // nday], half=False, a=a))
        o_ = day.toordinal()
        for i in range(390):
            r = rng.normal(0, sig) + plant_bp / 1e4 * call
            o = p; p = p * math.exp(r)
            w1, w2 = abs(rng.normal(0, 0.5 * sig)) * p, abs(rng.normal(0, 0.5 * sig)) * p
            a[:, i] = [round(o, 2), round(max(o, p) + w1, 2), round(min(o, p) - w2, 2), round(p, 2), float(rng.lognormal(9.2, 0.5))]
            if plant_m:
                e = i + 1
                for mm in (HIGHER_OF[plant_m], plant_m):            # the higher bar first: it is eligible at the same close
                    hit = ends[mm].get(e)
                    if hit:
                        kk, s0, s1 = hit
                        t = ser[mm].add(k, o_, 0, kk, nsl[mm], s0, s1, make_bar(a, s0, s1), H if mm == plant_m else None)
                        if mm == plant_m and t is not None:
                            r_ = decide(P, H, t, cache); online.append(r_); call = int(r_[2])
    return D, online


def rehearse():
    out = {}
    nday = 60
    for name, seed in (("random_walk_a", 7), ("random_walk_b", 11)):
        D, _ = synth_days(nday, seed)
        out[name] = engine(D, TRAIN + JUDGED, name)
    for m in LENS:
        name = "planted_%s" % NAME[m]
        D, online = synth_days(nday, 13 + m, plant_bp=0.2, plant_m=m)
        res, recs, ser = engine(D, TRAIN + JUDGED, name, keep_rec=True)
        rec = recs[m]
        off = [tuple(rec[c][i] for c in REC_COLS) for i in range(len(rec["t"]))]
        on = [tuple(float(x) for x in r) for r in online]
        same = len(on) == len(off) and all(all((a == b) or (np.isnan(a) and np.isnan(b)) for a, b in zip(x, y)) for x, y in zip(on, off))
        res["causality_online_equals_offline"] = bool(same)
        out[name] = dict(planted_bar=NAME[m], plant_bp_per_minute=0.2, result=res)
    summary = {}
    for k, v in out.items():
        r = v.get("result", v)
        summary[k] = {b: dict(r2=r["by_bar"][b]["reading2_signed_move"]["judged"].get("WORD"), r2_excess=r["by_bar"][b]["reading2_signed_move"]["judged"].get("excess_bp"),
                              r2_p=r["by_bar"][b]["reading2_signed_move"]["judged"].get("p_one_sided"),
                              r3=r["by_bar"][b]["reading3_plans"].get("judged", {}).get("WORD"), r3_mean_R=r["by_bar"][b]["reading3_plans"].get("judged", {}).get("mean_R"),
                              r3_n=r["by_bar"][b]["reading3_plans"].get("judged", {}).get("n"),
                              r1_hit=r["by_bar"][b]["reading1_own_check"]["judged"]["hit"], r1_base=r["by_bar"][b]["reading1_own_check"]["judged"]["baseline_hit"])
                      for b in r["by_bar"]}
        if "causality_online_equals_offline" in r:
            summary[k]["causality_online_equals_offline"] = r["causality_online_equals_offline"]
    json.dump(dict(summary=summary, detail=out), open(REH, "w"), indent=1, default=float)
    print(json.dumps(summary, indent=1, default=float))


# ------------------------------------------------------------------ power line (train years only)
def power():
    import holdout_2021 as HO
    import rb1_train2_v1 as R1
    R1.YEARS = list(TRAIN)                                       # train years only; the judged years are not read
    D = R1.load(); HO.refuse(np.array([int(x["date"].replace("-", "")) for x in D]), "twb power")
    assert sorted({d["y"] for d in D}) == sorted(TRAIN)
    t0 = time.time()
    meta = day_meta(D)
    S240 = build_series(D, 240); S60 = build_series(D, 60, S240); S15 = build_series(D, 15, S60); S5 = build_series(D, 5, S15)
    ser = {5: S5, 15: S15, 60: S60, 240: S240}
    out = dict(days=len(D), dropped_bars={NAME[k]: v.dropped for k, v in ser.items()}, by_bar={})
    rng = np.random.default_rng(SEED)
    for m in LENS:
        P, H = ser[m], ser[HIGHER_OF[m]]
        rec = decide_all(P, H, list(range(P.n)))
        S, R, ys, dates = matrices(D, P, rec, m)
        weeks = np.array([week_of(x) for x in dates])
        nh = np.array([not D[P.day[int(t)]]["half"] for t in rec["t"]])
        per_year = {y: dict(days=int((ys == y).sum()), calls=int(((S != 0) & np.isfinite(R) & (ys == y)[:, None]).sum())) for y in TRAIN}
        cov = dict(decisions=int(nh.sum()), ready=int(rec["ready"][nh].sum()), long=int(((rec["dir"] > 0) & nh).sum()), short=int(((rec["dir"] < 0) & nh).sum()),
                   higher_ready=int(((rec["higher_ready"] == 1) & nh).sum()), missing_outcome=int((~np.isfinite(R)).sum()), anchor_cells=int(R.size))
        # power, reading 2: real call layout, outcomes shuffled by whole days within year (no real link), edge planted on the calls
        res = {}
        for edge_mult in (0.0, 1.0, 1.5, 2.0):
            edge = EDGE_BP[m] * edge_mult; npass = nfail = 0; nrep = 120
            for rep in range(nrep):
                yy = list(rng.choice(TRAIN, 3, replace=False))
                sel = np.isin(ys, yy); S_, R_, ys_, wk_ = S[sel], R[sel].copy(), ys[sel], weeks[sel]
                perm = np.arange(len(ys_))
                for y in yy:
                    bl = np.where(ys_ == y)[0]; perm[bl] = bl[rng.permutation(len(bl))]
                R_ = R_[perm] + S_ * edge
                st = shuffle_stat(S_, R_, ys_, wk_, yy, 300, rng, EDGE_BP[m])
                npass += st["WORD"] == "PASS"; nfail += st["WORD"] == "FAIL"
            res["true_edge_%.1fx" % edge_mult] = dict(true_bp=round(edge, 2), PASS=round(npass / nrep, 3), FAIL=round(nfail / nrep, 3))
        # power, reading 3: plan R spread (week-clustered SE) on 3 train years, normal approximation at a true mean = the R edge
        rows = plans(D, P, rec, m, meta); kept = single_position(rows)
        r3 = {}
        if kept:
            Rv = np.array([r["R"] for r in kept]); wk = np.array([r["week"] for r in kept]); _, se4 = clustered(Rv, wk)
            se3 = se4 * math.sqrt(4 / 3); edgeR = float(np.mean([r["cost_R"] for r in kept]))
            r3 = dict(entered_single_position=len(kept), per_year={y: sum(r["y"] == y for r in kept) for y in TRAIN}, sd_R=round(float(Rv.std()), 3),
                      se_week_3yrs=round(se3, 4), edge_R=round(edgeR, 4), hours_mean=round(float(np.mean([r["hours"] for r in kept])), 3),
                      risk_bp_median=round(float(np.median([r["risk_bp"] for r in kept])), 2),
                      power_at_edge=round(0.5 * math.erfc(-(edgeR / se3 - Z_ALPHA) / math.sqrt(2)), 3),          # P(PASS | true mean = edge)
                      power_at_2x_edge=round(0.5 * math.erfc(-(2 * edgeR / se3 - Z_ALPHA) / math.sqrt(2)), 3),
                      fail_if_true_zero=round(0.5 * math.erfc(-(edgeR / se3 - 1.96) / math.sqrt(2)), 3),          # P(hi95 < edge | true 0)
                      statuses={s: sum(r["status"] == s for r in rows) for s in sorted({r["status"] for r in rows})})
        out["by_bar"][NAME[m]] = dict(coverage=cov, calls_per_train_year=per_year, reading2_power=res, reading3_power=r3, seconds=round(time.time() - t0, 1))
        print(NAME[m], json.dumps(out["by_bar"][NAME[m]], default=float), flush=True)
    json.dump(out, open(POW, "w"), indent=1, default=float)


# ------------------------------------------------------------------ selftest of this script
def selftest():
    names = TP._selftest(); print("port fixtures: %d checks passed" % len(names))
    a = np.full((5, 390), np.nan)
    for i in range(390):
        a[:, i] = [100 + i * .01, 100 + i * .01 + .05, 100 + i * .01 - .05, 100 + i * .01 + .01, 1000]
    b = make_bar(a, 0, 5); assert b[0] == a[0, 0] and b[3] == a[3, 4] and abs(b[1] - a[1, 4]) < 1e-12 and b[4] == 5000
    assert len(slots_of(60, 390)) == 7 and slots_of(60, 390)[-1] == (360, 390) and slots_of(240, 390) == [(0, 240), (240, 390)]
    assert len(slots_of(60, 210)) == 4 and slots_of(240, 210) == [(0, 210)] and len(slots_of(5, 390)) == 78 and len(slots_of(15, 390)) == 26
    assert close_at(a, 955) == a[3, 384] and close_at(a, 571) == a[3, 0]
    D = [dict(date="2019-03-01", y="2019", half=False, a=a.copy()), dict(date="2019-03-04", y="2019", half=False, a=a.copy()),
         dict(date="2019-03-11", y="2019", half=False, a=a.copy())]
    D[1]["a"][:, 100:105] = np.nan
    S = build_series(D, 5)
    assert S.n == 78 * 3 - 1 and S.dropped == 1
    assert S.adjacent(77, 78) and not S.adjacent(78 + 19, 78 + 20) and S.seg[-1] == 1 and not S.adjacent(78 * 2 - 2, 78 * 2 - 1)
    assert S.adjacent(78 + 18, 78 + 19) and S.emin[0] == 575 and S.emin[77] == 960 and S.key[0] % 1440 == 575
    S60 = build_series(D, 60); S15 = build_series(D, 15, S60)
    assert S15.hlast[3] == 0 and S15.hlast[2] == -1 and S15.hlast[7] == 1      # 15m bar ending 10:30 sees the 1h bar ending 10:30
    assert elapsed_trading_minutes(dt.date(2019, 3, 1).toordinal(), 975, dt.date(2019, 3, 4).toordinal(), 590) == 20
    # plan exits on hand-made minutes (long, entry 100.01, stop 99, T1 101, T2 102)
    def day(rows):
        x = np.full((5, 390), np.nan)
        for i in range(390):
            x[:, i] = [100, 100.2, 99.8, 100, 1]
        for i, (o, h, l, c) in rows.items():
            x[:4, i] = [o, h, l, c]
        return [dict(date="2019-03-05", y="2019", half=False, a=x), dict(date="2019-03-06", y="2019", half=False, a=x.copy())]
    Dx = day({10: (100, 102.5, 98.5, 100)})
    assert simulate_exit(Dx, 0, 5, 1, 100.01, 99, 101, 102, 0, CAP_MIN)[1] == "stop"
    Dx = day({10: (100, 101.5, 99.5, 101.2), 11: (101.2, 102.1, 99.0, 100)})
    r = simulate_exit(Dx, 0, 5, 1, 100.01, 99, 101, 102, 0, CAP_MIN); assert r[1] == "stop" and r[4] is True
    Dx = day({10: (98.5, 99.5, 98.0, 99.2)}); r = simulate_exit(Dx, 0, 5, 1, 100.01, 99, 101, 102, 0, CAP_MIN); assert r[1] == "gap-stop" and r[0] == 98.5
    Dx = day({10: (100, 102.0, 99.5, 101.8)}); r = simulate_exit(Dx, 0, 5, 1, 100.01, 99, 101, 102, 0, CAP_MIN); assert r[1] == "target2" and r[0] == 102 and r[4]
    Dx = day({}); r = simulate_exit(Dx, 0, 5, 1, 100.01, 99, 101, 102, 0, CAP_MIN); assert r[1] == "time" and r[3] == CAP_MIN and r[0] == 100
    Dx = day({}); Dx[1]["a"][:4, 0] = [98.0, 98.2, 97.9, 98.1]
    r = simulate_exit(Dx, 0, 5, 1, 100.01, 99, 101, 102, 1, CAP_MIN); assert r[1] == "gap-stop" and r[2] == 1 and r[0] == 98.0
    # shuffle machinery: a perfect link gives p at its floor; noise does not
    rng = np.random.default_rng(1); ys = np.array(["2017"] * 200); wk = np.arange(200) // 5
    Sx = rng.choice([-1, 0, 1], size=(200, 10)).astype(float); Rx = rng.normal(0, 10, (200, 10))
    st = shuffle_stat(Sx, Rx + Sx * 5, ys, wk, ["2017"], 500, rng, 1.0); assert st["p_one_sided"] < 0.01 and st["WORD"] == "PASS"
    st = shuffle_stat(Sx, Rx, ys, wk, ["2017"], 500, rng, 3.0); assert st["WORD"] != "PASS"
    print("script checks passed: bars, slots, 15:55 close, adjacency (missing bar, weekend, >4-day break), higher eligibility, elapsed minutes,"
          " plan exits (stop-first, T1 note, gap stop, T2, 15:55 time exit, overnight gap stop), shuffle")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "selftest":
        selftest()
    elif mode == "power":
        power()
    elif mode == "rehearse":
        rehearse()
    elif mode == "run":
        assert not os.path.exists(RES), "run already"
        import holdout_2021 as HO
        import rb1_train2_v1 as R1
        D = R1.load(); HO.refuse(np.array([int(x["date"].replace("-", "")) for x in D]), "twb")
        assert sorted({d["y"] for d in D}) == sorted(TRAIN + JUDGED)
        out = engine(D, TRAIN + JUDGED, "SPY")
        json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(out, indent=1, default=float))
    else:
        sys.exit("mode: selftest | power | rehearse | run")
