"""Z2: a next-day call bought on the eve of scheduled news (PREREG_2026-11-26_zdte-search_v1.md, section Z2). SPY end-of-day quotes 2018-2025. Laptop.
py -3.14 -I -X utf8 zdte_z2_news_eve_call_v1.py <anatomy dir> <spy option parquet> <events csv>"""
import json, os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds

A, OPT, EVF = sys.argv[1:4]; OUT = os.path.join(A, "optB_out_v1", "zdte_v1"); os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "z2.log"), "w", encoding="utf-8"); CO = 0.007


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


E = pd.read_csv(EVF); E = E[(E.unscheduled == 0) & E.event.isin(["CPI", "NFP", "GDP_ADVANCE", "FOMC_RATE"])][["date", "event"]]
FOMC25 = ["2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18", "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10"]
CN25 = ["2025-01-10", "2025-01-15", "2025-02-07", "2025-02-12", "2025-03-07", "2025-03-12", "2025-04-04", "2025-04-10", "2025-05-02", "2025-05-13", "2025-06-06", "2025-06-11",
        "2025-07-03", "2025-07-15", "2025-08-01", "2025-08-12", "2025-09-05", "2025-09-11", "2025-10-03", "2025-10-15", "2025-11-07", "2025-11-13", "2025-12-05", "2025-12-10"]
E = pd.concat([E, pd.DataFrame(dict(date=FOMC25, event="FOMC_RATE")), pd.DataFrame(dict(date=CN25, event="CPI_or_NFP_2025"))], ignore_index=True)
EV = E.groupby("date").event.apply(lambda x: "+".join(sorted(set(x)))).to_dict()
px = pd.read_csv(os.path.join(A, "optB_out_v1", "stitched_daily_now.csv")); px["date"] = px.date.astype(str).str[:10]
d = px.date.values; c = px.close.values.astype(float)
sel = [k for k in range(1, len(d)) if "2018-01-02" <= d[k - 1] and d[k] <= "2025-12-31"]
days = sorted({d[k - 1] for k in sel} | {d[k] for k in sel})
P("loading quotes for", len(days), "days ...")
parts = []
for i in range(0, len(days), 120):                                   # in pieces: only options expiring within 5 days are kept
    t = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=ds.field("date").isin(days[i:i + 120])).to_pandas()
    t["date"] = t.date.astype(str).str[:10]; t["expiry"] = t.expiry.astype(str).str[:10]
    parts.append(t[(pd.to_datetime(t.expiry) - pd.to_datetime(t.date)).dt.days <= 5])
Q = pd.concat(parts).drop_duplicates(["date", "right", "expiry", "strike"]).set_index(["date", "right", "expiry", "strike"]).sort_index()
P("rows kept (expiry within 5 days):", len(Q))


def q(date, right, ex, K):
    try:
        b, a = Q.loc[(date, right, ex, K), ["bid", "ask"]]
    except KeyError:
        return None
    b, a = float(b), float(a)
    return (b, a) if (np.isfinite(b) and np.isfinite(a) and a > 0 and b >= 0 and b <= a) else None


def chain(date, right, ex):
    try:
        ch = Q.loc[(date, right, ex)]
    except KeyError:
        return np.array([])
    return ch[(ch.ask > 0) & (ch.ask >= ch.bid)].index.values.astype(float)


def exit_val(right, ex, K, S1, side):
    """value at expiry on E: the end-of-day quote if valid (bid when we sell, ask when we buy back), else intrinsic."""
    y = q(ex, right, ex, K); intr = max(S1 - K, 0.0) if right == "call" else max(K - S1, 0.0)
    if y is None:
        return intr, intr, 0
    return (y[0] if side == "sell" else y[1]), (y[0] + y[1]) / 2, 1


