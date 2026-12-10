#!/usr/bin/env python3
"""Scorer for the forward paper record of the dealer-gamma rules: PREREG_2026-12-09_forward-gamma-gate-record_v3.md
(option form of v3; signals and reading of v2; gamma state, sigma and k of v1 / rb2). Paper only, nothing goes to a broker.

modes
  count                          per rule and day: signals and priced trades. Counts only: no price, no P&L is printed or saved.
  rehearse                       made-up data only (planted edge, coin x 20 seeds, guard). Writes fgr_rehearsal_v3.json / .log.
  read --rule A|U|B [--at 400]   the judged reading. Refuses below 400 (or 800) priced trades and refuses a second reading
                                 of the same rule and threshold (once-only marker fgr_v3/fgr_v3_read_<rule>_<at>.json).
train2: cd ~/mm/ag_work && ~/mm/venv/bin/python -I -B -W ignore fgr_score_v3.py count
Forward inputs (read-only): ~/mm/gex_live/rec/optsnap2/<date>_SPY_snap.csv, <date>_SPY_1m.csv, SPY_daily.csv (opt_snap_recorder_v2.py);
GEX ~/mm/gex_live/rec/optsnap/DIX.csv (owner's hand download); VIX the Cboe public VIX_History.csv (fetched at scoring time, dated copy kept).
[fill] choices (not fixed by the PREREGs) are marked [fill] below and listed in the PREREG's "Scorer and rehearsal" section.
"""
import argparse, datetime as dt, glob, json, os, shutil, sys, urllib.request
from collections import Counter
import numpy as np, pandas as pd
from scipy import stats
from scipy.special import ndtr

HERE = os.path.dirname(os.path.abspath(__file__))
REC = os.path.expanduser("~/mm/gex_live/rec")
STORE = os.path.join(HERE, "fgr_v3")
VIX_URL = "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv"
FIRST_DAY = "2026-12-09"                                   # first v2-recorder session = start of the forward record
RULES = ("A", "U", "B", "A_own", "U_own", "B_own")
OWN_STATE = os.path.join(REC, "own_gamma", "state.csv")          # own_gamma_v1.py build (PREREG_2026-12-10_own-dealer-gamma-state_v1.md)
# numbers written in the PREREGs (v1 shared definitions = rb2; v2 reading; v3 option form)
ADV_N, MED_N, RV_N, K_MULT, VIX_RV_CAP = 20, 126, 20, 0.75, 1.15
DELTA_T, COMM, FAIL_EDGE, THRESHOLDS = 0.70, 0.013, 0.02, (400, 800)
ALPHA = {"A": 0.05 / 3, "U": 0.05 / 3, "B": 0.05 / 3, "A_own": 0.05 / 6, "U_own": 0.05 / 6, "B_own": 0.05 / 6}
PATIENT, N_SHUFFLE, SHUFFLE_SEED = 0.45, 2000, 20261209
SLOTS = ["10:30", "11:30", "12:30", "13:30", "14:30", "15:30", "15:55"]; SLOTS_HALF = ["10:30", "11:30", "12:30", "12:55"]
HALF = {"2026-11-27", "2026-12-24", "2027-11-26", "2027-12-24"}          # as opt_snap_recorder_v2.py
FORMS = {"J": "judged: next expiry after today, |delta| nearest 0.70, ask in / bid out",
         "E2": "shown: 2nd expiry after today, 0.70 delta", "E3": "shown: 3rd expiry after today, 0.70 delta",
         "ITM0": "shown: v2 form, same-day expiry, one strike in the money (call <= S-1, put >= S+1)",
         "P": "shown: judged contract, patient fill (each leg 45% of the half spread from mid)",
         "J_1030_1130": "shown: judged form, 10:30 and 11:30 decisions only"}


class Refused(Exception):
    pass


def slot_min(s):
    h, m = s.split(":"); return int(h) * 60 + int(m)


def kthr(sh, T):                                           # rb3 kthr, T = decision minute from midnight
    return K_MULT * np.sqrt(0.5 + 0.5 * (T - 570) / 390) * sh


# ---------------------------------------------------------------- inputs
def read_gex(path):
    G = pd.read_csv(path, usecols=["date", "gex"]).dropna()
    G["date"] = G.date.astype(str).str[:10]; G = G.sort_values("date").drop_duplicates("date", keep="last")
    return G.date.to_numpy(), G.gex.to_numpy(float)


def read_vix(path):
    v = pd.read_csv(path); v.columns = [c.strip().upper() for c in v.columns]
    d = pd.to_datetime(v["DATE"], format="%m/%d/%Y").dt.strftime("%Y-%m-%d").to_numpy()
    s = pd.Series(v["CLOSE"].astype(float).to_numpy(), index=d); s = s[~s.index.duplicated(keep="last")].sort_index()
    return s.index.to_numpy(), s.to_numpy()


def read_daily(path):
    k = pd.read_csv(path); k["d"] = k.time_key.astype(str).str[:10]; k = k.drop_duplicates("d", keep="last").sort_values("d")
    return k.d.to_numpy(), k.close.to_numpy(float), k.volume.to_numpy(float)


