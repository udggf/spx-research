"""Owner's start-of-day trend read (1h, 4h, daily) as the day's direction (PREREG_2026-12-06_start-of-day-direction_v1.md). Screen 2019-2020."""
import os, sys, json, hashlib
sys.argv = ["x"]; os.environ["FR_MODE"] = "none"
exec(open("fr_engine_train2_v1.py").read().split('if __name__ == "__main__":')[0])
_h = hashlib.sha256(open("fr_engine_train2_v1.py", "rb").read()).hexdigest()[:16]; assert _h == "059c7ca342e2c470", _h
Y0, Y1 = 20190101, 20201231
DI = [int(d) for d in DAYS_ALL]                                                                       # every loaded session in order (warm-up uses prior sessions)
H_EDGES = [(571, 630), (631, 690), (691, 750), (751, 810), (811, 870), (871, 930), (931, 960)]       # 1h bars by END-labelled minute (last one 15:30-16:00)
F_EDGES = [(571, 810), (811, 960)]                                                                    # 4h: 09:30-13:30, 13:30-16:00


def bars_of(i, edges):
    out = []
    for a, b in edges:
        ja, jb = a - 571, b - 571; h, l, c, o = H0[i, ja:jb + 1], L0[i, ja:jb + 1], C0[i, ja:jb + 1], O0[i, ja:jb + 1]
        ok = np.isfinite(c)
        if ok.sum() < 0.8 * (jb - ja + 1): continue
        out.append((np.nanmax(h), np.nanmin(l), c[np.flatnonzero(ok)[-1]]))
    return out


def daily_bar(i):
    c = C0[i]; ok = np.isfinite(c)
    if ok.sum() < 30: return None                                                                    # amendment 1: half days count
    return (np.nanmax(H0[i]), np.nanmin(L0[i]), c[np.flatnonzero(ok)[-1]])


def trend_of(B):
    """Zigzag with minimum reversal U = mean range of the previous 20 bars (causal per bar), then the engine's trend rule on the last swings."""
    if len(B) < 25: return 0
    u = float(np.mean([b[0] - b[1] for b in B[-20:]]))                                             # amendment 1: one U per decision
    B = B[-60:]; sw, dirn, eh, el = [], 0, None, None
    for k, (h, l, c) in enumerate(B):
        if dirn == 0:
            eh = h if eh is None else max(eh, h); el = l if el is None else min(el, l)                    # audit 2: initialise extremes
            if eh - l >= u: sw.append(("H", eh)); dirn, el = -1, l
            elif h - el >= u: sw.append(("L", el)); dirn, eh = 1, h
        elif dirn == 1:
            if h > eh: eh = h
            elif eh - l >= u: sw.append(("H", eh)); dirn, el = -1, l
        else:
            if l < el: el = l
            elif h - el >= u: sw.append(("L", el)); dirn, eh = 1, h
    lows = [x[1] for x in sw if x[0] == "L"][-2:]; highs = [x[1] for x in sw if x[0] == "H"][-2:]
    if len(lows) < 2 or len(highs) < 2: return 0
    L1, L2 = lows; H1, H2 = highs; t = 0.5 * u
    up = (L2 >= L1 - t) and (H2 > H1 + t); dn = (H2 <= H1 + t) and (L2 < L1 - t)                          # amendment 1: his rule, strictly
    return 0 if up == dn else (1 if up else -1)


rows = []
for n, d in enumerate(DI):
    if not (Y0 <= d <= Y1) or n < 70: continue
    prev = range(max(0, n - 70), n)                                                                   # completed sessions before today
    D = [x for x in (daily_bar(k) for k in prev) if x is not None]
    Hh = [b for k in prev for b in bars_of(k, H_EDGES)]; F4 = [b for k in prev for b in bars_of(k, F_EDGES)]
    td, t4, t1 = trend_of(D), trend_of(F4), trend_of(Hh)
    cl = np.array([x[2] for x in D[-20:]]); mid, sd = cl.mean(), cl.std(); pc = D[-1][2]
    z = (pc - mid) / (2 * sd) if sd > 0 else 0.0
    rows.append(dict(di=d, n=n, td=td, t4=t4, t1=t1, z=float(z)))
R = pd.DataFrame(rows)


def move(i, side, j_in, j_out):
    o_in = O0[i, j_in]; c_out = C0[i, j_out]
    return side * (c_out / o_in - 1) * 1e4 if np.isfinite(o_in) and np.isfinite(c_out) else np.nan


