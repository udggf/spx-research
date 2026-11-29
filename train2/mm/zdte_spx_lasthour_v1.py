"""The late-day short butterfly on SPX's OWN same-day quotes. Plan: PREREG_2026-11-25_spx-0dte-lasthour_v1.md. Runs on train2.
python -I zdte_spx_lasthour_v1.py ~/mm                 group A (2016-2023): checks, the two primary cells, descriptive tables
python -I zdte_spx_lasthour_v1.py ~/mm --check 3       prints the first 3 days of every year leg by leg, no statistics
python -I zdte_spx_lasthour_v1.py ~/mm --open-b 900,930   group B (2024 - Jul 2026), ONLY the named primary cells, ONCE, only if they passed A
Rows are stamped at the END of their minute: the row stamped 15:00:00 is the best bid / ask at 15:00:00."""
import json
import os
import sys

import numpy as np
import pandas as pd

MM = os.path.expanduser(sys.argv[1])
CHECK = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[2] == "--check" else 0
OPENB = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[2] == "--open-b" else []
GROUP = "b_2024_2026_sealed" if OPENB else "a_2016_2023"
DIR = f"{MM}/in/spx_0dte_lasthour"; OUT = f"{MM}/out/zdte_spx_lasthour_v1"; os.makedirs(OUT, exist_ok=True)
M0, NS, LOOKBACK, MINPX = 895, 70, 5, 0.50          # first stamp 14:55; 70 stamps to 16:04; points
TIMES = (900, 930, 945); PRIMARY = (900, 930); WINGS = (20, 10, 30); FILLS = (1.0, 0.5, 0.0)
COMM = 0.013                                         # points a leg = $1.30 a contract
P = lambda *a: print(*a, flush=True)  # noqa: E731
FOMC = set("""2016-01-27 2016-03-16 2016-04-27 2016-06-15 2016-07-27 2016-09-21 2016-11-02 2016-12-14
2017-02-01 2017-03-15 2017-05-03 2017-06-14 2017-07-26 2017-09-20 2017-11-01 2017-12-13
2018-01-31 2018-03-21 2018-05-02 2018-06-13 2018-08-01 2018-09-26 2018-11-08 2018-12-19
2019-01-30 2019-03-20 2019-05-01 2019-06-19 2019-07-31 2019-09-18 2019-10-30 2019-12-11
2020-01-29 2020-04-29 2020-06-10 2020-07-29 2020-09-16 2020-11-05 2020-12-16
2021-01-27 2021-03-17 2021-04-28 2021-06-16 2021-07-28 2021-09-22 2021-11-03 2021-12-15
2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 2022-12-14
2023-02-01 2023-03-22 2023-05-03 2023-06-14 2023-07-26 2023-09-20 2023-11-01 2023-12-13""".split())
CLOSE = json.load(open(f"{DIR}/spx_0dte_lasthour_plan_v1.json"))["spx_close"]