def daystate(dates, close, vol, gd, gv, vd, vv):
    """rb2 / rb3 `daystate`, rewritten on daily bars. Forward differences: dollar volume = daily close x volume (v1 text) instead of the
    sum of 1-minute close x volume; the daily return is close-to-close of the (moomoo forward-adjusted) daily bars instead of the last
    regular-session minute against B_prev_close; VIX(d-1) = the Cboe close of the latest date before d instead of L4_vix_prev."""
    dv = close * vol; lr = np.full(len(dates), np.nan); lr[1:] = np.log(close[1:] / close[:-1])
    gh, S = [], {}
    for j, d in enumerate(dates):
        prev = list(range(max(0, j - ADV_N), j)); adv = float(np.mean(dv[prev])) if len(prev) == ADV_N else np.nan
        k = int(np.searchsorted(gd, d)) - 1; gex = gv[k] if k >= 0 else np.nan            # latest GEX row strictly before d (rb2)
        gn = gex / adv if np.isfinite(adv) and adv > 0 else np.nan
        med = float(np.median(gh[-MED_N:])) if len(gh) >= MED_N else np.nan
        r = lr[prev]; r = r[np.isfinite(r)]; rv = float(np.std(r, ddof=1) * np.sqrt(252)) if len(r) == RV_N else np.nan
        i = int(np.searchsorted(vd, d)) - 1; v = vv[i] if i >= 0 else np.nan
        sh = min(v / 100, VIX_RV_CAP * rv) / np.sqrt(252) if np.isfinite(v) and np.isfinite(rv) else np.nan
        S[d] = dict(prev_day=dates[j - 1] if j else None, gex_date=gd[k] if k >= 0 else None, vix_date=vd[i] if i >= 0 else None,
                    low=(bool(gn <= med) if np.isfinite(gn) and np.isfinite(med) else None), sh=float(sh))
        if np.isfinite(gn): gh.append(gn)
    return S


def load_states(src):
    gd, gv = read_gex(src["dix"]); vd, vv = read_vix(src["vix"]); files = []
    for p in src["daily"]:
        dts, c, v = read_daily(p); files.append((dts[-1], daystate(dts, c, v, gd, gv, vd, vv)))
    return sorted(files, key=lambda x: x[0])


def state_for(files, d):
    # [fill] SPY_daily.csv is rewritten each day with a 400-day window, so `count` keeps dated copies; day d takes its state from the
    # earliest-ending copy that holds d with a computable state (least later dividend adjustment).
    for _, S in files:
        if d in S and S[d]["low"] is not None and np.isfinite(S[d]["sh"]): return S[d]
    for _, S in files:
        if d in S: return S[d]
    return None


def read_snap(path):
    """{slot: dict(spy, code={code: rec}, et={(expiry, type): [rec]})}; rec = (code, expiry, type, strike, bid, ask, delta)."""
    t = pd.read_csv(path, dtype={"slot": str, "expiry": str, "type": str, "code": str})
    for c in ("spy", "strike", "bid", "ask", "delta"): t[c] = pd.to_numeric(t[c], errors="coerce")
    G = {}
    for r in zip(t.slot, t.spy, t.code, t.expiry.str[:10], t.type, t.strike, t.bid, t.ask, t.delta):
        g = G.setdefault(r[0], dict(spy=float(r[1]), code={}, et={})); rec = r[2:]
        g["code"][rec[0]] = rec                                  # a repeated code keeps the last row
    for g in G.values():
        for rec in g["code"].values(): g["et"].setdefault((rec[1], rec[2]), []).append(rec)
    return G


def prev_close_1m(path, d):
    # [fill] previous close = `last_close` of the day's first stored 1-minute bar (moomoo's previous close as of that day, from the
    # file written that evening, so later dividend adjustments never reach it). On an ex-dividend day this carries the dividend cut
    # (the v2 fix) if moomoo's forward adjustment includes cash dividends; the first ex-date in the record will show it.
    k = pd.read_csv(path)
    if not len(k) or str(k.time_key.iloc[0])[:10] != d: return np.nan
    return float(k.last_close.iloc[0])


# ---------------------------------------------------------------- trades
CODE, EXP, TYPE, STRIKE, BID, ASK, DELTA = range(7)


def pick_delta(e, exp, right, S):
    if exp is None: return None
    c = [r for r in e["et"].get((exp, right), []) if np.isfinite(r[DELTA]) and r[DELTA] != 0]
    if not c: return None
    # |delta| nearest 0.70; [fill] a tie goes to the strike nearer the money
    return min(c, key=lambda r: (round(abs(abs(r[DELTA]) - DELTA_T), 9), abs(r[STRIKE] - S)))


def pick_itm1(e, d, right, S):                             # gmt ITM1 on the same-day expiry
    c = [r for r in e["et"].get((d, right), []) if (r[STRIKE] <= S - 1 if right == "CALL" else r[STRIKE] >= S + 1)]
    if not c: return None
    return max(c, key=lambda r: r[STRIKE]) if right == "CALL" else min(c, key=lambda r: r[STRIKE])


def edge_value(x, con, intr):
    """[fill] exit value when the contract left the exit snapshot's strike window (deeper in the money than its deepest strike): the
    deepest quoted strike's bid plus the extra moneyness times the bid slope of the two deepest strikes (convexity makes this a lower
    bound), never below intrinsic value."""
    c = sorted([r for r in x["et"].get((con[EXP], con[TYPE]), []) if np.isfinite(r[BID]) and r[BID] > 0], key=lambda r: r[STRIKE])
    if len(c) < 2: return intr
    if con[TYPE] == "CALL":
        k1, k2 = c[0], c[1]
        if con[STRIKE] >= k1[STRIKE]: return intr
        sl = min(1.0, max(0.0, (k1[BID] - k2[BID]) / (k2[STRIKE] - k1[STRIKE]))); est = k1[BID] + (k1[STRIKE] - con[STRIKE]) * sl
    else:
        k1, k2 = c[-1], c[-2]
        if con[STRIKE] <= k1[STRIKE]: return intr
        sl = min(1.0, max(0.0, (k1[BID] - k2[BID]) / (k1[STRIKE] - k2[STRIKE]))); est = k1[BID] + (con[STRIKE] - k1[STRIKE]) * sl
    return max(intr, est)


