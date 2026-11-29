"""Z14: selling same-day premium with defined risk, short strikes away from the money, on the owner's full SPY chain (Nov 2025 - Oct 2026)
(PREREG_2026-11-26_zdte-search_v1.md, section Z14). train2:
  nice -n 10 ~/mm/venv/bin/python -I zdte_z14_sell_otm_v1.py <chain dir> <stitched_daily_now.csv> <out dir>"""
import json, os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds, pyarrow.compute as pc

CH, PX, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True); CO = 0.007; TOL = 2
LOG = open(os.path.join(OUT, "z14.log"), "w")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def plus(hm, k):
    h, m = map(int, hm.split(":")); m += k; return f"{h + m // 60:02d}:{m % 60:02d}"


ENTRIES = ["10:00", "12:00", "14:00"]; EXIT = "15:55"
STAMPS = sorted({plus(t, k) for t in ENTRIES for k in range(TOL + 2)} | {plus(EXIT, k) for k in range(TOL + 1)})
days = sorted(f[:10] for f in os.listdir(os.path.join(CH, "options")) if f.endswith(".parquet")); days = [x for x in days if x != "2026-10-30"]
D = pd.read_csv(PX); CLOSE = dict(zip(D.date.astype(str).str[:10], D.close.astype(float)))


def load(day):
    q = ds.dataset(os.path.join(CH, "options", f"{day}.parquet")).to_table(columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"],
                                                                         filter=pc.starts_with(ds.field("symbol"), f"SPY   {day[2:4]}{day[5:7]}{day[8:10]}")).to_pandas()
    ts = pd.to_datetime(q.ts_recv, utc=True).dt.tz_convert("America/New_York"); q["hm"] = ts.dt.strftime("%H:%M"); q = q[q.hm.isin(STAMPS)]
    q["right"] = q.symbol.str[12]; q["K"] = q.symbol.str[13:21].astype(int) / 1000; q = q[q.K % 1 == 0]
    ok = q.bid_px_00.notna() & q.ask_px_00.notna() & (q.ask_px_00 > 0) & (q.bid_px_00 >= 0) & (q.bid_px_00 <= q.ask_px_00)
    return q[ok].drop_duplicates(["hm", "right", "K"]).set_index(["hm", "right", "K"])[["bid_px_00", "ask_px_00"]].sort_index()


def quote(Q, hm0, right, K):
    for k in range(TOL + 1):
        try:
            b, a = Q.loc[(plus(hm0, k), right, K)].values
            return float(b), float(a)
        except KeyError:
            continue
    return None


def parity(Q, hm):
    try:
        c = Q.loc[(hm, "C")]; p = Q.loc[(hm, "P")]
    except KeyError:
        return None
    j = c.index.intersection(p.index)
    if not len(j):
        return None
    cm = (c.loc[j].bid_px_00 + c.loc[j].ask_px_00) / 2; pm = (p.loc[j].bid_px_00 + p.loc[j].ask_px_00) / 2
    k0 = (cm - pm).abs().idxmin(); return float(k0 + cm[k0] - pm[k0])


