"""Structural diagnostics, Test 1: Dip-buy calls v2.0, the 100 trades on real end-of-day quotes 2014-2025, plus the minute quotes 2016-2025
(PREREG_2026-11-25_structural-diagnostics_v1.md). Measurement only; entry and exit days are frozen (Part BE code, unchanged).
py -3.14 -I -X utf8 diag_dipbuy_v1.py <anatomy dir> <spy option parquet> <out dir>"""
import io, contextlib, json, math, os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds

A, OPT, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "diag_dipbuy.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


src = open(os.path.join(A, "optB_partBE_exit_model_v1.py"), encoding="utf-8").read().split("TRAIN = build_est")[0]
argv0 = sys.argv; sys.argv = ["x", A, OPT]; NS = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(src, "be", "exec"), NS)
sys.argv = argv0
d, c, TR, CO, vix = NS["d"], NS["c"], NS["TR"], NS["CO"], NS["vix"]
PATHS, DROPPED = NS["build_real"]("2014-01-02", "2025-12-23")
RATE, DIV = 0.02, 0.015; MINPX = 0.05


def ncdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def bs(S, K, T, v, call=True):
    if T <= 0 or v <= 0:
        return max(S - K, 0.0) if call else max(K - S, 0.0)
    d1 = (math.log(S / K) + (RATE - DIV + v * v / 2) * T) / (v * math.sqrt(T)); d2 = d1 - v * math.sqrt(T)
    if call:
        return S * math.exp(-DIV * T) * ncdf(d1) - K * math.exp(-RATE * T) * ncdf(d2)
    return K * math.exp(-RATE * T) * ncdf(-d2) - S * math.exp(-DIV * T) * ncdf(-d1)


def delta(S, K, T, v):
    return math.exp(-DIV * T) * ncdf((math.log(S / K) + (RATE - DIV + v * v / 2) * T) / (v * math.sqrt(T)))


def iv(px, S, K, T):
    if T <= 0 or not np.isfinite(px) or px <= bs(S, K, T, 0.005) + 1e-4 or px >= S:
        return np.nan
    lo, hi = 0.005, 5.0
    for _ in range(60):
        m = (lo + hi) / 2
        if bs(S, K, T, m) > px:
            hi = m
        else:
            lo = m
    return (lo + hi) / 2


# ---- frozen entry / exit days
TRD = []; fb_exit = 0
for p in PATHS:
    i, kb = p["i"], int(p["kb"]); te = kb
    while te >= 1 and not np.isfinite(p["val"][te]):
        te -= 1
    if te < 1:
        continue
    fb_exit += int(te != kb); TRD.append(dict(i=i, tg=p["tg"], te=te, kb=kb))
days = sorted({d[t["i"]] for t in TRD} | {d[t["i"] + t["te"]] for t in TRD})
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=ds.field("date").isin(days)).to_pandas().drop_duplicates()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]
QQ = dict(rows=int(len(Q)), crossed=int((Q.bid > Q.ask).sum()), ask_le0=int((Q.ask <= 0).sum()), bid0=int((Q.bid == 0).sum()), bid0_ask_gt005=int(((Q.bid == 0) & (Q.ask > MINPX)).sum()), nan=int((Q.bid.isna() | Q.ask.isna()).sum()))
Q = Q.drop_duplicates(["date", "right", "expiry", "strike"]).set_index(["date", "right", "expiry", "strike"]).sort_index()


def q(date, right, ex, K):
    """(bid, ask) if the quote is valid, else None."""
    try:
        b, a = Q.loc[(date, right, ex, K), ["bid", "ask"]]
    except KeyError:
        return None
    b, a = float(b), float(a)
    if not (np.isfinite(b) and np.isfinite(a)) or a <= 0 or b < 0 or b > a or (b == 0 and a > MINPX):
        return None
    return b, a


def chain(date, right, ex):
    try:
        ch = Q.loc[(date, right, ex)]
    except KeyError:
        return None
    return ch[(ch.ask >= MINPX) & (ch.ask >= ch.bid)]