def leg(rule, d, slot, side, form, con, e_spy, x):
    r = dict(rule=rule, date=d, slot=slot, side=side, form=form, e_spy=e_spy, x_spy=x["spy"] if x is not None else np.nan,
             priced=False, why="", xkind="")
    if con is None: r["why"] = "no contract"; return r
    K = float(con[STRIKE]); right = con[TYPE]
    r.update(code=con[CODE], K=K, right=right, ask=float(con[ASK]), bid=float(con[BID]) if np.isfinite(con[BID]) else np.nan)
    if not (np.isfinite(con[ASK]) and con[ASK] > 0): r["why"] = "no ask at entry"; return r
    if x is None: r["why"] = "no exit snapshot"; return r
    xs = r["x_spy"]; intr = max(0.0, xs - K) if right == "CALL" else max(0.0, K - xs)
    h = x["code"].get(con[CODE])
    if h is not None and np.isfinite(h[BID]) and h[BID] > 0:
        r.update(x_bid=float(h[BID]), x_ask=float(h[ASK]), xkind="bid")
    elif h is None:
        v = edge_value(x, con, intr); r.update(x_bid=v, x_ask=v, xkind="contract left the window: edge-strike lower bound")
    else:
        # [fill] contract quoted with no bid: exit at intrinsic value from the exit snapshot's SPY price (a floor for an American option)
        r.update(x_bid=intr, x_ask=intr, xkind="no bid: intrinsic")
    r["priced"] = True
    return r


def day_rows(d, snap, pc, sh, low, own, half):
    """low: v3 SqueezeMetrics state (True LOW / False HIGH / None not available); own: own_gamma state "NEG" / "POS" / None."""
    sched = SLOTS_HALF if half else SLOTS
    G = snap
    rows, grid, miss = [], [], Counter()
    for T_s, X_s in zip(sched[:-1], sched[1:]):
        e, x = G.get(T_s), G.get(X_s)
        if e is None: miss["no entry snapshot"] += 1; continue
        S = e["spy"]; T = slot_min(T_s); m = S / pc - 1; k = kthr(sh, T)
        exps = sorted({k_[0] for k_ in e["et"] if k_[0] > d}); ex = lambda i: exps[i] if len(exps) > i else None
        grid.append(leg("*", d, T_s, 1, "J", pick_delta(e, ex(0), "CALL", S), S, x))
        fires = {}
        for tag, lo_, hi_ in (("", low is True, low is False), ("_own", own == "NEG", own == "POS")):
            if lo_ and abs(m) >= k and m != 0: fires["A" + tag] = 1 if m > 0 else -1    # A FOLLOW (LOW / NEG)
            if lo_ and m >= k and m != 0: fires["U" + tag] = 1                          # U FOLLOW UP ONLY (LOW / NEG)
            if hi_ and m <= -k and m != 0: fires["B" + tag] = 1                         # B BOUNCE (HIGH / POS)
        for rule, side in fires.items():
            right = "CALL" if side > 0 else "PUT"
            for form, con in (("J", pick_delta(e, ex(0), right, S)), ("E2", pick_delta(e, ex(1), right, S)),
                              ("E3", pick_delta(e, ex(2), right, S)), ("ITM0", pick_itm1(e, d, right, S)),
                              ("BC", pick_delta(e, ex(0), "CALL", S))):
                rows.append(leg(rule, d, T_s, side, form, con, S, x))
    return rows, grid, miss


def read_own(path):
    if not path or not os.path.exists(path): return {}
    o = pd.read_csv(path, dtype={"date": str, "state": str})
    return {d[:10]: v for d, v in zip(o.date, o.state) if v in ("NEG", "POS")}


def build(src):
    if "_built" in src: return src["_built"]
    files = load_states(src); snapd = src["snapd"]; first = src["first_day"]
    snaps = {os.path.basename(p)[:10]: p for p in glob.glob(os.path.join(snapd, "*_SPY_snap.csv"))}
    snaps = {d: p for d, p in snaps.items() if d >= first}
    days = sorted(set(snaps) | {d for _, S in files for d in S if d >= first})
    rows, grid, status, miss = [], [], {}, Counter(); own_st = read_own(src.get("own_state")); fam = {}
    for d in days:
        st = state_for(files, d); m1 = os.path.join(snapd, f"{d}_SPY_1m.csv")
        if d not in snaps: status[d] = "no snapshot file"; continue
        if not os.path.exists(m1): status[d] = "no 1-minute file"; continue
        pc = prev_close_1m(m1, d)
        if not np.isfinite(pc): status[d] = "no previous close in the 1-minute file"; continue
        if st is None: status[d] = "day not in the daily bars"; continue
        # [fill] the GEX row and the VIX close used for day d must be dated the previous trading day (else the day waits)
        if st["vix_date"] != st["prev_day"]: status[d] = "VIX close for the previous trading day missing"; continue
        if not np.isfinite(st["sh"]): status[d] = "sigma not computable"; continue
        low = st["low"] if st["gex_date"] == st["prev_day"] else None
        own = own_st.get(d)
        fam[d] = dict(v3="LOW" if low else "HIGH" if low is False else ("GEX row for the previous trading day missing" if st["gex_date"] != st["prev_day"]
                      else "gamma state not computable"), own=own or "own state row missing")
        if low is None and own is None: status[d] = "no gamma state (v3 or own)"; continue
        snap = read_snap(snaps[d]); half = d in src["half"] or "12:55" in snap
        r, g, mi = day_rows(d, snap, pc, st["sh"], low, own, half); rows += r; grid += g; miss.update(mi); status[d] = "scored"
    cols = ["rule", "date", "slot", "side", "form", "e_spy", "x_spy", "priced", "why", "xkind", "code", "K", "right", "ask", "bid", "x_bid", "x_ask"]
    R = pd.DataFrame(rows, columns=cols); Gd = pd.DataFrame(grid, columns=cols)
    src["_built"] = (R, Gd, status, miss, {d: snaps[d] for d in snaps}, fam)
    return src["_built"]


