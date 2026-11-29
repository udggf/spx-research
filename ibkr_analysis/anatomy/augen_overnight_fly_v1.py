"""Augen's evening-before-expiry trade as a defined-risk short iron butterfly on SPY next-day options (PREREG_2026-11-25_augen-overnight-fly_v1.md).
Runs on train2:  nice -n 10 ~/mm/venv/bin/python -I augen_overnight_fly_v1.py <chain dir> <out dir>"""
import json, os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds, pyarrow.compute as pc

CH, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
COMM = 0.007; ENTRY = "15:55"; SPOT = "15:54"; EXITS = ["09:35", "09:31", "10:00"]; WIDTHS = [2, 5]; TOL = 2
LOG = open(os.path.join(OUT, "augen_v1.log"), "w")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


days = sorted(f[:10] for f in os.listdir(os.path.join(CH, "options")) if f.endswith(".parquet"))
days = [d for d in days if d != "2026-10-30"]                 # partial day


def load(day, exp, times):
    """quotes of options expiring `exp`, at the given New York minute stamps (and up to TOL later), on `day`."""
    t = ds.dataset(os.path.join(CH, "options", f"{day}.parquet")).to_table(columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"],
                                                                         filter=pc.starts_with(ds.field("symbol"), f"SPY   {exp[2:4]}{exp[5:7]}{exp[8:10]}"))
    q = t.to_pandas(); ts = pd.to_datetime(q.ts_recv, utc=True).dt.tz_convert("America/New_York")
    q["hm"] = ts.dt.strftime("%H:%M"); q = q[q.hm.isin(times)]
    q["right"] = q.symbol.str[12]; q["K"] = q.symbol.str[13:21].astype(int) / 1000
    q = q[(q.K % 1 == 0)]
    ok = q.bid_px_00.notna() & q.ask_px_00.notna() & (q.ask_px_00 > 0) & (q.bid_px_00 >= 0) & (q.bid_px_00 <= q.ask_px_00)
    return q[ok].set_index(["hm", "right", "K"])[["bid_px_00", "ask_px_00"]].sort_index()


def plus(hm, k):
    h, m = map(int, hm.split(":")); m += k; return f"{h + m // 60:02d}:{m % 60:02d}"


def legs_at(Q, hm0, legs):
    """first stamp in hm0 .. hm0+TOL where every leg has a valid quote -> {leg: (bid, ask)}"""
    for k in range(TOL + 1):
        hm = plus(hm0, k)
        try:
            return hm, {lg: tuple(Q.loc[(hm,) + lg].values) for lg in legs}
        except KeyError:
            continue
    return None, None


ROWS = []; DROP = dict(no_spot=0, no_entry=0, no_exit=0, capped=0)
for a, b in zip(days[:-1], days[1:]):
    try:
        QE = load(a, b, [plus(SPOT, 0)] + [plus(ENTRY, k) for k in range(TOL + 1)])
        QX = load(b, b, sorted({plus(e, k) for e in EXITS for k in range(TOL + 1)}))
    except Exception as e:
        P(a, "load error", e); continue
    try:
        c = QE.loc[(SPOT, "C")]; p = QE.loc[(SPOT, "P")]; j = c.index.intersection(p.index)
        cm = (c.loc[j].bid_px_00 + c.loc[j].ask_px_00) / 2; pm = (p.loc[j].bid_px_00 + p.loc[j].ask_px_00) / 2
        k0 = (cm - pm).abs().idxmin(); S = float(k0 + cm[k0] - pm[k0])
    except Exception:
        DROP["no_spot"] += 1; continue
    Kc = float(round(S))
    nights = (pd.Timestamp(b) - pd.Timestamp(a)).days
    for w in WIDTHS:
        legs = [("C", Kc), ("P", Kc), ("C", Kc + w), ("P", Kc - w)]; sgn = [-1, -1, 1, 1]     # -1 = sold
        he, E = legs_at(QE, ENTRY, legs)
        if E is None:
            DROP["no_entry"] += (w == 2); continue
        def fill(Qd, lg, side, f):
            b_, a_ = Qd[lg]; m_ = (b_ + a_) / 2
            return (b_ if side == "sell" else a_) * (1 - f) + m_ * f
        cr = {f: sum(fill(E, lg, "sell", f) for lg, s_ in zip(legs, sgn) if s_ < 0) - sum(fill(E, lg, "buy", f) for lg, s_ in zip(legs, sgn) if s_ > 0) for f in (0.0, 0.5, 1.0)}
        straddle_mid = sum((E[lg][0] + E[lg][1]) / 2 for lg in legs[:2])
        for ex in EXITS:
            hx, X = legs_at(QX, ex, legs)
            if X is None:
                DROP["no_exit"] += (w == 2 and ex == "09:35"); continue
            row = dict(day=a, exp=b, nights=nights, fri=pd.Timestamp(a).dayofweek == 4, w=w, exit=ex, S=S, K=Kc, entry_stamp=he, exit_stamp=hx,
                       straddle_mid=straddle_mid, credit_cross=cr[0.0], credit_mid=cr[1.0])
            for f, nm in ((0.0, "cross"), (0.5, "half"), (1.0, "mid")):
                # buy back: pay ask for the sold legs, receive bid for the bought legs (f moves toward mid)
                cost = sum(fill(X, lg, "buy", f) for lg, s_ in zip(legs, sgn) if s_ < 0) - sum(fill(X, lg, "sell", f) for lg, s_ in zip(legs, sgn) if s_ > 0)
                cap = min(max(cost, 0.0), w); DROP["capped"] += int(cap != cost and nm == "cross" and w == 2 and ex == "09:35")
                comm = 8 * COMM if nm != "mid" else 0.0
                pnl = cr[f] - cap - comm; risk = w - cr[f]
                row[f"pnl_{nm}"] = pnl * 100; row[f"rr_{nm}"] = pnl / risk if risk > 0 else np.nan
            mid_exit = sum((X[lg][0] + X[lg][1]) / 2 for lg in legs[:2]); row["straddle_exit_mid"] = mid_exit
            ROWS.append(row)
    if len(ROWS) % 60 == 0:
        P(a, "rows", len(ROWS))

