"""v2 (1 Dec 2026, BEFORE any return was computed): fixes from the independent pre-read audit (log: "Cycle 28 audit and v2 fixes").
  E3 (the rule) is now ARMED: the sign counts only after a close on the trade's side of the line (the last close before entry or any later one);
  this is his written "close THROUGH the middle line". The literal v1 reading is kept as E3lit (secondary). Middle line from REGULAR-HOURS closes
  only (09:30 on), mean of the last up-to-20, at least 5. E4 for moomoo = his FIRST LOT (sells matched first in, first out), same base as E1-E3;
  whole-trip E4 is reported beside it. No 15:59 clip: an exit uses the first quote row at or after its target within 3 minutes, else missing.
  IBKR p_in is his average fill (the records hold no first fill). The PASS bars include the 9% of fills that sit outside the quote +-10%.
Cycle 28 (design: CYCLE_LOG_0dte_v1.md, "Cycle 28 design", 1 Dec 2026 21:32 AEST). LAPTOP ONLY: reads the owner's private trade records.
Prints TOTALS ONLY; writes nothing row by row anywhere.

Question: do the owner's real regular-hours entries pay after costs when his exit is replaced by a strict rule?
Trades: IBKR positions (owner_ibkr_positions_v1.csv) + moomoo round trips (moomoo_deals_v2.csv via moomoo_trips.split_trips), SPX / SPXW / SPY
long options, entry 09:30-15:59 New York.
Entry: his FIRST fill (price and time). For a moomoo trip with several buys, E1-E3 use the first buy only; E4 uses his whole trip.
Exits (sell at the bid; missing / NaN / <= 0 bid on a quote row = $0; no quote row within 3 min of the target = trade missing for that exit, counted):
  E1 bid at entry + 5 min; E2 entry + 10 min;
  E3 (THE RULE): his reversal sign. SPY 1-minute closes (moomoo, bar k = minute k..k+1, close known at k+1), middle line = mean of the last 20 closes
     up to and including bar k. Call: first bar k (starting with the bar that contains the entry) whose close is below its line AND the next bar's
     close is also below its line; the sign is known at k+2; sell at the bid at k+3 (one minute after the sign). Put: mirror (above). Cap: entry + 15 min.
  E3x (secondary, declared before results): same, but the first close must CROSS the line (the previous close was on the trade's side of it).
  E4 his actual exit (IBKR px_out; moomoo whole-trip cash / premium).
Commission per contract round trip: $2.60 SPX / SPXW, $1.40 SPY; return = (exit - entry) / entry - commission / (100 * entry).
Quotes: SPX / SPXW cbbo-1m (D:/0dte/market_data/spx_cbbo_friend; 09:25-16:05 ET; expiries <= 7 days; strikes within 5% of the open).
  A quote row stamped T is read as the book at T; exits use the first row stamped at or after the target (never before it).
  SPY option quotes for Aug 2024 - Oct 2025 are not on the laptop: SPY trades are counted as 'no quotes'.
PASS (E3): mean > 0 with day-clustered t >= 2; positive in 2025 and in 2026 separately; better than E4 with t >= 2 on the paired difference;
  positive without the best 5 days.
IBKR times: read as Sydney time (see the clock-fix note in the code).
Usage: python cycle28_owner_entries_exit_v1.py [--coverage]   (--coverage prints only match / coverage counts, no returns)"""
import glob, os, sys
import numpy as np, pandas as pd

AN = os.path.dirname(os.path.abspath(__file__)); IB = os.path.dirname(AN); sys.path.insert(0, IB)
from moomoo_trips import split_trips

QD = r"D:\0dte\market_data\spx_cbbo_friend"; COVERAGE = "--coverage" in sys.argv
NY = "America/New_York"; COMM = {"SPX": 2.60, "SPXW": 2.60, "SPY": 1.40}

# ---- trades (first fill, contract) ----
I = pd.read_csv(os.path.join(AN, "owner_ibkr_positions_v1.csv"))
# Clock fix (1 Dec 2026, found by cycle28_match_check_v1-v4.py BEFORE any return was computed): the IBKR times are SYDNEY time mislabelled as
# Brisbane (et = opened_brisbane + fixed +10), so the 252 positions opened in Australian daylight saving were stamped one hour late. Read as
# Sydney time, his IBKR fills sit inside the quote (+-10% of the fill) at the recorded minute in 83-90% of trades in every season (18% before).
I["t"] = pd.to_datetime(I.opened_brisbane).dt.tz_localize("Australia/Sydney", ambiguous="NaT", nonexistent="NaT").dt.tz_convert(NY)
I = I[I.t.notna()].reset_index(drop=True)
k = I.contract.str.split()
T1 = pd.DataFrame(dict(src="IBKR", t=I.t, exp=k.str[0], cp=k.str[1], strike=k.str[2].astype(float), roots=[("SPXW", "SPX")] * len(I),
                       p_in=I.px_in.astype(float), e4=(I.px_out.astype(float) - I.px_in) / I.px_in - COMM["SPX"] / (100 * I.px_in),
                       qty=I.qty.astype(float), pnl_his=I.pnl.astype(float), single=True))
