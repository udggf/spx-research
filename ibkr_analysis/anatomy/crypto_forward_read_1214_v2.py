"""The 14 Dec 2026 forward read of the candidates queued on 8 Dec, on the NEW-RULE forward rows (the pilot's decisions from 7 Dec on).
Rules exactly as written in:
  PREREG_2026-12-08_crypto-side-and-clock-phase_v1.md        P1  skip windows opening at :00
  PREREG_2026-12-08_crypto-loss-cut-vol-and-us-open_v1.md    V2  skip the quiet third (rv60 cut points per coin from earlier days' trades)
  PREREG_2026-12-08_crypto-same-window-sizing_v1.md          K+  stake x2 in windows where 3+ coins trade
  PREREG_2026-12-08_crypto-loss-cut-day-and-agreement_v1.md  A4  stake 1 S1-only, 1.5 both / M2-only
  PREREG_2026-12-08_crypto-1m5m-card-own-trades_v1.md        C3  the frozen 1m/5m card as its own trades (and G1: busy windows only)
  PREREG_2026-12-08_crypto-cap-real-fee_v1.md                R1  real fee in the rule
  PREREG_2026-12-08_crypto-calibrated-edge_v1.md             C2  calibrated chances, 2c
Run on train2 ~/mm/crypto1s after `fwd_rows_export_v1.py` (VPS) has written fwd_rows_v1.json here.
  python crypto_forward_read_1214_v1.py           the read (only on or after 14 Dec 11:00 AEST)
  python crypto_forward_read_1214_v1.py --dry     mechanics test: every outcome replaced by a coin flip (seed 1); nothing is learned from it"""
import datetime as dt
import json
import sys
import numpy as np
import pandas as pd

DRY = "--dry" in sys.argv
if not DRY: assert dt.datetime.now(dt.timezone.utc) >= dt.datetime(2026, 12, 14, 1, 0, tzinfo=dt.timezone.utc), "the read opens 14 Dec 11:00 AEST"
R = json.load(open("fwd_rows_v1.json"))
rng = np.random.default_rng(1)
rows = []
for r in R:
    if r.get("up") is None or not r.get("books"): continue
    up = int(rng.integers(0, 2)) if DRY else int(r["up"])
    ask = {s: (r["books"].get(s, {}).get("asks") or [[None]])[0][0] for s in ("Up", "Down")}
    o = r.get("order") or {}; models = o.get("models") or {}
    rows.append(dict(coin=r["coin"], t0=r["t0"], up=up, ask_up=ask["Up"], ask_dn=ask["Down"], side2=r.get("side2"), p2=r.get("p2_side"),
                     side3=r.get("side3"), p3=r.get("p3_side"), rv60=(r.get("feats") or {}).get("rv60"), r15m=(r.get("feats") or {}).get("r15m"), r60m=(r.get("feats") or {}).get("r60m"), order_side=o.get("side") if models else None,
                     by=("both" if models.get("S1-base", {}).get("ok") and models.get("M2", {}).get("ok") else "S1" if models.get("S1-base", {}).get("ok") else "M2") if o.get("side") else None,
                     rule=o.get("rule") if models else None))   # v2: the order rule in force (v1.16 from 10 Dec 19:32 AEST: S1-base, M2 recorded only)
W = pd.DataFrame(rows); print(f"{'DRY RUN (coin-flip outcomes)' if DRY else 'READ'}: {len(W)} coin-windows with books and results, {W.t0.nunique()} windows, "
                              f"{pd.to_datetime(W.t0.min(), unit='s')} to {pd.to_datetime(W.t0.max(), unit='s')} UTC")