# ---------------------------------------------------------------- count (no prices, no P&L)
def count(src):
    R, Gd, status, miss, snaps, fam = build(src)
    J = R[R.form == "J"]; by_day = {}
    for d, s in status.items():
        row = dict(status=s, **({"state_v3": fam[d]["v3"], "state_own": fam[d]["own"]} if d in fam else {}))
        if s == "scored":
            for rule in RULES:
                x = J[(J.rule == rule) & (J.date == d)]; row[rule] = dict(signals=int(len(x)), priced=int(x.priced.sum()))
        by_day[d] = row
    tot = {rule: dict(signals=int((J.rule == rule).sum()), priced=int(((J.rule == rule) & J.priced).sum()),
                      not_priced=dict(Counter(J[(J.rule == rule) & ~J.priced].why)),
                      exits_not_at_bid=int(((J.rule == rule) & J.priced & (J.xkind != "bid")).sum())) for rule in RULES}
    return dict(days_recorded=len(snaps), days_scored=sum(v == "scored" for v in status.values()),
                days_not_scored=dict(Counter(v for v in status.values() if v != "scored")), slots_missing=dict(miss),
                totals=tot, by_day=by_day)


# ---------------------------------------------------------------- reading
def add_pnl(X, patient=False):
    X = X.copy()
    if patient:
        q = (X.bid > 0) & (X.ask > X.bid); qx = (X.x_bid > 0) & (X.x_ask > X.x_bid)
        ent = np.where(q, (X.bid + X.ask) / 2 + PATIENT * (X.ask - X.bid) / 2, X.ask)
        ext = np.where(qx, (X.x_bid + X.x_ask) / 2 - PATIENT * (X.x_ask - X.x_bid) / 2, X.x_bid)
    else:
        ent, ext = X.ask.to_numpy(float), X.x_bid.to_numpy(float)
    X["pnl"] = (ext - ent - COMM) / ent
    return X


def cellstat(X):
    """Mean per trade, standard error clustered by day (gmt cellstat), one-sided p and 95% range from Student t with days-1 df [fill]."""
    if len(X) == 0: return dict(n=0)
    g = X.groupby("date").pnl.agg(["sum", "size"]); N = int(g["size"].sum()); m = float(g["sum"].sum() / N); D = len(g)
    se = float(np.sqrt(D / (D - 1) * ((g["sum"] - m * g["size"]) ** 2).sum()) / N) if D > 1 else np.nan
    out = dict(n=N, days=D, mean_pct=round(m * 100, 3), median_pct=round(float(X.pnl.median()) * 100, 3),
               win_pct=round(float((X.pnl > 0).mean()) * 100, 1), _m=m)
    if np.isfinite(se) and se > 0:
        t = m / se; q = stats.t.ppf(0.975, D - 1)
        out.update(se_pct=round(se * 100, 3), t=round(t, 3), p_one_sided=float(stats.t.sf(t, D - 1)),
                   ci95_pct=[round((m - q * se) * 100, 3), round((m + q * se) * 100, 3)], _lo=m - q * se, _hi=m + q * se, _p=float(stats.t.sf(t, D - 1)))
    return out


def clean(c):
    return {k: v for k, v in c.items() if not k.startswith("_")}


def verdict(c, base, alpha):
    if not c.get("n") or "_p" not in c: return "NOT RESOLVED", False, False
    passed = c["_m"] > 0 and c["_p"] <= alpha and base.get("n", 0) > 0 and c["_m"] > base["_m"]
    failed = c["_hi"] < FAIL_EDGE
    if passed and failed: return "BOTH TESTS MET (above 0 with p <= alpha and above baseline, but whole 95% range below +2%): owner decides", True, True
    return ("PASS" if passed else "FAIL" if failed else "NOT RESOLVED"), passed, failed


def direction(J, Gw, shuffle=True):
    """Shown: hit rate and mean signed SPY move (bp) from entry to exit snapshot, against a day-shuffle of the recorded days."""
    J = J[np.isfinite(J.x_spy)]; Gw = Gw[np.isfinite(Gw.x_spy)]
    if not len(J): return dict(n=0)
    mv = J.side * (J.x_spy / J.e_spy - 1) * 1e4; out = dict(n=int(len(J)), hit_pct=round(float((mv > 0).mean()) * 100, 1), mean_bp=round(float(mv.mean()), 2))
    if not shuffle: return out
    days = sorted(Gw.date.unique()); di = {d: i for i, d in enumerate(days)}; si = {s: i for i, s in enumerate(SLOTS[:-1])}
    M = np.full((len(days), len(si)), np.nan)
    for r in Gw.itertuples(): M[di[r.date], si[r.slot]] = (r.x_spy / r.e_spy - 1) * 1e4
    a = np.array([di.get(d, -1) for d in J.date]); b = np.array([si[s] for s in J.slot]); sd = J.side.to_numpy(float); ok = a >= 0
    rng = np.random.default_rng(SHUFFLE_SEED); null = np.empty(N_SHUFFLE)
    for i in range(N_SHUFFLE):
        p = rng.permutation(len(days)); null[i] = np.nanmean(sd[ok] * M[p[a[ok]], b[ok]])
    out.update(shuffle_mean_bp=round(float(np.mean(null)), 2), shuffle_p_one_sided=round(float((1 + (null >= out["mean_bp"]).sum()) / (1 + N_SHUFFLE)), 4))
    return out