ROWS = []; SK = dict(event_no_expiry=0, event_total=0, missing=0)
for k in sel:
    d0, d1 = d[k - 1], d[k]; ev = EV.get(d1); S0, S1 = c[k - 1], c[k]
    ck, pk = chain(d0, "call", d1), chain(d0, "put", d1)
    if ev:
        SK["event_total"] += 1
    if not len(ck) or not len(pk):
        if ev:
            SK["event_no_expiry"] += 1
        continue
    row = dict(entry=d0, exp=d1, year=d1[:4], event=ev or "", is_event=bool(ev), S0=S0, S1=S1, spy_ret=S1 / S0 - 1)
    Kc = float(ck[np.argmin(np.abs(ck - S0))]); e = q(d0, "call", d1, Kc)
    Kp = float(pk[np.argmin(np.abs(pk - S0))]); p = q(d0, "put", d1, Kp)
    if e is None or p is None or e[1] < 0.05 or p[1] < 0.05:
        SK["missing"] += 1; continue
    xv, xm, real = exit_val("call", d1, Kc, S1, "sell"); m0 = (e[0] + e[1]) / 2
    row.update(A_K=Kc, A_ask=e[1], A_spr=(e[1] - e[0]) / m0, A_r=(xv - e[1] - CO - (CO if real else 0)) / e[1], A_mid=(xm - m0) / m0, A_usd=(xv - e[1] - 2 * CO) * 100, A_real_exit=real)
    xv, xm, real = exit_val("put", d1, Kp, S1, "sell"); pm0 = (p[0] + p[1]) / 2
    row.update(PUT_r=(xv - p[1] - CO - (CO if real else 0)) / p[1], PUT_mid=(xm - pm0) / pm0)
    up = ck[ck > Kc]
    if len(up):
        Ku = float(up[np.argmin(np.abs(up - 1.01 * S0))]); s = q(d0, "call", d1, Ku)
        if s is not None:
            deb = e[1] - s[0]; dm = m0 - (s[0] + s[1]) / 2
            lv, lm, r1 = exit_val("call", d1, Kc, S1, "sell"); sv, sm, r2 = exit_val("call", d1, Ku, S1, "buy"); val = min(max(lv - sv, 0.0), Ku - Kc)
            if deb >= 0.05 and dm > 0:
                row.update(B_w=Ku - Kc, B_deb=deb, B_r=(val - deb - 2 * CO - (r1 + r2) * CO) / deb, B_mid=(min(max(lm - sm, 0.0), Ku - Kc) - dm) / dm, B_usd=(val - deb - 4 * CO) * 100)
    dn = pk[pk < Kp]
    if len(dn):
        Kl = float(dn[np.argmin(np.abs(dn - 0.99 * S0))]); l = q(d0, "put", d1, Kl)
        if l is not None:
            w = Kp - Kl; cr = p[0] - l[1]; cm = pm0 - (l[0] + l[1]) / 2
            sv, sm, r1 = exit_val("put", d1, Kp, S1, "buy"); lv, lm, r2 = exit_val("put", d1, Kl, S1, "sell"); cost = min(max(sv - lv, 0.0), w)
            if cr >= 0.05 and w - cr > 0 and w - cm > 0:
                row.update(C_w=w, C_credit=cr, C_r=(cr - cost - 2 * CO - (r1 + r2) * CO) / (w - cr), C_mid=(cm - min(max(sm - lm, 0.0), w)) / (w - cm), C_usd=(cr - cost - 4 * CO) * 100)
    ROWS.append(row)
T = pd.DataFrame(ROWS); T.to_csv(os.path.join(OUT, "z2_trades.csv"), index=False)
rng = np.random.default_rng(26); NB = 10000


def st(g, k):
    if f"{k}_r" not in g:
        return None
    gg = g.dropna(subset=[f"{k}_r"]); x = gg[f"{k}_r"].values
    if len(x) < 8:
        return None
    bm = x[rng.integers(0, len(x), (NB, len(x)))].mean(1)
    h1, h2 = gg[gg.year <= "2021"][f"{k}_r"].values, gg[gg.year >= "2022"][f"{k}_r"].values
    wo2 = lambda v: float(np.sort(v)[:-2].mean()) if len(v) > 3 else float("nan")
    return dict(n=int(len(x)), win=round(100 * float((x > 0).mean()), 1), mean=round(100 * float(x.mean()), 1), median=round(100 * float(np.median(x)), 1), lb95=round(100 * float(np.percentile(bm, 5)), 1),
                lb975=round(100 * float(np.percentile(bm, 2.5)), 1), h1=round(100 * float(h1.mean()), 1) if len(h1) else None, h2=round(100 * float(h2.mean()), 1) if len(h2) else None, n1=len(h1), n2=len(h2),
                wo2_h1=round(100 * wo2(h1), 1), wo2_h2=round(100 * wo2(h2), 1), mid=round(100 * float(gg[f"{k}_mid"].mean()), 1))