def load_day(date):
    d = pd.read_parquet(f"{DIR}/{GROUP}/{date}.parquet", columns=["bid_px_00", "ask_px_00", "symbol"])
    if len(d) == 0:
        return None
    ts = d.index.tz_convert("America/New_York"); si = (ts.hour * 60 + ts.minute).values.astype(int) - M0
    sym = d["symbol"].astype(str); typ = np.where(sym.str[12].values == "C", 0, 1); k1000 = sym.str[13:21].astype(int).values
    ok = (si >= 0) & (si < NS) & (k1000 % 5000 == 0); K = np.unique(k1000[ok] // 1000); ki = np.searchsorted(K, k1000[ok] // 1000)
    out = dict(K=K)
    for nm, col in (("B", "bid_px_00"), ("A", "ask_px_00")):
        arr = np.full((2, len(K), NS), np.nan); arr[typ[ok], ki, si[ok]] = d[col].values[ok]; out[nm] = arr
    return out


def quote(D, ty, k, s, look=LOOKBACK):
    """(bid, ask) of type ty (0 call, 1 put), strike k, at stamp s or the last valid one up to `look` stamps earlier; None if none."""
    j = np.searchsorted(D["K"], k)
    if j >= len(D["K"]) or D["K"][j] != k:
        return None
    for q in range(s, max(s - look - 1, -1), -1):
        b, a = D["B"][ty, j, q], D["A"][ty, j, q]
        if np.isfinite(b) and np.isfinite(a) and a > 0 and a >= b and b >= 0:
            return float(b), float(a)
    return None


def forward(D, s):
    """SPX level from the options: K + call middle - put middle at the strike where the two middles are closest (rows stamped s only)."""
    best = None
    for k in D["K"]:
        c, p = quote(D, 0, k, s, 0), quote(D, 1, k, s, 0)
        if c is None or p is None:
            continue
        cm, pm = 0.5 * (c[0] + c[1]), 0.5 * (p[0] + p[1])
        if best is None or abs(cm - pm) < best[0]:
            best = (abs(cm - pm), float(k) + cm - pm)
    return None if best is None else best[1]


def px(q, buy, f):
    mid = 0.5 * (q[0] + q[1]); half = 0.5 * (q[1] - q[0])
    return mid + f * half if buy else mid - f * half


days = sorted(f[:-8] for f in os.listdir(f"{DIR}/{GROUP}") if f.endswith(".parquet"))
if CHECK:
    days = [d for y in sorted({d[:4] for d in days}) for d in [x for x in days if x[:4] == y][:CHECK]]
times = tuple(OPENB) if OPENB else TIMES
rows, last, skips = [], [], {}
for date in days:
    D = load_day(date); close = CLOSE.get(date)
    if D is None or close is None:
        skips["no rows or no SPX close"] = skips.get("no rows or no SPX close", 0) + 1; continue
    if not OPENB:                                                    # checks 2 and 3: the last stamps against the official close
        for nm, s in (("15:59", 959 - M0), ("16:00", 960 - M0)):
            F = forward(D, s)
            if F is None:
                last.append(dict(date=date, stamp=nm, F=np.nan)); continue
            k = int(5 * round(F / 5)); c, p = quote(D, 0, k, s, 0), quote(D, 1, k, s, 0)
            last.append(dict(date=date, stamp=nm, F=F, close=close, straddle_mid=(0.5 * (c[0] + c[1] + p[0] + p[1]) if c and p else np.nan), payoff=abs(close - k),
                             spread=((c[1] - c[0] + p[1] - p[0]) if c and p else np.nan)))
    for T in times:
        sd = T - M0; F = forward(D, sd)
        if F is None:
            skips["no SPX level from the options"] = skips.get("no SPX level from the options", 0) + 1; continue
        K0 = int(5 * round(F / 5)); s = sd + 1
        c, p = quote(D, 0, K0, s), quote(D, 1, K0, s)
        base = dict(date=date, tm=T, F=F, K=K0, close=close, year=int(date[:4]), half=("2016-19" if date < "2020" else "2020-23"),
                    fomc=date in FOMC, wd=pd.Timestamp(date).day_of_week)
        if c is None or p is None:
            skips["no quote at the strike"] = skips.get("no quote at the strike", 0) + 1; continue
        move = abs(close - K0)
        if CHECK:
            P(f"{date} {T // 60:02d}:{T % 60:02d} F {F:.2f} K {K0} call {c} put {p} wings20 {quote(D, 0, K0 + 20, s)} {quote(D, 1, K0 - 20, s)} close {close:.2f} |move| {move:.2f}")
        legs = {}
        for W in WINGS:
            cw, pw = quote(D, 0, K0 + W, s), quote(D, 1, K0 - W, s)
            if cw is not None and pw is not None:
                legs[W] = (cw, pw)
            elif W == 20:
                skips["no 20-point wing quote"] = skips.get("no 20-point wing quote", 0) + 1
        for f in FILLS:
            buy = px(c, True, f) + px(p, True, f); sell = px(c, False, f) + px(p, False, f); out = []
            if buy >= MINPX:
                out.append(("LS", 2, buy, move - buy, buy))
            if sell >= MINPX:
                out.append(("SS", 2, sell, sell - move, sell))
            for W, (cw, pw) in legs.items():
                cred = sell - px(cw, True, f) - px(pw, True, f); deb = buy - px(cw, False, f) - px(pw, False, f)
                if cred >= MINPX and W - cred >= MINPX:
                    out.append((f"SF{W}", 4, cred, cred - min(move, W), W))
                elif W == 20 and f == 1.0:
                    skips["20-point credit under 0.50 or over 19.50"] = skips.get("20-point credit under 0.50 or over 19.50", 0) + 1
                if deb >= MINPX and W - deb >= MINPX:
                    out.append((f"LF{W}", 4, deb, min(move, W) - deb, W))
            for st, nl, pin, res, den in out:
                rows.append(dict(base, st=st, f=f, pin=pin, gross=res, den=den, nl=nl, net=res - nl * COMM))
R = pd.DataFrame(rows)
P(f"group {GROUP}: days {len(days)}, rows {len(R)}, skips {skips}")
if CHECK:
    sys.exit(0)
rng = np.random.default_rng(5)


def stat(g, q=0.002):
    """dollars per ONE SPX butterfly / straddle (x100)."""
    v = g.net.to_numpy() * 100; sh = (g.net / g.den).to_numpy() * 100; n = len(v)
    if n == 0:
        return None
    bs = v[rng.integers(0, n, size=(20000, n), dtype=np.int32)].mean(1) if n >= 30 else np.array([np.nan])
    yrs = g.groupby("year").net.mean(); h = g.groupby("half").net.mean() * 100
    ex = np.concatenate([np.sort(x.net.to_numpy())[:-2] if len(x) > 2 else np.array([]) for _, x in g.groupby("year")]) * 100
    return dict(n=n, pin=float(g.pin.mean()), mean=float(v.mean()), share=float(sh.mean()), win=float((v > 0).mean() * 100),
                h1=float(h.get("2016-19", np.nan)), h2=float(h.get("2020-23", np.nan)), yrs_pos=int((yrs > 0).sum()), yrs=int(len(yrs)),
                by_year={int(k): round(float(x) * 100, 1) for k, x in yrs.items()},
                lb=float(np.quantile(bs, q)), lb95=float(np.quantile(bs, 0.05)), ex2=float(ex.mean()) if len(ex) else np.nan, worst=float(v.min()))


def hhmm(T):
    return f"{T // 60:02d}:{T % 60:02d}"


if OPENB:                                                            # ---------------- group B: the confirmation, once
    q = 0.025 if len(OPENB) == 2 else 0.05
    L = [f"# SPX late-day short butterfly, CONFIRMATION on 2024 - 9 Jul 2026 (cells opened: {', '.join(hhmm(t) for t in OPENB)}; bound {100 * (1 - q):.1f}%)", ""]
    res = {}
    for T in OPENB:
        g = R[(R.st == "SF20") & (R.f == 1.0) & (R.tm == T)]; s = stat(g, q)
        ok = bool(s and s["n"] >= 300 and s["mean"] > 0 and s["lb"] > 0 and all(s["by_year"].get(y, -1) > 0 for y in (2024, 2025, 2026)) and s["ex2"] > 0)
        res[hhmm(T)] = dict(s or {}, confirmed=ok)
        L.append(f"- {hhmm(T)}: {s['n']} days, credit {s['pin']:.2f} points, mean ${s['mean']:+.1f} a butterfly ({s['share']:+.2f}% of the width), winners {s['win']:.0f}%, "
                 f"by year {s['by_year']}, bound ${s['lb']:+.1f}, without each year's 2 best days ${s['ex2']:+.1f}, worst day ${s['worst']:.0f} -> **{'CONFIRMED' if ok else 'NOT CONFIRMED'}**")
    open(f"{OUT}/ZDTE_SPX_LASTHOUR_B_v1.md", "w").write("\n".join(L) + "\n"); json.dump(res, open(f"{OUT}/zdte_spx_lasthour_B_v1.json", "w"), indent=1, default=float)
    P("\n".join(L)); sys.exit(0)

# ---------------- group A
R.to_parquet(f"{OUT}/zdte_spx_lasthour_rows_v1.parquet", index=False)
LS_ = pd.DataFrame(last); LS_.to_parquet(f"{OUT}/zdte_spx_lasthour_laststamps_v1.parquet", index=False)
L = ["# SPX same-day options, last hour, 2016-2023 (group A): dollars per ONE SPX butterfly or straddle (multiplier 100), held to the close", ""]
L.append(f"Expiry days with rows: {len(days)}. Skipped day-times: {skips}.")
# check 2
L += ["", "## Check 2: SPX level from the options at the last stamps against the official close (points)", "",
      "| Stamp | Days with a level | Median absolute difference | 95th percentile | Median signed |", "|---|---|---|---|---|"]
gate = {}
for nm in ("15:59", "16:00"):
    x = LS_[(LS_.stamp == nm) & LS_.F.notna()]; dd = (x.F - x.close)
    gate[nm] = (len(x), float(dd.abs().median()) if len(x) else np.nan)
    L.append(f"| {nm} | {len(x)} of {len(days)} | {dd.abs().median():.2f} | {dd.abs().quantile(0.95):.2f} | {dd.median():+.2f} |")
use = "16:00" if gate["16:00"][0] >= 0.8 * len(days) else "15:59"
gate_ok = gate[use][1] < 1.5
L.append(f"\nGate (the {use} stamp; 15:59 is used only if under 80% of days have a level at 16:00): median absolute difference {gate[use][1]:.2f} points -> {'PASS' if gate_ok else 'FAIL: nothing below is to be read'}.")
# check 3
L += ["", "## Check 3: the at-the-money straddle's middle price at the last stamps less its payoff at the close (points; SPY showed 2.1 to 3.3 in SPX points)", "",
      "| Stamp | Days | Straddle middle | Payoff | Difference | Median difference | Straddle bid-ask (sum of 2 legs) | Years with a positive mean difference |", "|---|---|---|---|---|---|---|---|"]
for nm in ("15:59", "16:00"):
    x = LS_[(LS_.stamp == nm) & LS_.straddle_mid.notna()].copy(); x["d"] = x.straddle_mid - x.payoff; x["y"] = x.date.str[:4]
    yy = x.groupby("y").d.mean()
    L.append(f"| {nm} | {len(x)} | {x.straddle_mid.mean():.2f} | {x.payoff.mean():.2f} | {x.d.mean():+.2f} | {x.d.median():+.2f} | {x.spread.mean():.2f} | {int((yy > 0).sum())} of {len(yy)} |")
# primary cells
L += ["", "## The two primary cells: short iron butterfly, 20-point wings, full spread crossed on four legs, $1.30 a contract a leg", "",
      "| Time | Days | Credit (points) | Mean $ | Share of width | Winners | 2016-19 | 2020-23 | Years positive | 99.8% bound | Without each year's 2 best days | Worst day | Middle-price fill | Half-way fill | Passes A |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
summ = {}
for T in PRIMARY:
    g = R[(R.st == "SF20") & (R.tm == T)]; s = stat(g[g.f == 1.0]); s5 = stat(g[g.f == 0.5]); s0 = stat(g[g.f == 0.0])
    ok = bool(s["n"] >= 300 and s["h1"] > 0 and s["h2"] > 0 and s["lb"] > 0 and s["yrs_pos"] >= 6 and s["ex2"] > 0)
    summ[hhmm(T)] = dict(s, mid=s0["mean"], half=s5["mean"], passes_A=ok)
    L.append(f"| {hhmm(T)} | {s['n']} | {s['pin']:.2f} | {s['mean']:+.1f} | {s['share']:+.2f}% | {s['win']:.0f}% | {s['h1']:+.1f} | {s['h2']:+.1f} | {s['yrs_pos']} of {s['yrs']} | {s['lb']:+.1f} | "
             f"{s['ex2']:+.1f} | {s['worst']:.0f} | {s0['mean']:+.1f} | {s5['mean']:+.1f} | **{'YES' if ok else 'NO'}** |")
    L.append(f"|  | by year | {s['by_year']} | | | | | | | | | | | | |")
# against the SPY map on the same days
try:
    SP = pd.read_parquet(f"{MM}/out/zdte_map_v1/zdte_map_rows_v1.parquet"); SP = SP[(SP.st == "SF2") & (SP.f == 1.0) & SP.tm.isin(PRIMARY)][["date", "tm", "net_spx", "pin"]]
    L += ["", "## The same cells in the SPY price map, on the days both have (dollars per SPY-sized unit; the SPX figure is a tenth of a butterfly)", "",
          "| Time | Days in both | SPY map | SPX quotes | Difference | SPY credit | SPX credit / 10 |", "|---|---|---|---|---|---|---|"]
    for T in PRIMARY:
        g = R[(R.st == "SF20") & (R.f == 1.0) & (R.tm == T)].merge(SP[SP.tm == T], on="date", suffixes=("", "_spy"))
        L.append(f"| {hhmm(T)} | {len(g)} | {g.net_spx.mean() * 100:+.2f} | {g.net.mean() * 10:+.2f} | {(g.net.mean() * 10 - g.net_spx.mean() * 100):+.2f} | {g.pin_spy.mean():.3f} | {g.pin.mean() / 10:.3f} |")
        summ[hhmm(T)]["common_days"] = len(g); summ[hhmm(T)]["spy_map"] = float(g.net_spx.mean() * 100); summ[hhmm(T)]["spx_per_spy_unit"] = float(g.net.mean() * 10)
except Exception as exc:  # noqa: BLE001
    L.append(f"\n(SPY map rows not read: {exc!r})")
# descriptive: every structure and time
L += ["", "## Descriptive, no verdicts: every structure and time, full spread crossed (dollars per one SPX unit)", "",
      "| Structure | Time | Days | Price in (points) | Mean $ | Share | Winners | 2016-19 | 2020-23 | Years positive | Middle-price fill |", "|---|---|---|---|---|---|---|---|---|---|---|"]
desc = {}
for st in ("SF20", "SF10", "SF30", "LF20", "LS", "SS"):
    for T in TIMES:
        g = R[(R.st == st) & (R.tm == T)]; s = stat(g[g.f == 1.0]); s0 = stat(g[g.f == 0.0])
        if s is None:
            continue
        desc[f"{st}@{hhmm(T)}"] = dict(s, mid=s0["mean"] if s0 else np.nan)
        L.append(f"| {st} | {hhmm(T)} | {s['n']} | {s['pin']:.2f} | {s['mean']:+.1f} | {s['share']:+.2f}% | {s['win']:.0f}% | {s['h1']:+.1f} | {s['h2']:+.1f} | {s['yrs_pos']} of {s['yrs']} | {s0['mean'] if s0 else float('nan'):+.1f} |")
L += ["", "## Descriptive splits of the two primary cells (mean $ a butterfly, days)", ""]
for T in PRIMARY:
    g = R[(R.st == "SF20") & (R.f == 1.0) & (R.tm == T)].copy(); g["usd"] = g.net * 100
    L.append(f"- {hhmm(T)} weekday (Mon..Fri): " + ", ".join(f"{k}: {v.usd.mean():+.1f} ({len(v)})" for k, v in g.groupby("wd")))
    L.append(f"- {hhmm(T)} Fed decision day: " + ", ".join(f"{'yes' if k else 'no'}: {v.usd.mean():+.1f} ({len(v)})" for k, v in g.groupby("fomc")))
open(f"{OUT}/ZDTE_SPX_LASTHOUR_v1.md", "w").write("\n".join(L) + "\n")
json.dump(dict(group=GROUP, days=len(days), skips=skips, gate=dict(stamp=use, ok=gate_ok, detail=gate), primary=summ, descriptive=desc), open(f"{OUT}/zdte_spx_lasthour_summary_v1.json", "w"), indent=1, default=float)
P("\n".join(L))
