"""The owner's reversal rule with SPY 0DTE options on real bid / ask quotes, 2016-2023 (PREREG_2026-11-25_reversal-0dte-quotes_v1.md, PART 2: calls only, uptrend).
Usage adds a 3rd argument: the daily csv (stitched_daily_now.csv) and a 4th: "up" or "down" (days above / below the 200-day average at the previous close).
Confidential rule: local + train2 only.   python -I reversal_0dte_quotes_v1.py ~/mm ~/mm/out/REV0
"""
import json
import os
import sys

import numpy as np
import pandas as pd

MM, OUT, DAILY, SIDE = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
sys.path.insert(0, MM)
from context_lib import Panel  # noqa: E402

np.seterr(all="ignore")
os.makedirs(OUT, exist_ok=True)
OPTD = f"{MM}/in/opra_0dte"; NS = 392; COMM = 0.007; MINPX = 0.05; LAT = 1; XCLOSE = 385
LOG = open(os.path.join(OUT, "rev0.log"), "w", encoding="utf-8")
print(f"PART 2: calls only, days {SIDE} the 200-day average at the previous close", flush=True)


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def rsi6(x):
    s = pd.Series(x).diff(); u = s.clip(lower=0).ewm(alpha=1 / 6, adjust=False).mean(); d = (-s.clip(upper=0)).ewm(alpha=1 / 6, adjust=False).mean()
    return (100 * u / (u + d)).values


PAN = Panel(f"{MM}/in/spy_1m_2016_2023_panel.parquet")
B = PAN.bars("15m"); H = PAN.bars("1h"); F = PAN.bars("4h"); GC = PAN.G["close"]
c, h, l = B["c"], B["h"], B["l"]; s = pd.Series(c)
ma, sd = s.rolling(20).mean().values, s.rolling(20).std(ddof=0).values
rsi = rsi6(c)
hh, ll = pd.Series(h).rolling(21).max().values, pd.Series(l).rolling(21).min().values
mid = pd.Series(np.where(hh > ll, (c - ll) / np.where(hh > ll, hh - ll, 1) * 100, 50.0)).ewm(alpha=1 / 5, adjust=False).mean().values


def latest(TF):
    r = rsi6(TF["c"]); j = np.searchsorted(TF["key"], B["key"], side="right") - 1
    return np.where(j >= 0, r[np.clip(j, 0, None)], np.nan)


hr, fr = latest(H), latest(F)
lo_, up_ = c < ma - 2 * sd, c > ma + 2 * sd
RULES = {
    "R_main": ((lo_ & (rsi < 25) & (mid < 20) & (hr < 25)), (up_ & (rsi > 80) & (mid > 80) & (hr > 80))),
    "R_doc": ((lo_ & (rsi < 25)), (up_ & (rsi > 80) & (mid > 80))),
    "R_mtf": ((lo_ & (rsi < 25) & (mid < 20) & (hr < 25) & (fr < 25)), (up_ & (rsi > 80) & (mid > 80) & (hr > 80) & (fr > 80))),
    "REF_stretched": (lo_, up_),
}
endm, day = B["endm"], B["day"]
DD = pd.read_csv(DAILY); DD["date"] = DD.date.astype(str).str[:10]
dv = pd.read_csv(DAILY.replace("stitched_daily_now", "stitched_div_now")) if os.path.exists(DAILY.replace("stitched_daily_now", "stitched_div_now")) else None
cc = DD.close.values.astype(float); Dv = np.zeros(len(DD))
if dv is not None:
    for e_, am in zip(dv.ex_date, dv.amount):
        kx_ = int(np.searchsorted(DD.date.values, e_))
        if kx_ < len(DD):
            Dv[kx_] += am
acd = np.empty(len(DD)); acd[0] = cc[0]
for kx_ in range(1, len(DD)):
    acd[kx_] = acd[kx_ - 1] * (cc[kx_] + Dv[kx_]) / cc[kx_ - 1]
