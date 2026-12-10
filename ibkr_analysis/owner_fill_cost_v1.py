"""PREREG_2026-12-02_owner-fill-cost_v1.md (with amendment 6b). LOCAL ONLY: reads the owner's moomoo deals, writes aggregates only
(no account id, no dollar profit). py -3.14 -I -X utf8 owner_fill_cost_v1.py > owner_fill_cost_v1.out
Where did his real option fills land between the bid and the ask, calm trades first? Quotes are stamped at the END of each minute."""
import glob, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from moomoo_trips import split_trips  # noqa: E402

UNIT2 = 2 * 2305.0
D = pd.read_csv(os.path.join(HERE, "moomoo_records", "moomoo_deals_v2.csv"))
D = D[D.code.astype(str).str.match(r"US\.(SPXW|SPX|SPY)\d{6}[CP]\d+$")].copy()
D["t"] = pd.to_datetime(D.create_time, format="mixed"); D = D.sort_values("t", kind="stable").reset_index(drop=True)
D["contract"] = D.code.astype(str)
D = split_trips(D)
D["sgn"] = np.where(D.trd_side.astype(str).str.contains("BUY"), 1, -1)
x = D.contract.str.extract(r"US\.(SPXW|SPX|SPY)(\d{6})([CP])(\d+)$"); D["root"] = x[0]; D["exp"] = x[1]; D["cp"] = x[2]; D["Ki"] = x[3].astype(np.int64)
D["date"] = D.t.dt.strftime("%Y-%m-%d"); D["und"] = np.where(D.root == "SPY", "SPY", "SPX")
print("option fills in the record: SPX / SPXW %d, SPY %d | %s to %s" % ((D.und == "SPX").sum(), (D.und == "SPY").sum(), D.date.min(), D.date.max()))

# ---- round trips and the calm / emotional markers (fixed in the plan, section 4 and 6b)
rows = []
for code, g in D.groupby("code", sort=False):
    ok = g.sgn.iloc[0] == 1 and abs((g.sgn * g.qty).sum()) < 1e-9
    rows.append(dict(code=code, ok=ok, und=g.und.iloc[0], date=g.date.iloc[0], open=g.t.iloc[0], close=g.t.iloc[-1],
                     cost=float((g.qty * g.price * 100)[g.sgn > 0].sum()), pnl=float(-(g.sgn * g.qty * g.price * 100).sum())))
T = pd.DataFrame(rows); n_bad = int((~T.ok).sum()); T = T[T.ok].sort_values("open").reset_index(drop=True)
T["hold"] = (T.close - T.open).dt.total_seconds() / 60.0
T["oversize"] = T.cost > UNIT2; T["long"] = T.hold > 30.0; T["third"] = False; T["chase"] = False
for d, g in T.groupby("date"):
    for i in g.index:
        done = g[g.close <= T.at[i, "open"]].sort_values("close")
        nth = int((g.open < T.at[i, "open"]).sum()) + 1
        if nth >= 3 and len(done) >= 2 and (done.pnl.iloc[-2:] < 0).all(): T.at[i, "third"] = True
        if len(done) and ((done.pnl < 0) & ((T.at[i, "open"] - done.close).dt.total_seconds() <= 300)).any(): T.at[i, "chase"] = True
T["emotional"] = T.oversize | T.long | T.third | T.chase
print("round trips kept %d (dropped %d that are short-side or not closed) | calm %d, emotional %d (oversize %d, long hold %d, third call %d, chase %d; a trade can carry several)" % (
    len(T), n_bad, (~T.emotional).sum(), T.emotional.sum(), T.oversize.sum(), T.long.sum(), T.third.sum(), T.chase.sum()))
D = D.merge(T[["code", "oversize", "long", "third", "chase", "emotional", "cost"]].rename(columns={"cost": "trip_cost"}), on="code", how="inner")

# ---- quotes
qs = pd.read_parquet(os.path.join(HERE, "exit_style_data", "spy0dte_atm2pct_v1.parquet"))
qs["exp"] = qs.date.str[2:4] + qs.date.str[5:7] + qs.date.str[8:10]; qs["und"] = "SPY"
qx = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(os.path.join(HERE, "exit_style_data", "spx01dte_atm2pct_v1", "*.parquet")))], ignore_index=True)
qx = qx[qx.date.isin(set(D.date))]; qx["und"] = "SPX"
Q = pd.concat([qs[qs.date.isin(set(D.date))][["und", "date", "exp", "cp", "K", "minute", "bid", "ask"]], qx[["und", "date", "exp", "cp", "K", "minute", "bid", "ask"]]], ignore_index=True)
Q["Ki"] = np.round(Q.K.astype(np.float64) * 1000).astype(np.int64); Q["minute"] = Q.minute.astype(np.int64)
Q = Q[(Q.bid > 0) & (Q.ask >= Q.bid)].drop_duplicates(["und", "date", "exp", "cp", "Ki", "minute"])
KEY = ["und", "date", "exp", "cp", "Ki"]

