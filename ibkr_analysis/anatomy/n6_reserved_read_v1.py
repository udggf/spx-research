#!/usr/bin/env python3
"""PREREG_2026-12-10_n6-reserved-year-read_v1.md (`n6_reserved_read_v1.py prep | power | rehearse | read`): the one read of the reserved
stretch (decision dates 20 Nov 2025 - 2 Dec 2026, SPY sessions of 180+ one-minute bars) with the frozen N6 model.

Nothing of the forward record is recoded. The audited forward scripts are reused as text, with exact replacements (each must match
exactly once), the way `n6_fwd_prep_train2_v1.py` itself reuses the N1 builder:
  build    `n6_fwd_prep_train2_v1.py` -> a wrapper in n6_reserved/ whose forward bar path (moomoo to 25 Nov 2026, then the nightly Yahoo
           store, the early-close and vendor-boundary fixes) is unchanged; only its window (start AND end), its guards and its output
           folder change. The wrapper writes the generated N1 code; it is run from here.
  score    `n6_fwd_score_train2_v1.py`: the frozen-model check, `predict_units`, `spy_bars`, `inputs_from` are executed from its own
           text; its `parity` and `forward` branches are executed from its own text with the folder, file names and date asserts changed.
  stats    `cr1_t`, `week_of`, `stats`, `FOLDS` are taken from `n6_gate_train2_v1.py` (ast), and the weekly bootstrap is the gate's line.
The reserved-period guard opens only with N6_RESERVED_READ=1 and only in `prep` and `read`; `power` and `rehearse` refuse to run with it.
Everything is written to ~/mm/ag_work/n6_reserved/; the forward ledger ~/mm/ag_work/n6_fwd/ is never written.
  prep      parity first (10 - 19 Nov 2025 through the reserved build path, against the development dataset, must be exact), then the
            stretch inputs WITHOUT outcomes (the outcome simulation is cut out of the generated code and no outcome column is written),
            and the session list. Refuses once the read has started.
  power     the CONFIRMED rule's power by resampling the 907 gate trades by week to the stretch's counted sessions (prep's sessions - 20).
  rehearse  gate trades as the stretch (the gate's pooled numbers reproduced), coin outcomes (20 seeds), the corrected day permutation
            on the gate trades, the start marker and the read-only result, the option code on a synthetic chain. Reads no stretch data.
  read      ONCE: start marker (exclusive create), the build with outcomes, inputs identical to prep's, the forward scorer's own loop,
            the words, the shown items, the option re-pricing, a read-only result with hashes. Needs n6_reserved/REVIEW_GO.txt.
Amendment 2 (PREREG, commit f814e4d): the secondary SHARES-COST word (2 cents) is judged on the stretch alone (mean > 0 and its own
weekly bootstrap p <= 0.05); the moomoo half days of the stretch (28 Nov, 24 Dec 2025) join D-S1's list, so no bar after 13:00 exists
on any half day: no decision after 12:59 and no hold past the 13:00 close."""
import ast, datetime as dtm, glob, hashlib, json, os, shutil, subprocess, sys, tempfile, textwrap, time
import numpy as np
import pandas as pd

AG = os.path.expanduser("~/mm/ag_work"); RES = os.path.join(AG, "n6_reserved"); THIS = os.path.abspath(__file__)
FWD_PREP = os.path.join(AG, "n6_fwd_prep_train2_v1.py"); FWD_SCORE = os.path.join(AG, "n6_fwd_score_train2_v1.py")
N1_SRC = os.path.join(AG, "ag_n1_prep_symbol_train2_v1.py"); GATE = os.path.join(AG, "n6_gate_train2_v1.py"); LIB = os.path.join(AG, "n6_inputs_lib.py")
GATE_TRADES = os.path.join(AG, "n6_out", "n6_gate_trades_v1.csv"); GATE_RES = os.path.join(AG, "n6_out", "n6_gate_results_v1.json")
GATE_FOLDS = os.path.join(AG, "n6_out", "n6_gate_folds_v1.json"); FROZEN = os.path.join(AG, "n6_out", "frozen_v1")
CHAIN = os.path.expanduser("~/mm/in/owner_spy_chain_20251103_20261030")
LO, HI = 20251120, 20261202; COST = 9.0; SHARES = 2.0; SEED = 20261203; WARM = 20; FEE = 1.40 / 100.0
MARKER = os.path.join(RES, "READ_STARTED"); RESULT = os.path.join(RES, "n6_reserved_read_result_v1.json"); GO = os.path.join(RES, "REVIEW_GO.txt")
F_PARITY = os.path.join(RES, "n6_reserved_parity_results_v1.json"); F_SESS = os.path.join(RES, "n6_reserved_sessions_results_v1.json")
F_POWER = os.path.join(RES, "n6_reserved_power_results_v1.json"); F_REH = os.path.join(RES, "n6_reserved_rehearse_results_v1.json")
P = lambda *a: print(*a, flush=True)  # noqa: E731
HOLIDAYS = {"2025-11-27", "2025-12-25", "2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19", "2026-07-03", "2026-09-07", "2026-11-26"}  # NYSE, for the report only


def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()


def patched(text, pairs, what):
    for a, b in pairs:
        assert text.count(a) == 1, "%s: replacement target not found exactly once: %s" % (what, a[:100])
        text = text.replace(a, b)
    return text


def dump(obj, path):
    tmp = path + ".tmp"; json.dump(obj, open(tmp, "w"), indent=1, default=str); os.replace(tmp, path)


# ------------------------------------------------------------------------------------------------------------- reused gate statistics
_gsrc = open(GATE).read(); _gtree = ast.parse(_gsrc); GNS = {"np": np, "pd": pd, "COST": COST}
for _n in _gtree.body:
    if isinstance(_n, ast.Assign) and isinstance(_n.targets[0], ast.Name) and _n.targets[0].id in ("ACT", "FOLDS"): exec(ast.get_source_segment(_gsrc, _n), GNS)
    if isinstance(_n, ast.FunctionDef) and _n.name in ("cr1_t", "week_of", "stats"): exec(ast.get_source_segment(_gsrc, _n), GNS)
assert all(k in GNS for k in ("ACT", "FOLDS", "cr1_t", "week_of", "stats")) and GNS["COST"] == COST
cr1_t, week_of, gstats, FOLDS, ACTN = GNS["cr1_t"], GNS["week_of"], GNS["stats"], GNS["FOLDS"], GNS["ACT"]


def boot_p(net, weeks, rng):
    """The gate's weekly bootstrap line (n6_gate_train2_v1.py, gate stage), on an after-cost vector: one-sided p of the mean above 0."""
    net = np.asarray(net, float); wsum = pd.Series(net - net.mean()).groupby(np.asarray(weeks)).sum().to_numpy() / len(net)
    return float(((rng.choice([-1.0, 1.0], size=(10000, len(wsum))) @ wsum) >= net.mean()).mean())


def se_cluster(v, g):
    """cr1_t's standard error, not rounded (used for the 95% range of CONTRADICTED)."""
    v = np.asarray(v, float); s = pd.Series(v - v.mean()).groupby(np.asarray(g)).sum().to_numpy(); G = len(s)
    return float(np.sqrt((s ** 2).sum()) / len(v) * np.sqrt(G / (G - 1))) if len(v) > 1 and G > 1 else float("nan")


def words(st_net, st_dates, gate_net, gate_dates, seed=SEED, st_weeks=None, st_days=None):
    """The fixed words. CONFIRMED: the stretch's mean after cost above 0 AND the weekly bootstrap p of all unseen trades pooled (gate +
    stretch) at most 0.025. CONTRADICTED: the stretch's whole 95% range of mean after cost (mean +- 1.96 x the day-clustered se) below 0."""
    st_net = np.asarray(st_net, float); n = len(st_net); g_net = np.asarray(gate_net, float)
    sw = week_of(st_dates) if st_weeks is None else np.asarray(st_weeks); sd = np.asarray(st_dates) if st_days is None else np.asarray(st_days)
    pool = np.concatenate([g_net, st_net]); pw = np.concatenate([week_of(gate_dates), sw]) if n else week_of(gate_dates)
    p = boot_p(pool, pw, np.random.default_rng(seed))
    m = float(st_net.mean()) if n else float("nan"); se = se_cluster(st_net, sd) if n > 1 else float("nan")
    conf = bool(n > 0 and m > 0 and p <= 0.025); contra = bool(n > 1 and se == se and m + 1.96 * se < 0)
    return {"word": "CONFIRMED" if conf else ("CONTRADICTED" if contra else "NOT CONFIRMED"), "stretch_trades": n, "stretch_mean_after_cost_c": m, "stretch_se_day_c": se,
            "stretch_95_range_c": [m - 1.96 * se, m + 1.96 * se] if se == se else None, "pooled_trades": int(len(pool)), "pooled_mean_after_cost_c": float(pool.mean()),
            "pooled_weeks": int(len(np.unique(pw))), "pooled_weekly_bootstrap_p": p, "seed": seed}


