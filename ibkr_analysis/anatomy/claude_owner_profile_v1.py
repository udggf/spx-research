"""Owner strengths / weaknesses profile, 30 Nov 2026 (owner asked for a comprehensive evidence report). Local only; totals printed, no rows.
Sources: owner_real_trades_decompose_v2.csv (830 entries, Aug 2024 - Nov 2026), Playback DB (local copy), Replay Desk 120, SPX desk s000-s044."""
import json, glob, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
m = pd.read_parquet("ag_colab_chart_encoder_v1/upload_to_colab/spy_1m_clean_2016_2026.parquet")
DAY = {}
for d, g in m.groupby("date"):
    tp = (g.h + g.l + g.c) / 3
    DAY[d] = dict(ix=dict(zip(g.m.astype(int), range(len(g)))), c=g.c.to_numpy(), h=g.h.to_numpy(), l=g.l.to_numpy(),
                  vw=(np.cumsum(tp * g.v) / np.cumsum(g.v)).to_numpy(), o=float(g.o.iloc[0]),
                  hod=np.maximum.accumulate(g.h.to_numpy()), lod=np.minimum.accumulate(g.l.to_numpy()))
days = sorted(DAY)
prevc = {d: float(DAY[days[i - 1]]["c"][-1]) for i, d in enumerate(days) if i}
rng20 = {d: np.mean([DAY[x]["h"].max() - DAY[x]["l"].min() for x in days[i - 20:i]]) for i, d in enumerate(days) if i >= 20}


def tab(df, key, val="pnl", order=None, money=True):
    g = df.groupby(key, observed=True)[val].agg(n="size", total="sum", avg="mean", win=lambda s: (s > 0).mean())
    if order is not None:
        g = g.reindex([o for o in order if o in g.index])
    f = (lambda v: f"${v:,.0f}") if money else (lambda v: f"{v:+.3f}%")
    return "\n".join(f"    {str(k):34s} n={int(r.n):4d}  total {f(r.total):>10s}  avg {f(r.avg):>8s}  win {r.win:.0%}" for k, r in g.iterrows())


P = pd.read_csv("owner_real_trades_decompose_v2.csv")
P["cost"] = np.where(P.ret.abs() > 0.5, (P.pnl / (P.ret / 100)).abs(), np.nan)
E = P.groupby(["date", "m"]).agg(zone=("zone", "first"), src=("src", "first"), dr=("dr", "first"), hold=("hold", "max"), pnl=("pnl", "sum"),
                                 cost=("cost", "sum"), ret=("ret", "mean"), f5=("f5", "first"), f15=("f15", "first"), f30=("f30", "first"),
                                 f60=("f60", "first"), his=("his", "first"), exm=("exm", "max")).reset_index()
E["side"] = np.where(E.dr > 0, "CALL", "PUT")
E = E.sort_values(["date", "m"]).reset_index(drop=True)
print(f"===== REAL TRADES: {len(E)} entries, {E.date.nunique()} days, {E.date.min()}..{E.date.max()} | total ${E.pnl.sum():,.0f}")
print(tab(E, "zone"))
U = E[(E.zone == "US hours") & (E.m > 570)].copy()
Pm = E[E.zone != "US hours"]
print(f"\n[R1] US hours: n={len(U)} total ${U.pnl.sum():,.0f} | win {(U.pnl>0).mean():.0%} | avg win ${U.pnl[U.pnl>0].mean():,.0f} vs avg loss ${U.pnl[U.pnl<0].mean():,.0f} (payoff {U.pnl[U.pnl>0].mean()/-U.pnl[U.pnl<0].mean():.2f})")
print(tab(U, "side"))
print(tab(U, "src"))
U["holdb"] = pd.cut(U.hold, [-1, 2, 5, 15, 30, 60, 999], labels=["0-2m", "2-5m", "5-15m", "15-30m", "30-60m", ">60m"])
print("\n[R2] by hold length\n" + tab(U, "holdb"))
w, l = U[U.pnl > 0], U[U.pnl < 0]
print(f"\n[R3] disposition: median hold winners {w.hold.median():.1f} min vs losers {l.hold.median():.1f} min | mean {w.hold.mean():.1f} vs {l.hold.mean():.1f}")
print(f"     losers held >30 min: n={int((l.hold>30).sum())} total ${l[l.hold>30].pnl.sum():,.0f} | losers <=5 min: n={int((l.hold<=5).sum())} total ${l[l.hold<=5].pnl.sum():,.0f}")
print("\n[R4] SPY move your way: fixed exits vs your exit (US hours)")
for c in ("f5", "f15", "f30", "f60", "his"):
    print(f"    {c:4s} avg {U[c].mean():+.4f}%  win {(U[c]>0).mean():.0%}")


