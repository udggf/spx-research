"""PREREG_2026-12-02_owner-timing-audit_v1.md. LOCAL ONLY: reads the owner's moomoo deals, writes aggregates only (no account id, no dollars).
Three paired measurements on his real SPX / SPXW long-option round trips, all priced the same way on real one-minute SPXW quotes
(buy at the ask at the end of the entry minute, sell at the bid at the end of the exit minute, $2.60 commission a contract round trip,
an empty bid is $0), in % of the entry premium:
  ENTRY TIMING  his entry minute against the same contract entered 5 / 10 / 15 minutes earlier or later, same holding time
  EXIT TIMING   his exit minute against fixed exits 5 / 15 / 30 minutes after the entry and at 15:55
  SIDE          his contract against the opposite side at the mirrored strike, same minutes
Run once:  python -I -X utf8 owner_timing_audit_v1.py > owner_timing_audit_v1.out"""
import glob, math, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from moomoo_trips import split_trips  # noqa: E402

UNIT2, COMM, LAST = 2 * 2305.0, 0.026, 955
D = pd.read_csv(os.path.join(HERE, "moomoo_records", "moomoo_deals_v2.csv"))
D = D[D.code.astype(str).str.match(r"US\.(SPXW)\d{6}[CP]\d+$")].copy()
D["t"] = pd.to_datetime(D.create_time, format="mixed"); D = D.sort_values("t", kind="stable").reset_index(drop=True); D["contract"] = D.code.astype(str)
D = split_trips(D); D["sgn"] = np.where(D.trd_side.astype(str).str.contains("BUY"), 1, -1)
x = D.contract.str.extract(r"US\.(SPXW)(\d{6})([CP])(\d+)$"); D["exp"] = x[1]; D["cp"] = x[2]; D["Ki"] = x[3].astype(np.int64); D["date"] = D.t.dt.strftime("%Y-%m-%d")
rows = []
for code, g in D.groupby("code", sort=False):
    ok = g.sgn.iloc[0] == 1 and abs((g.sgn * g.qty).sum()) < 1e-9
    rows.append(dict(code=code, ok=ok, date=g.date.iloc[0], exp=g.exp.iloc[0], cp=g.cp.iloc[0], Ki=int(g.Ki.iloc[0]), open=g.t.iloc[0], close=g.t.iloc[-1],
                     cost=float((g.qty * g.price * 100)[g.sgn > 0].sum()), pnl=float(-(g.sgn * g.qty * g.price * 100).sum())))
T = pd.DataFrame(rows); T = T[T.ok].sort_values("open").reset_index(drop=True); T["hold"] = (T.close - T.open).dt.total_seconds() / 60.0
T["oversize"] = T.cost > UNIT2; T["long"] = T.hold > 30.0; T["third"] = False; T["chase"] = False
for d, g in T.groupby("date"):                                                   # the calm / emotional markers of the fill-cost plan, unchanged
    for i in g.index:
        done = g[g.close <= T.at[i, "open"]].sort_values("close"); nth = int((g.open < T.at[i, "open"]).sum()) + 1
        if nth >= 3 and len(done) >= 2 and (done.pnl.iloc[-2:] < 0).all(): T.at[i, "third"] = True
        if len(done) and ((done.pnl < 0) & ((T.at[i, "open"] - done.close).dt.total_seconds() <= 300)).any(): T.at[i, "chase"] = True
T["emotional"] = T.oversize | T.long | T.third | T.chase
T["e"] = T.open.dt.hour * 60 + T.open.dt.minute + 1                              # quote stamp at the END of the entry minute (after the fill)
T["x"] = T.close.dt.hour * 60 + T.close.dt.minute + 1                            # quote stamp at the END of the exit minute
T["actual"] = T.pnl / T.cost * 100.0                                             # his real result from his own fills, % of the money paid (before commission)

Q = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(os.path.join(HERE, "exit_style_data", "spx01dte_atm2pct_v1", "*.parquet")))], ignore_index=True)
Q = Q[Q.date.isin(set(T.date))].copy(); Q["bid"] = np.nan_to_num(Q.bid.to_numpy(float), nan=0.0).clip(min=0.0); Q = Q[(Q.ask > 0) & (Q.ask >= Q.bid)]
Q["Ki"] = np.round(Q.K.astype(np.float64) * 1000).astype(np.int64); Q["minute"] = Q.minute.astype(np.int64); Q = Q.drop_duplicates(["date", "exp", "cp", "Ki", "minute"])
BOOK = {k: g.set_index("minute")[["bid", "ask"]] for k, g in Q.groupby(["date", "exp", "cp", "Ki"], sort=False)}
SURF = {k: g for k, g in Q.groupby(["date", "exp", "minute"], sort=False)}


def ret(key, m_in, m_out):
    """% of premium: buy at the ask at stamp m_in, sell at the bid at stamp m_out (a missing row at the exit = no quote, None)."""
    b = BOOK.get(key)
    if b is None or m_in not in b.index or m_out not in b.index or m_out < m_in or m_in < 571 or m_out > 959: return None
    a = float(b.at[m_in, "ask"]); return (float(b.at[m_out, "bid"]) - a - COMM) / a * 100.0