T1["e4trip"] = T1.e4
D = pd.read_csv(os.path.join(IB, "moomoo_records", "moomoo_deals_v2.csv")); D["t"] = pd.to_datetime(D.create_time).dt.tz_localize(NY)
D = split_trips(D[D.code.str.match(r"US\.(SPXW|SPX|SPY)\d{6}[CP]\d+")])
D["sgn"] = np.where(D.trd_side.astype(str).str.contains("BUY"), 1, -1)
rows = []; n_open = 0
for code, g in D.groupby("code"):
    g = g.sort_values("t", kind="stable")
    if g.sgn.iloc[0] != 1: continue
    if abs((g.sgn * g.qty).sum()) > 1e-9: n_open += 1; continue   # never closed (held to expiry): counted, not priced
    c = code.split("~", 1)[1][3:]; root = c.rstrip("0123456789")[:-7]; body = c[len(root):]
    b = g[g.sgn > 0]; cost = (b.qty * b.price * 100).sum(); cash = (-g.sgn * g.qty * g.price * 100).sum()
    q1, p1, left, got = float(b.qty.iloc[0]), float(b.price.iloc[0]), float(b.qty.iloc[0]), 0.0   # first lot: earliest sells, FIFO
    for q, px in zip(g[g.sgn < 0].qty.values, g[g.sgn < 0].price.values):
        take = min(left, q); got += take * px; left -= take
        if left <= 1e-9: break
    rows.append(dict(src="moomoo", t=g.t.iloc[0], exp=body[:6], cp=body[6], strike=int(body[7:]) / 1000, roots=(root,), p_in=p1,
                     e4=(got / q1 - p1) / p1 - COMM[root] / (100 * p1), e4trip=cash / cost - COMM[root] * b.qty.sum() / cost,
                     single=len(b) == 1, qty=q1, pnl_his=cash))
P = pd.concat([T1, pd.DataFrame(rows)], ignore_index=True)
P["m"] = P.t.dt.hour * 60 + P.t.dt.minute + P.t.dt.second / 60; P["date"] = P.t.dt.strftime("%Y-%m-%d")
P = P[(P.m >= 570) & (P.m < 960) & (P.p_in > 0)].reset_index(drop=True)
P["dr"] = np.where(P.cp == "C", 1, -1); P["root0"] = P.roots.str[0]
print(f"regular-hours trades: {len(P)} ({P.src.value_counts().to_dict()}; roots {P.root0.value_counts().to_dict()}); "
      f"{P.date.min()[:7]} .. {P.date.max()[:7]} | moomoo trips never closed (held to expiry, not priced, all hours): {n_open}")

# ---- SPY 1-minute closes (moomoo; bar start minute) ----
months = sorted(set(P.date.str[:7]))
MM = pd.concat([pd.read_parquet(os.path.join(r"D:\0dte\market_data\moomoo\1m\SPY", f"{mo}.parquet")) for mo in months
                if os.path.exists(os.path.join(r"D:\0dte\market_data\moomoo\1m\SPY", f"{mo}.parquet"))], ignore_index=True)
tk = pd.to_datetime(MM.time_key) - pd.Timedelta(minutes=1)
MM = pd.DataFrame(dict(date=tk.dt.strftime("%Y-%m-%d"), k=tk.dt.hour * 60 + tk.dt.minute, c=MM.close.astype(float))).drop_duplicates(["date", "k"])
MM = MM[(MM.k >= 570) & (MM.k < 960)]   # regular-hours closes only (v2)
SPY = {d: g.sort_values("k").set_index("k").c for d, g in MM.groupby("date")}