def reading(src, rule, at):
    if rule not in RULES: raise Refused(f"unknown rule {rule}")
    if at not in THRESHOLDS: raise Refused(f"reading only at {THRESHOLDS}")
    os.makedirs(src["store"], exist_ok=True); marker = os.path.join(src["store"], f"fgr_v3_read_{rule}_{at}.json")
    if os.path.exists(marker): raise Refused(f"rule {rule} already read at {at}: {marker}")
    R, Gd, status, miss, snaps, fam = build(src)
    Jall = R[(R.rule == rule) & (R.form == "J")]; Jp = Jall[Jall.priced]
    if len(Jp) < at: raise Refused(f"rule {rule} has {len(Jp)} priced trades, fewer than {at}")
    cum = Jp.groupby("date").size().cumsum(); through = cum.index[int(np.argmax(cum.to_numpy() >= at))]
    W = R[(R.rule == rule) & (R.date <= through)]; Gw = Gd[Gd.date <= through]
    f = lambda form: add_pnl(W[(W.form == form) & W.priced])
    J = f("J"); fire_days = set(W[W.form == "J"].date)
    BC = f("BC"); BG = add_pnl(Gw[Gw.priced & Gw.date.isin(fire_days)]); BGall = add_pnl(Gw[Gw.priced])
    # [fill] baseline: A = the 0.70-delta next-expiry call at the same snapshots (v3 text). For U and B the signal option IS that call, so
    # "the same snapshots" would compare the rule with itself; their baseline is the same call at every decision snapshot of ALL scored days
    # up to the reading day (always-call). Not "every snapshot of the fire days": signals cluster within a day, so that set is mostly the
    # rule's own trades (rehearsal: a planted +13% U edge had a +13% fire-day baseline). All three baselines are shown for every rule.
    base = BC if rule in ("A", "A_own") else BGall
    cj, cb = cellstat(J), cellstat(base); word, passed, failed = verdict(cj, cb, ALPHA[rule])
    out = dict(prereg="PREREG_2026-12-09_forward-gamma-gate-record_v3.md" + ("" if rule in ("A", "U", "B") else " + PREREG_2026-12-10_own-dealer-gamma-state_v1.md"),
               rule=rule, at=at, through_day=through,
               read_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), WORD=word,
               judged=dict(form=FORMS["J"], **clean(cj)),
               baseline=dict(form="call at the same snapshots" if rule in ("A", "A_own") else "call at every decision snapshot of all scored days", **clean(cb)),
               shown_baselines=dict(call_same_snapshots=clean(cellstat(BC)), call_every_snapshot_fire_days=clean(cellstat(BG)),
                                    call_every_snapshot_all_scored_days=clean(cellstat(BGall))),
               shown_forms={"E2": clean(cellstat(f("E2"))), "E3": clean(cellstat(f("E3"))), "ITM0": clean(cellstat(f("ITM0"))),
                            "P": clean(cellstat(add_pnl(W[(W.form == "J") & W.priced], patient=True))),
                            "J_1030_1130": clean(cellstat(J[J.slot.isin(["10:30", "11:30"])]))},
               forms=FORMS, signals=int(len(W[W.form == "J"])), priced=int(len(J)),
               not_priced=dict(Counter(W[(W.form == "J") & ~W.priced].why)), exits_not_at_bid=dict(Counter(J[J.xkind != "bid"].xkind)),
               by_hour={s: clean(cellstat(g)) for s, g in J.groupby("slot")}, by_month={m: clean(cellstat(g)) for m, g in J.groupby(J.date.str[:7])},
               direction=direction(W[W.form == "J"], Gw),
               direction_by_hour={s: direction(g, Gw, False) for s, g in W[W.form == "J"].groupby("slot")},
               direction_by_month={m: direction(g, Gw, False) for m, g in W[W.form == "J"].groupby(W[W.form == "J"].date.str[:7])},
               alpha=ALPHA[rule], rules=dict(PASS=f"mean > 0, one-sided day-clustered p <= {ALPHA[rule]:.5f}, mean above baseline", FAIL="whole 95% range below +2% a trade",
                          other="NOT RESOLVED"))
    fd = os.open(marker, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)          # once-only
    with os.fdopen(fd, "w") as fh: json.dump(out, fh, indent=1, default=float)
    os.chmod(marker, 0o444)
    return out


# ---------------------------------------------------------------- real-data sources
def fetch_vix(store):
    os.makedirs(store, exist_ok=True); p = os.path.join(store, f"VIX_History_cboe_{dt.datetime.now(dt.timezone.utc):%Y-%m-%d}.csv")
    if not os.path.exists(p):
        req = urllib.request.Request(VIX_URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r: data = r.read()
        open(p, "wb").write(data)
    return p


def build_own_state():
    """PREREG_2026-12-10_own-dealer-gamma-state_v1.md: state.csv is rebuilt before each count or reading (reads no outcome)."""
    import subprocess
    r = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "own_gamma_v1.py"), "build"], capture_output=True, text=True, timeout=600)
    if r.returncode != 0: raise Refused(f"own_gamma_v1.py build failed: {r.stderr[-500:]}")


def real_src(vix=None):
    build_own_state(); os.makedirs(STORE, exist_ok=True); snapd = os.path.join(REC, "optsnap2"); live = os.path.join(snapd, "SPY_daily.csv")
    last = read_daily(live)[0][-1]; arch = os.path.join(STORE, f"SPY_daily_{last}.csv")
    if not os.path.exists(arch): shutil.copy2(live, arch)
    return dict(snapd=snapd, daily=sorted(glob.glob(os.path.join(STORE, "SPY_daily_*.csv"))), dix=os.path.join(REC, "optsnap", "DIX.csv"),
                vix=vix or fetch_vix(STORE), first_day=FIRST_DAY, half=HALF, store=STORE, own_state=OWN_STATE)


# ---------------------------------------------------------------- rehearsal (made-up data only)
def _bs(S, K, V, call):
    sv = np.sqrt(V); d1 = (np.log(S / K) + V / 2) / sv; d2 = d1 - sv; c = S * ndtr(d1) - K * ndtr(d2)
    return np.where(call, c, c - S + K), np.where(call, ndtr(d1), ndtr(d1) - 1), np.exp(-d1 ** 2 / 2) / np.sqrt(2 * np.pi) / (S * sv)


