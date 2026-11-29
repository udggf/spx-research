"""OPT-B Part AP: decide at 15:55 with the 15:55 SPY price, trade SPX calls at the 15:55 quote, vs the close version (PREREG ..., Part AP).
python -I -X utf8 optB_partAP_1555_v1.py <anatomy dir>     (inputs in optB_out_v1\\spx\\)
"""
import json
import os
import sys

import numpy as np
import pandas as pd

A = sys.argv[1]; OUTD = os.path.join(A, "optB_out_v1"); SPXD = os.path.join(OUTD, "spx"); CO = 0.02; KTOL = 10.0
P = lambda *a: print(*a, flush=True)  # noqa: E731
src = open(os.path.join(A, "optB_gemini_dip_filter_v1.py"), encoding="utf-8").read().split("LINES = (")[0]
argv0 = sys.argv; sys.argv = ["x", A]; G = {}; exec(compile(src, "gemini_prep", "exec"), G); sys.argv = argv0
d, c, o, h, ac, Dv, E, EL, rej2060 = G["d"], G["c"], G["o"], G["h"], G["ac"], G["Dv"], G["E"], G["EL"], G["rej2060"]
book, two, skip12, ex5, rtr = G["book"], G["two"], G["skip12"], G["ex5"], G["rtr"]
n = len(d); ix = {x: k for k, x in enumerate(d)}
s_ = pd.Series(ac); dd_ = s_.diff()
U = dd_.clip(lower=0).ewm(alpha=0.5, adjust=False).mean().values; DN = (-dd_.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean().values
R2 = 100 * U / (U + DN)
sd20 = pd.Series(rtr).rolling(20).std().shift(1).values
BG3 = np.nan_to_num(rtr <= -1.5 * sd20, nan=0).astype(bool)


def decide(t, c_est, o_est, h_est):
    """Entry flags (v1.1, v1.2, BG3) and the exit flag at day t when only day t's close / open / high are replaced."""
    a = ac[t - 1] * (c_est + Dv[t]) / c[t - 1]; fac = a / c_est; ao_, ah_ = o_est * fac, h_est * fac
    dl = a - ac[t - 1]; u = 0.5 * U[t - 1] + 0.5 * max(dl, 0.0); dn = 0.5 * DN[t - 1] + 0.5 * max(-dl, 0.0)
    r2 = 100 * u / (u + dn) if (u + dn) > 0 else np.nan; cum = r2 + R2[t - 1]
    s200 = (ac[t - 199:t].sum() + a) / 200; s5 = (ac[t - 4:t].sum() + a) / 5
    Et = {L: E[L][t - 1] + 2 / (L + 1) * (a - E[L][t - 1]) for L in EL}
    brk = sum(int(ac[t - 1] > E[L][t - 1] and a < Et[L]) for L in EL) >= 2
    rej = any(ac[t - 1] < E[L][t - 1] and ah_ >= Et[L] and max(ao_, a) <= Et[L] for L in (20, 60))
    sk = bool(rej2060[t - 5:t].any()) or rej
    bk = bool(cum < 35 and a > s200)
    v11 = bk and not brk; v12 = v11 and not sk
    bg3 = bool((a / ac[t - 1] - 1) <= -1.5 * sd20[t])
    return v11, v12, bg3, bool(a > s5)


# ---- check: with the actual day values the code must reproduce the engine's masks ----
t0, t1 = ix["2016-01-04"], int(np.where(d <= "2025-12-23")[0][-1])
mis = 0
for t in range(t0, t1 + 1):
    v11, v12, bg3, x5 = decide(t, c[t], o[t], h[t])
    mis += (v11 != bool(book[t] & ~two[t])) + (v12 != bool(book[t] & ~two[t] & ~skip12[t])) + (bg3 != bool(BG3[t])) + (x5 != bool(ex5[t]))
P(f"CHECK: masks rebuilt from actual values vs engine, 2016-2025: {mis} mismatches")
if mis:
    sys.exit("STOP: the 15:55 code does not reproduce the engine")

S = pd.read_csv(os.path.join(SPXD, "spy_1555.csv"), index_col=0)
F = {"v1.1": np.zeros(n, bool), "v1.2": np.zeros(n, bool), "v1.1 BG3": np.zeros(n, bool), "v1.2 BG3": np.zeros(n, bool)}; X5 = np.zeros(n, bool)
miss_spy = 0
for t in range(t0, t1 + 30 if t1 + 30 < n else n):
    if d[t] not in S.index:
        miss_spy += 1; continue
    r = S.loc[d[t]]; v11, v12, bg3, x5 = decide(t, float(r.p1555), float(r.open), float(r.high))
    F["v1.1"][t], F["v1.2"][t], F["v1.1 BG3"][t], F["v1.2 BG3"][t], X5[t] = v11, v12, v11 and bg3, v12 and bg3, x5
P(f"SPY 15:55 rows missing on {miss_spy} trading days")
CLOSE = {"v1.1": book & ~two, "v1.2": book & ~two & ~skip12}
CLOSE["v1.1 BG3"] = CLOSE["v1.1"] & BG3; CLOSE["v1.2 BG3"] = CLOSE["v1.2"] & BG3


def trades(entry, exitm):
    pos, T = None, []
    for t in range(t0, n):
        done = False
        if pos is not None and t > pos and exitm[t]:
            T.append((pos, t)); pos = None; done = True
        if pos is None and not done and t <= t1 and entry[t]:
            pos = t
        if pos is None and t > t1:
            break
    return T


g = json.load(open(os.path.join(SPXD, "GSPC.json")))["chart"]["result"][0]
SPX = dict(zip(pd.to_datetime(g["timestamp"], unit="s", utc=True).tz_convert("America/New_York").strftime("%Y-%m-%d"), g["indicators"]["quote"][0]["close"]))


def table(fn):
    Q = pd.read_parquet(os.path.join(SPXD, fn)); Q = Q[(Q.root == "SPXW") & (Q.right == "C")]
    Q = Q[(Q.ask >= 0.05) & (Q.ask >= Q.bid) & (Q.bid >= 0)].set_index(["date", "expiry", "strike"]).sort_index()
    return Q, set(Q.index.get_level_values(0).unique())


QC, qc = table("spx_close_dipbuy.parquet"); Q5, q5 = table("spx_1555_dipbuy.parquet")


def one(v):
    return float(v.iloc[0]) if isinstance(v, pd.Series) else float(v)


def price(Q, qd, i, x, mult, mind, spot):
    dt = d[i]
    if dt not in qd or spot is None:
        return "no_quote"
    day = Q.loc[dt]
    exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(dt)).days >= mind)
    if not exps:
        return "no_quote"
    ex = exps[0]; ch = day.loc[ex]
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - mult * spot))])
    if abs(K - mult * spot) > KTOL:
        return "strike_far"
    ea = one(ch.loc[K, "ask"]); xd = d[x]; how = "rule"
    if xd > ex:
        cand = [z for z in d[i + 1:x + 1] if z <= ex]
        if not cand:
            return "no_exit_day"
        xd = cand[-1]; how = "expiry"
    try:
        xb = one(Q.loc[(xd, ex, K), "bid"])
    except KeyError:
        return "no_quote"
    return dict(signal=dt, exit=xd, how=how, K=K, ask=ea, bid=xb, r=(xb - ea - 2 * CO) / ea)