D["m0"] = (D.t.dt.hour * 60 + D.t.dt.minute).astype(np.int64); D["m1"] = D.m0 + 1
D["w"] = (D.t.dt.second + D.t.dt.microsecond / 1e6) / 60.0
F = D.merge(Q.rename(columns={"minute": "m0", "bid": "b0", "ask": "a0"})[KEY + ["m0", "b0", "a0"]], on=KEY + ["m0"], how="left")
F = F.merge(Q.rename(columns={"minute": "m1", "bid": "b1", "ask": "a1"})[KEY + ["m1", "b1", "a1"]], on=KEY + ["m1"], how="left")
have_day = set(zip(Q.und, Q.date)); have_con = set(zip(Q.und, Q.date, Q.exp, Q.cp, Q.Ki))
def why(r):
    if r.root == "SPX": return "SPX root (morning-settled), no quotes"
    if (r.und, r.date) not in have_day: return "day outside the quote files"
    if (r.und, r.date, r.exp, r.cp, r.Ki) not in have_con: return "contract outside the quote file (further than 2% from the money, or a later expiry)"
    if not (571 <= r.m0 and r.m1 <= 959): return "outside 09:31-15:59"
    return "no valid quote on one side of the fill"
miss = F.b0.isna() | F.b1.isna()
print("fills matched to a quote on both sides: %d of %d" % ((~miss).sum(), len(F)))
print("  dropped:", F[miss].apply(why, axis=1).value_counts().to_dict())
F = F[~miss].copy()
F["mid0"] = (F.b0 + F.a0) / 2; F["mid1"] = (F.b1 + F.a1) / 2; F["hs0"] = (F.a0 - F.b0) / 2; F["hs1"] = (F.a1 - F.b1) / 2
F["mid"] = (1 - F.w) * F.mid0 + F.w * F.mid1; F["hs"] = (1 - F.w) * F.hs0 + F.w * F.hs1
for k, m in (("c", "mid"), ("c0", "mid0"), ("c1", "mid1")):
    F[k] = F.sgn * (F.price - F[m])        # cost of the fill in dollars of premium a share: + = worse than mid
F["leg"] = np.where(F.sgn > 0, "entry (buy)", "exit (sell)")
F["tod"] = pd.cut(F.m0, [0, 599, 899, 2000], labels=["09:31-10:00", "10:00-15:00", "15:00-16:00"])
F["spr"] = F.a0 - F.b0


def line(name, g):
    if len(g) < 5:
        print("  %-34s fills %4d (too few)" % (name, len(g))); return
    hs = max(float(g.hs.mean()), 1e-9); days = g.groupby("date").c.agg(["sum", "size"])
    mu = float(g.c.mean()); se = float(np.sqrt(((days["sum"] - mu * days["size"]) ** 2).sum()) / len(g))
    share_f = (g.c / g.hs.clip(lower=1e-9))
    print("  %-34s fills %4d, days %3d | half-spread %5.1fc | cost vs mid %+5.1fc (se %.1f; median %+5.1fc) | share of half-spread: %4.0f%% [earlier quote %4.0f%%, later quote %4.0f%%], median fill %4.0f%% | filled at or better than mid %4.1f%%, through the quote %4.1f%%" % (
        name, len(g), len(days), 100 * hs, 100 * mu, 100 * se, 100 * float(g.c.median()), 100 * mu / hs, 100 * float(g.c0.mean()) / max(float(g.hs0.mean()), 1e-9),
        100 * float(g.c1.mean()) / max(float(g.hs1.mean()), 1e-9), 100 * float(share_f.median()), 100 * float((g.c <= 0).mean()), 100 * float((g.c > g.hs).mean())))