def gen(root, seed, drift=0.0, plant="v3", spread=True, need=430, max_fwd=1500, nhist=170):
    """Synthetic record in the recorder's file formats. SPY: overnight gap (20% of day variance) + 390 one-minute steps; options priced
    Black-Scholes at zero rate with the true remaining variance, so mid prices are martingales without a drift (a fair coin).
    drift: planted log move per hour in the signal direction after each firing decision of the planted family: plant="v3" (A/U: side of
    m on LOW days; B: up on HIGH days) or plant="own" (the same on the made-up own state: NEG for A_own/U_own, POS for B_own).
    Made-up own state (rec/own_gamma/state.csv rows): NEG / POS at random each day, independent of LOW / HIGH; one day has no row.
    The generator computes the gamma state and the signals with its OWN code (independent of daystate/day_rows) for the parity check."""
    rng = np.random.default_rng(seed); snapd = os.path.join(root, "optsnap2"); os.makedirs(snapd, exist_ok=True)
    cal = pd.bdate_range("2031-01-02", periods=nhist + max_fwd + 5).strftime("%Y-%m-%d").tolist()
    first = cal[nhist]; half = {cal[nhist + 10]}; drop = {cal[nhist + 5]: "13:30"}; no_own = cal[nhist + 7]; own_rows = []
    C, V, GX, VX, gnh, daily = [], [], [], [], [], []; ar = 0.0; S0 = 600.0; fires = Counter(); gstate, gfire = {}, set()
    for j, d in enumerate(cal):
        ar = 0.97 * ar + np.sqrt(1 - 0.97 ** 2) * rng.normal(); sa = 0.15 * np.exp(0.3 * ar); sd = sa / np.sqrt(252)
        hd = d in half; nmin = 210 if hd else 390; cm = 780 if hd else 960; sched = SLOTS_HALF if hd else SLOTS
        fwd = j >= nhist; pc = C[-1] if C else S0
        low = sh = None
        if j >= 21:                                             # own state (rb2 formulas, independent code)
            cc, vv_ = np.array(C), np.array(V); adv = float(np.mean(cc[j - 20:j] * vv_[j - 20:j])); gn = GX[j - 1] / adv
            med = float(np.median(gnh[-126:])) if len(gnh) >= 126 else np.nan
            rv = float(np.std(np.log(cc[j - 20:j] / cc[j - 21:j - 1]), ddof=1) * np.sqrt(252)); sh = min(VX[j - 1] / 100, 1.15 * rv) / np.sqrt(252)
            low = bool(gn <= med) if np.isfinite(med) else None
        elif j >= 20:
            cc, vv_ = np.array(C), np.array(V); gn = GX[j - 1] / float(np.mean(cc[j - 20:j] * vv_[j - 20:j]))
        else:
            gn = np.nan
        own = ("NEG" if rng.random() < 0.5 else "POS") if fwd else None
        if fwd and d != no_own: own_rows.append([d, f"{d} 09:40:05", own])
        if d == no_own: own = None
        if fwd: gstate[d] = (low, sh, own)
        o = pc * np.exp(rng.normal(0, np.sqrt(0.2) * sd)); inc = rng.normal(0, np.sqrt(0.8 / 390) * sd, nmin)
        lp = np.empty(nmin); base = np.log(o); start = 0; dirn = 0.0; mu = drift / 60
        for s in sched + ["END"]:
            b = nmin - 1 if s == "END" else slot_min(s) - 571
            lp[start:b + 1] = base + np.cumsum(inc[start:b + 1] + dirn * mu); base = lp[b]; start = b + 1; dirn = 0.0
            if s == "END" or not fwd or s == sched[-1] or low is None or drop.get(d) == s: continue
            m = np.exp(lp[b]) / pc - 1; k = kthr(sh, slot_min(s))
            for tag, lo_, hi_ in (("", low is True, low is False), ("_own", own == "NEG", own == "POS")):
                pl = (tag == "") == (plant == "v3")
                if lo_ and abs(m) >= k: fires["A" + tag] += 1; gfire.add(("A" + tag, d, s)); dirn = np.sign(m) if pl else dirn
                if lo_ and m >= k: fires["U" + tag] += 1; gfire.add(("U" + tag, d, s))
                if hi_ and m <= -k: fires["B" + tag] += 1; gfire.add(("B" + tag, d, s)); dirn = 1.0 if pl else dirn
        cl = np.exp(lp); op = np.r_[o, cl[:-1]]; mv = np.round(rng.lognormal(np.log(7e7 / 390), 0.3, nmin))
        if fwd:
            parts = []
            for s in sched:
                if drop.get(d) == s: continue
                T = slot_min(s); S = float(cl[T - 571]); k0 = round(S)
                for q, e in enumerate(cal[j:j + 4]):
                    w = 6 if q == 0 else 8; Ks = np.arange(k0 - w, k0 + w + 1, dtype=float); Vr = (cm - T) / 390 * 0.8 * sd ** 2 + q * sd ** 2
                    for call in (True, False):
                        mid, de, ga = _bs(S, Ks, Vr, call)
                        if spread:
                            sp = np.clip(np.round(0.008 * mid, 2), 0.01, 0.15)
                            bid = np.maximum(0, np.floor((mid - sp / 2) * 100) / 100); ask = np.ceil((mid + sp / 2) * 100) / 100
                        else:
                            bid = ask = mid
                        parts.append(pd.DataFrame(dict(recv_ny=f"{d} {s}:0{int(rng.integers(0, 6))}", slot=s, spy=S,
                                                       code=[f"US.SPY{e[2:4]}{e[5:7]}{e[8:10]}{'C' if call else 'P'}{int(K * 1000)}" for K in Ks],
                                                       expiry=e, type="CALL" if call else "PUT", strike=Ks, bid=bid, ask=ask, last=mid, delta=de, iv=sa,
                                                       gamma=ga, oi=rng.integers(100, 50000, len(Ks)))))
            pd.concat(parts, ignore_index=True).to_csv(os.path.join(snapd, f"{d}_SPY_snap.csv"), index=False)
            tk = [f"{d} {(571 + i) // 60:02d}:{(571 + i) % 60:02d}:00" for i in range(nmin)]
            lc = np.r_[pc, cl[:-1]]
            pd.DataFrame(dict(code="US.SPY", name="SPDR S&P 500 ETF", time_key=tk, open=op, close=cl, high=np.maximum(op, cl) * 1.0002, low=np.minimum(op, cl) * 0.9998,
                              pe_ratio=0.0, turnover_rate=0.0, volume=mv.round(), turnover=mv * cl, change_rate=(cl / lc - 1) * 100, last_close=lc)).to_csv(
                os.path.join(snapd, f"{d}_SPY_1m.csv"), index=False)
        C.append(float(cl[-1])); V.append(float(mv.sum())); GX.append(float(3e9 * np.exp(0.6 * rng.normal()))); VX.append(100 * sa * 0.85)
        daily.append([d, o, cl[-1], cl.max(), cl.min(), V[-1], pc])
        if np.isfinite(gn): gnh.append(gn)
        if fwd and (all(fires[r] >= need for r in RULES) or j - nhist + 1 >= max_fwd): break
    D = pd.DataFrame(daily, columns=["d", "open", "close", "high", "low", "volume", "last_close"])
    pd.DataFrame(dict(code="US.SPY", name="SPDR S&P 500 ETF", time_key=D.d + " 00:00:00", open=D.open, close=D.close, high=D.high, low=D.low,
                      pe_ratio=0.0, turnover_rate=0.0, volume=D.volume.round(), turnover=D.volume * D.close, change_rate=(D.close / D.last_close - 1) * 100,
                      last_close=D.last_close)).to_csv(os.path.join(snapd, "SPY_daily.csv"), index=False)
    pd.DataFrame(dict(date=D.d, price=D.close * 10, dix=0.45, gex=GX[:len(D)])).to_csv(os.path.join(root, "DIX.csv"), index=False)
    dd = pd.to_datetime(D.d).dt.strftime("%m/%d/%Y"); vx = VX[:len(D)]
    pd.DataFrame(dict(DATE=dd, OPEN=vx, HIGH=vx, LOW=vx, CLOSE=vx)).to_csv(os.path.join(root, "VIX_History.csv"), index=False)
    os.makedirs(os.path.join(root, "own_gamma"), exist_ok=True)
    pd.DataFrame(own_rows, columns=["date", "snap", "state"]).to_csv(os.path.join(root, "own_gamma", "state.csv"), index=False)
    src = dict(snapd=snapd, daily=[os.path.join(snapd, "SPY_daily.csv")], dix=os.path.join(root, "DIX.csv"), vix=os.path.join(root, "VIX_History.csv"),
               first_day=first, half=half, store=os.path.join(root, "store"), own_state=os.path.join(root, "own_gamma", "state.csv"))
    return src, dict(gstate=gstate, gfire=gfire, fires=dict(fires), fwd_days=len(D) - nhist, half=sorted(half), drop=drop)


