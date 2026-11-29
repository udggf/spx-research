"""v2 (29 Nov 2026): moomoo deals split into round trips (moomoo_trips.split_trips); otherwise identical to v1.
PREREG_2026-11-27_owner-goodweek-profile_v1.md. Local only. py -3.14 -I -X utf8 owner_goodweek_profile_v1.py"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "guardrails"))
from spy_chart import load, fade_flags  # noqa: E402
rng = np.random.default_rng(11); MD = os.path.join(os.path.dirname(HERE), "market_data")
M = load(); PX = {d: pd.Series(x.close.values, index=x.minute.values) for d, x in M.groupby("date")}
R = M[(M.minute >= 570) & (M.minute < 960)]; DAY = R.groupby("date").close.last(); MA20 = DAY.rolling(20).mean()
V = pd.read_csv(os.path.join(MD, "vix_yahoo", "VIX_daily.csv")); dc = [c for c in V.columns if "date" in c.lower()][0]
cc = [c for c in V.columns if c.lower() in ("close", "adj close", "vix")][0]
VIX = pd.Series(V[cc].values, index=pd.to_datetime(V[dc]).dt.strftime("%Y-%m-%d")).sort_index()

# --- moomoo build set
D = pd.read_csv(os.path.join(HERE, "moomoo_records", "moomoo_deals_v2.csv")); D["t"] = pd.to_datetime(D.create_time).dt.tz_localize("America/New_York")
D = D[D.code.str.match(r"US\.(SPXW|SPX|SPY)\d{6}[CP]\d+")].sort_values("t"); D["sgn"] = np.where(D.trd_side.astype(str).str.contains("BUY"), 1, -1)
import sys as _s; _s.path.insert(0, 'D:/0dte/ibkr_analysis'); from moomoo_trips import split_trips; D = split_trips(D)  # v2: one row per round trip
rows = []
for code, g in D.groupby("code"):
    if g.sgn.iloc[0] != 1:
        continue
    b = g[g.sgn > 0]; cost = (b.qty * b.price * 100).sum(); pnl = (-(g.sgn * g.qty * g.price * 100)).sum()
    rows.append(dict(t=g.t.iloc[0], dr=1 if pd.Series([code]).str.extract(r"\d{6}([CP])")[0][0] == "C" else -1, pnl=pnl, ret=pnl / cost * 100))
B = pd.DataFrame(rows); B["week"] = B.t.dt.tz_convert("Australia/Brisbane").dt.tz_localize(None).dt.to_period("W-SUN").dt.start_time
good = set()
for st, k in (("2024-01-29", 8), ("2024-12-30", 4), ("2025-06-23", 8), ("2025-09-01", 5)):
    good |= set(pd.date_range(st, periods=k, freq="W-MON"))
B["good"] = B.week.isin(good)

# --- IBKR test set
I = pd.read_csv(os.path.join(HERE, "owner_trades_chart_tags_v1.csv")); I = I[(I.side == "buy") & (I.chart == True)]  # noqa: E712
I = pd.DataFrame(dict(t=pd.to_datetime(I.t, utc=True).dt.tz_convert("America/New_York"), dr=I.dr.values, pnl=I.pnl.values, ret=I.ret.values))


def feats(T):
    T = T.reset_index(drop=True).copy(); T["date"] = T.t.dt.strftime("%Y-%m-%d"); T["em"] = T.t.dt.hour * 60 + T.t.dt.minute
    fz = fade_flags(T[["t", "dr"]]); days = list(DAY.index); out = []
    for r in T.itertuples():
        k = int(np.searchsorted(days, r.date)); prev = days[k - 1] if k > 0 else None
        s = PX.get(r.date); x = s[s.index <= r.em - 1] if s is not None else None
        px = x.iloc[-1] if x is not None and len(x) else np.nan
        if 570 <= r.em < 960 and s is not None and (s.index >= 570).any():
            ref = s[s.index >= 570].iloc[0]
        else:
            ref = DAY.get(prev, np.nan) if prev else np.nan
        mvv = (px / ref - 1) * 100 if np.isfinite(px) and np.isfinite(ref) else np.nan
        tb = "09:30-10:00" if 570 <= r.em < 600 else "10:00-11:00" if 600 <= r.em < 660 else "11:00-16:00" if 660 <= r.em < 960 else "outside hours"
        vv = VIX[VIX.index < r.date]; vx = vv.iloc[-1] if len(vv) else np.nan
        mp = MA20.get(prev, np.nan) if prev else np.nan
        ma = None if not np.isfinite(mp) else bool((DAY.get(prev) > mp) == (r.dr > 0))
        out.append(dict(F3_time=tb, F4_vix=("<15" if vx < 15 else "15-20" if vx < 20 else ">=20") if np.isfinite(vx) else None, F5_ma20_with=ma,
                        F7_stretched=bool(abs(mvv) >= 0.5) if np.isfinite(mvv) else None, F8_dow={0: "Mon", 4: "Fri"}.get(r.t.weekday(), "mid"),
                        with_move=bool(np.sign(mvv) == r.dr) if np.isfinite(mvv) else None))
    T = pd.concat([T, pd.DataFrame(out)], axis=1)
    T["F1_fade"] = (fz == True).values  # noqa: E712
    T["F2_with"] = (T.with_move == True) & ~T.F1_fade & fz.notna().values  # noqa: E712
    T = T.sort_values("t"); T["n_day"] = T.groupby("date").cumcount() + 1
    T["F6_nth"] = np.where(T.n_day == 1, "1st", np.where(T.n_day == 2, "2nd", "3rd+"))
    return T


B = feats(B); I = feats(I)
LV = []
for f in ["F1_fade", "F2_with", "F3_time", "F4_vix", "F5_ma20_with", "F6_nth", "F7_stretched", "F8_dow"]:
    for v in sorted(B[f].dropna().astype(str).unique()):
        LV.append((f, v, round((B[B.good][f].astype(str) == v).mean() * 100), round((B[~B.good][f].astype(str) == v).mean() * 100)))
L = pd.DataFrame(LV, columns=["feature", "level", "good_week_share", "other_week_share"]); L["diff"] = L.good_week_share - L.other_week_share
print(f"build (moomoo): good-week trades {int(B.good.sum())}, other {int((~B.good).sum())}"); print(L.to_string(index=False))
prof = L[L["diff"] >= 15] if int(B.good.sum()) >= 20 else L.iloc[0:0]
print("\nPROFILE:", [f"{a}={b}" for a, b in zip(prof.feature, prof.level)])
if len(prof):
    need = len(prof) if len(prof) <= 2 else int(np.ceil(len(prof) / 2))
    for nm, T in (("moomoo (build, circular)", B), ("IBKR (test)", I)):
        sc = sum((T[a].astype(str) == b).astype(int) for a, b in zip(prof.feature, prof.level)); m = (sc >= need).values
        a, z = T[m], T[~m]; dd = a.pnl.mean() - z.pnl.mean(); dr_ = a.ret.mean() - z.ret.mean(); sd, sr = [], []
        pv, rv = T.pnl.values, T.ret.values
        for _ in range(10000):
            p = rng.permutation(m); sd.append(pv[p].mean() - pv[~p].mean()); sr.append(rv[p].mean() - rv[~p].mean())
        print(f"\n{nm}: profile trades {int(m.sum())}: win {(a.pnl > 0).mean() * 100:.0f}%, ${a.pnl.mean():,.0f} a trade, {a.ret.mean():+.1f}% of premium, "
              f"total ${a.pnl.sum():,.0f} | others {len(z)}: win {(z.pnl > 0).mean() * 100:.0f}%, ${z.pnl.mean():,.0f}, {z.ret.mean():+.1f}%, total ${z.pnl.sum():,.0f} "
              f"| p($) {(np.array(sd) >= dd).mean():.3f}, p(%) {(np.array(sr) >= dr_).mean():.3f}")
        for h in (5, 15):
            v = np.array([dr * (PX[d][e + h] / PX[d][e] - 1) * 100 if d in PX and e in PX[d].index and (e + h) in PX[d].index else np.nan
                          for d, e, dr in zip(T.date, T.em, T.dr)])
            print(f"   SPY move after the fill, {h} min: profile {np.nanmean(v[m]):+.4f}% vs others {np.nanmean(v[~m]):+.4f}%")