upd = acd > pd.Series(acd).rolling(200).mean().values
UPPREV = dict(zip(DD.date.values[1:], upd[:-1]))                          # state at the PREVIOUS close
upday = np.array([bool(UPPREV.get(PAN.DAYS[int(i_)], False)) for i_ in day])
keep = upday if SIDE == "up" else ~upday & np.array([PAN.DAYS[int(i_)] in UPPREV for i_ in day])
RULES = {r: (bu & keep, np.zeros_like(be)) for r, (bu, be) in RULES.items()}       # calls only, on the chosen days
win = (endm >= 14) & (endm <= 344) & np.isfinite(ma) & np.isfinite(hr)
SIGS = {}
for r, (bu, be) in RULES.items():
    k = np.where(win & (bu | be))[0]
    SIGS[r] = [(int(kk), 1 if bu[kk] else -1) for kk in k]                # a bar can't be both (below and above the band)
    P(f"{r}: {len(SIGS[r])} signal bars 2016-2023 ({sum(d > 0 for _, d in SIGS[r])} call, {sum(d < 0 for _, d in SIGS[r])} put)")
# per-day lists of 15m bar indices for the E1 exit
DAYBARS = {}
for kk in range(B["n"]):
    DAYBARS.setdefault(int(day[kk]), []).append(kk)