def parity(src, g):
    """Scorer's state and signals against the generator's own independent computation."""
    R, Gd, status, miss, snaps, fam = build(src)
    files = load_states(src); own = read_own(src["own_state"])
    bad_state = [d for d, (lo, sh, ow) in g["gstate"].items() if status.get(d) == "scored" and (
        state_for(files, d)["low"] != lo or abs(state_for(files, d)["sh"] - sh) > 1e-12 * max(1, abs(sh)) or own.get(d) != ow)]
    sc = set(zip(R[R.form == "J"].rule, R[R.form == "J"].date, R[R.form == "J"].slot))
    gf = {t for t in g["gfire"] if status.get(t[1]) == "scored"}
    return dict(state_mismatch_days=len(bad_state), signals_scorer=len(sc), signals_generator=len(gf), signal_mismatch=len(sc ^ gf))


def _one(job):
    """One made-up record: generate, parity check, count, read every rule at 400. Runs in a worker process."""
    tmp, tag, seed, kw, keep = job
    root = os.path.join(tmp, f"{tag}_{seed}"); src, g = gen(root, seed, **kw); par = parity(src, g); cnt = count(src); res = {}
    for rule in RULES:
        try:
            r = reading(src, rule, 400); res[rule] = dict(WORD=r["WORD"], mean_pct=r["judged"].get("mean_pct"), t=r["judged"].get("t"),
                                                           p=r["judged"].get("p_one_sided"), ci95=r["judged"].get("ci95_pct"), n=r["judged"]["n"],
                                                           days=r["judged"].get("days"), baseline_pct=r["baseline"].get("mean_pct"),
                                                           exits_not_at_bid=r["exits_not_at_bid"], P_pct=r["shown_forms"]["P"].get("mean_pct"),
                                                           ITM0_pct=r["shown_forms"]["ITM0"].get("mean_pct"), dir_hit=r["direction"].get("hit_pct"),
                                                           shuffle_p=r["direction"].get("shuffle_p_one_sided"))
        except Refused as e:
            res[rule] = dict(WORD="REFUSED", why=str(e))
    line = f"{tag} seed {seed}: fwd days {g['fwd_days']}, parity {par}, " + "; ".join(
        f"{r_} {v['WORD']} {v.get('mean_pct')}% t {v.get('t')} n {v.get('n')} base {v.get('baseline_pct')}%" for r_, v in res.items())
    if not keep: shutil.rmtree(root)
    src.pop("_built", None)
    return tag, dict(seed=seed, fwd_days=g["fwd_days"], parity=par, count_totals=cnt["totals"], days_not_scored=cnt["days_not_scored"],
                     slots_missing=cnt["slots_missing"], read=res), (src if keep else None), line


