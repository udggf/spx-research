"""Structural diagnostics, Test 2: the owner's reversal rule with SPY same-day options, real 1-minute bid / ask 2016-2023
(PREREG_2026-11-25_structural-diagnostics_v1.md). Measurement only. Confidential rule: LAPTOP ONLY.
py -3.14 -I -X utf8 diag_rev0dte_v1.py <rev0_mm dir> <out dir>"""
import json, os, sys
import numpy as np, pandas as pd

MM, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, MM)
from context_lib import Panel  # noqa: E402

np.seterr(all="ignore"); os.makedirs(OUT, exist_ok=True)
OPTD = f"{MM}/in/opra_0dte"; NS = 392; COMM = 0.007; MINPX = 0.05; S1555 = 385; S1515 = 345; S1530 = 360; TOL = 2
LOG = open(os.path.join(OUT, "diag_rev0dte.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def rsi6(x):
    s = pd.Series(x).diff(); u = s.clip(lower=0).ewm(alpha=1 / 6, adjust=False).mean(); d = (-s.clip(upper=0)).ewm(alpha=1 / 6, adjust=False).mean()
    return (100 * u / (u + d)).values


# ---- signals: identical to reversal_0dte_quotes_v1.py
PAN = Panel(f"{MM}/in/spy_1m_2016_2023_panel.parquet")
B = PAN.bars("15m"); H = PAN.bars("1h"); GC = PAN.G["close"]
c, h, l = B["c"], B["h"], B["l"]; s = pd.Series(c)
ma, sd = s.rolling(20).mean().values, s.rolling(20).std(ddof=0).values
rsi = rsi6(c)
hh, ll = pd.Series(h).rolling(21).max().values, pd.Series(l).rolling(21).min().values
mid_ = pd.Series(np.where(hh > ll, (c - ll) / np.where(hh > ll, hh - ll, 1) * 100, 50.0)).ewm(alpha=1 / 5, adjust=False).mean().values
rh = rsi6(H["c"]); j = np.searchsorted(H["key"], B["key"], side="right") - 1; hr = np.where(j >= 0, rh[np.clip(j, 0, None)], np.nan)
lo_, up_ = c < ma - 2 * sd, c > ma + 2 * sd
RULES = {"R_main": ((lo_ & (rsi < 25) & (mid_ < 20) & (hr < 25)), (up_ & (rsi > 80) & (mid_ > 80) & (hr > 80))),
         "R_doc": ((lo_ & (rsi < 25)), (up_ & (rsi > 80) & (mid_ > 80)))}
endm, day = B["endm"], B["day"]
win = (endm >= 14) & (endm <= 344) & np.isfinite(ma) & np.isfinite(hr)
SIGS = {r: [(int(k), 1 if bu[k] else -1) for k in np.where(win & (bu | be))[0]] for r, (bu, be) in RULES.items()}


def load_day(date):
    f = os.path.join(OPTD, f"{date}.parquet")
    if not os.path.exists(f):
        return None
    d = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"])
    if len(d) == 0:
        return None
    ts = d.index.tz_convert("America/New_York")          # UTC -> New York, daylight saving handled here
    si = (ts.hour * 60 + ts.minute).values.astype(int) - 570
    sym = d["symbol"].astype(str); typ = np.where(sym.str[12].values == "C", 0, 1); k1000 = sym.str[13:21].astype(int).values
    ok = (si >= 0) & (si < NS) & (k1000 % 1000 == 0)
    K = np.unique(k1000[ok] // 1000); ki = np.searchsorted(K, k1000[ok] // 1000); out = dict(K=K, rows=int(ok.sum()), rows_all=int(len(d)))
    for nm, col in (("B", "bid_px_00"), ("A", "ask_px_00")):
        arr = np.full((2, len(K), NS), np.nan, np.float64); arr[typ[ok], ki, si[ok]] = d[col].values[ok].astype(np.float64); out[nm] = arr
    b, a = out["B"], out["A"]; have = np.isfinite(b) | np.isfinite(a)
    out["V"] = np.isfinite(b) & np.isfinite(a) & (a > 0) & (b >= 0) & (b <= a) & ~((b == 0) & (a > MINPX))
    out["q"] = dict(cells=int(have.sum()), one_sided=int((have & ~(np.isfinite(b) & np.isfinite(a))).sum()), crossed=int((b > a).sum()), ask_le0=int((a <= 0).sum()),
                    bid0_worthless=int(((b == 0) & (a > 0) & (a <= MINPX)).sum()), bid0_glitch=int(((b == 0) & (a > MINPX)).sum()), valid=int(out["V"].sum()))
    return out


def first_valid(V, sl, t0, t1):
    """first stamp in [t0, t1] where every leg in sl is valid."""
    for t in range(t0, min(t1, NS - 1) + 1):
        if all(V[x][t] for x in sl):
            return t
    return None


def exit_stamp(V, sl, target, after):
    """(stamp, how): at / up to TOL later; else up to TOL earlier (but after the fill); else None -> intrinsic."""
    t = first_valid(V, sl, target, target + TOL)
    if t is not None:
        return t, ("ok" if t == target else "late")
    for t in range(target - 1, max(target - TOL, after + 1) - 1, -1):
        if all(V[x][t] for x in sl):
            return t, "early"
    return None, "intrinsic"


HOLDS = [("H5", 5), ("H10", 10), ("H15", 15), ("H30", 30), ("H60", 60), ("H120", 120)]
CHK = [h_[0] for h_ in HOLDS] + ["X1515", "X1530", "X1555", "SETTLE"]
SPH = ["H15", "H30", "H60", "X1515"]
ROWS, SPR, AUD = [], [], []
DROP = {r: dict(signals=len(v), no_expiry_day=0, no_strike=0, no_entry_quote=0, entry_late=0, traded=0) for r, v in SIGS.items()}
FB = dict(ok=0, late=0, early=0, intrinsic=0, capped=0); QA = dict(days=0, rows=0, rows_all=0, cells=0, one_sided=0, crossed=0, ask_le0=0, bid0_worthless=0, bid0_glitch=0, valid=0)
by_day = {}
for r, sg in SIGS.items():
    for kk, d in sg:
        by_day.setdefault(int(day[kk]), []).append((r, kk, d))
sig_days = sorted(by_day)
for i in range(len(PAN.DAYS)):
    date = PAN.DAYS[i]; Q = load_day(date)
    if Q is None:
        for r, kk, d in by_day.get(i, []):
            DROP[r]["no_expiry_day"] += 1
        continue
    QA["days"] += 1; QA["rows"] += Q["rows"]; QA["rows_all"] += Q["rows_all"]
    for k_, v_ in Q["q"].items():
        QA[k_] += v_
    K, QB, QAk, V = Q["K"], Q["B"], Q["A"], Q["V"]
    for r, kk, d in by_day.get(i, []):
        e = int(endm[kk]); spot = float(GC[i, e]); typ = 0 if d > 0 else 1; ka = int(np.argmin(np.abs(K - spot))); se0 = e + 2
        for mny, off in (("ATM", 0), ("ITM1", -1 if d > 0 else 1), ("OTM1", 1 if d > 0 else -1)):
            kx = ka + off
            if kx < 0 or kx >= len(K) or abs(K[kx] - K[ka]) != abs(off):
                if mny == "ATM":
                    DROP[r]["no_strike"] += 1
                continue
            leg = (typ, kx); se = first_valid(V, [leg], se0, se0 + TOL)
            if se is None or QAk[typ, kx, se] < MINPX:
                if mny == "ATM":
                    DROP[r]["no_entry_quote"] += 1
                continue
            a0, b0 = float(QAk[typ, kx, se]), float(QB[typ, kx, se]); m0 = (a0 + b0) / 2; Kx = float(K[kx])
            assert a0 >= b0 and a0 > 0
            if mny == "ATM":
                DROP[r]["traded"] += 1; DROP[r]["entry_late"] += int(se > se0)
            row = dict(rule=r, date=date, year=date[:4], dir=d, e=e, se=se, mny=mny, K=Kx, spot=spot, ask0=a0, bid0=b0, spr=(a0 - b0) / m0 if m0 > 0 else np.nan)

            def intr(stamp):
                sp = float(GC[i, min(stamp - 1, 389)]); return max(sp - Kx, 0.0) if d > 0 else max(Kx - sp, 0.0)

            def take(name, target):
                t, how = exit_stamp(V, [leg], target, se)
                if mny == "ATM":
                    FB[how] += 1
                if t is None:
                    xb = xm = intr(target); t = target; xa = xb
                else:
                    xb, xa = float(QB[typ, kx, t]), float(QAk[typ, kx, t]); xm = (xb + xa) / 2
                row[name + "_c"] = (xb - a0 - 2 * COMM) / a0; row[name + "_m"] = (xm - m0) / m0 if m0 > 0 else np.nan; row[name + "_usd"] = (xb - a0 - 2 * COMM) * 100
                return t, xb, xa, how

            for nm, mins in HOLDS:
                tg = se + mins
                if tg > S1555:
                    tg = S1555
                    if mny == "ATM":
                        FB["capped"] += 1
                take(nm, tg)
            for nm, st in (("X1515", S1515), ("X1530", S1530)):
                if se < st:
                    take(nm, st)
            tx, xb5, xa5, how5 = take("X1555", S1555)
            it = max(float(GC[i, 389]) - Kx, 0.0) if d > 0 else max(Kx - float(GC[i, 389]), 0.0)
            row["SETTLE_c"] = (it - a0 - COMM) / a0; row["SETTLE_m"] = (it - m0) / m0 if m0 > 0 else np.nan; row["SETTLE_usd"] = (it - a0 - COMM) * 100
            # MFE / MAE on the bid, minute by minute to 15:55
            tt = np.arange(se + 1, S1555 + 1); vb = V[typ, kx, tt]
            if vb.any():
                pr = (QB[typ, kx, tt][vb] - a0 - 2 * COMM) / a0; row["mfe"] = float(pr.max()); row["mae"] = float(pr.min()); row["tpeak"] = int(tt[vb][int(pr.argmax())] - se)
            ROWS.append(row)
            if mny == "ATM" and len(AUD) < 4000:
                AUD.append(dict(rule=r, entry_ts=f"{date} {9 + (30 + se) // 60:02d}:{(30 + se) % 60:02d}", exit_ts=f"{date} {9 + (30 + tx) // 60:02d}:{(30 + tx) % 60:02d}", SPY_entry=round(spot, 2),
                                SPY_exit=round(float(GC[i, min(tx - 1, 389)]), 2), contract=f"{Kx:.0f} {date} {'C' if d > 0 else 'P'}", entry_bid=b0, entry_ask=a0, exit_bid=xb5, exit_ask=xa5, exit_how=how5,
                                commission=2 * COMM * 100, mid_pnl=round(((xb5 + xa5) / 2 - m0) * 100, 2), net_crossing_pnl=round((xb5 - a0 - 2 * COMM) * 100, 2)))
            if mny != "ATM":
                continue
            # debit spreads on the same entry
            for w in (1, 2, 3):
                ks = ka + (w if d > 0 else -w)
                srow = dict(rule=r, date=date, year=date[:4], dir=d, e=e, w=w, miss=0)
                if ks < 0 or ks >= len(K) or abs(K[ks] - K[ka]) != w:
                    srow["miss"] = 1; SPR.append(srow); continue
                legs = [(typ, ka), (typ, ks)]; t0 = first_valid(V, legs, se0, se0 + TOL)
                if t0 is None:
                    srow["miss"] = 2; SPR.append(srow); continue
                la, lb, sa, sb = float(QAk[typ, ka, t0]), float(QB[typ, ka, t0]), float(QAk[typ, ks, t0]), float(QB[typ, ks, t0]); deb = la - sb; dm = (la + lb) / 2 - (sa + sb) / 2
                if deb < MINPX or dm <= 0:
                    srow["miss"] = 3; SPR.append(srow); continue
                srow.update(deb=deb, single_ask=la)
                for nm in SPH:
                    tg = S1515 if nm == "X1515" else min(t0 + dict(HOLDS)[nm], S1555)
                    if nm == "X1515" and t0 >= S1515:
                        continue
                    t, how = exit_stamp(V, legs, tg, t0)
                    if t is None:
                        sp = float(GC[i, min(tg - 1, 389)]); i1 = max(sp - K[ka], 0) if d > 0 else max(K[ka] - sp, 0); i2 = max(sp - K[ks], 0) if d > 0 else max(K[ks] - sp, 0); xv = xm = i1 - i2; fl = 0
                        xs = i1                                                               # single-leg value for the matched comparison
                    else:
                        raw = float(QB[typ, ka, t]) - float(QAk[typ, ks, t]); fl = int(raw < 0); xv = max(raw, 0.0)
                        xm = (float(QB[typ, ka, t]) + float(QAk[typ, ka, t])) / 2 - (float(QB[typ, ks, t]) + float(QAk[typ, ks, t])) / 2; xs = float(QB[typ, ka, t])
                    srow[nm + "_c"] = (xv - deb - 4 * COMM) / deb; srow[nm + "_m"] = (xm - dm) / dm; srow[nm + "_usd"] = (xv - deb - 4 * COMM) * 100; srow[nm + "_fl"] = fl
                    srow[nm + "_single_c"] = (xs - la - 2 * COMM) / la
                SPR.append(srow)

T = pd.DataFrame(ROWS); S = pd.DataFrame(SPR)
T.to_csv(os.path.join(OUT, "rev0dte_trades_v1.csv"), index=False); S.to_csv(os.path.join(OUT, "rev0dte_spreads_v1.csv"), index=False)
assert (T.ask0 >= T.bid0).all() and (T[[k + "_c" for k in CHK if k + "_c" in T]].min().min() >= -1.0 - 2 * COMM / MINPX)
rng = np.random.default_rng(25); NB = 10000


def ci_trade(x):
    x = x[np.isfinite(x)]
    if len(x) < 5:
        return (np.nan, np.nan)
    m = x[rng.integers(0, len(x), (NB, len(x)))].mean(1); return tuple(np.percentile(m, [2.5, 97.5]) * 100)


def ci_day(x, dates):
    ok = np.isfinite(x); g = pd.DataFrame(dict(x=x[ok], d=np.asarray(dates)[ok])).groupby("d").x.agg(["sum", "size"]); Sx, N = g["sum"].values, g["size"].values; m = len(g)
    if m < 5:
        return (np.nan, np.nan)
    idx = rng.integers(0, m, (NB, m)); mm = Sx[idx].sum(1) / N[idx].sum(1); return tuple(np.percentile(mm, [2.5, 97.5]) * 100)


def st(df, col, mid=None, usd=None):
    x = df[col].values.astype(float); ok = np.isfinite(x); x = x[ok]; d = df.date.values[ok]
    if len(x) == 0:
        return None
    o = np.argsort(d, kind="stable"); cum = np.cumsum(1000 * x[o]); dd = float((np.maximum.accumulate(np.maximum(cum, 0)) - cum).max())
    pos, neg = x[x > 0].sum(), -x[x < 0].sum(); lo, hi = ci_trade(x); dl, dh = ci_day(x, d)
    out = dict(n=int(len(x)), days=int(len(set(d))), win=round(100 * float((x > 0).mean()), 1), mean=round(100 * float(x.mean()), 2), median=round(100 * float(np.median(x)), 1), pf=round(float(pos / neg), 2) if neg > 0 else None,
               maxdd_usd=round(dd), ci=(round(lo, 1), round(hi, 1)), ci_day=(round(dl, 1), round(dh, 1)), usd1000=round(10 * 100 * float(x.mean()), 1))
    if mid:
        y = df[mid].values.astype(float)[ok]; a, b = ci_day(y, d); out.update(mid=round(100 * float(np.nanmean(y)), 2), mid_ci_day=(round(a, 1), round(b, 1)), mid_win=round(100 * float((y[np.isfinite(y)] > 0).mean()), 1))
    if usd:
        out["usd_contract"] = round(float(np.nanmean(df[usd].values.astype(float)[ok])), 2)
    return out


def line(tag, o):
    if o is None:
        P(f"   {tag:34s} no trades"); return
    P(f"   {tag:34s} N {o['n']:5d} ({o['days']:4d} d) win {o['win']:5.1f}% | CROSS mean {o['mean']:+7.2f}% med {o['median']:+7.1f}% PF {o['pf']} ci {o['ci']} day-ci {o['ci_day']} "
      f"${o.get('usd_contract', float('nan')):+7.2f}/ct ${o['usd1000']:+7.1f}/$1k maxDD ${o['maxdd_usd']:,}" + (f" | MID mean {o['mid']:+7.2f}% win {o['mid_win']}% day-ci {o['mid_ci_day']}" if "mid" in o else ""))


RES = dict(audit=dict(quotes=QA, drops=DROP, exit_fallbacks_ATM=FB))
P("=== PHASE 0: DATA COVERAGE AUDIT (Test 2) ===")
P(f"panel: {len(PAN.DAYS)} full sessions {PAN.DAYS[0]} .. {PAN.DAYS[-1]}; option files (same-day expiry): {QA['days']} days")
P(f"quote rows in session, $1 strikes: {QA['rows']:,} of {QA['rows_all']:,} rows in the files; quote cells {QA['cells']:,}: valid {QA['valid']:,} ({100 * QA['valid'] / QA['cells']:.2f}%), one-sided {QA['one_sided']:,}, "
  f"crossed bid>ask {QA['crossed']:,}, ask<=0 {QA['ask_le0']:,}, bid 0 worthless (ask<=0.05) {QA['bid0_worthless']:,}, bid 0 glitch (ask>0.05) {QA['bid0_glitch']:,}")
for r, dct in DROP.items():
    n = dct["signals"]; P(f"{r}: signal bars {n}; not an expiry day {dct['no_expiry_day']} ({100 * dct['no_expiry_day'] / n:.1f}%); no ATM strike {dct['no_strike']}; no valid entry quote within {TOL} min {dct['no_entry_quote']}; "
                           f"TRADED {dct['traded']} ({100 * dct['traded'] / n:.1f}%), of which filled 1-2 minutes late {dct['entry_late']}")
P(f"ATM exit look-ups: at the stamp {FB['ok']}, 1-2 min later {FB['late']}, 1-2 min earlier {FB['early']}, intrinsic fallback {FB['intrinsic']}; hold checkpoints capped at 15:55: {FB['capped']}")

for r in RULES:
    X = T[(T.rule == r) & (T.mny == "ATM")]; RES[r] = {}
    P(f"\n=== {r}: HOLD CURVE, ATM, all signal bars (calls + puts) ===")
    for nm in CHK:
        o = st(X, nm + "_c", nm + "_m", nm + "_usd"); RES[r]["hold_" + nm] = o; line(nm, o)
    P("   -- calls / puts apart")
    for nm in CHK:
        for dn, dv in (("calls", 1), ("puts", -1)):
            o = st(X[X.dir == dv], nm + "_c", nm + "_m", nm + "_usd"); RES[r][f"hold_{nm}_{dn}"] = o; line(f"{nm} {dn}", o)
    P("   -- first signal of each day only")
    F1 = X.sort_values(["date", "e"]).groupby("date").head(1)
    for nm in CHK:
        o = st(F1, nm + "_c", nm + "_m", nm + "_usd"); RES[r]["first_" + nm] = o; line(nm + " first-of-day", o)
    lose = X[X.X1555_c < 0]
    M = dict(mfe_mean=round(100 * float(X.mfe.mean()), 1), mfe_median=round(100 * float(X.mfe.median()), 1), mae_mean=round(100 * float(X.mae.mean()), 1), mae_median=round(100 * float(X.mae.median()), 1),
             tpeak_median_min=float(X.tpeak.median()), losers_at_1555=int(len(lose)), losers_profitable_earlier_pct=round(100 * float((lose.mfe > 0).mean()), 1),
             losers_up_20pct_earlier_pct=round(100 * float((lose.mfe > 0.2).mean()), 1), share_with_mfe_gt0=round(100 * float((X.mfe > 0).mean()), 1))
    RES[r]["mfe_mae"] = M; P(f"   MFE / MAE on the bid after costs (to 15:55): {M}")
    P(f"\n=== {r}: ENTRY TIME x MONEYNESS (+30 min and 15:55) ===")
    Y = T[T.rule == r]; bucket = np.where(Y.e == 14, "09:45", np.where(Y.e <= 239, "10:00-13:30", "13:45-15:15"))
    for bk in ("09:45", "10:00-13:30", "13:45-15:15"):
        for mny in ("ATM", "ITM1", "OTM1"):
            for nm in ("H30", "X1555"):
                o = st(Y[(bucket == bk) & (Y.mny == mny)], nm + "_c", nm + "_m", nm + "_usd"); RES[r][f"matrix_{bk}_{mny}_{nm}"] = o; line(f"{bk} {mny} {nm}", o)
    P(f"\n=== {r}: BEFORE / FROM 14 NOV 2022 (ATM) ===")
    for lab, m in (("before 2022-11-14", X.date < "2022-11-14"), ("from 2022-11-14", X.date >= "2022-11-14")):
        Z = X[m]; P(f"   {lab}: N {len(Z)}, median bid-ask spread {100 * Z.spr.median():.2f}% of mid, mean ask ${Z.ask0.mean():.2f}")
        RES[r][f"regime_{lab}"] = dict(n=int(len(Z)), spread_pct=round(100 * float(Z.spr.median()), 2))
        for nm in ("H30", "X1555"):
            o = st(Z, nm + "_c", nm + "_m", nm + "_usd"); RES[r][f"regime_{lab}_{nm}"] = o; line(f"{lab} {nm}", o)
    P(f"\n=== {r}: YEAR BY YEAR (ATM; +30 min | 15:55) ===")
    for y, g in X.groupby("year"):
        a, b = st(g, "H30_c", "H30_m"), st(g, "X1555_c", "X1555_m"); RES[r][f"year_{y}"] = dict(H30=a, X1555=b)
        P(f"   {y}: N {a['n']:4d} | +30m cross {a['mean']:+7.2f}% PF {a['pf']} mid {a['mid']:+7.2f}% | 15:55 cross {b['mean']:+7.2f}% PF {b['pf']} mid {b['mid']:+7.2f}%")
    P(f"\n=== {r}: DEBIT SPREADS, ATM long leg, same entries (single = the ATM option alone on the same signals and exit) ===")
    Z = S[S.rule == r]
    for w in (1, 2, 3):
        W = Z[Z.w == w]; ok = W[W.miss == 0]
        P(f"   ${w} wide: signals {len(W)}, missing short strike {int((W.miss == 1).sum())}, no joint quote {int((W.miss == 2).sum())}, debit under $0.05 {int((W.miss == 3).sum())}, traded {len(ok)}; mean debit ${ok.deb.mean():.2f} vs single ask ${ok.single_ask.mean():.2f}")
        for nm in SPH:
            o = st(ok, nm + "_c", nm + "_m", nm + "_usd"); o2 = st(ok, nm + "_single_c"); RES[r][f"spread_{w}_{nm}"] = dict(spread=o, single=o2, floored=int(ok[nm + "_fl"].sum()))
            line(f"${w} {nm} spread", o); P(f"   {'':34s} single-leg on the same trades: mean {o2['mean']:+7.2f}% day-ci {o2['ci_day']} | exits floored at 0: {int(ok[nm + '_fl'].sum())}")

A = pd.DataFrame(AUD); A = A[A.rule == "R_main"].sample(5, random_state=25).sort_values("entry_ts")
P("\n=== 5-TRADE AUDIT LOG (R_main, ATM, held to the 15:55 quote; prices per share, P&L per contract; IV not computed for same-day options) ===")
P(A.drop(columns=["rule"]).to_string(index=False)); A.to_csv(os.path.join(OUT, "rev0dte_audit5_v1.csv"), index=False)
json.dump(RES, open(os.path.join(OUT, "diag_rev0dte_result_v1.json"), "w"), indent=1, default=str)
P("done")