J_IN = 587 - 571        # bar ending 09:47 opens at 09:46 (END-labelled: bar m covers [m-1, m)); decision uses data to 09:45
J_OUT = 955 - 571       # bar ending 15:55: its close is the 15:55 price
out_rows = []
for r in R.itertuples():
    i = ROW[r.di]; n = r.n; nxt = DI[n + 1] if n + 1 < len(DI) else None
    if nxt is not None and (pd.Timestamp(str(nxt)) - pd.Timestamp(str(r.di))).days > 5: nxt = None              # no next session in the loaded data (e.g. 2021 held back)
    for side in (1, -1):
        out_rows.append(dict(di=r.di, side=side, td=r.td, t4=r.t4, t1=r.t1, z=r.z, same=move(i, side, J_IN, J_OUT),
                             nextday=(side * (C0[ROW[nxt], J_OUT] / O0[i, J_IN] - 1) * 1e4) if nxt is not None and np.isfinite(O0[i, J_IN]) and np.isfinite(C0[ROW[nxt], J_OUT]) else np.nan,
                             long_same=move(i, 1, J_IN, J_OUT)))
X = pd.DataFrame(out_rows)
_hx = open("fr_hisexit_v1.py").read(); exec(_hx[_hx.index("def against"):_hx.index("A = pd.read_parquet")])        # frozen his_exit + helpers
_fl = C0.reshape(-1); _ok = np.isfinite(_fl); MID = np.full(_fl.shape, np.nan); SD = np.full(_fl.shape, np.nan); _s = pd.Series(_fl[_ok])
MID[_ok] = _s.rolling(20, min_periods=20).mean().to_numpy(); SD[_ok] = _s.rolling(20, min_periods=20).std(ddof=0).to_numpy(); UP, DN = (MID + 2 * SD).reshape(C0.shape), (MID - 2 * SD).reshape(C0.shape)
WORLD = World(O0, H0, L0, C0, V0); _days = {}
def _hisx(d, side):
    if d not in _days: _days[d] = Day(WORLD, d)
    x = his_exit(_days[d], 586, side)[0]; return None if x is None else x * 100.0                     # audit 2: bp like the other outcomes
                                                             # decision minute 09:46 bar END = 586 -> entry at the 09:46 open
X["hisx"] = [_hisx(int(r.di), int(r.side)) for r in X.itertuples()]


def gate(df): return df[~((df["side"] * df["z"]) >= 1.0)]


def pick(df, agree):
    s = df["side"]; a = (df["td"] == s).astype(int) + (df["t4"] == s).astype(int) + (df["t1"] == s).astype(int)
    keep = (a >= agree) & ~((s * df["z"]) >= 1.0)                                                      # no entry when stretched on the daily
    return df[keep]


def stat(x, col):
    x = x.dropna(subset=[col])
    if len(x) < 10: return {"n": int(len(x)), "insufficient": True}
    v = x[col].to_numpy(); bi = np.random.default_rng(31).integers(0, len(v), (5000, len(v)))
    return {"n": int(len(x)), "mean": float(v.mean()), "lb": float(np.percentile(v[bi].mean(1), 2.5)), "win": float((v > 0).mean()),
            "y2019": float(x[x.di < 20200101][col].mean()), "y2020": float(x[x.di >= 20200101][col].mean())}


P = pick(X, 3)
d_ = (P["same"] - P["long_same"]).dropna().to_numpy(); bi = np.random.default_rng(32).integers(0, max(1, len(d_)), (5000, max(1, len(d_))))
out = {"first_screened_day": int(R["di"].min()), "y2019_is_partial": True, "days_screened": int(R["di"].nunique()), "trade_days": int(P["di"].nunique()), "count_first_ok": bool(P["di"].nunique() >= 60),
       "primary_same_day": stat(P, "same"), "vs_always_call": {"mean": float(d_.mean()) if len(d_) else None, "lb": float(np.percentile(d_[bi].mean(1), 2.5)) if len(d_) > 1 else None},
       "shown": {"next_day_1dte": stat(P, "nextday"), "calls": stat(P[P.side == 1], "same"), "puts": stat(P[P.side == -1], "same"),
                 "two_of_three": stat(pick(X, 2), "same"), "daily_only": stat(gate(X[(X.td == X.side)]), "same"), "four_h_only": stat(gate(X[(X.t4 == X.side)]), "same"),
                 "one_h_only": stat(gate(X[(X.t1 == X.side)]), "same"), "his_exits_primary": stat(P, "hisx"), "always_call_all_days": stat(X[X.side == 1], "same")},
       "label_counts": {k: {str(a): int(b) for a, b in R[k].value_counts().items()} for k in ("td", "t4", "t1")}}
s, v = out["primary_same_day"], out["vs_always_call"]
out["pass"] = bool(out["count_first_ok"] and not s.get("insufficient") and s["mean"] > 0 and s["lb"] > 0 and s["y2019"] > 0 and s["y2020"] > 0 and (v["lb"] or -1) > 0)
json.dump(out, open(os.path.join(OUT, "sod_2019_2020.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