def rehearse(seeds_coin=20, planted_seeds=(1, 2, 3, 4, 5), drift=0.0015, workers=6):
    import tempfile, multiprocessing as mp
    logp, resp = os.path.join(HERE, "fgr_rehearsal_v3.log"), os.path.join(HERE, "fgr_rehearsal_v3.json")
    lf = open(logp, "w")
    def log(m):
        s = f"{dt.datetime.now(dt.timezone.utc):%H:%M:%S}Z {m}"; print(s, flush=True); lf.write(s + "\n"); lf.flush()
    tmp = tempfile.mkdtemp(prefix="fgr_v3_rehearsal_", dir=os.path.expanduser("~/mm/ag_work")); out = dict(made_up_data_only=True, drift_per_hour=drift, rules=list(RULES), alpha=ALPHA)
    log(f"rehearsal on made-up data in {tmp}; real record paths are not read")
    jobs = ([(tmp, "a_planted", s, dict(drift=drift, plant="v3"), s == planted_seeds[0]) for s in planted_seeds]
            + [(tmp, "a_planted_own", 50 + s, dict(drift=drift, plant="own"), False) for s in planted_seeds]
            + [(tmp, "b_coin_spread", 100 + s, dict(spread=True), False) for s in range(seeds_coin)]
            + [(tmp, "b_coin_fair", 200 + s, dict(spread=False), False) for s in range(seeds_coin)])
    for k in ("a_planted", "a_planted_own", "b_coin_spread", "b_coin_fair"): out[k] = []
    with mp.get_context("fork").Pool(workers) as pool:
        for tag, r, ksrc, line in pool.imap(_one, jobs):
            out[tag].append(r); log(line)
            if ksrc is not None: keep_src = ksrc
    out["a_all_pass"] = all(r["read"][k]["WORD"] == "PASS" for r in out["a_planted"] for k in ("A", "U", "B"))
    out["a_own_all_pass"] = all(r["read"][k]["WORD"] == "PASS" for r in out["a_planted_own"] for k in ("A_own", "U_own", "B_own"))
    for tag in ("b_coin_spread", "b_coin_fair"):
        out[tag + "_pass_count"] = {rule: sum(r["read"][rule]["WORD"] == "PASS" for r in out[tag]) for rule in RULES}
        out[tag + "_ok"] = all(v <= 1 for v in out[tag + "_pass_count"].values())
    # (c) guard and once-only marker
    gd = {}
    def tries(name, fn):
        try: fn(); gd[name] = "ALLOWED"
        except Refused as e: gd[name] = f"REFUSED: {e}"
    keep_src.pop("_built", None)
    tries("second read of U at 400 (marker exists)", lambda: reading(keep_src, "U", 400))
    tries("read of B at 800 (fewer than 800 priced)", lambda: reading(keep_src, "B", 800))
    tries("read at 500 (not a threshold)", lambda: reading(keep_src, "A", 500))
    gd["markers_written"] = sorted(os.path.basename(p) for p in glob.glob(os.path.join(keep_src["store"], "*.json")))
    gd["marker_read_only"] = all(not os.access(p, os.W_OK) for p in glob.glob(os.path.join(keep_src["store"], "*.json")))
    small, _ = gen(os.path.join(tmp, "small"), 999, max_fwd=120)
    tries("read of A at 400 on a 120-day record", lambda: reading(small, "A", 400))
    gd["small_record_counts"] = {k: v["priced"] for k, v in count(small)["totals"].items()}
    gd["markers_after_refusal"] = sorted(os.path.basename(p) for p in glob.glob(os.path.join(small["store"], "*")))
    def keys(o): return set(o) | {k for v in o.values() if isinstance(v, dict) for k in keys(v)} if isinstance(o, dict) else set()
    gd["count_output_has_no_price_or_pnl_field"] = not (keys(count(small)) & {"pnl", "ask", "bid", "x_bid", "x_ask", "e_spy", "x_spy", "mean_pct", "K", "code"})
    out["c_guard"] = gd
    out["c_ok"] = (gd["second read of U at 400 (marker exists)"].startswith("REFUSED") and gd["read of B at 800 (fewer than 800 priced)"].startswith("REFUSED")
                   and gd["read of A at 400 on a 120-day record"].startswith("REFUSED") and not gd["markers_after_refusal"]
                   and len(gd["markers_written"]) == len(RULES) and gd["marker_read_only"] and gd["count_output_has_no_price_or_pnl_field"])
    out["parity_ok"] = all(r["parity"]["state_mismatch_days"] == 0 and r["parity"]["signal_mismatch"] == 0
                           for k in ("a_planted", "a_planted_own", "b_coin_spread", "b_coin_fair") for r in out[k])
    log(f"guard: {gd}")
    log(f"SUMMARY a_all_pass={out['a_all_pass']} a_own_all_pass={out['a_own_all_pass']} b_coin_spread={out['b_coin_spread_pass_count']} b_coin_fair={out['b_coin_fair_pass_count']} c_ok={out['c_ok']} parity_ok={out['parity_ok']}")
    json.dump(out, open(resp, "w"), indent=1, default=float); shutil.rmtree(tmp); lf.close()
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("mode", choices=["count", "rehearse", "read"]); ap.add_argument("--rule")
    ap.add_argument("--at", type=int, default=400); ap.add_argument("--vix", help="use this Cboe VIX_History.csv instead of fetching")
    ap.add_argument("--drift", type=float, default=0.0015); ap.add_argument("--coin-seeds", type=int, default=20)
    a = ap.parse_args()
    if a.mode == "rehearse":
        rehearse(seeds_coin=a.coin_seeds, drift=a.drift)
    elif a.mode == "count":
        src = real_src(a.vix); c = count(src); os.makedirs(STORE, exist_ok=True)
        p = os.path.join(STORE, f"fgr_v3_count_{dt.datetime.now(dt.timezone.utc):%Y-%m-%d}.json"); json.dump(c, open(p, "w"), indent=1)
        print(json.dumps(c, indent=1)); print("saved", p)
    else:
        try:
            r = reading(real_src(a.vix), a.rule, a.at); print(json.dumps(r, indent=1, default=float))
        except Refused as e:
            print("REFUSED:", e); sys.exit(2)