ROWS = []; MISS = dict(itm=0, debit=0, credit=0, itm_intr=0, debit_intr=0, credit_intr=0, floored=0); AUD = []
for t in TRD:
    i, tg, te = t["i"], t["tg"], t["te"]; R = TR[tg]; d0, d1 = d[i], d[i + te]; S0, S1 = float(c[i]), float(c[i + te])
    cal = chain(d0, "call", None) if False else None
    day = Q.loc[(d0, "call")]; ex = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d0)).days >= R["md"])[0]
    ch = chain(d0, "call", ex); K = float(ch.index.values[np.argmin(np.abs(ch.index.values - R["m"] * S0))])
    T0 = (pd.Timestamp(ex) - pd.Timestamp(d0)).days / 365; T1 = (pd.Timestamp(ex) - pd.Timestamp(d1)).days / 365
    assert T0 > 0 and T1 >= 0
    b0, a0 = q(d0, "call", ex, K); x = q(d1, "call", ex, K)
    if x is None:                                                    # same value the baseline used (bid only); ask unknown -> mid = bid
        bid1 = float(Q.loc[(d1, "call", ex, K), "bid"]); x = (bid1, bid1)
    b1, a1 = x; m0, m1 = (a0 + b0) / 2, (a1 + b1) / 2
    assert a0 >= b0 and a1 >= b1
    iv0, iv1 = iv(m0, S0, K, T0), iv(m1, S1, K, T1)
    row = dict(entry=d0, exit=d1, year=d0[:4], tg=tg, days=te, S0=S0, S1=S1, K=K, ex=ex, dte0=round(T0 * 365), dte1=round(T1 * 365), bid0=b0, ask0=a0, bid1=b1, ask1=a1, iv0=iv0, iv1=iv1, vix0=float(vix[i]), vix1=float(vix[i + te]),
               own_c=(b1 - a0 - 2 * CO) / a0, own_m=(m1 - m0) / m0, own_usd=(b1 - a0 - 2 * CO) * 100, own_risk=a0 * 100, spr0=(a0 - b0) / m0, spr1=(a1 - b1) / m1 if m1 > 0 else np.nan)
    if np.isfinite(iv0):
        v_t = bs(S0, K, T1, iv0); v_s = bs(S1, K, T1, iv0)
        row.update(at_time=(v_t - m0) / a0, at_dir=(v_s - v_t) / a0, at_iv=(m1 - v_s) / a0, at_fric=((b1 - a0 - 2 * CO) - (m1 - m0)) / a0)
        assert abs(row["at_time"] + row["at_dir"] + row["at_iv"] + row["at_fric"] - row["own_c"]) < 1e-9
    assert row["own_c"] >= -1 - 2 * CO / MINPX
    # ---- other vehicles: same entry day, exit day and expiry
    katm = float(ch.index.values[np.argmin(np.abs(ch.index.values - S0))]); qa = q(d0, "call", ex, katm); ivatm = iv((qa[0] + qa[1]) / 2, S0, katm, T0) if qa else np.nan
    if not np.isfinite(ivatm):
        ivatm = iv0 if np.isfinite(iv0) else vix[i] / 100

    def leg_exit(right, Kx):
        """(bid, ask, how) on the exit day; intrinsic if the exit day is the expiry day and no valid quote."""
        y = q(d1, right, ex, Kx)
        if y is not None:
            return y[0], y[1], "quote"
        if d1 == ex:
            v = max(S1 - Kx, 0.0) if right == "call" else max(Kx - S1, 0.0); return v, v, "intrinsic"
        return None

    # a) deep in-the-money call, delta nearest 0.825
    ks = [float(k) for k in ch.index.values if k < S0]; best = None
    for k in ks:
        dl = delta(S0, k, T0, ivatm)
        if best is None or abs(dl - 0.825) < abs(best[1] - 0.825):
            best = (k, dl)
    y0 = q(d0, "call", ex, best[0]) if best else None; y1 = leg_exit("call", best[0]) if best else None
    if y0 and y1 and 0.70 <= best[1] <= 0.93:
        mm0, mm1 = (y0[0] + y0[1]) / 2, (y1[0] + y1[1]) / 2
        row.update(itm_K=best[0], itm_delta=round(best[1], 3), itm_c=(y1[0] - y0[1] - 2 * CO) / y0[1], itm_m=(mm1 - mm0) / mm0, itm_usd=(y1[0] - y0[1] - 2 * CO) * 100, itm_risk=y0[1] * 100); MISS["itm_intr"] += int(y1[2] == "intrinsic")
    else:
        MISS["itm"] += 1
    # b) bull call debit spread, long nearest SPY, short nearest 1.01 x SPY
    kl = katm; cand = [float(k) for k in ch.index.values if k > kl]; ksh = min(cand, key=lambda k: abs(k - 1.01 * S0)) if cand else None
    l0 = q(d0, "call", ex, kl); s0 = q(d0, "call", ex, ksh) if ksh else None; l1 = leg_exit("call", kl); s1 = leg_exit("call", ksh) if ksh else None
    if l0 and s0 and l1 and s1 and l0[1] - s0[0] >= MINPX:
        deb = l0[1] - s0[0]; dm = (l0[0] + l0[1]) / 2 - (s0[0] + s0[1]) / 2; raw = l1[0] - s1[1]; xv = max(raw, 0.0); MISS["floored"] += int(raw < 0); xm = (l1[0] + l1[1]) / 2 - (s1[0] + s1[1]) / 2
        row.update(deb_w=ksh - kl, deb_c=(xv - deb - 4 * CO) / deb, deb_m=(xm - dm) / dm if dm > 0 else np.nan, deb_usd=(xv - deb - 4 * CO) * 100, deb_risk=deb * 100); MISS["debit_intr"] += int(l1[2] == "intrinsic" or s1[2] == "intrinsic")
    else:
        MISS["debit"] += 1
    # c) bull put credit spread, short nearest SPY, long nearest 0.98 x SPY
    pc = chain(d0, "put", ex)
    if pc is not None and len(pc):
        kS = float(pc.index.values[np.argmin(np.abs(pc.index.values - S0))]); cand = [float(k) for k in pc.index.values if k < kS]; kL = min(cand, key=lambda k: abs(k - 0.98 * S0)) if cand else None
        ps0 = q(d0, "put", ex, kS); pl0 = q(d0, "put", ex, kL) if kL else None; ps1 = leg_exit("put", kS); pl1 = leg_exit("put", kL) if kL else None
    else:
        ps0 = pl0 = ps1 = pl1 = None; kS = kL = None
    if ps0 and pl0 and ps1 and pl1 and ps0[0] - pl0[1] >= MINPX and (kS - kL) - (ps0[0] - pl0[1]) > 0:
        w = kS - kL; cr = ps0[0] - pl0[1]; cm = (ps0[0] + ps0[1]) / 2 - (pl0[0] + pl0[1]) / 2; cost = min(max(ps1[1] - pl1[0], 0.0), w); xm = min(max((ps1[0] + ps1[1]) / 2 - (pl1[0] + pl1[1]) / 2, 0.0), w)
        row.update(cred_w=w, cred_credit=cr, cred_c=(cr - cost - 4 * CO) / (w - cr), cred_m=(cm - xm) / (w - cm), cred_usd=(cr - cost - 4 * CO) * 100, cred_risk=(w - cr) * 100); MISS["credit_intr"] += int(ps1[2] == "intrinsic" or pl1[2] == "intrinsic")
    else:
        MISS["credit"] += 1
    ROWS.append(row)
    AUD.append(dict(entry_ts=d0 + " close", exit_ts=d1 + " close", trigger=tg, SPY_entry=round(S0, 2), SPY_exit=round(S1, 2), contract=f"{K:g} {ex} C", entry_bid=b0, entry_ask=a0, exit_bid=b1, exit_ask=a1,
                    entry_IV=round(iv0, 3) if np.isfinite(iv0) else None, exit_IV=round(iv1, 3) if np.isfinite(iv1) else None, commission=2 * CO * 100, mid_pnl=round((m1 - m0) * 100, 2), net_crossing_pnl=round((b1 - a0 - 2 * CO) * 100, 2)))