def gap(k):
    a, b = T[T.is_event][f"{k}_r"].dropna().values, T[~T.is_event][f"{k}_r"].dropna().values
    dm = a[rng.integers(0, len(a), (NB, len(a)))].mean(1) - b[rng.integers(0, len(b), (NB, len(b)))].mean(1)
    return round(100 * float(a.mean() - b.mean()), 1), round(100 * float(np.percentile(dm, 5)), 1), round(100 * float(np.percentile(dm, 2.5)), 1)


RES = dict(skips=SK, trades=len(T), events=int(T.is_event.sum()))
P(f"days with a next-day expiry and quotes: {len(T)}; news eves {int(T.is_event.sum())} of {SK['event_total']} ({SK['event_no_expiry']} had no expiry on the news day); missing quotes {SK['missing']}")
P(f"ATM call: mean ask ${T.A_ask.mean():.2f}, spread {100 * T.A_spr.median():.1f}% of mid; exits priced from a real end-of-day quote {100 * T.A_real_exit.mean():.0f}%; "
  f"SPY close-to-close on news days {1e4 * T[T.is_event].spy_ret.mean():+.1f} bp, other days {1e4 * T[~T.is_event].spy_ret.mean():+.1f} bp")
for k, nm in (("A", "A long ATM call"), ("B", "B call debit spread ATM / +1%"), ("C", "C put credit spread ATM / -1%"), ("PUT", "long ATM put (for comparison)")):
    for lab, m in (("news eves", T.is_event), ("other days", ~T.is_event)):
        s = st(T[m], k); RES[f"{k}|{lab}"] = s
        if s:
            P(f"   {nm:32s} {lab:10s} N {s['n']:4d} win {s['win']:5.1f}% mean {s['mean']:+6.1f}% median {s['median']:+6.1f}% mid {s['mid']:+6.1f}% | bound95 {s['lb95']:+6.1f} | "
              f"halves {s['h1']} ({s['n1']}) / {s['h2']} ({s['n2']}) | wo2 {s['wo2_h1']} / {s['wo2_h2']}")
    g_ = gap(k); RES[f"{k}|gap"] = g_; P(f"   {'':32s} news minus other: {g_[0]:+.1f} points, bound95 {g_[1]:+.1f}, bound97.5 {g_[2]:+.1f}")
P("\nA by release type (news eves):")
for ev, g in T[T.is_event].groupby("event"):
    s = st(g, "A"); P(f"   {ev:26s} N {len(g):3d} " + (f"mean {s['mean']:+6.1f}% win {s['win']}% bound95 {s['lb95']:+.1f}" if s else f"mean {100 * g.A_r.mean():+.1f}% (few)"))
P("A by year (news eves | other days):")
for y, g in T.groupby("year"):
    a, b = g[g.is_event].A_r, g[~g.is_event].A_r; P(f"   {y}: news N {len(a):3d} mean {100 * a.mean():+6.1f}% | other N {len(b):3d} mean {100 * b.mean():+6.1f}%")
s = RES["A|news eves"]; g_ = RES["A|gap"]
lead = bool(s and s["mean"] > 0 and s["lb95"] > 0 and s["h1"] > 0 and s["h2"] > 0 and s["wo2_h1"] > 0 and s["wo2_h2"] > 0 and g_[0] > 0 and g_[1] > 0)
RES["A_LEAD"] = lead; P(f"\nPRIMARY A is a LEAD: {lead}")
json.dump(RES, open(os.path.join(OUT, "z2_result.json"), "w"), indent=1, default=str); P("done")
