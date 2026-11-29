"""Z5: fading the day in the last half-hour with a same-day option (PREREG_2026-11-26_zdte-search_v1.md, section Z5). SPY chain Nov 2025 - Oct 2026.
train2:  nice -n 10 ~/mm/venv/bin/python -I zdte_z5_late_fade_v1.py <chain dir> <flags json> <out dir>"""
import json, os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds, pyarrow.compute as pc

CH, FLAGS, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
CO = 0.007; TOL = 2; NEW_FROM = "2026-07-10"
F = json.load(open(FLAGS)); fd = sorted(F)
LOG = open(os.path.join(OUT, "z5.log"), "w")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def plus(hm, k):
    h, m = map(int, hm.split(":")); m += k; return f"{h + m // 60:02d}:{m % 60:02d}"


STAMPS = sorted({plus(t, k) for t in ("15:00", "15:01", "15:30", "15:31", "15:59") for k in range(TOL + 1)})
days = sorted(f[:10] for f in os.listdir(os.path.join(CH, "options")) if f.endswith(".parquet")); days = [d for d in days if d != "2026-10-30"]


def load(day):
    q = ds.dataset(os.path.join(CH, "options", f"{day}.parquet")).to_table(columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"],
                                                                         filter=pc.starts_with(ds.field("symbol"), f"SPY   {day[2:4]}{day[5:7]}{day[8:10]}")).to_pandas()
    if not len(q):
        return None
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


ROWS = []; DROP = dict(no_expiry=0, no_price=0, no_prev=0, flat=0)
for day in days:
    Q = load(day)
    if Q is None or not len(Q):
        DROP["no_expiry"] += 1; continue
    i = fd.index(day) if day in F else -1
    if i <= 0:
        DROP["no_prev"] += 1; continue
    prev = F[fd[i - 1]]["close"]; close = F[day]["close"]
    for ent in ("15:30", "15:00"):
        S = parity(Q, ent)
        if S is None:
            DROP["no_price"] += (ent == "15:30"); continue
        if S == prev:
            DROP["flat"] += 1; continue
        up = S > prev; row = dict(day=day, entry=ent, new=day >= NEW_FROM, S=S, prev=prev, close=close, up=bool(up), fade_bp=1e4 * (-(close / S - 1) if up else (close / S - 1)))
        ka = float(round(S))
        for side, nm in ((("P" if up else "C"), "fade"), (("C" if up else "P"), "with")):
            for cell, K in (("ATM", ka), ("ITM1", ka + 1 if side == "P" else ka - 1)):
                e = quote(Q, plus(ent, 1), side, K)
                if e is None or e[1] < 0.03:
                    continue
                x = quote(Q, "15:59", side, K)
                if x is None:
                    v = max(close - K, 0.0) if side == "C" else max(K - close, 0.0); x = (v, v); how = 1
                else:
                    how = 0
                m0 = (e[0] + e[1]) / 2
                row.update({f"{nm}_{cell}_r": (x[0] - e[1] - 2 * CO) / e[1], f"{nm}_{cell}_mid": ((x[0] + x[1]) / 2 - m0) / m0, f"{nm}_{cell}_usd": (x[0] - e[1] - 2 * CO) * 100,
                            f"{nm}_{cell}_ask": e[1], f"{nm}_{cell}_spr": (e[1] - e[0]) / m0, f"{nm}_{cell}_intr": how})
        ROWS.append(row)
T = pd.DataFrame(ROWS); T.to_csv(os.path.join(OUT, "z5_trades.csv"), index=False)
rng = np.random.default_rng(26)


def stats(g, k):
    if f"{k}_r" not in g:
        return None
    gg = g.dropna(subset=[f"{k}_r"]); x = gg[f"{k}_r"].values
    if len(x) < 8:
        return None
    bm = x[rng.integers(0, len(x), (10000, len(x)))].mean(1); a, b = gg[~gg.new][f"{k}_r"].values, gg[gg.new][f"{k}_r"].values
    wo2 = lambda v: float(np.sort(v)[:-2].mean()) if len(v) > 3 else float("nan")
    return dict(n=int(len(x)), win=round(100 * float((x > 0).mean()), 1), mean=round(100 * float(x.mean()), 2), median=round(100 * float(np.median(x)), 1), lb95=round(100 * float(np.percentile(bm, 5)), 2),
                old=round(100 * float(a.mean()), 2) if len(a) else None, n_old=len(a), new=round(100 * float(b.mean()), 2) if len(b) else None, n_new=len(b), wo2_old=round(100 * wo2(a), 2), wo2_new=round(100 * wo2(b), 2),
                mid=round(100 * float(gg[f"{k}_mid"].mean()), 2), usd=round(float(gg[f"{k}_usd"].mean()), 2), ask=round(100 * float(gg[f"{k}_ask"].mean()), 0), spr=round(100 * float(gg[f"{k}_spr"].median()), 1),
                intrinsic_exits=int(gg[f"{k}_intr"].sum()))


RES = dict(drops=DROP)
P(f"days {len(days)}; drops {DROP}")
for ent in ("15:30", "15:00"):
    g = T[T.entry == ent]; a, b = g[~g.new].fade_bp, g[g.new].fade_bp
    P(f"\n=== entry {ent}: {len(g)} days ({int((~g.new).sum())} in-sample to 9 Jul 2026, {int(g.new.sum())} new) ===")
    P(f"   the share effect, fading from {ent} to the official close: all {g.fade_bp.mean():+.2f} bp (se {g.fade_bp.std() / np.sqrt(len(g)):.2f}); in-sample days {a.mean():+.2f} bp; new days {b.mean():+.2f} bp (se {b.std() / np.sqrt(max(len(b), 1)):.2f})")
    for k, nm in (("fade_ATM", "FADE, at the money"), ("fade_ITM1", "FADE, 1 strike in the money"), ("with_ATM", "WITH the day, at the money"), ("with_ITM1", "WITH the day, 1 in the money")):
        s = stats(g, k); RES[f"{ent}|{k}"] = s
        if s:
            P(f"   {nm:30s} N {s['n']:3d} win {s['win']:5.1f}% mean {s['mean']:+7.2f}% (median {s['median']:+6.1f}%, mid {s['mid']:+6.2f}%) ${s['usd']:+6.2f} on ${s['ask']:.0f}, spread {s['spr']}% | bound95 {s['lb95']:+7.2f} | "
              f"in-sample {s['old']} ({s['n_old']}) / new {s['new']} ({s['n_new']}) | wo2 {s['wo2_old']} / {s['wo2_new']} | intrinsic exits {s['intrinsic_exits']}")
s = RES["15:30|fade_ATM"]
lead = bool(s and s["mean"] > 0 and s["lb95"] > 0 and s["old"] > 0 and s["new"] > 0 and s["wo2_old"] > 0 and s["wo2_new"] > 0)
RES["LEAD"] = lead; P(f"\nPRIMARY (fade, at the money, 15:30) LEAD: {lead}")
json.dump(RES, open(os.path.join(OUT, "z5_result.json"), "w"), indent=1, default=str); P("done")