def load_day(date):
    f = os.path.join(OPTD, f"{date}.parquet")
    if not os.path.exists(f):
        return None
    d = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"])
    if len(d) == 0:
        return None
    ts = d.index.tz_convert("America/New_York")
    si = (ts.hour * 60 + ts.minute).values.astype(int) - 570
    sym = d["symbol"].astype(str)
    typ = np.where(sym.str[12].values == "C", 0, 1)
    k1000 = sym.str[13:21].astype(int).values
    ok = (si >= 0) & (si < NS) & (k1000 % 1000 == 0)
    K = np.unique(k1000[ok] // 1000); ki = np.searchsorted(K, k1000[ok] // 1000)
    out = dict(K=K)
    for nm, col in (("B", "bid_px_00"), ("A", "ask_px_00")):
        arr = np.full((2, len(K), NS), np.nan, np.float32)
        arr[typ[ok], ki, si[ok]] = d[col].values[ok].astype(np.float32)
        out[nm] = arr
    return out


def exit_decision(kk, d, ex):
    """minute index of the exit decision (fills at +LAT+1 stamp), or None = hold to 15:55."""
    e = int(endm[kk])
    if ex == "E2":
        return e + 30
    if ex == "E3":
        return None
    for k2 in DAYBARS[int(day[kk])]:
        if k2 <= kk or endm[k2] > 374:
            continue
        if (d > 0 and c[k2] >= ma[k2]) or (d < 0 and c[k2] <= ma[k2]):
            return int(endm[k2])
    return None


CELLS = [(r, st, ex) for r in RULES for st in ("ATM", "ITM1") for ex in ("E1", "E2", "E3")]
TR = {cell: [] for cell in CELLS}; DROP = {cell: dict(no_entry=0, no_exit=0, strike=0) for cell in CELLS}
by_day = {cell: {} for cell in CELLS}
for cell in CELLS:
    for kk, d in SIGS[cell[0]]:
        by_day[cell].setdefault(int(day[kk]), []).append((kk, d))
days_all = sorted({i for cell in CELLS for i in by_day[cell]})
n_days_opt = 0
for i in days_all:
    date = PAN.DAYS[i]; Q = load_day(date)
    if Q is None:
        continue
    n_days_opt += 1; K, QB, QA = Q["K"], Q["B"], Q["A"]
    for cell in CELLS:
        r, st, ex = cell; busy_until = -1
        for kk, d in by_day[cell].get(i, []):
            e = int(endm[kk])
            if e <= busy_until:
                continue
            spot = GC[i, e]; typ = 0 if d > 0 else 1
            ka = int(np.argmin(np.abs(K - spot)))
            kx = ka + (-1 if d > 0 else 1) if st == "ITM1" else ka
            if kx < 0 or kx >= len(K):
                DROP[cell]["strike"] += 1; continue
            se = e + 1 + LAT; ask = QA[typ, kx, se]; bid0 = QB[typ, kx, se]
            if not np.isfinite(ask) or ask < MINPX:
                DROP[cell]["no_entry"] += 1; continue
            xd = exit_decision(kk, d, ex)
            sx = min(xd + 1 + LAT, XCLOSE) if xd is not None else XCLOSE
            sx = max(sx, se + 1)
            xb = np.nan; xm = np.nan
            for t in range(sx, min(sx + 6, NS)):
                if np.isfinite(QB[typ, kx, t]):
                    xb = float(QB[typ, kx, t]); xa = QA[typ, kx, t]; xm = (xb + xa) / 2 if np.isfinite(xa) else np.nan; break
            if not np.isfinite(xb):
                DROP[cell]["no_exit"] += 1; continue
            m0 = (ask + bid0) / 2 if np.isfinite(bid0) else np.nan
            TR[cell].append(dict(date=date, year=date[:4], dir=d, e=e, sx=sx, K=float(K[kx]), ask=float(ask), bid=xb,
                                 r=(xb - ask - 2 * COMM) / ask, usd=(xb - ask - 2 * COMM) * 100,
                                 gross=(xm - m0) / m0 if np.isfinite(xm) and np.isfinite(m0) and m0 > 0 else np.nan))
            busy_until = xd if xd is not None else 999
P(f"days with signals and a same-day expiry file: {n_days_opt}")

rng = np.random.default_rng(25)


def boot(T, q):
    g = T.groupby("date").r.agg(["sum", "size"]); S, N = g["sum"].values, g["size"].values; m = len(g)
    idx = rng.integers(0, m, (2000, m)); means = S[idx].sum(1) / N[idx].sum(1)
    return float(np.percentile(means, q * 100))


def summ(T):
    if not len(T):
        return dict(n=0)
    o = dict(n=int(len(T)), mean=round(float(T.r.mean() * 100), 2), win=round(float((T.r > 0).mean() * 100), 1),
             usd=round(float(T.usd.mean()), 2), gross=round(float(T.gross.mean() * 100), 2), median=round(float(T.r.median() * 100), 1))
    return o


RES = {}
for cell in CELLS:
    T = pd.DataFrame(TR[cell]); key = " | ".join(cell); R = RES[key] = dict(drops=DROP[cell])
    if not len(T):
        R["verdict"] = "no trades"; continue
    for nm, a, b in (("2016-19", "2016", "2019"), ("2020-23", "2020", "2023"), ("all", "2016", "2023")):
        R[nm] = summ(T[(T.year >= a) & (T.year <= b)])
    R["calls"], R["puts"] = summ(T[T.dir > 0]), summ(T[T.dir < 0])
    yr = T.groupby("year").r.mean(); R["years_pos"] = int((yr > 0).sum()); R["years"] = {y: round(float(v * 100), 1) for y, v in yr.items()}
    wo = T.groupby("year", group_keys=False).apply(lambda g: g.sort_values("r").iloc[:-2] if len(g) > 2 else g.iloc[:0])
    R["mean_wo2best"] = round(float(wo.r.mean() * 100), 2) if len(wo) else None
    R["lb95"], R["lb997"] = round(boot(T, 0.05) * 100, 2), round(boot(T, 0.0015) * 100, 2)
    base = R["2016-19"].get("mean", -1) > 0 and R["2020-23"].get("mean", -1) > 0 and R["years_pos"] >= 6 and (R["mean_wo2best"] or -1) > 0
    R["pass_primary"] = bool(base and R["lb95"] > 0) if cell == ("R_main", "ATM", "E1") else None
    R["lead"] = bool(base and R["lb997"] > 0) if not cell[0].startswith("REF") else None
    T.to_csv(os.path.join(OUT, "trades_" + "_".join(cell) + ".csv"), index=False)
P("\nPER CELL: mean net return on premium a trade (n) 2016-19 | 2020-23 | all: win, $ a contract, mid-to-mid before costs | years + | without 2 best | 95% / 99.7% lower bound")
for key, R in RES.items():
    if "all" not in R:
        P(f"   {key:28s} no trades {R['drops']}"); continue
    a, b, z = R["2016-19"], R["2020-23"], R["all"]
    P(f"   {key:28s} {a.get('mean', float('nan')):+7.2f}% ({a.get('n', 0):4d}) | {b.get('mean', float('nan')):+7.2f}% ({b.get('n', 0):4d}) | all {z['mean']:+7.2f}% win {z['win']:4.1f}% "
      f"${z['usd']:+6.2f} gross {z['gross']:+6.2f}% | yrs+ {R['years_pos']}/8 | wo2 {R['mean_wo2best']}% | lb {R['lb95']:+.2f} / {R['lb997']:+.2f}"
      f" | calls {R['calls'].get('mean')}% ({R['calls'].get('n')}) puts {R['puts'].get('mean')}% ({R['puts'].get('n')}) | drops {R['drops']}")
pr = RES["R_main | ATM | E1"]
P(f"\nPRIMARY (R_main, ATM, E1): PASS = {pr.get('pass_primary')}")
P("LEADS (all four tests with the 99.7% bound): " + (", ".join(k for k, R in RES.items() if R.get("lead")) or "none"))
json.dump(RES, open(os.path.join(OUT, "rev0_result_v1.json"), "w"), indent=1)
P("done")