fpub = lambda c, a: np.where(c == "BTC", 0.05, 0.01) * a * (1 - a)  # noqa: E731
f07 = lambda a: 0.07 * a * (1 - a)  # noqa: E731
days = np.arange(W.t0.min() // 86400, W.t0.max() // 86400 + 1)


def ret_of(side_up, ask, coin, up):
    won = np.where(side_up, up == 1, up == 0).astype(float); return won / (ask + fpub(coin, ask)) - 1, won


def stats(t0, r):
    r = pd.Series(np.asarray(r, float), index=t0); d = r.groupby(r.index // 86400).sum().reindex(days, fill_value=0.0)
    pw = r.groupby(level=0).sum().sort_index(); cum = np.r_[0, pw.cumsum().values]
    return dict(n=int(r.notna().sum()), mean=float(r.mean()), total=float(r.sum()), sharpe=float(d.mean() / d.std() * np.sqrt(365)) if d.std() > 0 else np.nan,
                worst=float(d.min()), drop=float((np.maximum.accumulate(cum) - cum).max()))


def show(nm, S): print(f"  {nm}: trades {S['n']}, {S['mean']:+.1%} a trade, total {S['total']:+.2f}, Sharpe {S['sharpe']:.1f}, worst day {S['worst']:+.2f}, drop {S['drop']:.2f}")


# ---- the live rule's trades (HOLD)
T = W[W.order_side.notna()].copy(); T["side_up"] = T.order_side == "Up"; T["ask"] = np.where(T.side_up, T.ask_up, T.ask_dn)
T = T[T.ask.notna()]; T["ret"], T["won"] = ret_of(T.side_up.values, T.ask.values, T.coin.values, T.up.values)
H = stats(T.t0, T.ret); print("LIVE RULE (HOLD):"); show("HOLD", H)
for rl, g in T.groupby("rule"): show(f"HOLD under '{rl}' ({pd.to_datetime(g.t0.min(), unit='s'):%d %b %H:%M} - {pd.to_datetime(g.t0.max(), unit='s'):%d %b %H:%M} UTC)", stats(g.t0, g.ret))
T["minute"] = (T.t0 % 3600) // 60; T["k"] = T.groupby("t0").t0.transform("size")

# P1
print("P1 skip :00 opens:"); m00 = T.minute == 0
print(f"  :00 {m00.sum()} trades {T.ret[m00].mean():+.1%}; others {(~m00).sum()} {T.ret[~m00].mean():+.1%}"); S = stats(T.t0[~m00], T.ret[~m00]); show("P1", S)
print("  P1 CONFIRMED" if T.ret[m00].mean() < T.ret[~m00].mean() and S["sharpe"] > H["sharpe"] else "  P1 not confirmed")

# V2 (cut points per coin from earlier days' trades: the 574 backtest trades' rv60 plus earlier forward days)
BT = pd.read_parquet("realask_solxrp_rows_v2.parquet")[["coin", "t0", "rv60"]]
BT = pd.concat([BT, pd.read_parquet("panel_dev_v1.parquet", columns=["coin", "t0", "rv60"])]).drop_duplicates(["coin", "t0"])
E = pd.DataFrame(json.load(open("exit_paths_v1.json")))[["coin", "t0"]].merge(BT, on=["coin", "t0"])
lo = []
for i, x in T.iterrows():
    prev = pd.concat([E[E.coin == x.coin].rv60, T[(T.coin == x.coin) & (T.t0 // 86400 < x.t0 // 86400)].rv60]).dropna()
    lo.append(np.quantile(prev, 1 / 3) if len(prev) >= 15 else np.nan)
T["quiet"] = (T.rv60 < np.array(lo)).fillna(False)
print("V2 skip the quiet third:"); q = T.quiet.astype(bool)
print(f"  quiet {q.sum()} trades {T.ret[q].mean():+.1%}; others {(~q).sum()} {T.ret[~q].mean():+.1%}"); S = stats(T.t0[~q], T.ret[~q]); show("V2", S)
print("  V2 CONFIRMED" if T.ret[q].mean() < T.ret[~q].mean() and S["sharpe"] > H["sharpe"] and S["drop"] < H["drop"] else "  V2 not confirmed")

# K+ and A4 (stakes rescaled to an average of 1)
print("K+ stake x2 when 3+ coins trade:"); k3 = T.k >= 3
print(f"  k>=3 {k3.sum()} trades {T.ret[k3].mean():+.1%}; k=1 {(T.k == 1).sum()} {T.ret[T.k == 1].mean():+.1%}")
st_ = np.where(k3, 2.0, 1.0); S = stats(T.t0, T.ret * st_ / st_.mean()); show("K+", S)
print("  K+ CONFIRMED" if T.ret[k3].mean() > T.ret[T.k == 1].mean() and S["sharpe"] > H["sharpe"] else "  K+ not confirmed")
print("A4 stake by who cleared:"); print("  " + "; ".join(f"{b}: {(T.by == b).sum()} trades {T.ret[T.by == b].mean():+.1%}" for b in ("both", "S1", "M2")))
st_ = np.where(T.by == "S1", 1.0, 1.5); S = stats(T.t0, T.ret * st_ / st_.mean()); show("A4", S)
print("  A4 CONFIRMED" if S["sharpe"] > H["sharpe"] else "  A4 not confirmed")

# R1 / C2 beside the live rule (re-selected from both models' chances and the decision books)
from sklearn.isotonic import IsotonicRegression  # noqa: E402
cal = {}
for k, f, col in (("2", "wf_s1base_preds.parquet", "p"), ("3", "wf_mech_base_preds.parquet", "p_m2")):
    P = pd.read_parquet(f, columns=["t0", col, "up"]); P = P[(P.t0 >= 1767225600) & (P.t0 < 1795219200)].dropna()
    cal[k] = IsotonicRegression(y_min=0.5, y_max=0.99, out_of_bounds="clip").fit(np.maximum(P[col], 1 - P[col]), np.where(P[col] >= .5, P.up == 1, P.up == 0))


def select(maxfee, margin, calibrated, mode="either"):
    """The live order path's form: cap = min(floor((side chance - largest fee - margin) x 100) / 100, 0.60); a model clears when its side's best
    ask <= cap; order when one clears and they do not oppose; buy at the best ask. maxfee(coin) = the fee at 0.50 for that coin."""
    cl, s, a = {}, {}, {}
    for k in ("2", "3"):
        s[k] = (W["side" + k] == "Up").values; a[k] = np.where(s[k], W.ask_up, W.ask_dn).astype(float); ps = W["p" + k].astype(float).values
        ps = cal[k].predict(np.nan_to_num(ps, nan=0.5)) if calibrated else ps
        cap = np.minimum(np.floor((ps - maxfee(W.coin.values) - margin) * 100 + 1e-9) / 100, 0.60)
        cl[k] = np.nan_to_num(a[k], nan=9) <= cap + 1e-9
    c1, c2 = cl["2"], cl["3"]
    take = {"either": (c1 | c2) & ~(c1 & c2 & (s["2"] != s["3"])), "S1-base alone": c1, "M2 alone": c2, "both clear": c1 & c2 & (s["2"] == s["3"])}[mode]
    if mode == "M2 alone": c1 = np.zeros(len(c1), bool)   # side and ask from M2
    side_up = np.where(c1, s["2"], s["3"]); ask = np.where(c1, a["2"], a["3"]); r, _ = ret_of(side_up, ask, W.coin.values, W.up.values)
    ok = take & np.isfinite(r) & (ask > 0)
    return stats(W.t0[ok], r[ok])


print("Selection rules on all coin-windows (by Sharpe; owner: choose the highest Sharpe):")
for nm, args in (("live rule re-selected", (lambda c: np.full(len(c), 0.0175), 0.03, False)),
                 ("R1 real fee 3c", (lambda c: np.where(c == "BTC", 0.0125, 0.0025), 0.03, False)),
                 ("C2 calibrated 2c", (lambda c: np.full(len(c), 0.0175), 0.02, True))):
    show(nm, select(*args))
print("The four rules of PREREG_2026-12-07_crypto-newrule-total-profit-read_v1.md (margin 0.03, largest fee; owner: highest Sharpe):")
for mode in ("either", "S1-base alone", "M2 alone", "both clear"): show(mode, select(lambda c: np.full(len(c), 0.0175), 0.03, False, mode))

# C3 / G1: the frozen card (votes need the 1-second files for these days on train2)
try:
    exec(open("crypto_1m5m_scorecard_v2.py").read().split("BUILD = span")[0])   # noqa: S102  span, VOTES  (v2 card, label fixed 8 Dec)
    d0, d1 = pd.to_datetime(W.t0.min(), unit="s").date(), pd.to_datetime(W.t0.max(), unit="s").date()
    V = span(["BTC", "ETH", "SOL", "XRP"], d0, d1)[["coin", "t0"] + VOTES]  # noqa: F821
    X = W.merge(V, on=["coin", "t0"], how="inner"); S_ = X[VOTES].fillna(0).values @ np.array([0.0, 0.1, -0.1, 0.0, 0.0, -0.1, 0.1])
    act = np.abs(S_) >= 0.10 - 1e-9; sup = S_ > 0; ask = np.where(sup, X.ask_up, X.ask_dn).astype(float); r, won = ret_of(sup, ask, X.coin.values, X.up.values)
    ok = act & np.isfinite(r) & (ask <= 0.60)
    print(f"C3 card as its own trades: right {won[act].mean():.1%} where it acts ({act.sum()})"); show("C3", stats(X.t0[ok], r[ok]))
except Exception as e:  # noqa: BLE001
    print(f"C3 card: not run ({type(e).__name__}: {str(e)[:80]}) - the 1-second files for these days may not be on train2 yet")

# Chainlink lean (PREREG_2026-12-08_crypto-chainlink-lean-unseen_v1.md): S stake 1.5 / 1 / 0.5 and K3 skip when Chainlink leans against us > 2 bp
try:
    import glob, gzip, os  # noqa: E401
    CLp = {c: {} for c in ("BTC", "ETH", "SOL", "XRP")}
    for f in sorted(glob.glob(os.path.expanduser("~/ctouch/ag1_forward/raw/ticks/ticks_*.csv.gz"))):
        for line in gzip.open(f, "rt"):
            p = line.split(",")
            if len(p) >= 4 and p[1] == "px" and int(p[0]) % 900 == 895: CLp[p[2][:-3].upper()][int(p[0])] = float(p[3])
    bnc = {}
    def bn1(coin, ts):  # noqa: E301
        day = pd.to_datetime(ts, unit="s").strftime("%Y-%m-%d")
        if (coin, day) not in bnc:
            f = os.path.expanduser(f"~/mm/crypto1s/{coin}/{day}.parquet"); d = pd.read_parquet(f) if os.path.exists(f) else None
            bnc[(coin, day)] = dict(zip(d.ts, (d.high + d.low) / 2)) if d is not None else {}
        return bnc[(coin, day)].get(ts)
    def g_of(c, t0):  # noqa: E301
        a, b = CLp[c].get(t0 - 5), bn1(c, t0 - 5); return (a - b) / b * 1e4 if a is not None and b else np.nan
    t_lo = int(W.t0.min()) - 2 * 86400
    Gc = pd.DataFrame([(c, t, g_of(c, t)) for c in CLp for t in range(t_lo - t_lo % 900, int(W.t0.max()) + 900, 900)], columns=["coin", "t0", "g"]).sort_values(["coin", "t0"])
    Gc["med24"] = Gc.groupby("coin").g.transform(lambda s: s.shift(1).rolling(96, min_periods=40).median())
    TT = T.merge(Gc, on=["coin", "t0"], how="left"); TT["sgap"] = (TT.g - TT.med24) * np.where(TT.side_up, 1, -1); TT = TT[TT.sgap.notna()]
    print(f"Chainlink lean on {len(TT)} live-rule trades with a gap:")
    for lab, m in (("against > 2 bp", TT.sgap < -2), ("within 2 bp", TT.sgap.abs() <= 2), ("our way > 2 bp", TT.sgap > 2)):
        print(f"  {lab}: {m.sum()} trades, won {TT.won[m].mean():.0%}, {TT.ret[m].mean():+.1%} a trade")
    H2 = stats(TT.t0, TT.ret); show("flat (these trades)", H2)
    st_ = np.where(TT.sgap > 2, 1.5, np.where(TT.sgap < -2, 0.5, 1.0)); S = stats(TT.t0, TT.ret * st_ / st_.mean()); show("S", S)
    print("  S CONFIRMED" if TT.ret[TT.sgap > 2].mean() > TT.ret[TT.sgap < -2].mean() and S["sharpe"] > H2["sharpe"] else "  S not confirmed")
    k3 = ~(TT.sgap < -2); S = stats(TT.t0[k3], TT.ret[k3]); show("K3", S)
    print("  K3 CONFIRMED" if TT.ret[TT.sgap < -2].mean() < TT.ret[k3].mean() and S["sharpe"] > H2["sharpe"] else "  K3 not confirmed")
except Exception as e:  # noqa: BLE001
    print(f"Chainlink lean: not run ({type(e).__name__}: {str(e)[:80]})")

# B1 / B2 (PREREG_2026-12-08_crypto-bounce-in-steady-fall_v1.md): the bounce inside a steady fall / dip inside a steady rise
try:
    sgn = np.where(T.side_up, 1, -1)
    case = (sgn * np.sign(T.r15m.astype(float)) < 0) & (np.sign(T.r60m.astype(float)) == np.sign(T.r15m.astype(float))) & (T.r15m.astype(float).abs() >= 40)
    case = case.fillna(False).values.astype(bool)
    print(f"B1 / B2 the case: {case.sum()} trades {T.ret[case].mean():+.1%} a trade; the rest {(~case).sum()} {T.ret[~case].mean():+.1%}")
    S = stats(T.t0[~case], T.ret[~case]); show("B1 skip the case", S)
    print("  B1 CONFIRMED" if T.ret[case].mean() < T.ret[~case].mean() and S["sharpe"] > H["sharpe"] else "  B1 not confirmed")
    print("  (B2, 2c more edge in the case, needs both models' chances per trade: reported from the selection section's data at the read)")
except Exception as e:  # noqa: BLE001
    print(f"B1 / B2: not run ({type(e).__name__}: {str(e)[:80]})")

# M3 chart structure (PREREG_2026-12-08_crypto-m3-chart-structure_v1.md): A (now), B (+ M3 as a third vote), C (M3 alone), frozen m3_structure_v1.json
try:
    src = open("crypto_m3_structure_v1.py").read().split("cache = ")[0]; ns = {}; exec(src, ns)   # noqa: S102  build(), span(), FEATS (own namespace)
    d0, d1 = pd.to_datetime(W.t0.min(), unit="s").date(), pd.to_datetime(W.t0.max(), unit="s").date()
    V = ns["span"](["BTC", "ETH", "SOL", "XRP"], d0, d1); m3 = __import__("xgboost").XGBClassifier(); m3.load_model("m3_structure_v1.json")
    V["pm3"] = np.where(V[ns["FEATS"]].notna().all(axis=1), m3.predict_proba(V[ns["FEATS"]].fillna(0))[:, 1], np.nan)
    WM = W.merge(V[["coin", "t0", "pm3"]], on=["coin", "t0"], how="left")
    def sel3(use):  # noqa: E301
        cl, s, a = {}, {}, {}
        _lg = lambda p: np.log(np.clip(p, 1e-4, 1 - 1e-4) / (1 - np.clip(p, 1e-4, 1 - 1e-4)))
        u2 = np.where(WM.side2 == "Up", WM.p2.astype(float), 1 - WM.p2.astype(float)); u3 = np.where(WM.side3 == "Up", WM.p3.astype(float), 1 - WM.p3.astype(float))
        pb = pd.Series(1 / (1 + np.exp(-(_lg(u2) + _lg(u3) + _lg(WM.pm3.values)) / 3)), index=WM.index)
        chances = {"2": (WM.side2 == "Up", WM.p2.astype(float)), "3": (WM.side3 == "Up", WM.p3.astype(float)), "m3": (WM.pm3 >= .5, np.maximum(WM.pm3, 1 - WM.pm3)), "pb": (pb >= .5, np.maximum(pb, 1 - pb))}
        for k in use:
            up_, ps = chances[k]; s[k] = up_.values; a[k] = np.where(s[k], WM.ask_up, WM.ask_dn).astype(float)
            cap = np.minimum(np.floor((ps.values - 0.0175 - 0.03) * 100 + 1e-9) / 100, 0.60); cl[k] = (np.nan_to_num(a[k], nan=9) <= cap + 1e-9) & np.isfinite(ps.values)
        anyc = np.zeros(len(WM), bool); side = np.zeros(len(WM), bool); ask = np.full(len(WM), np.nan); opp = np.zeros(len(WM), bool)
        for k in use:
            new = cl[k] & ~anyc; side = np.where(new, s[k], side); ask = np.where(new, a[k], ask); opp |= cl[k] & anyc & (s[k] != side); anyc |= cl[k]
        ok = anyc & ~opp & (ask > 0); r, _ = ret_of(side, ask, WM.coin.values, WM.up.values)
        return stats(WM.t0[ok], r[ok])
    print(f"M3 on {WM.pm3.notna().sum()} coin-windows:")
    for nm, use in (("A now", ["2", "3"]), ("B + M3", ["2", "3", "m3"]), ("C M3 alone", ["m3"]), ("D1 blended (shown beside)", ["pb"])): show(nm, sel3(use))
except Exception as e:  # noqa: BLE001
    print(f"M3: not run ({type(e).__name__}: {str(e)[:80]})")

# CM continuous move (PREREG_2026-12-08_crypto-loss-cut-continuous-move_v1.md and ...-market-wide-move_v1.md): counts by the run of windows against
# us, and W0 (stated 8 Dec after the backtest, forward only): skip a trade when the coin's window now ending is going OUR way
try:
    UPW = {(c, t): u for c, t, u in zip(W.coin, W.t0, W.up)}; R15W = {(c, t): r for c, t, r in zip(W.coin, W.t0, W.r15m)}
    def _run(coin, t0, side_up):  # noqa: E301
        r = R15W.get((coin, t0)); r = float(r) if r is not None else np.nan
        if not (np.isfinite(r) and r != 0 and ((r < 0) == side_up)): return 0
        n, t = 1, t0 - 1800
        while UPW.get((coin, t)) is not None and (UPW[(coin, t)] == 1) != side_up: n += 1; t -= 900
        return n
    run = np.array([_run(x.coin, x.t0, bool(x.side_up)) for x in T.itertuples()]); brun = np.array([_run("BTC", x.t0, bool(x.side_up)) for x in T.itertuples()])
    for nm, v in (("coin's run against us", run), ("BTC's run against us", brun)):
        print(f"CM {nm}: " + "; ".join(f"{lab}: {m.sum()} trades, won {T.won[m].mean():.0%}, {T.ret[m].mean():+.1%}" for lab, m in (("0", v == 0), ("1-3", (v >= 1) & (v <= 3)), ("4+", v >= 4)) if m.sum()))
    keep = run >= 1; S = stats(T.t0[keep], T.ret[keep]); show("W0 skip when the window now ending is going our way", S)
    print(f"  W0 removes losses {int((~keep & (T.won == 0)).sum())}, wins {int((~keep & (T.won == 1)).sum())}")
    print("  W0 CONFIRMED" if T.ret[~keep].mean() < T.ret[keep].mean() and S["sharpe"] > H["sharpe"] and S["drop"] < H["drop"] else "  W0 not confirmed")
except Exception as e:  # noqa: BLE001
    print(f"CM: not run ({type(e).__name__}: {str(e)[:80]})")