def sign_minute(d, m, dr, mode):
    """Clock minute at which to sell under the reversal rule (k + 3), or None if no sign before the cap. Uses closes up to bar k+1 only.
    mode 'armed' (THE RULE): the sign counts only after a close on the trade's side of the line, from the last close before entry on.
    'literal' (v1 reading): any close beyond the line from the entry bar on. 'cross': the immediately previous close was on the trade's side."""
    s = SPY.get(d)
    if s is None: return "nospy"
    ma = s.rolling(20, min_periods=5).mean(); ks = s.index.values; c = s.values; mv = ma.values; k0 = int(np.floor(m))
    i0 = int(np.searchsorted(ks, k0))
    armed = i0 > 0 and not np.isnan(mv[i0 - 1]) and (c[i0 - 1] - mv[i0 - 1]) * dr >= 0
    for i in range(i0, len(ks) - 1):
        kk = ks[i]
        if kk + 2 > m + 15: break
        if np.isnan(mv[i]): continue
        if (c[i] - mv[i]) * dr >= 0: armed = True; continue
        if np.isnan(mv[i + 1]) or ks[i + 1] != kk + 1 or (c[i + 1] - mv[i + 1]) * dr >= 0: continue
        if mode == "armed" and not armed: continue
        if mode == "cross" and not (i > 0 and ks[i - 1] == kk - 1 and not np.isnan(mv[i - 1]) and (c[i - 1] - mv[i - 1]) * dr >= 0): continue
        return kk + 3
    return None


# ---- quotes and exits ----
def qfile(d):
    for sub in ("friend_spx", "friend2_spx"):
        f = os.path.join(QD, sub, f"{d}.cbbo.parquet")
        if os.path.exists(f): return f


cnt = dict(spy_no_quotes=0, no_quote_day=0, contract_not_in_file=0, no_entry_quote=0, no_spy_bars=0)
R = []
for d, g in P.groupby("date"):
    f = qfile(d); spx = g[g.root0 != "SPY"]; cnt["spy_no_quotes"] += int((g.root0 == "SPY").sum())
    if not len(spx): continue
    if f is None: cnt["no_quote_day"] += len(spx); continue
    Q = pd.read_parquet(f, columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]); Q["symbol"] = Q.symbol.astype(str)
    Q["qm"] = (Q.ts_recv.dt.tz_convert(NY).dt.hour * 60 + Q.ts_recv.dt.tz_convert(NY).dt.minute).astype(int)
    G = {s: x.sort_values("qm") for s, x in Q.groupby("symbol")}
    for _, r in spx.iterrows():
        q = None
        for root in r.roots:
            q = G.get(f"{root:<6}{r.exp}{r.cp}{int(round(r.strike * 1000)):08d}")
            if q is not None: break
        if q is None: cnt["contract_not_in_file"] += 1; continue
        qm, bid, ask = q.qm.values, np.nan_to_num(q.bid_px_00.values.astype(float), nan=0.0), q.ask_px_00.values.astype(float)
        j = np.searchsorted(qm, int(np.floor(r.m)))
        if j >= len(qm) or qm[j] > np.floor(r.m) + 1: cnt["no_entry_quote"] += 1; continue
        inside = (bid[j] - 0.10 * r.p_in <= r.p_in <= ask[j] + 0.10 * r.p_in) if np.isfinite(ask[j]) else False  # +-10% of the fill (1-min snapshot)
        inside_strict = (bid[j] - 0.10 <= r.p_in <= ask[j] + 0.10) if np.isfinite(ask[j]) else False

        def exit_ret(target):
            target = int(np.ceil(target)); i = np.searchsorted(qm, target)   # v2: no 15:59 clip
            if i >= len(qm) or qm[i] > target + 3: return np.nan
            return (max(bid[i], 0.0) - r.p_in) / r.p_in - COMM[r.root0] / (100 * r.p_in)

        out = dict(date=d, src=r.src, single=r.single, e4trip=r.e4trip, inside=inside, inside_strict=inside_strict, p_in=r.p_in, qty=r.qty, e4=r.e4, pnl_his=r.pnl_his, e1=exit_ret(r.m + 5), e2=exit_ret(r.m + 10))
        for nm, mode in (("e3", "armed"), ("e3lit", "literal"), ("e3x", "cross")):
            s = sign_minute(d, r.m, r.dr, mode)
            if s == "nospy": out[nm] = np.nan; out[nm + "_why"] = "nospy"; continue
            out[nm] = exit_ret(r.m + 15 if s is None else min(s, r.m + 15)); out[nm + "_why"] = "cap" if s is None or s > r.m + 15 else "sign"
        if out["e3_why"] == "nospy": cnt["no_spy_bars"] += 1
        R.append(out)