def shares_word(st_net, st_dates, seed=SEED, st_weeks=None, st_days=None):
    """AMENDMENT 2, the SHARES-COST word on the stretch ALONE (results at 2 cents a trade): CONFIRMED when the stretch's mean is above 0
    AND its own one-sided weekly bootstrap p (the gate's line) is at most 0.05; CONTRADICTED when its whole 95% range (mean +- 1.96 x
    the day-clustered se) is below 0. Secondary: it never changes the primary word."""
    v = np.asarray(st_net, float); n = len(v); wk = week_of(st_dates) if st_weeks is None else np.asarray(st_weeks); dd = np.asarray(st_dates) if st_days is None else np.asarray(st_days)
    p = boot_p(v, wk, np.random.default_rng(seed)) if n > 1 and len(np.unique(wk)) > 1 else float("nan")
    m = float(v.mean()) if n else float("nan"); se = se_cluster(v, dd) if n > 1 else float("nan")
    conf = bool(n > 0 and m > 0 and p == p and p <= 0.05); contra = bool(n > 1 and se == se and m + 1.96 * se < 0)
    return {"word": "CONFIRMED" if conf else ("CONTRADICTED" if contra else "NOT CONFIRMED"), "cost_c": SHARES, "basis": "stretch alone", "alpha": 0.05, "stretch_trades": n,
            "stretch_mean_after_cost_c": m, "stretch_se_day_c": se, "stretch_95_range_c": [m - 1.96 * se, m + 1.96 * se] if se == se else None, "stretch_weekly_bootstrap_p": p, "seed": seed}


def line(T, seed=SEED):
    """One shown line on trades with result_c (before cost) and after_cost_c: no word depends on it."""
    if not len(T): return {"trades": 0}
    v = T["after_cost_c"].to_numpy(float); d = T["date"].to_numpy(); wk = week_of(d); sd = se_cluster(v, d); sw = se_cluster(v, wk)
    return {"trades": int(len(v)), "days": int(len(np.unique(d))), "mean_before_cost_c": round(float(T["result_c"].mean()), 2), "mean_after_cost_c": round(float(v.mean()), 2),
            "se_day_c": round(sd, 2), "t_after_cost_by_day": round(float(v.mean() / sd), 2) if sd == sd and sd > 0 else None, "se_week_c": round(sw, 2),
            "t_after_cost_by_week": round(float(v.mean() / sw), 2) if sw == sw and sw > 0 else None,
            "weekly_bootstrap_p_after_cost": boot_p(v, wk, np.random.default_rng(seed)) if len(np.unique(wk)) > 1 else None,
            "winners_pct": round(100 * float((T["result_c"] > 0).mean()), 1), "total_after_cost_c": round(float(v.sum()), 1)}


def perm_test(T, blocks, rng, draws=10000):
    """The same-minute random-day permutation as corrected by Antigravity (AG_REAUDIT A-B1): within each block the counted sessions are
    permuted, each trade takes the outcome of its action at its minute on the mapped day (a missing minute counts 0, divided by all
    trades, as the gate did), and NO cost is charged on the permuted side. p_after = share of draws with mean(perm) >= mean(real) - 9."""
    real = float(T["result_c"].mean()); N = len(T); tot = np.zeros(draws); seen = 0
    for days, Yg, slot in blocks:
        m = np.isin(T["date"].to_numpy(), days)
        if not m.any(): continue
        t = T[m]; di = np.searchsorted(days, t["date"].to_numpy()); assert (days[di] == t["date"].to_numpy()).all()
        si = np.array([slot[int(x)] for x in t["tm"]]); ai = np.where(t["action"].to_numpy() == "call_target", 0, 1); seen += int(m.sum())
        perm = np.argsort(rng.random((draws, len(days))), axis=1); tot += np.nan_to_num(Yg[perm[:, di], si, ai], nan=0.0).sum(axis=1)
    assert seen == N, "a trade outside every block"
    pm = tot / N
    return {"draws": draws, "real_mean_before_cost_c": round(real, 2), "perm_mean_c": round(float(pm.mean()), 3), "perm_sd_c": round(float(pm.std()), 3),
            "p_after_cost": float((pm >= real - COST).mean()), "p_before_cost": float((pm >= real).mean())}


def ygrid(dt, tm, Y2, days):
    """Outcome grid [day, decision minute, call target / put target] of the given (counted) days; NaN where no row."""
    slots = np.arange(580, 945, 5); slot = {int(s): i for i, s in enumerate(slots)}; G = np.full((len(days), len(slots), 2), np.nan)
    m = np.isin(dt, days); di = np.searchsorted(days, dt[m]); si = np.array([slot[int(x)] for x in tm[m]]); G[di, si] = Y2[m]
    return (np.asarray(days), G, slot)


