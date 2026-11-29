"""Z3: a day calendar, short the same-day option and long the next-day one (PREREG_2026-11-26_zdte-search_v1.md, section Z3). SPY chain Nov 2025 - Oct 2026.
train2:  nice -n 10 ~/mm/venv/bin/python -I zdte_z3_day_calendar_v1.py <chain dir> <out dir>"""
import json, os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds, pyarrow.compute as pc

CH, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
COMM = 0.007; TOL = 2; ENTRIES = ["10:00", "12:00", "14:00"]; EXIT = "15:55"
LOG = open(os.path.join(OUT, "z3.log"), "w")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


days = sorted(f[:10] for f in os.listdir(os.path.join(CH, "options")) if f.endswith(".parquet")); days = [d for d in days if d != "2026-10-30"]


def plus(hm, k):
    h, m = map(int, hm.split(":")); m += k; return f"{h + m // 60:02d}:{m % 60:02d}"


STAMPS = sorted({plus(t, k) for t in ENTRIES + [EXIT] for k in range(TOL + 1)})


def load(day, exps):
    """quotes on `day` at the needed stamps for the given expiry dates -> frame indexed (exp, hm, right, K)"""
    pre = [f"SPY   {e[2:4]}{e[5:7]}{e[8:10]}" for e in exps]
    flt = pc.starts_with(ds.field("symbol"), pre[0])
    for p_ in pre[1:]:
        flt = flt | pc.starts_with(ds.field("symbol"), p_)
    q = ds.dataset(os.path.join(CH, "options", f"{day}.parquet")).to_table(columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"], filter=flt).to_pandas()
    ts = pd.to_datetime(q.ts_recv, utc=True).dt.tz_convert("America/New_York"); q["hm"] = ts.dt.strftime("%H:%M"); q = q[q.hm.isin(STAMPS)]
    q["exp"] = "20" + q.symbol.str[6:8] + "-" + q.symbol.str[8:10] + "-" + q.symbol.str[10:12]; q["right"] = q.symbol.str[12]; q["K"] = q.symbol.str[13:21].astype(int) / 1000
    q = q[q.K % 1 == 0]
    ok = q.bid_px_00.notna() & q.ask_px_00.notna() & (q.ask_px_00 > 0) & (q.bid_px_00 >= 0) & (q.bid_px_00 <= q.ask_px_00)
    return q[ok].drop_duplicates(["exp", "hm", "right", "K"]).set_index(["exp", "hm", "right", "K"])[["bid_px_00", "ask_px_00"]].sort_index()


def quote(Q, exp, hm0, right, K):
    for k in range(TOL + 1):
        try:
            b, a = Q.loc[(exp, plus(hm0, k), right, K)].values
            return float(b), float(a)
        except KeyError:
            continue
    return None


def parity(Q, exp, hm):
    try:
        c = Q.loc[(exp, hm, "C")]; p = Q.loc[(exp, hm, "P")]
    except KeyError:
        return None
    j = c.index.intersection(p.index)
    if not len(j):
        return None
    cm = (c.loc[j].bid_px_00 + c.loc[j].ask_px_00) / 2; pm = (p.loc[j].bid_px_00 + p.loc[j].ask_px_00) / 2
    k0 = (cm - pm).abs().idxmin(); return float(k0 + cm[k0] - pm[k0])


mid = lambda x: (x[0] + x[1]) / 2
ROWS = []; DROP = dict(no_spot=0, no_leg=0)
for i in range(len(days) - 1):
    D, N = days[i], days[i + 1]; N2 = days[i + 2] if i + 2 < len(days) else None
    try:
        Q = load(D, [D, N] + ([N2] if N2 else []))
    except Exception as e:
        P(D, "load error", repr(e)[:100]); continue
    for ent in ENTRIES:
        S = parity(Q, D, ent)
        if S is None:
            DROP["no_spot"] += (ent == "10:00"); continue
        K = float(round(S)); S1 = parity(Q, D, EXIT) or parity(Q, N, EXIT)
        L = {}
        for lab, exp in (("d", D), ("n", N)):
            for r in ("C", "P"):
                L[(lab, r, 0)] = quote(Q, exp, ent, r, K); L[(lab, r, 1)] = quote(Q, exp, EXIT, r, K)
        if any(v is None for v in L.values()) or S1 is None:
            DROP["no_leg"] += (ent == "10:00"); continue
        row = dict(day=D, entry=ent, S0=S, S1=S1, K=K, move=abs(S1 / S - 1), fri=pd.Timestamp(D).day_of_week == 4,
                   strad_d0=mid(L[("d", "C", 0)]) + mid(L[("d", "P", 0)]), strad_d1=mid(L[("d", "C", 1)]) + mid(L[("d", "P", 1)]),
                   strad_n0=mid(L[("n", "C", 0)]) + mid(L[("n", "P", 0)]), strad_n1=mid(L[("n", "C", 1)]) + mid(L[("n", "P", 1)]))
        if N2:
            a0, a1, b0, b1 = (quote(Q, N2, t, r, K) for t, r in ((ent, "C"), (EXIT, "C"), (ent, "P"), (EXIT, "P")))
            if None not in (a0, a1, b0, b1):
                row.update(strad_20=mid(a0) + mid(b0), strad_21=mid(a1) + mid(b1))
        for r, nm in (("C", "CC"), ("P", "PC")):
            sd0, sd1, ln0, ln1 = L[("d", r, 0)], L[("d", r, 1)], L[("n", r, 0)], L[("n", r, 1)]
            debit = ln0[1] - sd0[0]; value = ln1[0] - sd1[1]; dm = mid(ln0) - mid(sd0); vm = mid(ln1) - mid(sd1)
            row.update({f"{nm}_debit": debit, f"{nm}_pnl": (value - debit - 4 * COMM) * 100, f"{nm}_ret": (value - debit - 4 * COMM) / debit if debit > 0.02 else np.nan, f"{nm}_mid": (vm - dm) * 100,
                        f"{nm}_spread_cost": ((ln0[1] - ln0[0]) + (sd0[1] - sd0[0]) + (ln1[1] - ln1[0]) + (sd1[1] - sd1[0])) / 2 * 100})
        row.update(DC_debit=row["CC_debit"] + row["PC_debit"], DC_pnl=row["CC_pnl"] + row["PC_pnl"], DC_mid=row["CC_mid"] + row["PC_mid"],
                   DC_ret=(row["CC_pnl"] + row["PC_pnl"]) / 100 / (row["CC_debit"] + row["PC_debit"]) if row["CC_debit"] + row["PC_debit"] > 0.04 else np.nan,
                   gate=row["strad_d0"] >= (2 / 3) * row["strad_n0"])
        ROWS.append(row)
T = pd.DataFrame(ROWS); T.to_csv(os.path.join(OUT, "z3_trades.csv"), index=False)
rng = np.random.default_rng(26)


def stats(g, k):
    x = g[f"{k}_pnl"].dropna().values.astype(float)
    if len(x) < 8:
        return None
    bm = x[rng.integers(0, len(x), (10000, len(x)))].mean(1); h1, h2 = g[g.day <= "2026-04-30"][f"{k}_pnl"].values, g[g.day >= "2026-05-01"][f"{k}_pnl"].values
    wo2 = lambda v: float(np.sort(v)[:-2].mean()) if len(v) > 3 else float("nan"); mon = g.groupby(g.day.str[:7])[f"{k}_pnl"].mean(); cum = np.cumsum(x)
    return dict(n=int(len(x)), mean=round(float(x.mean()), 2), median=round(float(np.median(x)), 2), win=round(100 * float((x > 0).mean()), 1), lb95=round(float(np.percentile(bm, 5)), 2),
                h1=round(float(h1.mean()), 2), h2=round(float(h2.mean()), 2), wo2_h1=round(wo2(h1), 2), wo2_h2=round(wo2(h2), 2), months_pos=int((mon > 0).sum()), months=int(len(mon)),
                worst=round(float(x.min()), 0), best=round(float(x.max()), 0), maxdd=round(float((np.maximum.accumulate(np.maximum(cum, 0)) - cum).max()), 0),
                mid=round(float(g[f"{k}_mid"].mean()), 2), debit=round(100 * float(g[f"{k}_debit"].mean()), 0), ret_pct=round(100 * float(g[f"{k}_ret"].mean()), 2))


RES = dict(drops=DROP, days=len(days) - 1)
P(f"day pairs {len(days) - 1}; drops at 10:00 {DROP}")
for ent in ENTRIES:
    g = T[T.entry == ent]; P(f"\n=== entry {ent}, exit {EXIT}: {len(g)} days ===")
    chg = lambda a, b: f"{100 * (g[b] / g[a] - 1).median():+.1f}% median, {100 * (g[b].sum() / g[a].sum() - 1):+.1f}% in total"
    P(f"   at-the-money straddle at mid: same-day ${g.strad_d0.mean():.2f} -> ${g.strad_d1.mean():.2f} ({chg('strad_d0', 'strad_d1')}); next-day ${g.strad_n0.mean():.2f} -> ${g.strad_n1.mean():.2f} ({chg('strad_n0', 'strad_n1')})"
      + (f"; 2-day ${g.strad_20.mean():.2f} -> ${g.strad_21.mean():.2f} ({100 * (g.strad_21 / g.strad_20 - 1).median():+.1f}% median)" if "strad_20" in g else ""))
    for k, nm in (("CC", "call calendar"), ("PC", "put calendar"), ("DC", "double calendar")):
        s = stats(g, k); RES[f"{ent}|{k}"] = s
        if s:
            P(f"   {nm:16s} N {s['n']:3d} win {s['win']:5.1f}% | ${s['mean']:+7.2f} a calendar (median {s['median']:+7.2f}, mid ${s['mid']:+7.2f}), {s['ret_pct']:+6.2f}% of the ${s['debit']:.0f} debit | bound95 {s['lb95']:+7.2f} | "
              f"halves {s['h1']} / {s['h2']} | wo2 {s['wo2_h1']} / {s['wo2_h2']} | months+ {s['months_pos']}/{s['months']} | worst {s['worst']:+.0f} best {s['best']:+.0f} maxDD {s['maxdd']:,.0f}")
    P(f"   spread cost of the four call-calendar crossings ${g.CC_spread_cost.mean():.2f} + commission ${4 * COMM * 100:.2f}")
    for lab, m in (("gate passed (same-day straddle >= 2/3 of next-day)", g.gate), ("gate failed", ~g.gate), ("quiet day (move under the median)", g.move < g.move.median()), ("big day", g.move >= g.move.median())):
        s = stats(g[m], "CC")
        if s:
            P(f"      CC, {lab}: N {s['n']} ${s['mean']:+.2f} (mid ${s['mid']:+.2f}), win {s['win']}%")
pr = RES["10:00|CC"]
lead = bool(pr and pr["h1"] > 0 and pr["h2"] > 0 and pr["lb95"] > 0 and pr["wo2_h1"] > 0 and pr["wo2_h2"] > 0 and pr["months_pos"] >= 8)
RES["LEAD"] = lead; P(f"\nPRIMARY (call calendar, 10:00 -> 15:55) LEAD: {lead}")
json.dump(RES, open(os.path.join(OUT, "z3_result.json"), "w"), indent=1, default=str); P("done")