T = pd.DataFrame(ROWS); T.to_csv(os.path.join(OUT, "augen_v1_trades.csv"), index=False)
rng = np.random.default_rng(25)


def stats(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    if len(x) < 5:
        return None
    bm = x[rng.integers(0, len(x), (10000, len(x)))].mean(1); cum = np.cumsum(x)
    return dict(n=int(len(x)), mean=round(float(x.mean()), 2), median=round(float(np.median(x)), 2), win=round(100 * float((x > 0).mean()), 1),
                lb95=round(float(np.percentile(bm, 5)), 2), worst=round(float(x.min()), 2), best=round(float(x.max()), 2),
                maxdd=round(float((np.maximum.accumulate(np.maximum(cum, 0)) - cum).max()), 2), total=round(float(x.sum()), 2))


RES = dict(drops=DROP, days=len(days) - 1)
P(f"\ndays {len(days)}; pairs {len(days) - 1}; drops {DROP}")
for w in WIDTHS:
    for ex in EXITS:
        g = T[(T.w == w) & (T.exit == ex)]
        for nm in ("cross", "half", "mid"):
            s = stats(g[f"pnl_{nm}"]); RES[f"w{w}_{ex}_{nm}"] = s
            P(f"w${w} exit {ex} {nm:5s}: {s}")
        P(f"      share of risk (cross) mean {100 * g.rr_cross.mean():+.1f}% | credit cross ${g.credit_cross.mean():.3f} mid ${g.credit_mid.mean():.3f} | straddle mid in ${g.straddle_mid.mean():.3f} -> out ${g.straddle_exit_mid.mean():.3f} "
          f"({100 * (g.straddle_exit_mid / g.straddle_mid - 1).median():+.1f}% median)")
g = T[(T.w == 2) & (T.exit == "09:35")].copy(); g["month"] = g.day.str[:7]
h1, h2 = g[g.day <= "2026-04-30"], g[g.day >= "2026-05-01"]
def wo2(x):
    return float(np.sort(x)[:-2].mean()) if len(x) > 3 else np.nan
mon = g.groupby("month").pnl_cross.mean()
prim = dict(all=stats(g.pnl_cross), h1=stats(h1.pnl_cross), h2=stats(h2.pnl_cross), wo2_h1=round(wo2(h1.pnl_cross.values), 2), wo2_h2=round(wo2(h2.pnl_cross.values), 2),
            months_pos=int((mon > 0).sum()), months=int(len(mon)), by_month={k: round(float(v), 2) for k, v in mon.items()},
            fri=stats(g[g.fri].pnl_cross), other=stats(g[~g.fri].pnl_cross), mid=stats(g.pnl_mid))
ok = (prim["h1"]["mean"] > 0 and prim["h2"]["mean"] > 0 and prim["all"]["lb95"] > 0 and prim["wo2_h1"] > 0 and prim["wo2_h2"] > 0 and prim["months_pos"] >= 8)
prim["PASS"] = bool(ok); RES["primary"] = prim
P("\nPRIMARY ($2 wings, 09:35, full crossing), $ per butterfly:")
for k, v in prim.items():
    P(f"   {k}: {v}")
S = T[(T.w == 2) & (T.exit == "09:35")]
mv = 100 * (S.S.shift(-1) / S.S - 1)
P(f"SPY 15:54 level range {S.S.min():.2f}..{S.S.max():.2f}; mean credit as share of $2 width {100 * S.credit_cross.mean() / 2:.1f}%")
json.dump(RES, open(os.path.join(OUT, "augen_v1_result.json"), "w"), indent=1, default=str)
P("PASS" if ok else "FAIL", "done")
