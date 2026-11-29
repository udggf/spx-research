"""0DTE price map (PREREG_2026-11-25_0dte-price-map_v1.md): at 9 times of day on every same-day SPY expiry 2016-2023, the result of
a long straddle, a short and a long $2 (and $1) iron butterfly, held to the close and settled at intrinsic value (as a cash-settled
SPX option), at three fill prices and two commission levels. Quotes: Databento OPRA cbbo-1m. Runs on train2.

    python -I zdte_price_map_v1.py ~/mm [--check N]     (--check N: first N days of each year, prints fills, writes nothing)
"""
import json
import os
import sys

import numpy as np
import pandas as pd

MM = os.path.expanduser(sys.argv[1]); CHECK = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[2] == "--check" else 0
OPTD = f"{MM}/in/opra_0dte"; OUT = f"{MM}/out/zdte_map_v1"; os.makedirs(OUT, exist_ok=True)
NS = 392; MINPX = 0.05; LOOKBACK = 5
TIMES = (575, 600, 630, 660, 720, 780, 840, 900, 930)          # decision, minute of day New York
COMM = {"spx": 0.0013, "spy": 0.007}                           # dollars a share a leg
FILLS = (1.0, 0.5, 0.0)
P = lambda *a: print(*a, flush=True)  # noqa: E731
FOMC = set("""2016-01-27 2016-03-16 2016-04-27 2016-06-15 2016-07-27 2016-09-21 2016-11-02 2016-12-14
2017-02-01 2017-03-15 2017-05-03 2017-06-14 2017-07-26 2017-09-20 2017-11-01 2017-12-13
2018-01-31 2018-03-21 2018-05-02 2018-06-13 2018-08-01 2018-09-26 2018-11-08 2018-12-19
2019-01-30 2019-03-20 2019-05-01 2019-06-19 2019-07-31 2019-09-18 2019-10-30 2019-12-11
2020-01-29 2020-04-29 2020-06-10 2020-07-29 2020-09-16 2020-11-05 2020-12-16
2021-01-27 2021-03-17 2021-04-28 2021-06-16 2021-07-28 2021-09-22 2021-11-03 2021-12-15
2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 2022-12-14
2023-02-01 2023-03-22 2023-05-03 2023-06-14 2023-07-26 2023-09-20 2023-11-01 2023-12-13""".split())