ROWS = []
for day in days:
    if day not in CLOSE:
        continue
    Q = load(day); Sc = CLOSE[day]
    for t in ENTRIES:
        S = parity(Q, t)
        if S is None:
            continue
        K0 = float(round(S)); c0, p0 = quote(Q, t, "C", K0), quote(Q, t, "P", K0)
        if c0 is None or p0 is None:
            continue
        M = (c0[0] + c0[1] + p0[0] + p0[1]) / 2
        for z in (0.5, 1.0, 1.5):
            for W in (2, 5):
                legs = {}
                for side, sg in (("P", -1), ("C", 1)):
                    Ks = float(round(S + sg * z * M)); Kl = Ks + sg * W
                    e_s, e_l = quote(Q, plus(t, 1), side, Ks), quote(Q, plus(t, 1), side, Kl); x_s, x_l = quote(Q, EXIT, side, Ks), quote(Q, EXIT, side, Kl)
                    if e_s is None or e_l is None:
                        continue
                    credit = e_s[0] - e_l[1]
                    intr = (lambda K_: max(K_ - Sc, 0.0)) if side == "P" else (lambda K_: max(Sc - K_, 0.0))
                    settle = intr(Ks) - intr(Kl)
                    buyback = min(max(x_s[1] - x_l[0], 0.0), W) if (x_s is not None and x_l is not None) else np.nan
                    legs[side] = dict(credit=credit, settle=settle, buyback=buyback, Ks=Ks)
                for st_, sides in (("PCS", ["P"]), ("CCS", ["C"]), ("IC", ["P", "C"])):
                    if not all(s_ in legs for s_ in sides):
                        continue
                    cr = sum(legs[s_]["credit"] for s_ in sides); nleg = 2 * len(sides); risk = W - cr
                    if risk <= 0:
                        continue
                    pay_b = sum(legs[s_]["settle"] for s_ in sides); pay_a = sum(legs[s_]["buyback"] for s_ in sides)
                    rb = (cr - pay_b - nleg * CO) / risk; ra = (cr - pay_a - 2 * nleg * CO) / risk if np.isfinite(pay_a) else np.nan
                    ROWS.append(dict(day=day, stamp=t, z=z, W=W, st=st_, credit=cr, risk=risk, M=M, r_settle=rb, r_spy=ra, usd_settle=(cr - pay_b - nleg * CO) * 100))
T = pd.DataFrame(ROWS); T.to_csv(os.path.join(OUT, "z14_trades.csv"), index=False); P(f"rows {len(T)} on {T.day.nunique()} days")
rng = np.random.default_rng(26)


def stats(g, col):
    g = g.dropna(subset=[col]); x = g[col].values
    if len(x) < 30:
        return None
    dd = g.groupby("day")[col].mean(); v = dd.values; bm = v[rng.integers(0, len(v), (20000, len(v)))].mean(1)
    h1, h2 = g[g.day <= "2026-04-30"][col].values, g[g.day >= "2026-05-01"][col].values
    return dict(n=int(len(x)), mean=round(100 * float(x.mean()), 2), win=round(100 * float((x > 0).mean()), 1), lb95=round(100 * float(np.percentile(bm, 5)), 2),
                lbcorr=round(100 * float(np.percentile(bm, 100 * 0.05 / 108)), 2), h1=round(100 * float(h1.mean()), 2), h2=round(100 * float(h2.mean()), 2),
                wo2=round(100 * float(np.sort(x)[:-2].mean()), 2), worst=round(100 * float(x.min()), 1), credit=round(100 * float(g.credit.mean()), 1), risk=round(100 * float(g.risk.mean()), 0))


RES = {}
P("cell: structure z width stamp | (b) held to settlement | (a) bought back at 15:55 on SPY")
for (st_, z, W, t), g in T.groupby(["st", "z", "W", "stamp"]):
    b, a = stats(g, "r_settle"), stats(g, "r_spy"); key = f"{st_}|z{z}|W{W}|{t}"; RES[key] = dict(settle=b, spy=a)
    if b:
        P(f"{key:22s} (b) n {b['n']:3d} mean {b['mean']:+6.2f}% win {b['win']:5.1f}% bound95 {b['lb95']:+6.2f} corr {b['lbcorr']:+6.2f} halves {b['h1']:+6.2f}/{b['h2']:+6.2f} wo2 {b['wo2']:+6.2f} "
          f"worst {b['worst']:+6.1f}% credit ${b['credit']:.0f} on ${b['risk']:.0f} | (a) " + (f"{a['mean']:+6.2f}% win {a['win']:.0f}% worst {a['worst']:+.1f}%" if a else "-"))
p = RES.get("IC|z1.0|W5|12:00", {}).get("settle")
lead = bool(p and p["mean"] > 0 and p["lb95"] > 0 and p["h1"] > 0 and p["h2"] > 0 and p["wo2"] > 0)
RES["PRIMARY_LEAD"] = lead; P(f"\nPRIMARY (iron condor, z 1.0, $5, 12:00, held to settlement): {p}\nLEAD: {lead}")
json.dump(RES, open(os.path.join(OUT, "z14_result.json"), "w"), indent=1); P("done")