T = pd.DataFrame(ROWS); T.to_csv(os.path.join(OUT, "dipbuy_trades_v1.csv"), index=False)
rng = np.random.default_rng(25); NB = 10000


def st(df, col, mid=None, usd=None, risk=None):
    x = df[col].values.astype(float); ok = np.isfinite(x); x = x[ok]
    if len(x) < 2:
        return None
    o = np.argsort(df.entry.values[ok], kind="stable"); cum = np.cumsum(1000 * x[o]); dd = float((np.maximum.accumulate(np.maximum(cum, 0)) - cum).max())
    pos, neg = x[x > 0].sum(), -x[x < 0].sum(); m = x[rng.integers(0, len(x), (NB, len(x)))].mean(1); lo, hi = np.percentile(m, [2.5, 97.5]) * 100
    out = dict(n=int(len(x)), win=round(100 * float((x > 0).mean()), 1), mean=round(100 * float(x.mean()), 1), median=round(100 * float(np.median(x)), 1), pf=round(float(pos / neg), 2) if neg > 0 else None, maxdd_usd=round(dd),
               ci=(round(lo, 1), round(hi, 1)), usd1000=round(1000 * float(x.mean())))
    if mid:
        y = df[mid].values.astype(float)[ok]; y = y[np.isfinite(y)]; mm = y[rng.integers(0, len(y), (NB, len(y)))].mean(1); a, b = np.percentile(mm, [2.5, 97.5]) * 100; out.update(mid=round(100 * float(y.mean()), 1), mid_ci=(round(a, 1), round(b, 1)))
    if usd:
        out["usd_contract"] = round(float(df[usd].values.astype(float)[ok].mean()), 1)
    if risk:
        out["risk_contract"] = round(float(df[risk].values.astype(float)[ok].mean()))
    return out


