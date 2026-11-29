"""Z1b: the weak-close night with an at-the-money next-day call, 2016-2023, real quotes at both ends
(PREREG_2026-11-26_zdte-search_v1.md, section Z1b). Laptop.
py -3.14 -I -X utf8 zdte_z1b_weakclose_call_v1.py <anatomy dir> <spy option parquet> <minute panel parquet> <opra_0dte dir>"""
import json, os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds

A, OPT, PANEL, O0 = sys.argv[1:5]; OUT = os.path.join(A, "optB_out_v1", "zdte_v1"); os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "z1b.log"), "w", encoding="utf-8"); CO = 0.007; EXITS = {"09:35": 5, "09:31": 1, "10:00": 30}; TOL = 2


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


px = pd.read_csv(os.path.join(A, "optB_out_v1", "stitched_daily_now.csv")); dv = pd.read_csv(os.path.join(A, "optB_out_v1", "stitched_div_now.csv")); px["date"] = px.date.astype(str).str[:10]
d = px.date.values; c = px.close.values.astype(float); n = len(d); Dv = np.zeros(n)
for e, am in zip(dv.ex_date, dv.amount):
    k = int(np.searchsorted(d, str(e)[:10]))
    if k < n and d[k] == str(e)[:10]:
        Dv[k] += am
ac = np.empty(n); ac[0] = c[0]
for k in range(1, n):
    ac[k] = ac[k - 1] * (c[k] + Dv[k]) / c[k - 1]
sma = pd.Series(ac).rolling(200).mean().values; above = ac > sma
M = pd.read_parquet(PANEL); M = M[(M.d >= "2016-01-01") & (M.d <= "2024-01-10")]
ibs = {}; px_at = {}
for day, g in M.groupby("d"):
    h = g[g.m <= 949]
    if len(h) >= 300:
        hi, lo, last = h.high.max(), h.low.min(), h.close.iloc[-1]; ibs[day] = float((last - lo) / (hi - lo)) if hi > lo else 0.5
    px_at[day] = dict(zip(g.m.values, g.close.values))                 # close of each minute bar; the price at stamp 09:35 is the close of bar 09:34 (m = 574)
have0 = {f[:10] for f in os.listdir(O0) if f.endswith(".parquet")}
nights = [(k - 1, k) for k in range(201, n) if "2016-01-04" <= d[k - 1] <= "2023-12-28" and d[k] in have0]
entry_days = sorted({d[i] for i, _ in nights})
P(f"nights with a same-day quote file on N: {len(nights)}")
parts = []
for i in range(0, len(entry_days), 150):
    t = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"],
                                                    filter=ds.field("date").isin(entry_days[i:i + 150]) & (ds.field("right") == "call")).to_pandas()
    t["date"] = t.date.astype(str).str[:10]; t["expiry"] = t.expiry.astype(str).str[:10]
    parts.append(t[(pd.to_datetime(t.expiry) - pd.to_datetime(t.date)).dt.days <= 5])
Q = pd.concat(parts).drop_duplicates(["date", "expiry", "strike"]).set_index(["date", "expiry", "strike"]).sort_index()


def exit_quotes(day, K):
    """{exit: (bid, ask) or None} for the call with strike K expiring on `day`, from the same-day file."""
    f = pd.read_parquet(os.path.join(O0, f"{day}.parquet"), columns=["bid_px_00", "ask_px_00", "symbol"])
    sym = f"SPY   {day[2:4]}{day[5:7]}{day[8:10]}C{int(round(K * 1000)):08d}"; g = f[f.symbol == sym]
    out = {ex: None for ex in EXITS}
    if not len(g):
        return out, False
    ts = g.index.tz_convert("America/New_York"); st = (ts.hour * 60 + ts.minute).values - 570
    b, a = g.bid_px_00.values.astype(float), g.ask_px_00.values.astype(float); ok = np.isfinite(b) & np.isfinite(a) & (a > 0) & (b >= 0) & (b <= a)
    for ex, s0 in EXITS.items():
        for s in range(s0, s0 + TOL + 1):
            j = np.where((st == s) & ok)[0]
            if len(j):
                out[ex] = (float(b[j[0]]), float(a[j[0]])); break
    return out, True


ROWS = []; SK = dict(no_expiry_in_eod=0, no_entry_quote=0, strike_outside_file=0, no_exit_quote=0)
for i, k in nights:
    d0, d1 = d[i], d[k]
    try:
        ch = Q.loc[(d0, d1)]
    except KeyError:
        SK["no_expiry_in_eod"] += 1; continue
    ch = ch[(ch.ask > 0) & (ch.ask >= ch.bid) & (ch.bid >= 0)]
    if not len(ch):
        SK["no_entry_quote"] += 1; continue
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - c[i]))]); b0, a0 = float(ch.loc[K, "bid"]), float(ch.loc[K, "ask"])
    if a0 < 0.05 or abs(K - c[i]) > 1.0:
        SK["no_entry_quote"] += 1; continue
    xq, in_file = exit_quotes(d1, K)
    row = dict(day=d0, exp=d1, year=d0[:4], up=bool(above[i - 1]), ibs=ibs.get(d0), weak=bool(above[i - 1] and ibs.get(d0) is not None and ibs[d0] < 0.20), ibs_known=d0 in ibs,
               fri=pd.Timestamp(d0).dayofweek == 4, S0=c[i], K=K, ask0=a0, bid0=b0, spr0=(a0 - b0), in_file=in_file)
    for ex, s0 in EXITS.items():
        Sx = px_at.get(d1, {}).get(570 + s0 - 1)
        if xq[ex] is not None:
            xb, xa = xq[ex]; how = "quote"
        elif not in_file and Sx is not None:
            xb = xa = max(Sx - K, 0.0); how = "intrinsic"
        else:
            row[f"how_{ex}"] = "missing"; continue
        m0 = (a0 + b0) / 2
        row.update({f"pnl_{ex}": (xb - a0 - 2 * CO) * 100, f"ret_{ex}": (xb - a0 - 2 * CO) / a0, f"mid_{ex}": ((xb + xa) / 2 - m0) * 100, f"how_{ex}": how,
                    f"spy_{ex}": (Sx / c[i] - 1) if Sx else np.nan})
    SK["strike_outside_file"] += int(not in_file); SK["no_exit_quote"] += int(row.get("how_09:35") == "missing")
    ROWS.append(row)