def mv(d, t, s, h):
    D = DAY.get(d)
    if D is None:
        return np.nan
    k0 = D["ix"].get(t - 1); k1 = D["ix"].get(min(t + h - 1, 959))
    return np.nan if k0 is None or k1 is None else s * (D["c"][k1] / D["c"][k0] - 1) * 100


rg = np.random.default_rng(7)
sg = np.where(U.dr > 0, 1, -1)
for h in (5, 15):
    obs = np.nanmean([mv(d, t, s, h) for d, t, s in zip(U.date, U.m, sg)])
    null = np.array([np.nanmean([mv(d, int(np.clip(t + rg.integers(-60, 61), 572, 959 - h)), s, h) for d, t, s in zip(U.date, U.m, sg)]) for _ in range(300)])
    print(f"[R5] entry edge {h}-min move: yours {obs:+.4f}% vs random +-60 min {null.mean():+.4f}% -> beat {(obs>null).mean():.0%} of draws")
U["slot"] = pd.cut(U.m, [570, 600, 660, 720, 780, 840, 900, 960], labels=["9:30-10", "10-11", "11-12", "12-13", "13-14", "14-15", "15-16"])
print("\n[R6] time of day x side\n" + tab(U, ["side", "slot"]))
print("\n[R6b] pre-market entries by side\n" + tab(Pm, "side"))
U["dow"] = pd.to_datetime(U.date).dt.day_name().str[:3]
print("\n[R7] day of week\n" + tab(U, "dow", order=["Mon", "Tue", "Wed", "Thu", "Fri"]))
ctx = []
for d, t, s in zip(U.date, U.m, sg):
    D = DAY.get(d)
    k = D["ix"].get(t - 1) if D else None
    k0 = D["ix"].get(t - 31) if D else None
    if k is None:
        ctx.append((None,) * 6); continue
    px = D["c"][k]; rngd = D["hod"][k] - D["lod"][k]; pos = (px - D["lod"][k]) / max(rngd, 1e-6)
    ctx.append(("with" if k0 is not None and s * (px - D["c"][k0]) > 0 else ("against" if k0 is not None else "first 30m"),
                "right" if s * (px - D["vw"][k]) > 0 else "wrong",
                "with gap" if s * (D["o"] - prevc.get(d, D["o"])) > 0 else "against gap",
                "top third" if pos > 2 / 3 else "bottom third" if pos < 1 / 3 else "middle",
                "with day" if s * (px - D["o"]) > 0 else "against day",
                ("wide day" if rngd > 0.8 * rng20[d] else "normal") if d in rng20 else None))
U[["d30", "vwap", "gap", "pos", "daydir", "vol"]] = pd.DataFrame(ctx, index=U.index)
print("\n[R8] context at entry")
for k, tl in [("d30", "last 30 min direction"), ("vwap", "side of VWAP"), ("gap", "vs the opening gap"), ("daydir", "vs the move since the open"),
              ("vol", "day's range so far vs 20-day avg"), ("pos", "position in the day's range so far")]:
    print(f"  {tl}\n" + tab(U, ["side", k]))
U["nth"] = U.groupby("date").cumcount() + 1
U["nthb"] = U.nth.clip(upper=6).map({1: "1st", 2: "2nd", 3: "3rd", 4: "4th", 5: "5th", 6: "6th+"})
print("\n[R9] trade number in the day\n" + tab(U, "nthb", order=["1st", "2nd", "3rd", "4th", "5th", "6th+"]))
dd = U.groupby("date").agg(n=("pnl", "size"), pnl=("pnl", "sum"))
dd["nb"] = pd.cut(dd.n, [0, 2, 4, 7, 12, 99], labels=["1-2", "3-4", "5-7", "8-12", "13+"])
print("  days by number of trades")
for k, r in dd.groupby("nb", observed=True).pnl.agg(["size", "sum", "mean"]).iterrows():
    print(f"    {k:6s} days={int(r['size'])}  total ${r['sum']:,.0f}  avg day ${r['mean']:,.0f}")
U["prev"] = U.groupby("date").pnl.shift(1); U["prev2"] = U.groupby("date").pnl.shift(2)
U["after"] = np.where(U.prev.isna(), "first of day", np.where(U.prev > 0, "after a win", np.where(U.prev2 < 0, "after 2 losses", "after 1 loss")))
print("\n[R10] after wins / losses\n" + tab(U, "after", order=["first of day", "after a win", "after 1 loss", "after 2 losses"]))
U["prevcost"] = U.groupby("date").cost.shift(1)
U["sizechg"] = np.where(U.prevcost.isna() | U.cost.isna(), "n/a",
                        np.where(U.cost > 1.3 * U.prevcost, "bigger than last", np.where(U.cost < 0.77 * U.prevcost, "smaller than last", "same size")))