def line(tag, o):
    if o is None:
        P(f"   {tag:40s} too few trades"); return
    P(f"   {tag:40s} N {o['n']:3d} win {o['win']:5.1f}% | CROSS mean {o['mean']:+7.1f}% med {o['median']:+7.1f}% PF {o['pf']} ci {o['ci']} ${o['usd1000']:+5d}/$1k ${o.get('usd_contract', float('nan')):+7.1f}/ct "
      f"(risk ${o.get('risk_contract', 0):,}/ct) maxDD ${o['maxdd_usd']:,} | MID mean {o.get('mid', float('nan')):+7.1f}% ci {o.get('mid_ci')}")


GR = [("All 100", T.tg.notna()), ("A fear", T.tg == "A"), ("B deep", T.tg == "B"), ("C ordinary", T.tg == "C"), ("A+B", T.tg.isin(["A", "B"]))]
RES = dict(audit=dict(trades=len(T), dropped_no_quotes=DROPPED, exit_bid_fallback=fb_exit, quotes_on_used_days=QQ, vehicle_missing=MISS))
P("=== PHASE 0: DATA COVERAGE AUDIT (Test 1) ===")
P(f"signals -> trades: {len(T)} traded, {DROPPED} dropped for missing quotes, {fb_exit} used an earlier bid at the exit (baseline rule); entry days {T.entry.min()} .. {T.entry.max()}")
P(f"end-of-day quote rows on the {len(days)} entry / exit days: {QQ['rows']:,}; crossed bid>ask {QQ['crossed']:,}; ask<=0 {QQ['ask_le0']:,}; bid 0 {QQ['bid0']:,} (of which ask > $0.05: {QQ['bid0_ask_gt005']:,}); missing {QQ['nan']:,}")
P(f"own-call rows used: entry spread median {100 * T.spr0.median():.1f}% of mid, exit {100 * T.spr1.median():.1f}%; IV invertible at entry {int(T.iv0.notna().sum())}/100, at exit {int(T.iv1.notna().sum())}/100 "
  f"(exit IV fails when the call is at or below intrinsic or sold on its expiry day)")