T = pd.DataFrame(ROWS); T.to_csv(os.path.join(OUT, "z1b_trades.csv"), index=False)
rng = np.random.default_rng(26)


def stats(g, ex):
    if f"pnl_{ex}" not in g:
        return None
    gg = g.dropna(subset=[f"pnl_{ex}"]); x = gg[f"pnl_{ex}"].values.astype(float)
    if len(x) < 8:
        return None
    bm = x[rng.integers(0, len(x), (10000, len(x)))].mean(1); h1, h2 = gg[gg.year <= "2019"][f"pnl_{ex}"].values, gg[gg.year >= "2020"][f"pnl_{ex}"].values
    wo2 = lambda v: float(np.sort(v)[:-2].mean()) if len(v) > 3 else float("nan")
    yr = gg.groupby("year")[f"pnl_{ex}"].mean(); cum = np.cumsum(x)
    return dict(n=int(len(x)), mean=round(float(x.mean()), 2), median=round(float(np.median(x)), 2), win=round(100 * float((x > 0).mean()), 1), lb95=round(float(np.percentile(bm, 5)), 2),
                h1=round(float(h1.mean()), 2) if len(h1) else None, n1=len(h1), h2=round(float(h2.mean()), 2) if len(h2) else None, n2=len(h2), wo2_h1=round(wo2(h1), 2), wo2_h2=round(wo2(h2), 2),
                years_pos=int((yr > 0).sum()), years=int(len(yr)), by_year={y: round(float(v), 1) for y, v in yr.items()}, ret_pct=round(100 * float(gg[f"ret_{ex}"].mean()), 2),
                cost_ct=round(100 * float(gg.ask0.mean()), 0), mid=round(float(gg[f"mid_{ex}"].mean()), 2), spy_bp=round(1e4 * float(gg[f"spy_{ex}"].mean()), 2),
                intrinsic_exits=int((gg[f"how_{ex}"] == "intrinsic").sum()), worst=round(float(x.min()), 0), best=round(float(x.max()), 0),
                maxdd=round(float((np.maximum.accumulate(np.maximum(cum, 0)) - cum).max()), 0), spr0=round(float(gg.spr0.mean()), 3))


RES = dict(skips=SK, nights=len(T))
P(f"nights traded {len(T)}; skips {SK}; weak-close nights {int(T.weak.sum())}; entry spread mean ${T.spr0.mean():.3f}")
SETS = {"W weak close in an uptrend": T.weak, "uptrend, not a weak close": T.up & T.ibs_known & ~T.weak, "all nights": T.up | ~T.up}
for sn, sm in SETS.items():
    P(f"\n=== {sn} ===")
    for ex in EXITS:
        s = stats(T[sm], ex); RES[f"{sn}|{ex}"] = s
        if s:
            P(f"   exit {ex}: N {s['n']:4d} win {s['win']:5.1f}% | ${s['mean']:+7.2f} a contract (median {s['median']:+7.2f}, mid ${s['mid']:+7.2f}), {s['ret_pct']:+6.2f}% of ${s['cost_ct']:,.0f} | bound95 {s['lb95']:+7.2f} | "
              f"halves {s['h1']} ({s['n1']}) / {s['h2']} ({s['n2']}) | wo2 {s['wo2_h1']} / {s['wo2_h2']} | years+ {s['years_pos']}/{s['years']} | SPY {s['spy_bp']:+.2f} bp | "
              f"worst {s['worst']:+.0f} best {s['best']:+.0f} maxDD {s['maxdd']:,.0f} | intrinsic exits {s['intrinsic_exits']}")
            if sn.startswith("W"):
                P(f"      by year: {s['by_year']}")
pr = RES["W weak close in an uptrend|09:35"]
lead = bool(pr and pr["mean"] > 0 and pr["lb95"] > 0 and pr["h1"] > 0 and pr["h2"] > 0 and pr["wo2_h1"] > 0 and pr["wo2_h2"] > 0 and pr["years_pos"] >= 5)
RES["LEAD"] = lead; P(f"\nPRIMARY (W, at the money, 09:35) LEAD: {lead}")
json.dump(RES, open(os.path.join(OUT, "z1b_result.json"), "w"), indent=1, default=str); P("done")