def analyse(ST, GT, blocks, seed=SEED):
    """Words and shown items. ST: stretch trades (date, tm, action, u, result_c, after_cost_c); GT: the 907 gate trades (csv as written)."""
    out = {"words": words(ST["after_cost_c"].to_numpy(float), ST["date"].to_numpy(), GT["result_c"].to_numpy(float) - COST, GT["date"].to_numpy(), seed)}
    # AMENDMENT 2 (replaces Amendment 1's pooled form): the SHARES-COST word on the stretch alone at 2 cents; never changes the word above
    out["words_shares_cost"] = shares_word(ST["result_c"].to_numpy(float) - SHARES, ST["date"].to_numpy(), seed)
    sh = {"stretch_alone": line(ST, seed)}
    if len(ST):
        q = pd.to_datetime(ST["date"].astype(str)).dt.to_period("Q").astype(str).to_numpy()
        sh["by_quarter"] = {k: line(ST[q == k], seed) for k in sorted(set(q))}
        u = ST["u"].to_numpy(float)
        sh["by_day_type_u"] = {"calm (u < 0.8)": line(ST[u < 0.8], seed), "normal (0.8 <= u < 1.3)": line(ST[(u >= 0.8) & (u < 1.3)], seed), "volatile (u >= 1.3)": line(ST[u >= 1.3], seed)}
        sh["slice_S1_u_ge_1.3"] = line(ST[u >= 1.3], seed); sh["slice_S2_entered_11_00_to_12_59"] = line(ST[(ST["tm"].astype(int) // 60).isin([11, 12]).to_numpy()], seed)
        day = ST.groupby("date")["after_cost_c"].agg(["sum", "size"]).sort_values("sum", ascending=False)
        sh["ten_best_days"] = [{"date": int(k), "trades": int(r["size"]), "after_cost_c": round(float(r["sum"]), 1)} for k, r in day.head(10).iterrows()]
        sh["ten_worst_days"] = [{"date": int(k), "trades": int(r["size"]), "after_cost_c": round(float(r["sum"]), 1)} for k, r in day.tail(10).iloc[::-1].iterrows()]
        sh["total_after_cost_c"] = round(float(day["sum"].sum()), 1); sh["total_without_two_best_days_c"] = round(float(day["sum"].iloc[2:].sum()), 1) if len(day) > 2 else None
        sh["by_action"] = {a: line(ST[ST["action"] == a], seed) for a in ("call_target", "put_target")}
        sh["gate_stats_function_on_the_stretch"] = gstats(ST.assign(action=np.where(ST["action"] == "call_target", 1, 5)))
        sh["day_permutation"] = perm_test(ST, blocks, np.random.default_rng(seed))
    out["shown"] = sh
    return out


# ------------------------------------------------------------------------------------------------------------- option re-pricing (shown)
def chain_manifest(chain):
    m = pd.read_csv(os.path.join(chain, "manifest.csv")); last = pd.to_datetime(m["last_stamp_utc"], utc=True).dt.tz_convert("America/New_York")
    return dict(zip(m["date"].astype(str), (last.dt.hour * 60 + last.dt.minute).to_numpy()))


def chain_day(chain, d, right):
    """Rows of one right for the trade day's expiry (the trade day if listed, else the nearest later expiry within a week)."""
    import pyarrow.parquet as pq
    f = os.path.join(chain, "options", d.isoformat() + ".parquet")
    for k in range(8):
        e = d + dtm.timedelta(days=k); pfx = "SPY   " + e.strftime("%y%m%d") + right
        t = pq.read_table(f, columns=["ts_recv", "ts_event", "price", "bid_px_00", "ask_px_00", "symbol"], filters=[("symbol", ">=", pfx), ("symbol", "<", pfx + "~")]).to_pandas()
        if len(t): break
    else:
        return None, None
    ny = pd.to_datetime(t["ts_recv"], utc=True).dt.tz_convert("America/New_York"); ev = pd.to_datetime(t["ts_event"], utc=True).dt.tz_convert("America/New_York")
    out = pd.DataFrame({"m": (ny.dt.hour * 60 + ny.dt.minute).to_numpy(), "price": t["price"].to_numpy(float), "bid": t["bid_px_00"].to_numpy(float), "ask": t["ask_px_00"].to_numpy(float),
                        "strike": t["symbol"].astype(str).str[-8:].astype(int).to_numpy() / 1000.0})
    out["ev"] = np.where((ev.dt.date == d).to_numpy(), (ev.dt.hour * 60 + ev.dt.minute + ev.dt.second / 60.0).to_numpy(), np.nan)
    return e, out[(ny.dt.date == d).to_numpy()].reset_index(drop=True)


def last_trade(g, m_end):
    """Rule 3 of the 3 Dec prereg on the chain: the last trade in [m_end - 4:00, m_end:00) New York, i.e. the trade bar of the SPY minute
    ending m_end, else the three minutes before; never a later price."""
    x = g[(g["ev"] >= m_end - 4) & (g["ev"] < m_end) & np.isfinite(g["price"])]
    return float(x.loc[x["ev"].idxmax(), "price"]) if len(x) else float("nan")


def last_quote(g, m_end):
    x = g[(g["m"] <= m_end) & (g["m"] >= m_end - 3) & (g["bid"] > 0) & (g["ask"] >= g["bid"] - 1e-9)].sort_values("m")
    return (float(x["bid"].iloc[-1]), float(x["ask"].iloc[-1])) if len(x) else (float("nan"), float("nan"))


def reprice(T, spy_close, chain, min_timing_days=10):
    """PREREG_2026-12-03_n6-gate-trades-as-real-options_v1.md on the owner chain (cbbo-1m: bid / ask at each minute stamp, and the last
    trade). T: date, tm, action, u, result_c, entm, exm, spy_in. Returns (summary, per-trade frame)."""
    man = chain_manifest(chain); T = T.copy(); T["d"] = pd.to_datetime(T["date"].astype(str)).dt.date; T["right"] = np.where(T["action"] == "call_target", "C", "P")
    T["covered"] = [(d.isoformat() in man) and int(man[d.isoformat()]) >= int(x) for d, x in zip(T["d"], T["exm"])]; days = sorted(T.loc[T["covered"], "d"].unique()); cache = {}   # the day's file runs past the exit

    def get(d, r):
        if (d, r) not in cache: cache.clear(); cache[(d, r)] = chain_day(chain, d, r)
        return cache[(d, r)]
    cc = {0: [], 1: [], 2: []}                                                       # rule 2: timing, expected shift 0 for minute stamps
    for d in days[:40]:
        e, g = get(d, "C"); di = int(d.strftime("%Y%m%d")); s10 = spy_close.get((di, 600), np.nan)
        if g is None or not len(g) or s10 != s10: continue
        k0 = g["strike"].unique()[np.argmin(np.abs(g["strike"].unique() - s10))]; o = g[(g["strike"] == k0) & (g["bid"] > 0)].assign(mid=lambda x: (x["bid"] + x["ask"]) / 2).drop_duplicates("m").set_index("m")["mid"].sort_index()
        sd = {m: v for (dd, m), v in spy_close.items() if dd == di}
        for s in cc:
            sp = pd.Series({m - s: v for m, v in sd.items()}).sort_index(); j = o.index.intersection(sp.index)
            if len(j) > 50: cc[s].append(np.corrcoef(np.diff(o.loc[j].to_numpy()), np.diff(sp.loc[j].to_numpy()))[0, 1])
    cal = {s: (round(float(np.nanmean(v)), 3) if len(v) else None) for s, v in cc.items()}; ndays = len(cc[0])
    summ = {"chain": chain, "timing_check_corr_by_shift": cal, "timing_days": ndays, "trades": int(len(T)), "covered_by_chain": int(T["covered"].sum())}
    if ndays < min_timing_days or max(cal, key=lambda s: -9 if cal[s] is None else cal[s]) != 0:
        summ["stopped"] = "timing check failed or too few days: option results not computed"; return summ, T
    rows = []
    for _, r in T.iterrows():
        rec = {"date": int(r["date"]), "tm": int(r["tm"]), "right": r["right"], "u": float(r["u"]), "spy_result_c": float(r["result_c"]), "spy_in": float(r["spy_in"]), "covered": bool(r["covered"]), "priced": False}
        if r["covered"]:
            e, g = get(r["d"], r["right"]); rec["dte"] = None if e is None else (e - r["d"]).days
            if g is not None and len(g):
                near = g[(g["ev"] >= r["entm"] - 4) & (g["ev"] < r["entm"]) & np.isfinite(g["price"])]
                if len(near):
                    ks = near["strike"].unique(); K = float(ks[np.argmin(np.abs(ks - r["spy_in"]))]); gk = g[g["strike"] == K]; pin = last_trade(gk, int(r["entm"])); pout = last_trade(gk, int(r["exm"]))
                    rec.update(strike=K, opt_in=pin, opt_out=pout)
                    if pin == pin and pout == pout and pin > 0:
                        rec["priced"] = True; rec["A_usd"] = 100.0 * (pout - pin - FEE); rec["A_ret"] = 100.0 * (pout - pin - FEE) / pin
                        bi, ai = last_quote(gk, int(r["entm"])); bo, ao = last_quote(gk, int(r["exm"]))
                        if ai == ai and bo == bo and ai > 0:
                            rec.update(quoted=True, ask_in=ai, bid_out=bo, spread_in=ai - bi, spread_out=ao - bo, B_usd=100.0 * (bo - ai - FEE), B_ret=100.0 * (bo - ai - FEE) / ai)
        rows.append(rec)
    R = pd.DataFrame(rows); Rp = R[R["priced"]].copy()

    def ln(x, col):
        if not len(x): return {"trades": 0}
        v = x[col].to_numpy(float); u = x[col.replace("_ret", "_usd")].to_numpy(float); se = se_cluster(v, x["date"].to_numpy()); seu = se_cluster(u, x["date"].to_numpy())
        return {"trades": int(len(v)), "mean_return_on_premium_pct": round(float(v.mean()), 2), "se_pct": round(se, 2), "t": round(float(v.mean() / se), 2) if se == se and se > 0 else None,
                "winners_pct": round(100 * float((v > 0).mean()), 1), "mean_usd_a_contract": round(float(u.mean()), 2), "se_usd": round(seu, 2)}
    summ.update(priced=int(len(Rp)), not_covered=int((~R["covered"]).sum()), not_covered_spy_result_c=round(float(R.loc[~R["covered"], "spy_result_c"].mean()), 2) if (~R["covered"]).any() else None,
                covered_not_priced=int((R["covered"] & ~R["priced"]).sum()), covered_not_priced_spy_result_c=round(float(R.loc[R["covered"] & ~R["priced"], "spy_result_c"].mean()), 2) if (R["covered"] & ~R["priced"]).any() else None,
                all_trades_spy_result_c=round(float(R["spy_result_c"].mean()), 2))
    if len(Rp):
        summ["median_premium_usd_a_share"] = round(float(Rp["opt_in"].median()), 3); summ["same_day_expiry_share_pct"] = round(100 * float((Rp["dte"] == 0).mean()), 1)
        summ["option_cents_per_spy_cent"] = round(float(np.polyfit(Rp["spy_result_c"] * Rp["spy_in"] / 680.0, 100.0 * (Rp["opt_out"] - Rp["opt_in"]), 1)[0]), 3) if len(Rp) > 2 else None
        q = pd.to_datetime(Rp["date"].astype(str)).dt.to_period("Q").astype(str).to_numpy(); u = Rp["u"].to_numpy(float)
        summ["A_trade_prices"] = {"all priced trades": ln(Rp, "A_ret"), **{k: ln(Rp[q == k], "A_ret") for k in sorted(set(q))},
                                  "calm (u < 0.8)": ln(Rp[u < 0.8], "A_ret"), "normal": ln(Rp[(u >= 0.8) & (u < 1.3)], "A_ret"), "volatile (u >= 1.3)": ln(Rp[u >= 1.3], "A_ret")}
        Q = Rp[Rp["quoted"] == True] if "quoted" in Rp else Rp.iloc[:0]  # noqa: E712
        summ["B_bid_ask"] = {"quoted trades": ln(Q, "B_ret"), "the same trades at trade prices": ln(Q, "A_ret")}
        if len(Q): summ["spread"] = {"median_quoted_spread_usd": round(float(((Q["spread_in"] + Q["spread_out"]) / 2).median()), 3), "median_round_trip_cost_vs_trade_prices_usd": round(float(((Q["A_usd"] - Q["B_usd"]) / 100).median()), 3)}
    return summ, R


# ------------------------------------------------------------------------------------------------------------- reuse of the forward code
WIN = {"parity": ("2025-11-10", "2025-11-19", "parity_SPY_n1.npz", True), "inputs": ("2025-11-20", "2026-12-02", "stretch_inputs_SPY_n1.npz", False),
       "full": ("2025-11-20", "2026-12-02", "stretch_full_SPY_n1.npz", True),
       "devcheck": ("2025-08-01", "2025-11-19", "devcheck_SPY_n1.npz", True)}   # seen gate days: the read's scoring code is rehearsed on them
WRAP = [  # targets in n6_fwd_prep_train2_v1.py
    ('HERE = os.path.dirname(os.path.abspath(__file__))', 'HERE = %r' % AG),
    ('FWD = os.path.join(HERE, "n6_fwd"); os.makedirs(FWD, exist_ok=True)', 'FWD = os.path.join(HERE, "n6_reserved"); os.makedirs(FWD, exist_ok=True)'),
    ('parity = os.environ.get("N6F_PARITY") == "1"', 'parity = False  # n6_reserved_read: every build goes through the forward bar path'),
    ('start = "2025-11-10" if parity else os.environ.get("N6F_START", "2026-12-03")', 'start, end = @START@, @END@'),
    ('assert parity or start >= "2026-12-03", "the forward record starts on 3 Dec 2026; an earlier start would build rows of the reserved period"',
     'assert os.environ.get("N6_RESERVED_READ") == "1", "the reserved-period guard is closed: N6_RESERVED_READ=1 is not set"'),
    ('out_name = "parity_SPY_n1.npz" if parity else "fwd_SPY_n1.npz"', 'out_name = @OUT@'),
    (r"""'        if "%s" <= d < CUTOFF_ALLOWED\n' % start)""", r"""'        if "%s" <= d <= "%s"\n' % (start, end))"""),
    ('lo = int(start.replace("-", ""))', 'lo = int(start.replace("-", "")); hi = int(end.replace("-", ""))'),
    (r"""rep('    H.refuse(dec_dt, f"ag_n1_prep_{SYM}")\n'""",
     r"""guard = ('    assert int(dec_dt.min()) >= %d and int(dec_dt.max()) <= %d, "a decision row outside the window of this build"\n'
         '    assert not ((dec_dt >= 20210101) & (dec_dt <= 20211231)).any(), "a 2021 decision row"\n') % (lo, hi)
rep('    H.refuse(dec_dt, f"ag_n1_prep_{SYM}")\n'"""),
    (r"""'    keep_rth = rth_dt_int >= %d\n' % lo + (""", r"""'    keep_rth = (rth_dt_int >= %d) & (rth_dt_int <= %d)\n' % (lo, hi) + ("""),
    (r"""'    assert not ((rth_dt_int[keep_rth] >= 20251120) & (rth_dt_int[keep_rth] <= 20261202)).any(), "a bar of the reserved period would be written"\n'""",
     r"""'    assert int(rth_dt_int[keep_rth].min()) >= %d and int(rth_dt_int[keep_rth].max()) <= %d, "a bar outside the window would be written"\n' % (lo, hi)"""),
    ('os.path.join(MM, "ag_work", "n6_fwd", "%s")', 'os.path.join(MM, "ag_work", "n6_reserved", "%s")'),
    ('gen = os.path.join(HERE, "_n6_fwd_prep_parity_generated.py" if parity else "_n6_fwd_prep_generated.py")', 'gen = os.path.join(FWD, @GEN@)'),
    ('os.execv(sys.executable, [sys.executable, gen] + sys.argv[1:])', 'print("GENERATED", gen, flush=True)'),
    # AMENDMENT 2: the moomoo half days of the stretch join D-S1's own list (bars after 13:00 dropped, as on the Yahoo half days)
    (r'isin({\"2026-11-27\", \"2026-12-24\", \"2027-11-26\"})', r'isin({\"2025-11-28\", \"2025-12-24\", \"2026-11-27\", \"2026-12-24\", \"2027-11-26\"})'),
]
HALF_DAYS = [20251128, 20251224, 20261127]   # NYSE 13:00 closes in the stretch, from the published calendar (exchange_calendars is not on train2)
NO_OUTCOME = [  # targets in the generated N1 code: prep computes and writes no outcome
    ('            j15 = min(int(np.searchsorted(ms, min(ent_m + 15, 955), side="left")), L_d - 1)\n'
     '            mv_15 = float((cs[j15] / ent_px - 1.0) * 68000.0)\n\n'
     '            up_mvs, up_exs = sim_4_exit_styles(+1.0, loc_k, ent_k, L_d, idxs, ms, os_, hs, ls, cs, a1, a15, dist_res15, d)\n'
     '            dn_mvs, dn_exs = sim_4_exit_styles(-1.0, loc_k, ent_k, L_d, idxs, ms, os_, hs, ls, cs, a1, a15, dist_sup15, d)\n',
     '            mv_15 = float("nan"); up_mvs = dn_mvs = (float("nan"),) * 4; up_exs = dn_exs = (-1,) * 4   # n6_reserved_read prep: no outcome is computed\n'),
    ('    assert np.isfinite(Y_moves).all() and np.isfinite(mv_15m).all()\n',
     '    assert np.isnan(Y_moves).all() and np.isnan(mv_15m).all() and (Y_exm == -1).all()   # n6_reserved_read prep: no outcome was computed\n'),
    ('        Xctx=Xctx, Y_moves=Y_moves, Y_exm=Y_exm, mv_15m=mv_15m,\n', '        Xctx=Xctx,\n'),
]
SC_HEAD = [('FWD = os.path.join(HERE, "n6_fwd"); os.makedirs(os.path.join(FWD, "scores"), exist_ok=True)', 'FWD = os.path.join(HERE, "n6_reserved"); os.makedirs(os.path.join(FWD, "scores"), exist_ok=True)'),
           ('    return dt, tm, X1, vol, D["Y_moves"].astype(np.float64), D["Y_exm"].astype(np.int64)',
            '    return dt, tm, X1, vol, (D["Y_moves"].astype(np.float64) if "Y_moves" in D.files else None), (D["Y_exm"].astype(np.int64) if "Y_exm" in D.files else None)'),
           ('raw = raw[~(raw["date"].isin({"2026-11-27", "2026-12-24", "2027-11-26"}) & (raw["m"] > 780))]',          # AMENDMENT 2, the same list as the build
            'raw = raw[~(raw["date"].isin({"2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24", "2027-11-26"}) & (raw["m"] > 780))]')]
SC_PARITY = [('inputs_from(os.path.join(FWD, "parity_SPY_n1.npz"), forward=False)', 'inputs_from(os.path.join(FWD, "parity_SPY_n1.npz"), forward=True)'),
             ('"n6_fwd_parity_results_v1.json"', '"n6_reserved_parity_results_v1.json"')]
SC_FORWARD = [('inputs_from(os.path.join(FWD, "fwd_SPY_n1.npz"), forward=True)', 'inputs_from(os.path.join(FWD, "stretch_full_SPY_n1.npz"), forward=True)'),
              ('assert int(dt.min()) >= 20261203, "a row before the forward start"', 'assert int(dt.min()) >= 20251120 and int(dt.max()) <= 20261202, "a row outside the reserved stretch"'),
              ('("n6_forward_days.csv", pd.DataFrame(rows)), ("n6_forward_trades.csv",', '("n6_reserved_days.csv", pd.DataFrame(rows)), ("n6_reserved_trades.csv",')]


def build(variant):
    """Runs the forward prep (patched) for one window; returns (npz path, generated code path)."""
    start, end, out, outcomes = WIN[variant]
    pairs = [(a, b.replace("@START@", repr(start)).replace("@END@", repr(end)).replace("@OUT@", repr(out)).replace("@GEN@", repr("_n6r_prep_generated_%s.py" % variant))) for a, b in WRAP]
    wp = os.path.join(RES, "_n6r_prep_wrapper_%s.py" % variant); open(wp, "w").write(patched(open(FWD_PREP).read(), pairs, "forward prep"))
    env = dict(os.environ); assert env.get("N6_RESERVED_READ") == "1"
    r = subprocess.run([sys.executable, "-W", "ignore", wp, "SPY"], env=env, capture_output=True, text=True); P(r.stdout.strip(), r.stderr.strip())
    assert r.returncode == 0 and "GENERATED" in r.stdout, "the wrapper failed"
    gen = os.path.join(RES, "_n6r_prep_generated_%s.py" % variant); assert r.stdout.strip().endswith(gen)
    if not outcomes:
        g = patched(open(gen).read(), NO_OUTCOME, "generated N1 code"); assert g.count("sim_4_exit_styles(") == 1 and "Y_moves=Y_moves" not in g; open(gen, "w").write(g)
    npz = os.path.join(RES, out)
    if os.path.exists(npz): os.remove(npz)
    r = subprocess.run([sys.executable, "-W", "ignore", gen, "SPY"], env=env); assert r.returncode == 0, "the generated N1 build failed (%s)" % variant
    with np.load(npz) as D:
        assert ("Y_moves" in D.files) == outcomes and ("Y_exm" in D.files) == outcomes and ("mv_15m" in D.files) == outcomes, "outcome columns present/absent wrongly"
        lo, hi = int(start.replace("-", "")), int(end.replace("-", "")); assert int(D["dec_dt"].min()) >= lo and int(D["dec_dt"].max()) <= hi
    return npz, gen, wp


def scorer():
    """The forward scorer's own text: the head executed here (frozen-model check, predict_units, spy_bars, inputs_from), and its parity
    and forward branches returned as text to be executed in the same namespace."""
    src = open(FWD_SCORE).read(); i = src.index('\nif MODE == "reload":'); head = patched(src[:i], SC_HEAD, "forward scorer head"); rest = src[i:]
    a, b, c = '\nelif MODE == "parity":\n', '\nelif MODE == "forward":\n', '\nelse:\n    raise SystemExit'
    par = textwrap.dedent(rest[rest.index(a) + len(a):rest.index(b)]); fwd = textwrap.dedent(rest[rest.index(b) + len(b):rest.index(c)])
    ns = {"__file__": FWD_SCORE, "__name__": "n6_fwd_score_reused"}; argv = sys.argv; sys.argv = [FWD_SCORE, "reused"]
    try:
        exec(compile(head, FWD_SCORE + " (head, reused)", "exec"), ns)
    finally:
        sys.argv = argv
    return ns, patched(par, SC_PARITY, "parity branch"), patched(fwd, SC_FORWARD, "forward branch")


def run_branch(ns, code, name):
    try:
        exec(compile(code, FWD_SCORE + " (%s branch, reused)" % name, "exec"), ns)
    except SystemExit as e:
        return e.code
    return 0


def score_and_analyse(ns, fwd_code, folder, hs_expected, G):
    """The forward scorer's own loop (patched branch) on `folder`/stretch_full_SPY_n1.npz, then the words and shown items, and the trade
    frame for the option re-pricing (entry and exit minutes, SPY at entry). Used by `read`, and by `rehearse` on seen days."""
    ns["FWD"] = folder; os.makedirs(os.path.join(folder, "scores"), exist_ok=True)
    assert not glob.glob(os.path.join(folder, "scores", "*.npz")), "stored scores exist before scoring"
    assert run_branch(ns, fwd_code, "forward") == 0, "the forward scorer failed"
    dt, tm, Y = ns["dt"], ns["tm"], ns["Y"]; hs = session_hashes(dt, tm, ns["X1"])
    assert hs_expected is None or hs_expected == hs, "session inputs differ from prep's"
    for f in glob.glob(os.path.join(folder, "scores", "*.npz")): assert str(np.load(f)["inputs_sha"]) == hs[int(os.path.basename(f)[:8])]
    days = sorted(hs); counted = np.array(days[WARM:], np.int64); ST = pd.read_csv(os.path.join(folder, "n6_reserved_trades.csv"))
    res = {"sessions_scored": len(days), "counted_sessions": int(len(counted))}; res.update(analyse(ST, G, [ygrid(dt, tm, Y[:, [1, 5]], counted)]))
    D = np.load(os.path.join(folder, "stretch_full_SPY_n1.npz")); key = pd.Series(np.arange(len(D["dec_dt"])), index=pd.MultiIndex.from_arrays([D["dec_dt"].astype(np.int64), D["dec_tm"].astype(np.int64)]))
    ix = key.reindex(pd.MultiIndex.from_arrays([ST["date"].astype(np.int64), ST["tm"].astype(np.int64)])).to_numpy().astype(np.int64)
    rth = ns["spy_bars"](True); sc = dict(zip(zip(ns["L"].date_int(rth["date"]).tolist(), rth["m"].astype(int).tolist()), rth["close"].astype(float).tolist()))
    TT = ST.assign(entm=D["dec_entm"].astype(np.int64)[ix], exm=D["Y_exm"].astype(np.int64)[ix, np.where(ST["action"] == "call_target", 1, 5)])
    TT["spy_in"] = [sc.get((int(d), int(m)), np.nan) for d, m in zip(TT["date"], TT["entm"])]
    assert (TT["entm"] > TT["tm"]).all() and (TT["exm"] > TT["entm"]).all() and np.isfinite(TT["spy_in"]).all(), "entry / exit minutes or SPY at entry wrong"
    hd = {}                                                                    # AMENDMENT 2: half days, no decision after 12:59, no hold past 13:00
    for x in HALF_DAYS:
        if x not in hs: continue
        t = TT[TT["date"] == x]; hd[x] = {"decisions": int((dt == x).sum()), "last_decision_tm": int(tm[dt == x].max()), "trades": int(len(t)),
                                          "trades_exiting_at_the_13_00_close": int((t["exm"] == 780).sum()), "latest_exit_m": int(t["exm"].max()) if len(t) else None}
        assert hd[x]["last_decision_tm"] <= 779 and (t["exm"] <= 780).all(), "a half-day decision after 12:59 or a hold past 13:00"
    res["half_days"] = hd
    return res, TT, sc


def session_hashes(dt, tm, X1):
    """Per session, the forward scorer's own inputs hash (X1 rows in minute order)."""
    out = {}
    for x in np.unique(dt):
        m = dt == x; o = np.argsort(tm[m]); out[int(x)] = hashlib.sha256(X1[m][o].tobytes()).hexdigest()
    return out


def raw_bar_counts(L):
    """RTH bar count per stretch day from the stored bars, as the forward loader splits the vendors (time stamps only)."""
    fs = [f for f in sorted(glob.glob(os.path.join(L.MM, "in", "moomoo", "1m", "SPY", "*.parquet"))) if "2025-11" <= os.path.basename(f)[:7] <= "2026-11"]
    raw = pd.concat([pd.read_parquet(f, columns=["time_key"]).assign(_y=False) for f in fs] + [pd.read_parquet(os.path.join(AG, "a17_fwd", "yahoo_SPY_1m.parquet"), columns=["time_key"]).assign(_y=True)], ignore_index=True)
    ts = pd.to_datetime(raw["time_key"]); raw["date"] = ts.dt.strftime("%Y-%m-%d"); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(int)
    raw = raw[(~raw["_y"] & (raw["date"] <= "2026-11-25")) | (raw["_y"] & (raw["date"] > "2026-11-25"))]
    raw = raw[~(raw["date"].isin({"2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24", "2027-11-26"}) & (raw["m"] > 780))]
    raw = raw[(raw["m"] >= 571) & (raw["m"] <= 960) & (raw["date"] >= "2025-11-20") & (raw["date"] <= "2026-12-02")].drop_duplicates(["date", "m"])
    return raw.groupby("date").agg(n=("m", "size"), yahoo=("_y", "max")), fs


def script_hashes(extra=()):
    fs = [THIS, FWD_PREP, FWD_SCORE, N1_SRC, LIB, os.path.join(AG, "holdout_2021.py"), GATE, GATE_TRADES] + list(extra)
    return {os.path.relpath(f, AG): sha(f) for f in fs if os.path.exists(f)}


def frozen_hash():
    return json.load(open(os.path.join(FROZEN, "MANIFEST.json")))["files"]["_all"]


def marker_create(path):
    """Exclusive create: fails if the marker exists (a read starts once)."""
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o444)
    with os.fdopen(fd, "w") as fh: fh.write(json.dumps({"started_utc": dtm.datetime.now(dtm.timezone.utc).isoformat(), "pid": os.getpid(), "script_sha256": sha(THIS)}) + "\n")


def result_write(path, obj):
    """Read-only result: refuses if it exists, writes a temporary file, makes it read-only, then moves it in place."""
    assert not os.path.exists(path), "a result exists already: " + path
    tmp = path + ".tmp"; json.dump(obj, open(tmp, "w"), indent=1, default=str); os.chmod(tmp, 0o444); os.replace(tmp, path)


def gate_blocks():
    """Counted sessions of each gate fold (SPY test days less the first 20) and their outcome grids, from the development dataset."""
    sys.path.insert(0, AG); import holdout_2021 as H
    D = np.load(os.path.join(AG, "ag_n1_dataset.npz")); dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); sy = D["dec_sym"].astype(int); H.refuse(dt, "n6_reserved_read gate blocks")
    s = sy == 0; Y2 = D["Y_moves"][s][:, [1, 5]].astype(np.float64); dts, tms = dt[s], tm[s]; blocks = []; counted = {}
    for f in FOLDS:
        days = np.unique(dts[(dts >= f["te"][0]) & (dts <= f["te"][1])])[WARM:]; counted[f["name"]] = days; blocks.append(ygrid(dts, tms, Y2, days))
    return blocks, counted


def gate_as_stretch(G):
    return pd.DataFrame({"date": G["date"].astype(np.int64), "tm": G["tm"].astype(np.int64), "action": np.where(G["action"] == 1, "call_target", "put_target"), "u": G["u"].astype(float),
                         "result_c": G["result_c"].astype(float), "after_cost_c": G["result_c"].astype(float) - COST})


# ------------------------------------------------------------------------------------------------------------- modes
MODE = sys.argv[1] if len(sys.argv) > 1 else ""; FLAG = os.environ.get("N6_RESERVED_READ") == "1"; T0 = time.time()
if MODE in ("prep", "read"):
    assert FLAG, "the reserved-period guard is closed: %s needs N6_RESERVED_READ=1" % MODE
elif MODE in ("power", "rehearse"):
    assert not FLAG, "power and rehearse run with the reserved-period guard closed: unset N6_RESERVED_READ"
else:
    raise SystemExit("usage: n6_reserved_read_v1.py prep | power | rehearse | read")
os.makedirs(RES, exist_ok=True); assert os.path.realpath(RES) != os.path.realpath(os.path.join(AG, "n6_fwd"))
os.nice(10); P("[n6 reserved %s] %s UTC, script sha256 %s, frozen %s" % (MODE, dtm.datetime.now(dtm.timezone.utc).strftime("%F %T"), sha(THIS)[:16], frozen_hash()[:16]))

if MODE == "prep":
    assert not os.path.exists(MARKER), "the read has started: prep is closed"
    # 1. parity: 10 - 19 Nov 2025 through the reserved build path (forward bar path, window-limited), against the development dataset
    npz, gen_p, wrap_p = build("parity"); ns, par, fwd = scorer()
    code = run_branch(ns, par, "parity"); res = json.load(open(F_PARITY)); ref = json.load(open(os.path.join(AG, "n6_fwd", "n6_fwd_parity_results_v1.json")))
    res["same_as_forward_parity_json"] = bool(set(res) == set(ref) and all(res[k] == ref[k] for k in ref))
    res["build_path"] = "n6_fwd_prep_train2_v1.py forward bar path (moomoo to 25 Nov 2026, then Yahoo), window 2025-11-10..2025-11-19, guard N6_RESERVED_READ=1"
    res["script_sha256"] = sha(THIS); res["wrapper_sha256"] = sha(wrap_p); res["generated_sha256"] = sha(gen_p); dump(res, F_PARITY)
    P("[prep] parity exit %s, pass %s, identical to the forward parity json: %s" % (code, res["pass"], res["same_as_forward_parity_json"]))
    assert code == 0 and res["pass"] and res["same_as_forward_parity_json"], "PARITY FAILED: stop"
    # 2. seen gate days 1 Aug - 19 Nov 2025 through the same path, for rehearsing the read's scoring code (no reserved row)
    npz_d, gen_d, wrap_d = build("devcheck"); P("[prep] devcheck build (seen days, for the rehearsal): %s" % sha(npz_d)[:16])
    # 3. the stretch inputs, no outcome
    npz, gen_i, wrap_i = build("inputs"); dt, tm, X1, vol, Y, EX = ns["inputs_from"](npz, forward=True); assert Y is None and EX is None
    assert int(dt.min()) >= LO and int(dt.max()) <= HI and not ((dt >= 20210101) & (dt <= 20211231)).any()
    hs = session_hashes(dt, tm, X1); counts, fs = raw_bar_counts(ns["L"]); u = vol.astype(np.float64) / ns["MED"]
    sess = [{"date": int(x), "decisions": int((dt == x).sum()), "bars": int(counts.loc["%d-%02d-%02d" % (x // 10000, x // 100 % 100, x % 100), "n"]),
             "vendor": "yahoo" if bool(counts.loc["%d-%02d-%02d" % (x // 10000, x // 100 % 100, x % 100), "yahoo"]) else "moomoo", "inputs_sha256": hs[int(x)]} for x in np.unique(dt)]
    have = {"%d-%02d-%02d" % (s["date"] // 10000, s["date"] // 100 % 100, s["date"] % 100) for s in sess}
    wd = [d.strftime("%Y-%m-%d") for d in pd.bdate_range("2025-11-20", "2026-12-02")]
    out = {"window": [LO, HI], "sessions_scorable": len(sess), "counted_after_warm_up": len(sess) - WARM, "first_counted_session": sess[WARM]["date"] if len(sess) > WARM else None,
           "bars_source": {"moomoo_monthly_files": [os.path.relpath(f, ns["L"].MM) for f in fs], "moomoo_used_to": "2026-11-25", "yahoo_store": "ag_work/a17_fwd/yahoo_SPY_1m.parquet", "yahoo_used_from": "2026-11-26"},
           "by_vendor": {"moomoo": sum(s["vendor"] == "moomoo" for s in sess), "yahoo": sum(s["vendor"] == "yahoo" for s in sess)},
           "short_sessions_under_390_bars": [s for s in sess if s["bars"] < 390], "decisions_total": int(len(dt)),
           "half_days_amendment_2": {int(x): {"decisions": int((dt == x).sum()), "last_decision_tm": int(tm[dt == x].max()), "bars": next(s["bars"] for s in sess if s["date"] == x)} for x in HALF_DAYS if (dt == x).any()},
           "weekdays_without_a_session": {d: ("NYSE holiday" if d in HOLIDAYS else "MISSING") for d in wd if d not in have},
           "days_with_bars_but_under_180": [d for d, r in counts.iterrows() if r["n"] < 180], "u_median_of_decision_rows": round(float(np.median(u)), 3),
           "inputs_npz_sha256": sha(npz), "inputs_npz_keys": sorted(np.load(npz).files), "wrapper_sha256": sha(wrap_i), "generated_sha256": sha(gen_i), "devcheck_npz_sha256": sha(npz_d),
           "script_sha256": sha(THIS), "sessions": sess}
    dump(out, F_SESS)
    P("[prep] stretch: %d scorable sessions (%d moomoo, %d yahoo), %d counted after the %d warm-up sessions, first counted %s; %d decision rows; keys written %s" % (
        len(sess), out["by_vendor"]["moomoo"], out["by_vendor"]["yahoo"], out["counted_after_warm_up"], WARM, out["first_counted_session"], len(dt), out["inputs_npz_keys"]))
    P("[prep] weekdays without a session: %s; sessions under 390 bars: %s" % (out["weekdays_without_a_session"], [(s["date"], s["bars"]) for s in out["short_sessions_under_390_bars"]]))
    assert set(out["half_days_amendment_2"]) == set(HALF_DAYS) and all(v["last_decision_tm"] <= 779 and v["bars"] <= 210 for v in out["half_days_amendment_2"].values()), "half-day cut not applied"
    P("[prep] half days (Amendment 2: no decision after 12:59, bars to 13:00 only): %s" % out["half_days_amendment_2"])
    P("[prep] PREP DONE [%.0fs]" % (time.time() - T0))

elif MODE == "power":
    S = json.load(open(F_SESS)); assert S["script_sha256"] == sha(THIS), "prep was run with another version of this script: run prep again"
    K = S["sessions_scorable"] - WARM; G = pd.read_csv(GATE_TRADES); assert len(G) == 907
    graw = G["result_c"].to_numpy(float); gnet = graw - COST; gdates = G["date"].to_numpy(); gweeks = week_of(gdates)
    _, counted = gate_blocks(); fj = json.load(open(GATE_FOLDS)); fj = fj.get("folds", fj); assert {k: len(v) for k, v in counted.items()} == {k: fj[k]["counted_sessions"] for k in counted}
    days = np.concatenate(list(counted.values())); assert np.isin(gdates, days).all()
    dweek = week_of(days); W = []
    for w in np.unique(dweek):
        dd = days[dweek == w]; m = np.isin(gdates, dd); W.append((len(dd), graw[m], np.searchsorted(dd, gdates[m])))   # before-cost results
    P("[power] stretch counted sessions K = %d (%d scorable - %d); gate: %d counted sessions in %d weeks, %d trades, mean after cost %+.3f" % (K, S["sessions_scorable"], WARM, len(days), len(W), len(gnet), gnet.mean()))
    out = {"K_counted_sessions": K, "gate_weeks": len(W), "gate_counted_sessions": int(len(days)), "draws": 2000, "bootstrap_draws_each": 10000, "scenarios": {}}
    # primary word at 9 cents, pooled (true mean +9.0 and 0); AMENDMENT 2, SHARES-COST word at 2 cents on the stretch alone (+16.0 = +18.0 - 2, and 0)
    for cost, true_mean, seed in ((COST, 9.0, 91), (COST, 0.0, 90), (SHARES, 16.0, 93), (SHARES, 0.0, 92)):
        gnet = graw - cost; rng = np.random.default_rng(seed); shift = true_mean - float(gnet.mean()) - cost; rec = []   # stretch after cost = raw - cost + (true_mean - mean(gnet))
        for it in range(2000):                                                 # weeks of the gate drawn with replacement until K counted sessions
            vals, wks, dys, n, k = [], [], [], 0, 0
            while n < K:
                ns_, v, di = W[rng.integers(len(W))]; n += ns_; vals.append(v + shift); wks += ["S%04d" % k] * len(v); dys.append(k * 10 + di); k += 1
            v = np.concatenate(vals); sw_, sd_ = np.array(wks, dtype=object), np.concatenate(dys)
            if cost == COST: w = words(v, None, gnet, gdates, seed=seed * 100000 + it, st_weeks=sw_, st_days=sd_); p = w["pooled_weekly_bootstrap_p"]
            else: w = shares_word(v, None, seed=seed * 100000 + it, st_weeks=sw_, st_days=sd_); p = w["stretch_weekly_bootstrap_p"]
            rec.append((len(v), w["stretch_mean_after_cost_c"], p, w["word"] == "CONFIRMED", w["word"] == "CONTRADICTED", n))
        R = pd.DataFrame(rec, columns=["trades", "mean", "p", "confirmed", "contradicted", "sessions"]); alpha = 0.025 if cost == COST else 0.05
        key = "cost_%dc_true_mean_%+.1f" % (cost, true_mean)
        out["scenarios"][key] = {"cost_c": cost, "word": "primary (pooled with the gate)" if cost == COST else "SHARES-COST (stretch alone, Amendment 2)", "seed": seed,
            "gate_mean_after_this_cost_c": round(float(gnet.mean()), 3), "P_CONFIRMED": round(float(R["confirmed"].mean()), 4), "P_stretch_mean_above_0": round(float((R["mean"] > 0).mean()), 4),
            "P_p_at_most_alpha": round(float((R["p"] <= alpha).mean()), 4), "alpha": alpha, "p_is": "pooled weekly bootstrap" if cost == COST else "stretch-alone weekly bootstrap",
            "P_CONTRADICTED": round(float(R["contradicted"].mean()), 4), "median_p": round(float(R["p"].median()), 4),
            "mean_trades": round(float(R["trades"].mean()), 1), "trades_5_95": [int(R["trades"].quantile(0.05)), int(R["trades"].quantile(0.95))], "sd_of_stretch_mean_c": round(float(R["mean"].std()), 2),
            "mean_sessions_drawn": round(float(R["sessions"].mean()), 1)}
        P("[power] cost %d cents, true mean %+.1f: %s [%.0fs]" % (cost, true_mean, out["scenarios"][key], time.time() - T0))
    out["script_sha256"] = sha(THIS); dump(out, F_POWER); P("[power] POWER DONE [%.0fs]" % (time.time() - T0))

elif MODE == "rehearse":
    G = pd.read_csv(GATE_TRADES); gj = json.load(open(GATE_RES)); ST = gate_as_stretch(G); blocks, counted = gate_blocks(); chk = {}
    # 1. the gate trades fed as the stretch
    A = analyse(ST, G, blocks); al = A["shown"]["stretch_alone"]; gs = A["shown"]["gate_stats_function_on_the_stretch"]
    p0 = words(np.zeros(0), np.zeros(0, np.int64), G["result_c"].to_numpy(float) - COST, G["date"].to_numpy())["pooled_weekly_bootstrap_p"]
    wo2 = A["shown"]["total_without_two_best_days_c"]; t10 = sum(d["after_cost_c"] for d in A["shown"]["ten_best_days"]) / A["shown"]["total_after_cost_c"]
    chk["stats_reproduce_gate_pooled"] = {"gate_stats_dict_identical": gs == gj["pooled"], "weekly_bootstrap_p_stretch_alone": al["weekly_bootstrap_p_after_cost"], "pooled_p_with_empty_stretch": p0,
        "gate_p": gj["tests"]["weekly_bootstrap_p_after_cost"], "without_two_best_days_c": wo2, "gate_without_two_best_days_c": gj["tests"]["after_cost_total_without_2_best_days_c"],
        "mean_after_cost_c": al["mean_after_cost_c"], "se_day_c": al["se_day_c"], "t_by_day": al["t_after_cost_by_day"], "t_by_week": al["t_after_cost_by_week"], "ten_best_days_share_pct": round(100 * t10, 1),
        "plan_section_17": {"after_cost": 9.0, "se": 6.0, "t_by_day": 1.50, "t_by_week": 1.38, "p_boot": 0.084, "wo2": 5197.4, "ten_best_share_pct": 102}}
    c = chk["stats_reproduce_gate_pooled"]
    c["pass"] = bool(c["gate_stats_dict_identical"] and al["weekly_bootstrap_p_after_cost"] == c["gate_p"] and p0 == c["gate_p"] and wo2 == c["gate_without_two_best_days_c"]
                     and abs(al["mean_after_cost_c"] - 9.0) <= 0.005 and abs(al["se_day_c"] - 6.02) <= 0.005 and abs(al["t_after_cost_by_day"] - 1.50) <= 0.006 and abs(al["t_after_cost_by_week"] - 1.38) <= 0.006)
    P("[rehearse] 1. gate trades as the stretch: %s" % c)
    # 2. the corrected day permutation on the gate trades (Antigravity: 0.0257 on counted days, 10,000 draws)
    pm = A["shown"]["day_permutation"]; chk["corrected_permutation_on_gate_trades"] = {**pm, "antigravity_p_after_cost_counted_days": 0.0257, "pass": bool(abs(pm["p_after_cost"] - 0.0257) <= 0.008)}
    P("[rehearse] 2. corrected permutation on the gate trades: %s" % chk["corrected_permutation_on_gate_trades"])
    # 3. coin outcomes: the gate trades as the stretch, after-cost result replaced by a fair coin of the same size
    coin = []
    for s in range(1, 21):
        r = np.random.default_rng(5000 + s); v = np.where(r.random(len(ST)) < 0.5, 1.0, -1.0) * np.abs(ST["after_cost_c"].to_numpy())
        w = words(v, ST["date"].to_numpy(), G["result_c"].to_numpy(float) - COST, G["date"].to_numpy()); coin.append({"seed": 5000 + s, "word": w["word"], "stretch_mean": round(w["stretch_mean_after_cost_c"], 2), "pooled_p": w["pooled_weekly_bootstrap_p"]})
    nc = sum(x["word"] == "CONFIRMED" for x in coin); chk["coin_20_seeds"] = {"runs": coin, "confirmed": nc, "pass": nc <= 1}
    P("[rehearse] 3. coin outcomes, 20 seeds: CONFIRMED %d times (allowed 1): %s" % (nc, [(x["word"], x["stretch_mean"], round(x["pooled_p"], 3)) for x in coin]))
    # AMENDMENT 2. 1b: the gate trades at the 2-cent shares cost, as the stretch, through the stretch-alone SHARES-COST word; 3b: coin outcomes
    g2 = G["result_c"].to_numpy(float) - SHARES; al2 = line(ST.assign(after_cost_c=ST["result_c"] - SHARES)); ws = A["words_shares_cost"]
    wd = shares_word(g2, G["date"].to_numpy())
    c1b = {"mean_after_2c": al2["mean_after_cost_c"], "expected_gate_before_cost_less_2": round(gj["pooled"]["mean_c"] - SHARES, 2), "se_day_c": al2["se_day_c"], "se_day_at_9c": al["se_day_c"],
           "t_by_day": al2["t_after_cost_by_day"], "t_by_week": al2["t_after_cost_by_week"], "weekly_bootstrap_p_line": al2["weekly_bootstrap_p_after_cost"], "weekly_bootstrap_p_word": wd["stretch_weekly_bootstrap_p"],
           "total_after_2c": al2["total_after_cost_c"], "expected_total": round(float(g2.sum()), 1), "word": wd["word"], "word_in_analyse": ws["word"], "basis": ws["basis"], "alpha": ws["alpha"]}
    c1b["pass"] = bool(abs(c1b["mean_after_2c"] - c1b["expected_gate_before_cost_less_2"]) <= 0.005 and c1b["se_day_c"] == c1b["se_day_at_9c"] and c1b["weekly_bootstrap_p_line"] == c1b["weekly_bootstrap_p_word"]
                       and c1b["total_after_2c"] == c1b["expected_total"] and wd == ws and ws["basis"] == "stretch alone" and ws["cost_c"] == SHARES)
    chk["shares_cost_gate_trades_as_stretch"] = c1b; P("[rehearse] 1b. gate trades at the 2-cent shares cost: %s" % c1b)
    coin2 = []
    for s in range(1, 21):
        r = np.random.default_rng(6000 + s); v = np.where(r.random(len(ST)) < 0.5, 1.0, -1.0) * np.abs(ST["result_c"].to_numpy() - SHARES)
        w = shares_word(v, ST["date"].to_numpy()); coin2.append({"seed": 6000 + s, "word": w["word"], "stretch_mean": round(w["stretch_mean_after_cost_c"], 2), "stretch_p": w["stretch_weekly_bootstrap_p"]})
    nc2 = sum(x["word"] == "CONFIRMED" for x in coin2); chk["coin_20_seeds_shares_cost"] = {"runs": coin2, "confirmed": nc2, "pass": nc2 <= 1}
    P("[rehearse] 3b. coin outcomes, SHARES-COST word on the stretch alone, 20 seeds: CONFIRMED %d times (allowed 1): %s" % (nc2, [(x["word"], x["stretch_mean"], round(x["stretch_p"], 3)) for x in coin2]))
    # 4. the start marker and the read-only result, in a temporary folder
    tmp = tempfile.mkdtemp(prefix="marker_test_", dir=RES); mk = os.path.join(tmp, "READ_STARTED"); rs = os.path.join(tmp, "result.json"); m4 = {}
    marker_create(mk); m4["first_marker_created"] = os.path.exists(mk)
    try: marker_create(mk); m4["second_marker_refused"] = False
    except FileExistsError: m4["second_marker_refused"] = True
    result_write(rs, {"x": 1}); m4["result_mode_octal"] = oct(os.stat(rs).st_mode & 0o777)
    try: open(rs, "w"); m4["result_write_refused"] = False
    except PermissionError: m4["result_write_refused"] = True
    try: result_write(rs, {"x": 2}); m4["second_result_refused"] = False
    except AssertionError: m4["second_result_refused"] = True
    m4["result_unchanged"] = json.load(open(rs)) == {"x": 1}; m4["pass"] = bool(m4["first_marker_created"] and m4["second_marker_refused"] and m4["result_mode_octal"] == "0o444" and m4["result_write_refused"] and m4["second_result_refused"] and m4["result_unchanged"])
    for f in (mk, rs): os.chmod(f, 0o644)
    shutil.rmtree(tmp); chk["marker_and_read_only_result"] = m4; P("[rehearse] 4. marker and read-only result: %s" % m4)
    # 5. the option code on a synthetic chain (no real option price is read)
    tmp = tempfile.mkdtemp(prefix="chain_test_", dir=RES); os.makedirs(os.path.join(tmp, "options")); rr = np.random.default_rng(7); spyc = {}; mrows = []
    for d in ("2030-01-07", "2030-01-08", "2030-01-09"):
        di = int(d.replace("-", "")); S_ = 500.0 + np.cumsum(rr.normal(0, 0.05, 390)); ms = np.arange(571, 961); spyc.update({(di, int(m)): float(s) for m, s in zip(ms, S_)}); rows = []
        e = dtm.date.fromisoformat(d).strftime("%y%m%d")
        for right in ("C", "P"):
            for K in np.arange(495.0, 506.0):
                px = np.round(np.maximum(0.0, (S_ - K) if right == "C" else (K - S_)) + 1.0, 2)
                t_ = pd.to_datetime(d + " 00:00").tz_localize("America/New_York") + pd.to_timedelta(ms, unit="min")
                rows.append(pd.DataFrame({"ts_recv": t_.tz_convert("UTC"), "ts_event": (t_ - pd.Timedelta(seconds=30)).tz_convert("UTC"), "price": px, "bid_px_00": px - 0.01, "ask_px_00": px + 0.01,
                                          "symbol": "SPY   %s%s%08d" % (e, right, int(K * 1000))}))
        pd.concat(rows, ignore_index=True).sort_values(["symbol", "ts_recv"]).to_parquet(os.path.join(tmp, "options", d + ".parquet"), index=False)
        mrows.append({"date": d, "last_stamp_utc": "%s 21:00:00+00:00" % d})
    mrows.append({"date": "2030-01-10", "last_stamp_utc": "2030-01-10 14:26:00+00:00"}); pd.DataFrame(mrows).to_csv(os.path.join(tmp, "manifest.csv"), index=False)
    TT = pd.DataFrame({"date": [20300107, 20300108, 20300109, 20300110, 20300111], "tm": [595, 700, 800, 600, 600], "action": ["call_target", "put_target", "call_target", "call_target", "put_target"],
                       "u": [0.7, 1.0, 1.5, 1.0, 1.0], "result_c": [10.0, -5.0, 3.0, 1.0, 2.0], "entm": [600, 705, 805, 605, 605], "exm": [630, 735, 806, 640, 640]})
    TT["spy_in"] = [spyc.get((d, m), 500.0) for d, m in zip(TT["date"], TT["entm"])]
    summ, R = reprice(TT, spyc, tmp, min_timing_days=3); r0 = R.iloc[0]; K0 = float(np.arange(495.0, 506.0)[np.argmin(np.abs(np.arange(495.0, 506.0) - r0["spy_in"]))])
    pin = round(max(0.0, spyc[(20300107, 600)] - K0) + 1.0, 2); pout = round(max(0.0, spyc[(20300107, 630)] - K0) + 1.0, 2)
    ok5 = bool(summ.get("timing_check_corr_by_shift", {}).get(0) is not None and max(summ["timing_check_corr_by_shift"], key=lambda s: summ["timing_check_corr_by_shift"][s] or -9) == 0
               and r0["priced"] and abs(r0["strike"] - K0) < 1e-9 and abs(r0["A_usd"] - 100 * (pout - pin - FEE)) < 1e-6 and abs(r0["B_usd"] - 100 * ((pout - 0.01) - (pin + 0.01) - FEE)) < 1e-6
               and summ["not_covered"] == 2 and summ["priced"] == 3)
    chk["option_code_on_synthetic_chain"] = {"summary": summ, "expected_first_trade_A_usd": round(100 * (pout - pin - FEE), 3), "got": round(float(r0["A_usd"]), 3), "pass": ok5}
    shutil.rmtree(tmp); P("[rehearse] 5. option code on a synthetic chain: timing %s, priced %s, not covered %s, A_usd %.3f (expected %.3f) -> %s" % (
        summ.get("timing_check_corr_by_shift"), summ.get("priced"), summ.get("not_covered"), r0["A_usd"], 100 * (pout - pin - FEE), ok5))
    # 6. the read's scoring code (the forward scorer's own loop, as patched for the read) on seen days 1 Aug - 19 Nov 2025, in a
    #    temporary folder. These days are IN-SAMPLE for the frozen fit (trained to 12 Nov 2025): mechanics only, no result is kept.
    S = json.load(open(F_SESS)); assert S["script_sha256"] == sha(THIS), "prep was run with another version of this script: run prep again"
    npz_d = os.path.join(RES, WIN["devcheck"][2]); assert sha(npz_d) == S["devcheck_npz_sha256"]
    ns, par, fwd = scorer(); fwd_d = patched(fwd, [('assert int(dt.min()) >= 20251120 and int(dt.max()) <= 20261202, "a row outside the reserved stretch"',
                                                   'assert int(dt.min()) >= 20250801 and int(dt.max()) <= 20251119, "a row outside the seen check window"')], "rehearsal")
    tmp = tempfile.mkdtemp(prefix="devcheck_", dir=RES); shutil.copy(npz_d, os.path.join(tmp, "stretch_full_SPY_n1.npz"))
    r6, TT6, _ = score_and_analyse(ns, fwd_d, tmp, None, G); DD = pd.read_csv(os.path.join(tmp, "n6_reserved_days.csv")); nd = int(len(np.unique(np.load(npz_d)["dec_dt"])))
    bar = DD.set_index("date")["bar_units"] if "bar_units" in DD else pd.Series(dtype=float); TT6 = TT6.sort_values(["date", "tm"])
    one = all((g["tm"].to_numpy()[1:] >= g["exm"].to_numpy()[:-1]).all() for _, g in TT6.groupby("date"))
    c6 = {"sessions": nd, "sessions_scored": r6["sessions_scored"], "counted": r6["counted_sessions"], "trades": int(len(TT6)), "score_files": len(glob.glob(os.path.join(tmp, "scores", "*.npz"))),
          "all_trades_on_counted_days": bool(TT6["date"].isin(DD.loc[DD["status"] == "counted", "date"]).all()), "one_position_at_a_time": bool(one),
          "every_entry_at_or_above_its_day_bar_and_above_0": bool(len(TT6) and (TT6["score_units"].to_numpy() >= bar.reindex(TT6["date"]).to_numpy() - 1e-4).all() and (TT6["score_units"] > 0).all()),
          "after_cost_is_result_less_9": bool(np.allclose(TT6["after_cost_c"], TT6["result_c"] - COST, atol=0.011)), "word_computed": r6["words"]["word"] in ("CONFIRMED", "NOT CONFIRMED", "CONTRADICTED"),
          "shown_items": sorted(r6["shown"]), "option_frame_columns_ok": bool({"entm", "exm", "spy_in"} <= set(TT6.columns)), "note": "in-sample days for the frozen fit: mechanics only, no result kept"}
    c6["pass"] = bool(c6["sessions_scored"] == nd and c6["counted"] == nd - WARM and c6["score_files"] == nd and c6["trades"] > 0 and c6["all_trades_on_counted_days"] and c6["one_position_at_a_time"]
                      and c6["every_entry_at_or_above_its_day_bar_and_above_0"] and c6["after_cost_is_result_less_9"] and c6["word_computed"])
    shutil.rmtree(tmp); assert not glob.glob(os.path.join(RES, "scores", "*.npz")); chk["read_scoring_code_on_seen_days"] = c6
    P("[rehearse] 6. the read's scoring code on seen days (mechanics only): %s" % {k: v for k, v in c6.items() if k != "shown_items"})
    out = {"checks": chk, "shown_items_on_gate_trades_as_stretch": A, "pass": bool(all(v["pass"] for v in chk.values())), "script_sha256": sha(THIS), "scripts": script_hashes()}
    dump(out, F_REH); P("[rehearse] REHEARSAL %s [%.0fs]" % ("PASS" if out["pass"] else "FAIL", time.time() - T0))

elif MODE == "read":
    assert os.path.exists(GO), "no independent review GO on file (%s): the read does not start" % GO
    for f, nm in ((F_PARITY, "parity"), (F_SESS, "prep"), (F_POWER, "power"), (F_REH, "rehearse")):
        j = json.load(open(f)); assert j["script_sha256"] == sha(THIS), "%s was run with another version of this script" % nm
    assert json.load(open(F_PARITY))["pass"] and json.load(open(F_REH))["pass"], "parity or rehearsal not passed"
    assert not glob.glob(os.path.join(RES, "scores", "*.npz")), "stored stretch scores exist before the read"
    marker_create(MARKER); started = dtm.datetime.now(dtm.timezone.utc).isoformat(); P("[read] START MARKER written %s" % MARKER)
    S = json.load(open(F_SESS)); npz_i = os.path.join(RES, WIN["inputs"][2]); assert sha(npz_i) == S["inputs_npz_sha256"], "prep's inputs file changed"
    npz, gen_f, wrap_f = build("full")
    with np.load(npz) as A_, np.load(npz_i) as B_:
        for k in B_.files: assert np.array_equal(A_[k], B_[k], equal_nan=True), "the read's inputs differ from prep's: " + k
    ns, par, fwd = scorer(); G = pd.read_csv(GATE_TRADES)
    r_, TT, sc = score_and_analyse(ns, fwd, RES, {s["date"]: s["inputs_sha256"] for s in S["sessions"]}, G)
    res = {"prereg": "PREREG_2026-12-10_n6-reserved-year-read_v1.md", "started_utc": started}; res.update(r_)
    P("[read] WORD: %s | %s" % (res["words"]["word"], res["words"])); P("[read] SHARES-COST word (2 cents, stretch alone, secondary): %s | %s" % (res["words_shares_cost"]["word"], res["words_shares_cost"]))
    P("[read] half days (Amendment 2): %s" % res["half_days"])
    dump(res, RESULT + ".partial")
    try:                                                                       # shown, not gated: an error here never changes the word
        summ, R = reprice(TT, sc, CHAIN); R.to_csv(os.path.join(RES, "n6_reserved_option_trades.csv"), index=False); res["options"] = summ
    except Exception as e:                                                     # noqa: BLE001
        res["options"] = {"error": repr(e)}
    res["finished_utc"] = dtm.datetime.now(dtm.timezone.utc).isoformat(); res["frozen_model_sha256"] = frozen_hash()
    outs = [npz, npz_i, wrap_f, gen_f, F_SESS, F_PARITY, F_POWER, F_REH, os.path.join(RES, "n6_reserved_days.csv"), os.path.join(RES, "n6_reserved_trades.csv")] + sorted(glob.glob(os.path.join(RES, "scores", "*.npz")))
    if os.path.exists(os.path.join(RES, "n6_reserved_option_trades.csv")): outs.append(os.path.join(RES, "n6_reserved_option_trades.csv"))
    res["hashes"] = {"scripts": script_hashes(), "outputs": {os.path.relpath(f, AG): sha(f) for f in outs}}
    result_write(RESULT, res); os.remove(RESULT + ".partial")
    for f in outs: os.chmod(f, 0o444)
    P("[read] RESULT written read-only: %s | WORD %s [%.0fs]" % (RESULT, res["words"]["word"], time.time() - T0))