def mirror(date, exp, cp, Ki, m):
    """the opposite side at the strike mirrored through the level implied by put-call parity at stamp m"""
    g = SURF.get((date, exp, m))
    if g is None: return None
    c = g[g.cp == "C"].set_index("Ki"); p = g[g.cp == "P"].set_index("Ki"); ks = c.index.intersection(p.index)
    if not len(ks): return None
    mc = (c.bid + c.ask).reindex(ks) / 2; mp = (p.bid + p.ask).reindex(ks) / 2; k0 = (mc - mp).abs().idxmin(); F = k0 + (mc[k0] - mp[k0]) * 1000.0
    other = p if cp == "C" else c; tgt = 2 * F - Ki; kk = other.index[np.argmin(np.abs(other.index.to_numpy() - tgt))]
    return (date, exp, "P" if cp == "C" else "C", int(kk)) if abs(kk - tgt) <= 0.003 * F else None


out = []; drop = dict(no_quotes_for_contract=0, no_quote_at_his_minutes=0, outside_hours=0)
for r in T.itertuples():
    key = (r.date, r.exp, r.cp, r.Ki); e, xx = int(r.e), int(r.x)
    if key not in BOOK: drop["no_quotes_for_contract"] += 1; continue
    if e < 571 or xx > 959: drop["outside_hours"] += 1; continue
    base = ret(key, e, xx)
    if base is None: drop["no_quote_at_his_minutes"] += 1; continue
    sh = [ret(key, e + d_, xx + d_) for d_ in (-15, -10, -5, 5, 10, 15)]; sh = [v for v in sh if v is not None]
    fx = {h: ret(key, e, min(e + h, LAST)) for h in (5, 15, 30)}; fx["close"] = ret(key, e, LAST) if e <= LAST else None
    mk = mirror(r.date, r.exp, r.cp, r.Ki, e); fl = ret(mk, e, xx) if mk else None
    out.append(dict(date=r.date, hold=r.hold, emotional=bool(r.emotional), actual=r.actual, base=base, shift=np.mean(sh) if len(sh) >= 3 else np.nan,
                    f5=fx[5], f15=fx[15], f30=fx[30], fclose=fx["close"], flip=fl))
A = pd.DataFrame(out).astype({"f5": float, "f15": float, "f30": float, "fclose": float, "flip": float})


def ct(v, d):
    m = np.isfinite(v); v, d = np.asarray(v[m], float), np.asarray(d[m])
    if len(v) < 10: return len(v), float("nan"), float("nan")
    mu = v.mean(); dev = pd.Series(v - mu).groupby(d).sum().to_numpy(); se = math.sqrt(float(np.sum(dev ** 2))) / len(v); return len(v), mu, (mu / se if se > 0 else float("nan"))


def show(name, g):
    print("\n== %s: %d round trips on %d days" % (name, len(g), g.date.nunique()))
    for lab, v in (("his real result from his own fills (before commission)", g.actual), ("the same trades priced on end-of-minute quotes (the base for the comparisons)", g.base),
                   ("ENTRY TIMING lift: base minus the same contract entered 5-15 min earlier / later", g.base - g["shift"]),
                   ("EXIT TIMING lift: base minus a fixed exit after 5 min", g.base - g.f5), ("EXIT TIMING lift: base minus a fixed exit after 15 min (the reference)", g.base - g.f15),
                   ("EXIT TIMING lift: base minus a fixed exit after 30 min", g.base - g.f30), ("EXIT TIMING lift: base minus holding to 15:55", g.base - g.fclose),
                   ("SIDE lift: base minus the opposite side at the mirrored strike", g.base - g.flip)):
        n, mu, t = ct(v.to_numpy(float), g.date.to_numpy()); print("   %-86s n %4d  mean %+7.2f%%  t %+5.2f" % (lab, n, mu, t))
    return {k: ct((g.base - g[c]).to_numpy(float), g.date.to_numpy()) for k, c in (("entry", "shift"), ("exit15", "f15"), ("side", "flip"))}, ct(g.base.to_numpy(float), g.date.to_numpy())


print("SPXW long round trips in the record: %d | priced: %d | dropped: %s | %s to %s" % (len(T), len(A), drop, A.date.min(), A.date.max()))
ok2 = A[A.hold >= 2]; print("validity (trips held 2 minutes or more, n %d): rank correlation of quote-priced against real result %.2f | same sign %.0f%%" % (
    len(ok2), ok2.base.corr(ok2.actual, method="spearman"), float((np.sign(ok2.base) == np.sign(ok2.actual)).mean() * 100)))
L, B = show("ALL priced round trips", A); show("calm", A[~A.emotional]); show("emotional", A[A.emotional]); show("held under 5 minutes", A[A.hold < 5]); show("held 5 minutes or more", A[A.hold >= 5])
v = {k: ("VALUE SHOWN" if x[1] > 0 and x[2] >= 2.0 else "NOT SHOWN") for k, x in L.items()}
gate = "PASS" if (B[1] > 0 and (v["entry"] == "VALUE SHOWN" or v["exit15"] == "VALUE SHOWN")) else "STOP"
print("\nREADING (all priced round trips): entry timing %s | exit timing (against the 15-minute exit) %s | side %s | quote-priced net result %+.2f%% a trade -> GATE: %s" % (v["entry"], v["exit15"], v["side"], B[1], gate))
