"""K1 / K2 (PREREG_2026-11-24_playbook-K-selling-option-premium_v1.md): sell a same-day SPY iron butterfly at 10:00 (short call and put at
the strike nearest the price, long call +2 and put -2), close every leg at 15:55. K1 = quiet uptrend days (above the 200-day average,
VIX in its low third), K2 = every expiry day. Quotes: Databento OPRA cbbo-1m, 2016-2023. Runs on train2.

python -I playbook_K_same_day_premium_v1.py ~/mm [--check N]      (--check N: first N days of each year, prints fills, writes nothing)
"""
import json
import os
import sys

import numpy as np
import pandas as pd

MM = sys.argv[1]; CHECK = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[2] == "--check" else 0
OPTD = f"{MM}/in/opra_0dte"; OUT = f"{MM}/out/K"; os.makedirs(OUT, exist_ok=True)
NS = 392; COMM = 0.007; MINPX = 0.05; WING = 2; E_STAMP = 10 * 60 + 1 - 570; X_STAMP = 15 * 60 + 55 - 570; LOOKBACK = 5
NRULES = 20
P = lambda *a: print(*a, flush=True)  # noqa: E731


def load_day(date):
    f = os.path.join(OPTD, f"{date}.parquet")
    if not os.path.exists(f):
        return None
    d = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"])
    if len(d) == 0:
        return None
    ts = d.index.tz_convert("America/New_York")
    si = (ts.hour * 60 + ts.minute).values.astype(int) - 570
    sym = d["symbol"].astype(str)
    typ = np.where(sym.str[12].values == "C", 0, 1)
    k1000 = sym.str[13:21].astype(int).values
    ok = (si >= 0) & (si < NS) & (k1000 % 1000 == 0)
    K = np.unique(k1000[ok] // 1000)
    ki = np.searchsorted(K, k1000[ok] // 1000)
    out = dict(K=K)
    for nm, col in (("B", "bid_px_00"), ("A", "ask_px_00")):
        arr = np.full((2, len(K), NS), np.nan, np.float32)
        arr[typ[ok], ki, si[ok]] = d[col].values[ok].astype(np.float32)
        out[nm] = arr
    return out


def ok_q(b, a):
    return bool(np.isfinite(b) and np.isfinite(a) and a > 0 and a >= b and b >= 0)


def quote(B, A, ty, j, s, back):
    """Bid and ask at stamp s, or the last valid quote up to `back` stamps earlier; None if there is none."""
    for q in range(s, s - back - 1, -1):
        b, a = B[ty, j, q], A[ty, j, q]
        if ok_q(b, a):
            return float(b), float(a)
    return None


flags = pd.read_csv(f"{MM}/in/playbook_K_day_flags_v1.csv"); flags["date"] = flags.date.astype(str); FL = flags.set_index("date")
pan = pd.read_parquet(f"{MM}/in/spy_1m_2016_2023_panel.parquet", columns=["d", "m", "close"]); pan["d"] = pan.d.astype(str)
S10 = pan[pan.m == 599].set_index("d").close.to_dict(); S1555 = pan[pan.m == 954].set_index("d").close.to_dict(); del pan
days = sorted(f[:-8] for f in os.listdir(OPTD) if f.endswith(".parquet"))
if CHECK:
    days = [d for y in sorted({d[:4] for d in days}) for d in [x for x in days if x[:4] == y][:CHECK]]
rec = []; skip = {}
for date in days:
    def sk(why):
        skip[why] = skip.get(why, 0) + 1
    if date not in FL.index or not bool(FL.at[date, "known200"]):
        sk("no day label (not a full session or no 200-day average)"); continue
    if date not in S10 or date not in S1555:
        sk("no SPY price at 10:00 or 15:55"); continue
    st = load_day(date)
    if st is None:
        sk("no quote file"); continue
    K, B, A = st["K"], st["B"], st["A"]; spot = float(S10[date]); k0 = int(np.floor(spot + 0.5))
    legs = [(0, k0, -1), (1, k0, -1), (0, k0 + WING, 1), (1, k0 - WING, 1)]          # (type, strike, +1 long / -1 short)
    jj = [int(np.searchsorted(K, k)) for _, k, _ in legs]
    if any(j >= len(K) or K[j] != k for j, (_, k, _) in zip(jj, legs)):
        sk("a strike is not in the file"); continue
    qe = [quote(B, A, ty, j, E_STAMP, 0) for (ty, _, _), j in zip(legs, jj)]
    if any(q is None for q in qe):
        sk("no usable entry quote on a leg"); continue
    if qe[0][0] < MINPX or qe[1][0] < MINPX:
        sk("a short leg bids under $0.05"); continue
    credit = qe[0][0] + qe[1][0] - qe[2][1] - qe[3][1]; mid_in = sum(-sd * (q[0] + q[1]) / 2 for q, (_, _, sd) in zip(qe, legs))
    risk = WING - credit
    if credit < 0.05 or risk < 0.05:
        sk("credit or risk under $0.05"); continue
    qx = [quote(B, A, ty, j, X_STAMP, LOOKBACK) for (ty, _, _), j in zip(legs, jj)]
    s_x = float(S1555[date]); fb = 0
    for i, ((ty, k, sd), q) in enumerate(zip(legs, qx)):
        if q is None:                                                           # no quote in 15:50-15:55: intrinsic value, against us
            intr = max(s_x - k, 0.0) if ty == 0 else max(k - s_x, 0.0); fb += 1
            qx[i] = (intr, intr + 0.02) if sd == -1 else (max(intr - 0.02, 0.0), intr)
    side_c, side_p = qx[0][1] - qx[2][0], qx[1][1] - qx[3][0]                 # cost to close the call side and the put side at the quotes
    cap_c, cap_p = side_c >= WING, side_p >= WING                             # AMENDMENT 1: a side is never worth more than the width; left to expire
    debit = min(side_c, WING) + min(side_p, WING); mid_out = sum(-sd * (q[0] + q[1]) / 2 for q, (_, _, sd) in zip(qx, legs))
    comm = COMM * (4 + (0 if cap_c else 1 + (qx[2][0] > 0)) + (0 if cap_p else 1 + (qx[3][0] > 0)))
    pnl = credit - debit - comm; pnl_mid = mid_in - mid_out
    strad_in = (qe[0][0] + qe[0][1] + qe[1][0] + qe[1][1]) / 2; strad_out = (qx[0][0] + qx[0][1] + qx[1][0] + qx[1][1]) / 2
    up = bool(FL.at[date, "up_prev"]); vt = FL.at[date, "vthird"]
    rec.append(dict(date=date, yr=date[:4], spot=spot, k0=k0, spot_1555=s_x, credit=credit, risk=risk, debit=debit, comm=comm, pnl=pnl, pnl_mid=pnl_mid,
                    ret_width=pnl / WING, ret_width_mid=pnl_mid / WING, ret_risk=pnl / risk, straddle_in=strad_in, straddle_out=strad_out,
                    straddle_seller_gross=(strad_in - strad_out) / strad_in, move_abs=abs(s_x - spot), up_prev=up, vthird=vt, exit_fallback_legs=fb,
                    quiet_uptrend=bool(up and vt == 0)))
    if CHECK:
        P(f"{date} spot {spot:.2f} k0 {k0} | entry quotes {[(round(b, 2), round(a, 2)) for b, a in qe]} credit {credit:.2f} (mid {mid_in:.2f}) | 15:55 {s_x:.2f} exit quotes "
          f"{[(round(b, 2), round(a, 2)) for b, a in qx]} debit {debit:.2f} | comm {comm:.3f} | pnl {pnl:+.3f} (before costs {pnl_mid:+.3f}) | uptrend {up} VIX third {vt}")
D = pd.DataFrame(rec)
P(f"\nexpiry days in the store {len(days)}; trades {len(D)}; skipped {skip}; trades with an exit leg valued at intrinsic {int((D.exit_fallback_legs > 0).sum()) if len(D) else 0}")
if CHECK or not len(D):
    sys.exit(0)


def stat(vals, years, test=True):
    r = np.asarray(vals, float); rs = np.random.default_rng(5)
    boot = r[rs.integers(0, len(r), (10000, len(r)))].mean(1)
    lo, lo_s = float(np.percentile(boot, 5)), float(np.percentile(boot, 100 * 0.05 / NRULES)); ex2 = np.sort(r)[:-2]
    by = pd.Series(r).groupby(np.asarray(years)).agg(["count", "sum"]); big = by[by["count"] >= 5]
    c = [len(r) >= 30, r.mean() > 0 and lo > 0, ex2.mean() > 0, (big["sum"] > 0).sum() >= np.ceil(2 * len(big) / 3)]
    return dict(n=int(len(r)), winners=round(float((r > 0).mean()), 3), mean_pct=round(float(r.mean() * 100), 3), bound_pct=round(lo * 100, 3), strict_bound_pct=round(lo_s * 100, 3),
                total_pct=round(float(r.sum() * 100), 1), without_2_best_pct=round(float(ex2.mean() * 100), 3), worst5_pct=[round(float(x) * 100, 1) for x in np.sort(r)[:5]],
                best_pct=round(float(r.max() * 100), 1), by_year={str(y): f"{v['sum'] * 100:+.1f}% ({int(v['count'])})" for y, v in by.iterrows()},
                years_positive=f"{int((big['sum'] > 0).sum())} of {len(big)}", conditions=[bool(x) for x in c], passed=bool(all(c)), passed_strict=bool(all(c) and lo_s > 0))


def block(nm, X):
    s = stat(X.ret_width.values, X.yr.values)
    s.update(mean_before_costs_pct=round(float(X.ret_width_mid.mean() * 100), 3), mean_pnl_usd_per_fly=round(float(X.pnl.mean() * 100), 2), mean_pnl_usd_before_costs=round(float(X.pnl_mid.mean() * 100), 2),
             mean_credit_usd=round(float(X.credit.mean() * 100), 1), mean_risk_usd=round(float(X.risk.mean() * 100), 1), mean_return_on_risk_pct=round(float(X.ret_risk.mean() * 100), 2),
             median_return_on_risk_pct=round(float(X.ret_risk.median() * 100), 2), straddle_seller_before_costs_pct_of_price=round(float(X.straddle_seller_gross.mean() * 100), 2),
             mean_straddle_usd=round(float(X.straddle_in.mean() * 100), 1), mean_abs_move_usd=round(float(X.move_abs.mean() * 100), 1), mean_cost_usd=round(float((X.pnl_mid - X.pnl).mean() * 100), 2))
    P(f"\n{nm}: {s['n']} trades | winners {s['winners']:.3f} | mean return on the $2 width {s['mean_pct']:+.3f}% (one-sided 95% bound {s['bound_pct']:+.3f}%, at 5%/{NRULES} {s['strict_bound_pct']:+.3f}%) | "
      f"before costs {s['mean_before_costs_pct']:+.3f}% | total {s['total_pct']:+.1f}% | without the 2 best {s['without_2_best_pct']:+.3f}%")
    P(f"    per butterfly: ${s['mean_pnl_usd_per_fly']:+.2f} after costs, ${s['mean_pnl_usd_before_costs']:+.2f} before (costs ${s['mean_cost_usd']:.2f}) | credit ${s['mean_credit_usd']:.0f}, risk ${s['mean_risk_usd']:.0f} | "
      f"return on risk mean {s['mean_return_on_risk_pct']:+.2f}%, median {s['median_return_on_risk_pct']:+.2f}% | worst five {s['worst5_pct']}%, best {s['best_pct']}% of width")
    P(f"    plain straddle seller before costs: {s['straddle_seller_before_costs_pct_of_price']:+.2f}% of the straddle price (straddle ${s['mean_straddle_usd']:.0f}, mean move by 15:55 ${s['mean_abs_move_usd']:.0f})")
    P(f"    by year {s['by_year']} | years positive {s['years_positive']}")
    P(f"    test conditions [30 trades, mean and bound, without 2 best, two-thirds of years] {s['conditions']} -> {'PASS' if s['passed'] else 'FAIL'}; at the stricter level: {'PASS' if s['passed_strict'] else 'FAIL'}")
    return s


RES = {"K1 same-day premium, quiet uptrend days": block("K1 same-day premium, quiet uptrend days", D[D.quiet_uptrend]),
       "K2 same-day premium, every expiry day": block("K2 same-day premium, every expiry day", D)}
P("\nK2 by situation (descriptive, not rules):")
RES["by situation"] = {}
for lab, m in (("uptrend, VIX low third (= K1)", D.up_prev & (D.vthird == 0)), ("uptrend, VIX middle third", D.up_prev & (D.vthird == 1)), ("uptrend, VIX high third", D.up_prev & (D.vthird == 2)),
               ("below the 200-day average", ~D.up_prev)):
    X = D[m]
    if len(X):
        RES["by situation"][lab] = dict(n=int(len(X)), mean_pct=round(float(X.ret_width.mean() * 100), 3), before_costs_pct=round(float(X.ret_width_mid.mean() * 100), 3),
                                        straddle_seller_before_costs_pct=round(float(X.straddle_seller_gross.mean() * 100), 2), winners=round(float((X.pnl > 0).mean()), 3))
        P(f"  {lab}: {len(X)} trades, mean {X.ret_width.mean() * 100:+.3f}% of width after costs, {X.ret_width_mid.mean() * 100:+.3f}% before; plain straddle seller before costs {X.straddle_seller_gross.mean() * 100:+.2f}% of its price; winners {float((X.pnl > 0).mean()):.3f}")
D.to_csv(f"{OUT}/playbook_K_trades_v1.csv", index=False)
json.dump(dict(skipped=skip, results=RES), open(f"{OUT}/playbook_K_result_v1.json", "w"), indent=1, default=str)
P("written", OUT)