P(f"vehicles not buildable (missing leg / strike): deep ITM {MISS['itm']}, debit spread {MISS['debit']}, credit spread {MISS['credit']}; exit valued at intrinsic on the expiry day: ITM {MISS['itm_intr']}, debit {MISS['debit_intr']}, "
  f"credit {MISS['credit_intr']}; debit-spread exits floored at 0: {MISS['floored']}")
P("quote time of the end-of-day file is not recorded (after 15:59); SPY's 16:00 close is the matched underlying: a limit of every IV figure below.")

P("\n=== PHASE 3.1: IMPLIED VOLATILITY AND P&L ATTRIBUTION (own call; parts are % of the ask paid and add up to the net result) ===")
for lab, m in GR:
    g = T[m & T["at_time"].notna()]; both = g[g.iv1.notna()]
    o = dict(n=int(len(g)), net=round(100 * float(g.own_c.mean()), 1), direction=round(100 * float(g.at_dir.mean()), 1), time=round(100 * float(g["at_time"].mean()), 1), iv_change=round(100 * float(g.at_iv.mean()), 1),
             friction=round(100 * float(g.at_fric.mean()), 1), iv0=round(100 * float(g.iv0.mean()), 1), n_iv1=int(len(both)), iv0_same=round(100 * float(both.iv0.mean()), 1), iv1=round(100 * float(both.iv1.mean()), 1),
             d_iv=round(100 * float((both.iv1 - both.iv0).mean()), 1), vix0=round(float(g.vix0.mean()), 1), vix1=round(float(g.vix1.mean()), 1), spy_move=round(100 * float((g.S1 / g.S0 - 1).mean()), 2), days=round(float(g.days.mean()), 1),
             med_direction=round(100 * float(g.at_dir.median()), 1), med_time=round(100 * float(g["at_time"].median()), 1), med_iv=round(100 * float(g.at_iv.median()), 1), med_fric=round(100 * float(g.at_fric.median()), 1))
    RES["attr_" + lab] = o
    P(f"   {lab:12s} N {o['n']:3d} | net {o['net']:+6.1f}% = direction {o['direction']:+6.1f} + time {o['time']:+6.1f} + IV change {o['iv_change']:+6.1f} + friction {o['friction']:+6.1f} "
      f"(medians {o['med_direction']:+.1f} / {o['med_time']:+.1f} / {o['med_iv']:+.1f} / {o['med_fric']:+.1f}) | SPY {o['spy_move']:+.2f}% in {o['days']} days | entry IV {o['iv0']}% ; exit IV {o['iv1']}% vs entry {o['iv0_same']}% on the {o['n_iv1']} "
      f"with both ({o['d_iv']:+.1f} pts) | VIX {o['vix0']} -> {o['vix1']}")

P("\n=== PHASE 3.2: OTHER VEHICLES, SAME ENTRY AND EXIT DAYS, SAME EXPIRY ===")
VEH = [("own call (v2.0)", "own"), ("deep ITM call ~0.825 delta", "itm"), ("bull call debit spread ~1% wide", "deb"), ("bull put credit spread ATM / -2%", "cred")]
for lab, m in GR:
    P(f" {lab}")
    for vn, k in VEH:
        o = st(T[m], k + "_c", k + "_m", k + "_usd", k + "_risk"); RES[f"veh_{lab}_{k}"] = o; line(vn, o)
P(f"   deep ITM: mean delta {T.itm_delta.mean():.2f}; debit spread mean width ${T.deb_w.mean():.1f} ({100 * (T.deb_w / T.S0).mean():.2f}% of SPY); credit spread mean width ${T.cred_w.mean():.1f}, mean credit ${T.cred_credit.mean():.2f}")
P("\n   year by year (all triggers): N, mean, profit factor")
for y, g in T.groupby("year"):
    s = f"   {y}:"
    for vn, k in VEH:
        o = st(g, k + "_c"); RES[f"year_{y}_{k}"] = o; s += f" | {k} N {o['n'] if o else 0:2d} {o['mean'] if o else float('nan'):+7.1f}% PF {o['pf'] if o else None}"
    P(s)