def load_day(date):                                             # as playbook_K_same_day_premium_v1.load_day
    f = os.path.join(OPTD, f"{date}.parquet")
    d = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"])
    if len(d) == 0:
        return None
    ts = d.index.tz_convert("America/New_York"); si = (ts.hour * 60 + ts.minute).values.astype(int) - 570
    sym = d["symbol"].astype(str); typ = np.where(sym.str[12].values == "C", 0, 1); k1000 = sym.str[13:21].astype(int).values
    ok = (si >= 0) & (si < NS) & (k1000 % 1000 == 0); K = np.unique(k1000[ok] // 1000); ki = np.searchsorted(K, k1000[ok] // 1000)
    out = dict(K=K)
    for nm, col in (("B", "bid_px_00"), ("A", "ask_px_00")):
        arr = np.full((2, len(K), NS), np.nan, np.float32); arr[typ[ok], ki, si[ok]] = d[col].values[ok].astype(np.float32); out[nm] = arr
    return out


def quote(D, ty, k, s):
    """(bid, ask) of type ty (0 call, 1 put), strike k, at stamp s or the last valid one up to LOOKBACK stamps earlier; None if none."""
    j = np.searchsorted(D["K"], k)
    if j >= len(D["K"]) or D["K"][j] != k:
        return None
    for q in range(s, max(s - LOOKBACK - 1, -1), -1):
        b, a = D["B"][ty, j, q], D["A"][ty, j, q]
        if np.isfinite(b) and np.isfinite(a) and a > 0 and a >= b and b >= 0:
            return float(b), float(a)
    return None


def px(q, buy, f):
    """Fill price: f = 1 crosses the spread, f = 0 is the middle."""
    mid = 0.5 * (q[0] + q[1]); half = 0.5 * (q[1] - q[0])
    return mid + f * half if buy else mid - f * half


flags = pd.read_csv(f"{MM}/in/playbook_K_day_flags_v1.csv"); flags["date"] = flags.date.astype(str); FL = flags.set_index("date")
vix = pd.read_csv(f"{MM}/in/VIX_History_to2023.csv"); vix["date"] = pd.to_datetime(vix.DATE).dt.strftime("%Y-%m-%d"); vix = vix.sort_values("date")
vix["prev"] = vix.CLOSE.shift(1); VP = vix.set_index("date").prev.to_dict()
pan = pd.read_parquet(f"{MM}/in/spy_1m_2016_2023_panel.parquet", columns=["d", "m", "open", "close"]); pan["d"] = pan.d.astype(str)
PX = {d: g.set_index("m").close.to_dict() for d, g in pan.groupby("d")}; OP = pan[pan.m == 570].set_index("d").open.to_dict(); del pan
days = sorted(f[:-8] for f in os.listdir(OPTD) if f.endswith(".parquet"))
if CHECK:
    days = [d for y in sorted({d[:4] for d in days}) for d in [x for x in days if x[:4] == y][:CHECK]]
rows = []; skips = {}
for date in days:
    D = load_day(date); pxd = PX.get(date)
    if D is None or pxd is None or 959 not in pxd:
        skips["no quotes or no full SPY day"] = skips.get("no quotes or no full SPY day", 0) + 1; continue
    close = pxd[959]; fl = FL.loc[date] if date in FL.index else None
    for T in TIMES:
        S = pxd.get(T - 1)
        if S is None:
            skips["no SPY price"] = skips.get("no SPY price", 0) + 1; continue
        K0 = int(round(S)); s = T + 1 - 570
        c, p = quote(D, 0, K0, s), quote(D, 1, K0, s)
        base = dict(date=date, tm=T, S=S, K=K0, close=close, year=int(date[:4]), half=("2016-19" if date < "2020" else "2020-23"),
                    up200=(None if fl is None else bool(fl.known200)), vthird=(None if fl is None else int(fl.vthird)), vixprev=VP.get(date),
                    fomc=date in FOMC, wd=pd.Timestamp(date).day_of_week, move=abs(S / OP.get(date, S) - 1) * 100)
        if c is None or p is None:
            skips["no quote at the strike"] = skips.get("no quote at the strike", 0) + 1; continue
        move = abs(close - K0)
        if CHECK:
            P(f"{date} {T // 60:02d}:{T % 60:02d} S {S:.2f} K {K0} call {c} put {p} close {close:.2f} |move| {move:.2f}")
        legs = {}
        for W in (1, 2):
            cw, pw = quote(D, 0, K0 + W, s), quote(D, 1, K0 - W, s)
            if cw is not None and pw is not None:
                legs[W] = (cw, pw)
        for f in FILLS:
            buy = px(c, True, f) + px(p, True, f); sell = px(c, False, f) + px(p, False, f)
            out = []
            if buy >= MINPX:
                out.append(("LS", 2, buy, move - buy, buy))                               # (structure, legs, price in, result before commission, denominator)
            if sell >= MINPX:
                out.append(("SS", 2, sell, sell - move, sell))
            for W, (cw, pw) in legs.items():
                cred = sell - px(cw, True, f) - px(pw, True, f); deb = buy - px(cw, False, f) - px(pw, False, f)
                if cred >= MINPX and W - cred >= MINPX:
                    out.append((f"SF{W}", 4, cred, cred - min(move, W), W))
                if deb >= MINPX and W - deb >= MINPX:
                    out.append((f"LF{W}", 4, deb, min(move, W) - deb, W))
            for st, nl, pin, res, den in out:
                rows.append(dict(base, st=st, f=f, pin=pin, gross=res, den=den, nl=nl))
        if T == 600 and 2 in legs:                                                         # reconciliation with K2: mid in at 10:01, mid out at 15:55
            x = [quote(D, 0, K0, 955 - 570), quote(D, 1, K0, 955 - 570), quote(D, 0, K0 + 2, 955 - 570), quote(D, 1, K0 - 2, 955 - 570)]
            if all(q is not None for q in x[:2]):
                m = lambda q: 0.5 * (q[0] + q[1])  # noqa: E731
                wing_out = sum(m(q) if q is not None else 0.0 for q in x[2:])
                rows.append(dict(base, st="K2mid", f=0.0, pin=m(c) + m(p) - m(legs[2][0]) - m(legs[2][1]),
                                 gross=(m(c) + m(p) - m(legs[2][0]) - m(legs[2][1])) - min(m(x[0]) + m(x[1]) - wing_out, 2.0), den=2, nl=4))
                rows.append(dict(base, st="SSmid1555", f=0.0, pin=m(c) + m(p), gross=(m(c) + m(p)) - (m(x[0]) + m(x[1])), den=m(c) + m(p), nl=2))
R = pd.DataFrame(rows)
P(f"days {len(days)}, rows {len(R)}, skips {skips}")
if CHECK:
    sys.exit(0)
for nm, cm in COMM.items():
    R[f"net_{nm}"] = R.gross - R.nl * cm
R.to_parquet(f"{OUT}/zdte_map_rows_v1.parquet", index=False)
rng = np.random.default_rng(5)


def stat(g, col="net_spx"):
    v = g[col].to_numpy() * 100; sh = (g[col] / g.den).to_numpy() * 100; n = len(v)
    if n == 0:
        return None
    bs = v[rng.integers(0, n, size=(20000, n))].mean(1) if n >= 30 else np.array([np.nan])
    yrs = g.groupby("year")[col].mean(); h = g.groupby("half")[col].mean() * 100
    ex = np.concatenate([np.sort(x[col].to_numpy())[:-2] if len(x) > 2 else np.array([]) for _, x in g.groupby("year")]) * 100
    return dict(n=n, pin=float(g.pin.mean() * 100), mean=float(v.mean()), share=float(sh.mean()), win=float((v > 0).mean() * 100),
                h1=float(h.get("2016-19", np.nan)), h2=float(h.get("2020-23", np.nan)), yrs_pos=int((yrs > 0).sum()), yrs=int(len(yrs)),
                lb998=float(np.quantile(bs, 0.002)), lb95=float(np.quantile(bs, 0.05)), ex2=float(ex.mean()) if len(ex) else np.nan, worst=float(v.min()))


def hhmm(T):
    return f"{T // 60:02d}:{T % 60:02d}"


L = ["# 0DTE price map, SPY same-day expiries 2016-2023 (dollars per SPY-sized unit of 100 shares; held to the close, settled at intrinsic)", ""]
k2 = R[R.st == "K2mid"]; ss = R[R.st == "SSmid1555"]; ss10 = R[(R.st == "SS") & (R.tm == 600) & (R.f == 0.0)]
L += [f"SANITY: 10:00 $2 butterfly, mid in / 15:55 mid out: {len(k2)} days, mean {k2.gross.mean() * 100:+.2f} (K2: +2.15 on 1,196); "
      f"10:00 straddle sold at mid, bought back at 15:55 mid: {(ss.gross / ss.den).mean() * 100:+.2f}% of its price (K: +4.5%); "
      f"held to the close instead: {(ss10.gross / ss10.den).mean() * 100:+.2f}%", ""]
summ = {}
L += ["## Primary family (27 cells): f = 1 (full spread crossed), SPX commission. LEAD needs all five conditions.", "",
      "| Structure | Time | Days | Price in | Mean $ | Share | Winners | 2016-19 | 2020-23 | Years + | 99.8% bound | Without 2 best a year | Worst day | Mean $ at half spread | at the middle | SPY commission (f=1) | Verdict |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for st in ("LS", "SF2", "LF2"):
    for T in TIMES:
        g = R[(R.st == st) & (R.tm == T)]; a = stat(g[g.f == 1.0]); b = stat(g[g.f == 0.5]); c0 = stat(g[g.f == 0.0]); spy = stat(g[g.f == 1.0], "net_spy")
        def lead(x):
            return bool(x and x["n"] >= 300 and x["h1"] > 0 and x["h2"] > 0 and x["lb998"] > 0 and x["yrs_pos"] >= 6 and x["ex2"] > 0)
        v = "**LEAD**" if lead(a) else ("fill-dependent lead" if lead(b) else "no")
        summ[f"{st}_{T}"] = dict(f1=a, f05=b, f0=c0, spy=spy, verdict=v)
        L.append(f"| {st} | {hhmm(T)} | {a['n']} | {a['pin']:.0f} | {a['mean']:+.2f} | {a['share']:+.2f}% | {a['win']:.0f}% | {a['h1']:+.2f} | {a['h2']:+.2f} | {a['yrs_pos']} of {a['yrs']} | "
                 f"{a['lb998']:+.2f} | {a['ex2']:+.2f} | {a['worst']:+.0f} | {b['mean']:+.2f} | {c0['mean']:+.2f} | {spy['mean']:+.2f} | {v} |")
L += ["", "Share: LS as a share of the premium paid; butterflies as a share of the $2 width.", "",
      "## The raw premium: straddle at the middle price, held to the close (short side; needs margin, reference only) and the $1 butterflies", "",
      "| Time | Straddle price | Short straddle mean $ | Share of its price | Winners | Years + | SF1 mean $ (f=1) | LF1 mean $ (f=1) |", "|---|---|---|---|---|---|---|---|"]
for T in TIMES:
    a = stat(R[(R.st == "SS") & (R.tm == T) & (R.f == 0.0)], "gross"); s1 = stat(R[(R.st == "SF1") & (R.tm == T) & (R.f == 1.0)]); l1 = stat(R[(R.st == "LF1") & (R.tm == T) & (R.f == 1.0)])
    mm = lambda x: "n/a" if x is None else f"{x['mean']:+.2f}"  # noqa: E731
    L.append(f"| {hhmm(T)} | {a['pin']:.0f} | {a['mean']:+.2f} | {a['share']:+.2f}% | {a['win']:.0f}% | {a['yrs_pos']} of {a['yrs']} | {mm(s1)} | {mm(l1)} |")
L += ["", "## Conditional map (descriptive): mean $ at f = 1, SPX commission [days]; * = nominated (150+ days, both halves and 6 of 8 years above zero)", ""]
R["vb"] = pd.cut(R.vixprev, [0, 15, 20, 30, 1e9], labels=["VIX<15", "15-20", "20-30", "30+"], right=False).astype(str)
R["mb"] = pd.cut(R.move, [-1, 0.2, 0.5, 1e9], labels=["move<0.2%", "0.2-0.5%", ">0.5%"]).astype(str)
R["reg"] = np.where(R.up200.isna(), "n/a", np.where(R.up200 == True, "up", "down")) + "/v" + R.vthird.astype("Int64").astype(str)  # noqa: E712
R["wdn"] = R.wd.map({0: "Mon", 1: "Tue", 2: "Wed", 3: "Thu", 4: "Fri"}); R["fd"] = np.where(R.fomc, "Fed day", "other")
noms = []
for nm, col in (("200-day trend / VIX third", "reg"), ("previous VIX close", "vb"), ("Fed decision day", "fd"), ("move from the open", "mb"), ("weekday", "wdn"), ("year", "year")):
    L += [f"### by {nm}", "", "| Structure | Time | " + " | ".join(str(x) for x in sorted(R[col].dropna().unique())) + " |", "|---|---|" + "---|" * R[col].nunique()]
    for st in ("LS", "SF2", "LF2"):
        for T in TIMES:
            cells = []
            for val in sorted(R[col].dropna().unique()):
                g = R[(R.st == st) & (R.tm == T) & (R.f == 1.0) & (R[col] == val)]
                if len(g) < 20:
                    cells.append(f"[{len(g)}]"); continue
                yrs = g.groupby("year").net_spx.mean(); big = g.groupby("year").size() >= 20; h = g.groupby("half").net_spx.mean()
                ok = len(g) >= 150 and (h > 0).all() and len(h) == 2 and ((yrs > 0).sum() >= 6 or (big.sum() >= 3 and (yrs[big] > 0).all())) and col != "year"
                if ok:
                    noms.append(dict(structure=st, time=hhmm(T), by=nm, value=str(val), days=int(len(g)), mean=float(g.net_spx.mean() * 100)))
                cells.append(f"{g.net_spx.mean() * 100:+.1f} [{len(g)}]{'*' if ok else ''}")
            L.append(f"| {st} | {hhmm(T)} | " + " | ".join(cells) + " |")
    L.append("")
L += [f"Nominated conditional cells: {len(noms)} (about 6 expected by luck alone)"] + [f"- {x}" for x in noms]
json.dump(dict(primary=summ, nominated=noms, skips=skips, days=len(days)), open(f"{OUT}/zdte_map_summary_v1.json", "w"), indent=1, default=float)
txt = "\n".join(L); open(f"{OUT}/ZDTE_PRICE_MAP_v1.md", "w").write(txt + "\n"); P(txt)