for und in ("SPX", "SPY"):
    U = F[F.und == und]
    print("\n==== %s options (cents are cents of premium a share; x100 = dollars a contract) ====" % und)
    if not len(U): print("  no matched fills"); continue
    calm = U[~U.emotional]
    line("ALL matched fills", U); line("CALM", calm); line("EMOTIONAL (any marker)", U[U.emotional])
    for mk, nm in (("oversize", "  oversize"), ("long", "  long hold"), ("third", "  third call"), ("chase", "  chase")): line(nm, U[U[mk]])
    print(" calm fills by leg, time of day and quoted spread:")
    for lg, g in calm.groupby("leg"): line("  " + lg, g)
    for td, g in calm.groupby("tod", observed=True): line("  " + str(td), g)
    cuts = [0, 0.1001, 0.2001, 99] if und == "SPX" else [0, 0.0101, 0.0201, 99]; labs = ["spread up to $0.10", "spread $0.10-0.20", "spread above $0.20"] if und == "SPX" else ["spread 1 cent", "spread 2 cents", "spread 3 cents or more"]
    for sp, g in calm.groupby(pd.cut(calm.spr, cuts, labels=labs), observed=True): line("  " + str(sp), g)
    # round trips where every fill was matched
    n_f = D[D.und == und].groupby("code").size(); mt = U.groupby("code").agg(n=("c", "size"), real=("c", lambda s: 0.0), emo=("emotional", "first"), prem=("trip_cost", "first"))
    U2 = U.assign(cq=U.c * U.qty * 100, hq=U.hs * U.qty * 100); agg = U2.groupby("code").agg(real=("cq", "sum"), quoted=("hq", "sum"))
    mt["real"] = agg.real; mt["quoted"] = agg.quoted; mt = mt[mt.n == n_f.reindex(mt.index)]
    for nm, g in (("calm", mt[~mt.emo]), ("emotional", mt[mt.emo])):
        if len(g) >= 5:
            print(" round trips fully matched, %-9s: %4d | cost against mid: mean %.2f%% of the premium, median %.2f%% | crossing the full quoted spread would be: mean %.2f%%, median %.2f%% | real / quoted (totals) %.0f%%" % (
                nm, len(g), 100 * float((g.real / g.prem).mean()), 100 * float((g.real / g.prem).median()), 100 * float((g.quoted / g.prem).mean()), 100 * float((g.quoted / g.prem).median()), 100 * float(g.real.sum() / max(g.quoted.sum(), 1e-9))))
    n = len(calm)
    if n < 100:
        print(" READING: %d calm fills, under the 100 needed: a measurement only, no conclusion." % n)
    else:
        s, s0, s1 = [100 * float(calm[a].mean()) / max(float(calm[b].mean()), 1e-9) for a, b in (("c", "hs"), ("c0", "hs0"), ("c1", "hs1"))]
        band = lambda v: "60% or less: real cost clearly under the assumed one" if v <= 60 else ("60% to 110%: the assumption stands" if v <= 110 else "above 110%: fills are worse than the quote")
        same = band(s0) == band(s1) == band(s)
        print(" READING (%d calm fills): share of the half-spread paid %.0f%% -> %s%s" % (n, s, band(s), "" if same else " | BUT the earlier-quote (%.0f%%) and later-quote (%.0f%%) figures fall in different bands, so the answer lies between them" % (s0, s1)))
print("\ncommission: the moomoo deals file has no fee column, so commission is not in these figures.")

# ---- ADDED AFTER THE FIRST READ (2 Dec 2026), NOT part of the pre-set reading: the first read showed fills scattered far on both
# sides of the quote (a third "through the quote", half "better than mid"), which means the option moved more inside the minute than
# the spread is wide. This diagnostic keeps only QUIET minutes, where the mid moved by no more than the half-spread between the two
# quotes around the fill, so the reference price is known to within the spread.
print("\n==== diagnostic added after the first read: quiet minutes only (SPX) ====")
U = F[F.und == "SPX"].copy(); U["move"] = (U.mid1 - U.mid0).abs(); U["quiet"] = U.move <= np.minimum(U.hs0, U.hs1)
c = U[~U.emotional]
print("  calm fills: the mid moved a median %.1fc inside the fill's minute against a median half-spread of %.1fc (ratio median %.1fx); quiet minutes: %.0f%% of calm fills" % (
    100 * float(c.move.median()), 100 * float(c.hs.median()), float((c.move / c.hs.clip(lower=1e-9)).median()), 100 * float(c.quiet.mean())))
line("CALM, quiet minutes", c[c.quiet]); line("  entry (buy)", c[c.quiet & (c.sgn > 0)]); line("  exit (sell)", c[c.quiet & (c.sgn < 0)])
line("EMOTIONAL, quiet minutes", U[U.emotional & U.quiet])
line("CALM, busy minutes", c[~c.quiet])