P("\n=== PHASE 3.3: INTRADAY PEAK AGAINST THE RULE'S EXIT (minute quotes of each trade's own call, entries 2016-2025) ===")
I = pd.read_parquet(os.path.join(A, "optB_out_v1", "spy_intraday_calls_v2trades_v1.parquet")); PL = pd.read_csv(os.path.join(A, "optB_out_v1", "spy_intraday_v2trades_plan_v1_trades.csv"))
nI = len(I); I = I[(I.bid >= 0) & (I.ask > 0) & (I.ask >= I.bid) & ~((I.bid == 0) & (I.ask > MINPX))]; P(f"   minute rows {nI:,}; valid (ask >= bid, ask > 0; bid 0 kept only when ask <= $0.05) {len(I):,}")
sym = dict(zip(PL.entry, PL.symbol)); PK = []
for _, r in T.iterrows():
    s = sym.get(r.entry)
    if s is None:
        continue
    g = I[(I.symbol == s) & (I.date > r.entry) & (I.date <= r.exit)].sort_values(["date", "minute"])
    if not len(g) or r.exit not in set(g.date):
        continue
    last = g[g.date == r.exit].iloc[-1]; j = int(g.bid.values.argmax()); pk = g.iloc[j]; dl = sorted(g.date.unique())
    PK.append(dict(entry=r.entry, tg=r.tg, paid=r.ask0, exit_bid=float(last.bid), peak_bid=float(pk.bid), peak_date=pk.date, peak_min=int(pk.minute), exit_ret=(last.bid - r.ask0 - 2 * CO) / r.ask0, peak_ret=(pk.bid - r.ask0 - 2 * CO) / r.ask0,
                   sessions_before=dl.index(r.exit) - dl.index(pk.date), mins_before=(dl.index(r.exit) - dl.index(pk.date)) * 389 + int(last.minute) - int(pk.minute), sessions=len(dl)))
K = pd.DataFrame(PK); K.to_csv(os.path.join(OUT, "dipbuy_intraday_peak_v1.csv"), index=False)
for lab, m in (("All", K.tg.notna()), ("A+B", K.tg.isin(["A", "B"])), ("C", K.tg == "C")):
    g = K[m]; lose = g[g.exit_ret < 0]
    o = dict(n=int(len(g)), peak_earlier_session=round(100 * float((g.sessions_before >= 1).mean())), peak_same_day_30min_before=round(100 * float(((g.sessions_before == 0) & (g.mins_before >= 30)).mean())),
             peak_within_30min_of_exit=round(100 * float((g.mins_before < 30).mean())), median_minutes_before=float(g.mins_before.median()), exit_mean=round(100 * float(g.exit_ret.mean()), 1), peak_mean=round(100 * float(g.peak_ret.mean()), 1),
             exit_median=round(100 * float(g.exit_ret.median()), 1), peak_median=round(100 * float(g.peak_ret.median()), 1), giveback_median=round(100 * float((g.peak_ret - g.exit_ret).median()), 1),
             losers=int(len(lose)), losers_above_cost_earlier=round(100 * float((lose.peak_ret > 0).mean())) if len(lose) else None, losers_up25_earlier=round(100 * float((lose.peak_ret >= 0.25).mean())) if len(lose) else None)
    RES["peak_" + lab] = o; P(f"   {lab:4s} {o}")

A5 = pd.DataFrame(AUD).sample(5, random_state=25).sort_values("entry_ts")
P("\n=== 5-TRADE AUDIT LOG (own call; prices per share, P&L per contract) ===")
P(A5.to_string(index=False)); A5.to_csv(os.path.join(OUT, "dipbuy_audit5_v1.csv"), index=False)
json.dump(RES, open(os.path.join(OUT, "diag_dipbuy_result_v1.json"), "w"), indent=1, default=str)
P("done")