print("  size change after a LOSS\n" + tab(U[U.prev < 0], "sizechg"))
print("  size change after a WIN\n" + tab(U[U.prev > 0], "sizechg"))
U["sizeq"] = pd.qcut(U.cost, 4, labels=["smallest 25%", "2nd", "3rd", "biggest 25%"])
print(f"\n[R11] by size (cost quartiles; median ${U.cost.median():,.0f})\n" + tab(U.dropna(subset=["sizeq"]), "sizeq"))
L = U[U.pnl < 0].sort_values("pnl"); k10 = max(1, len(L) // 10)
print(f"\n[R12] tail: worst 10% of losers ({k10}) = ${L.pnl.head(k10).sum():,.0f} of ${L.pnl.sum():,.0f} lost ({L.pnl.head(k10).sum()/L.pnl.sum():.0%}); option -50% or worse: n={int((U.ret<=-50).sum())} ${U[U.ret<=-50].pnl.sum():,.0f}")
print(f"     worst 10 trades: median hold {L.head(10).hold.median():.0f} min, calls {int((L.head(10).dr>0).sum())}/10, median size ${L.head(10).cost.median():,.0f}")
print("\n[R13] by quarter\n" + tab(U.assign(q=pd.to_datetime(U.date).dt.to_period("Q").astype(str)), "q"))
dsum = U.groupby("date").pnl.sum()
print(f"\n[R14] days: {len(dsum)} | green {(dsum>0).mean():.0%} | worst 5 days ${dsum.sort_values().head(5).sum():,.0f} | best 5 ${dsum.sort_values().tail(5).sum():,.0f} | total ${dsum.sum():,.0f}")
nxt = [dsum.iloc[i + 1] for i in range(len(dsum) - 1) if dsum.iloc[i] < -1000]
if nxt:
    print(f"     next trading day after a -$1,000+ day: n={len(nxt)} avg ${np.mean(nxt):,.0f}")
# ---------------- PLAYBACK ----------------
rows, skip = [], []
for f in glob.glob("playback_db_LOCAL_ONLY/data/users/me/p*.json"):
    r = json.load(open(f, encoding="utf8")); r = r.get("data", r)
    if r.get("excluded") or r["mid"] == "p008" or r.get("watched", 0) < 15:
        continue
    skip.append(sum(1 for e in r.get("log", []) if e and e[0] == "skip"))
    for x in r.get("trades", []):
        if x.get("excluded") or x.get("practice") or x["exit_m"] == x["m"]:
            continue
        rows.append(dict(side="CALL" if x["side"] > 0 else "PUT", move=x["move"], hold=x["exit_m"] - x["m"], playing=bool(x.get("playing")),
                         why=x.get("why_in") or "(none)", tf=str(x.get("tf_in")), auto=bool(x.get("auto"))))
PB = pd.DataFrame(rows)
print(f"\n===== PLAYBACK: {len(PB)} trades | total {PB.move.sum():+.2f}% | avg {PB.move.mean():+.3f}% | charts using +5m/+1h skips: {np.mean([s > 0 for s in skip]):.0%}")
print("[P1] entered while chart playing vs paused\n" + tab(PB.assign(p=np.where(PB.playing, "playing", "paused")), "p", "move", money=False))
print("[P2] timeframe on screen at entry\n" + tab(PB, "tf", "move", money=False))
print("[P3] reason tapped\n" + tab(PB, "why", "move", money=False))


def desk(files, name):
    R = [json.load(open(f, encoding="utf8")) for f in files]; R = [r.get("data", r) for r in R]
    D = pd.DataFrame([dict(dir=r.get("dir"), conf=r.get("conf"), m5=r.get("m5"), m15=r.get("m15"), m60=r.get("m60")) for r in R])
    T = D[D.dir.isin(["buy", "sell"])].copy(); s = np.where(T.dir == "buy", 1, -1)
    for c in ("m5", "m15", "m60"):
        T["y" + c] = s * T[c]
    print(f"\n[{name}] {len(D)} moments | buy {(D.dir=='buy').mean():.0%} sell {(D.dir=='sell').mean():.0%} hold {(D.dir=='hold').mean():.0%}")
    print(f"    right way: 5 min {(T.ym5>0).mean():.0%} ({T.ym5.mean():+.3f}%), 15 min {(T.ym15>0).mean():.0%} ({T.ym15.mean():+.3f}%), 60 min {(T.ym60>0).mean():.0%} ({T.ym60.mean():+.3f}%)")
    print(f"    always-buy at the same moments: 15 min {(T.m15>0).mean():.0%} ({T.m15.mean():+.3f}%) | |15-min move| on your HOLDs {D[D.dir=='hold'].m15.abs().mean():.3f}% vs on trades {T.m15.abs().mean():.3f}%")
    for cv, g in T.groupby("conf"):
        print(f"    confidence {cv}: n={len(g)} right way 15 min {(g.ym15>0).mean():.0%} ({g.ym15.mean():+.3f}%)")
    for sd, g in T.groupby("dir"):
        print(f"    {sd}: n={len(g)} right way 15 min {(g.ym15>0).mean():.0%} ({g.ym15.mean():+.3f}%)")


desk(sorted(glob.glob("replay_desk_answers/data/users/me/m*.json")), "SPY REPLAY DESK")
desk([f"spx_desk_answers/data/users/me/s{i:03d}.json" for i in range(45)], "SPX DESK s000-s044")
# ---- Supplement: same splits on SPY move your way (his exit) and option % return, to separate reading skill from bet size ----
print("\n===== SUPPLEMENT: SPY move your way (his exit) and avg option return, per split (US hours)")
def tab2(df, key, order=None):
    g = df.groupby(key, observed=True).agg(n=("his", "size"), spy=("his", "mean"), opt=("ret", "mean"), sz=("cost", "median"))
    if order is not None: g = g.reindex([o for o in order if o in g.index])
    return "\n".join(f"    {str(k):34s} n={int(r.n):4d}  SPY {r.spy:+.3f}%  option {r.opt:+.1f}%  median size ${r.sz:,.0f}" for k, r in g.iterrows())
for k, tl in [("holdb", "hold"), (["side", "slot"], "time x side"), (["side", "d30"], "30-min direction"), (["side", "gap"], "gap"), (["side", "daydir"], "day direction"),
              (["side", "pos"], "position in range"), (["side", "vol"], "range"), ("nthb", "trade number"), ("after", "after win/loss"), ("dow", "weekday")]:
    print(f"  {tl}\n" + tab2(U, k))
print("  pre-market\n" + tab2(Pm.assign(x=Pm.side), "x"))
dd2 = U.merge(dd[["nb"]], left_on="date", right_index=True); print("  trades on days with N trades\n" + tab2(dd2, "nb"))
# ---- Flat-size check: every trade re-scaled to the median size, to separate reading skill from bet size ----
med = U.cost[U.cost > 50].median(); V = U.copy(); V["flat"] = V.ret / 100 * med
big = V.cost.fillna(0) > 2 * med
print(f"\n===== FLAT-SIZE CHECK (every trade at ${med:,.0f}): actual ${V.pnl.sum():,.0f} -> flat-size ${V.flat.sum():,.0f} | n={len(V)}")
print(f"  trades over 2x normal size: n={int(big.sum())} ({big.mean():.0%}) actual ${V[big].pnl.sum():,.0f} | same trades at normal size ${V[big].flat.sum():,.0f}")
print(f"  trades at or under 2x size: n={int((~big).sum())} actual ${V[~big].pnl.sum():,.0f}")
for k, tl in [("holdb", "hold"), (["side", "slot"], "time x side"), (["side", "d30"], "30-min direction"), (["side", "pos"], "position in range"), ("nthb", "trade number"),
              ("after", "after win/loss"), ("dow", "weekday")]:
    g = V.groupby(k, observed=True).agg(n=("flat", "size"), actual=("pnl", "sum"), flat=("flat", "sum"))
    print(f"  {tl}\n" + "\n".join(f"    {str(i):34s} n={int(r.n):4d}  actual ${r.actual:>9,.0f}  flat-size ${r.flat:>8,.0f}" for i, r in g.iterrows()))
dd3 = V.merge(dd[["nb"]], left_on="date", right_index=True).groupby("nb", observed=True).agg(n=("flat", "size"), actual=("pnl", "sum"), flat=("flat", "sum"))
print("  days with N trades\n" + "\n".join(f"    {str(i):34s} n={int(r.n):4d}  actual ${r.actual:>9,.0f}  flat-size ${r.flat:>8,.0f}" for i, r in dd3.iterrows()))
Vp = Pm.copy(); print(f"  pre-market: actual ${Vp.pnl.sum():,.0f} -> flat-size ${(Vp.ret/100*med).sum():,.0f} (n={len(Vp)})")