R = pd.DataFrame(R)
print("not priced:", cnt, f"| priced: {len(R)} on {R.date.nunique()} days")
print(f"entry check: fill inside the quoted bid-ask +-$0.10 at the entry minute: {R.inside_strict.mean():.0%}; +-10% of the fill: {R.inside.mean():.0%} "
      f"(IBKR {R[R.src == 'IBKR'].inside.mean():.0%}, moomoo {R[R.src == 'moomoo'].inside.mean():.0%})")
print(f"exits by the sign (rest at the 15-min cap): E3 {np.mean(R.e3_why == 'sign'):.0%} | E3lit {np.mean(R.e3lit_why == 'sign'):.0%} | E3x {np.mean(R.e3x_why == 'sign'):.0%}"
      + " | missing exit rows: " + ", ".join(f"{c} {int(R[c].isna().sum())}" for c in ("e1", "e2", "e3", "e3lit", "e3x")))
if COVERAGE: sys.exit(0)


def ct(x, days):
    """Mean and day-clustered t."""
    x = pd.Series(np.asarray(x, float), index=days).dropna()
    if len(x) < 5: return np.nan, np.nan, len(x)
    dev = (x - x.mean()).groupby(level=0).sum(); se = np.sqrt((dev ** 2).sum()) / len(x)
    return x.mean(), x.mean() / se if se > 0 else np.nan, len(x)


def line(nm, x):
    m, t, n = ct(x, R.date.values); s = pd.Series(np.asarray(x, float), index=R.date.values).dropna()
    yr = {y: s[s.index.str[:4] == y].mean() * 100 for y in ("2024", "2025", "2026")}
    best = s.groupby(level=0).sum().nlargest(5).index; wo = s[~s.index.isin(best)].mean()
    print(f"{nm:<28} mean {m * 100:+6.1f}% (day-clustered t {t:+.2f}) n {n} | 2024 {yr['2024']:+.1f}% 2025 {yr['2025']:+.1f}% 2026 {yr['2026']:+.1f}% "
          f"| w/o best 5 days {wo * 100:+.1f}% | right {np.mean(s > 0):.0%}")
    return m, t, yr, wo


print("\nReturn a trade on premium, after commission (his first fill; sell at the bid):")
res = {nm: line(lab, R[nm]) for nm, lab in (("e1", "E1 sell at +5 min"), ("e2", "E2 sell at +10 min"), ("e3", "E3 RULE reversal sign / 15 min"),
                                             ("e3lit", "E3lit literal v1 reading"), ("e3x", "E3x cross version"),
                                             ("e4", "E4 his actual exit, first lot"), ("e4trip", "E4trip his whole trip"))}
dm, dt_, _ = ct(R.e3 - R.e4, R.date.values); print(f"{'E3 minus E4 (paired)':<28} mean {dm * 100:+6.1f}% (day-clustered t {dt_:+.2f})")
dm2, dt2, _ = ct(R.e3x - R.e4, R.date.values); print(f"{'E3x minus E4 (paired)':<28} mean {dm2 * 100:+6.1f}% (day-clustered t {dt2:+.2f})")
sg = R[R.single]; dm3, dt3, n3 = ct(sg.e3 - sg.e4, sg.date.values); m3, t3, _ = ct(sg.e3, sg.date.values)
print(f"{'single-buy trips + IBKR only':<28} E3 mean {m3 * 100:+.1f}% (t {t3:+.2f}) | E3 minus E4 {dm3 * 100:+.1f}% (t {dt3:+.2f}) n {n3}")
inn = R[R.inside]; m_in, t_in, n_in = ct(inn.e3, inn.date.values)
print(f"E3 on trades whose fill sat inside the quote only: mean {m_in * 100:+.1f}% (t {t_in:+.2f}) n {n_in}")
dol = lambda c: np.nansum(R[c] * R.p_in * 100 * R.qty)
print(f"\nDollars (NOT comparable bases: E rows at first-lot size; his actual = whole trips, IBKR after / moomoo before commission): E3 ${dol('e3'):,.0f} | E3x ${dol('e3x'):,.0f} | E1 ${dol('e1'):,.0f} | his actual (records, whole trips) ${R.pnl_his.sum():,.0f}")
m, t, yr, wo = res["e3"]
ok = [m > 0 and t >= 2, yr["2025"] > 0 and yr["2026"] > 0, dt_ >= 2 and dm > 0, wo > 0]
print(f"\nPASS bars (E3): mean>0 & t>=2 {ok[0]} | 2025 and 2026 > 0 {ok[1]} | beats E4 t>=2 {ok[2]} | w/o best 5 days > 0 {ok[3]}  ->  {'PASS' if all(ok) else 'FAIL'}")