def spot1555(i):
    if d[i] not in S.index or d[i - 1] not in SPX:
        return None
    return SPX[d[i - 1]] * float(S.loc[d[i], "p1555"]) / c[i - 1]


def path(r, f=0.10):
    eq, pk, dd = 1.0, 1.0, 0.0
    for x in r:
        eq *= 1 + f * x; pk = max(pk, eq); dd = max(dd, 1 - eq / pk)
    return round(10000 * eq), round(dd * 100, 1)


HALF = (("2016-2019", "2016-01-01", "2019-12-31"), ("2020-2025", "2020-01-01", "2025-12-31"))
LINES = [("v1.1", 1.00, 7), ("v1.1", 0.99, 21), ("v1.2", 1.00, 7), ("v1.2", 0.99, 21), ("v1.1 BG3", 1.00, 7), ("v1.2 BG3", 1.00, 7)]
RES, ok_all = {}, True
P("\nLine | half | CLOSE version: n, mean, account at 10% | 15:55 version: n, mean, account at 10% | missing (15:55) | signal agreement")
for ver, m, md in LINES:
    TC, T5 = trades(CLOSE[ver], ex5), trades(F[ver], X5)
    ec, e5 = {d[i] for i, _ in TC}, {d[i] for i, _ in T5}
    LC = [price(QC, qc, i, x, m, md, SPX.get(d[i])) for i, x in TC]
    L5 = [price(Q5, q5, i, x, m, md, spot1555(i)) for i, x in T5]
    miss5 = sum(p == "no_quote" for p in L5)
    DC, D5 = pd.DataFrame([p for p in LC if isinstance(p, dict)]), pd.DataFrame([p for p in L5 if isinstance(p, dict)])
    key = f"{ver} | {m:.2f} x >={md}d"; RES[key] = dict(close_trades=len(TC), t1555_trades=len(T5), same_entry=len(ec & e5), only_close=len(ec - e5), only_1555=len(e5 - ec),
                                                         missing_1555=miss5, missing_close=sum(p == "no_quote" for p in LC))
    for nm, a, b in HALF:
        gc = DC[(DC.signal >= a) & (DC.signal <= b)]; g5 = D5[(D5.signal >= a) & (D5.signal <= b)]
        mc, m5 = float(gc.r.mean() * 100), float(g5.r.mean() * 100)
        close_ok = abs(m5 - mc) <= 5 and np.sign(m5) == np.sign(mc)
        ok_all &= bool(close_ok)
        RES[key][nm] = dict(n_close=len(gc), mean_close=round(mc, 2), end10_close=path(gc.r.values), n_1555=len(g5), mean_1555=round(m5, 2), end10_1555=path(g5.r.values),
                            within_5_same_sign=bool(close_ok))
        r = RES[key][nm]
        P(f"   {key:22s} {nm} | close n {r['n_close']:3d} mean {mc:+7.2f}% ${r['end10_close'][0]:,} | 15:55 n {r['n_1555']:3d} mean {m5:+7.2f}% ${r['end10_1555'][0]:,}"
          f" | {'OK' if close_ok else 'DIFFERS'}")
    r = RES[key]
    P(f"   {'':22s} entries: same {r['same_entry']}, close only {r['only_close']}, 15:55 only {r['only_1555']} | missing quotes: 15:55 {r['missing_1555']}/{len(L5)}, close {r['missing_close']}/{len(LC)}")
mx = max(RES[k]["missing_1555"] / max(RES[k]["t1555_trades"], 1) for k in RES)
P(f"\nlargest missing share (15:55 lines): {mx * 100:.1f}% (rule: above 5% -> pull those days first, no reading)")
P(f"READING (fixed): close timing matters little = every line within 5 points and same sign in both halves -> {ok_all if mx <= 0.05 else 'NOT READ (missing days)'}")
json.dump(dict(res=RES, close_timing_matters_little=bool(ok_all), max_missing=mx), open(os.path.join(OUTD, "optB_partAP_result_v1.json"), "w"), indent=1)
P("\ndone")
