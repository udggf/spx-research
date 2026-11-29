"""v3 (27 Nov 2026): v2 + bad-print wicks clamped (anatomy/spy_clean_wicks_v1.py). v2 (27 Nov 2026): the same 30 moments, candles from the moomoo SPY 1-minute bars; hf_spy_stock_1m highs / lows carry bad prints on
~140 days 2020-2026 (owner spotted 2% wicks on 23 Apr 2025; closes agree). Teach-back Desk data (owner 27 Nov 2026: "i prefer that then me doing it all over again"). Claude calls new moments with the owner's process
as written in anatomy/OWNER_PROCESS_2026-11-27_from-replay-notes_v1.md, writes its reasons per timeframe, and the owner grades the call and the
reasons. The rules below are Claude's v1 reading of that process (a description to be graded, not a tested strategy).
Moments: SPY 1-minute bars (stand-in for SPX: same % moves) on days that have SPX 0DTE quotes (train2 ~/spxday, Jan 2024 - Oct 2025), not used
in Replay Desk 1; 10:00-15:00 New York on a 15-minute grid; one moment per day. Mix: 12 reversal calls, 10 pullback calls, 8 holds.
Everything Claude reads is known at the decision: 1m / 5m / 15m / 1h use finished candles only; 4h and D include today's candle so far (as the
desk shows them). Dates are kept locally only (teachback_key_LOCAL_ONLY.json).
  py -3.14 -I -X utf8 teachback_data_v1.py"""
import json, os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = r"D:\0dte\ibkr_analysis\anatomy\teachback_src"; os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(20261127)
import glob
MM = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(r"D:\0dte\market_data\moomoo\1m\SPY\*.parquet"))])
tsx = pd.to_datetime(MM.time_key) - pd.Timedelta(minutes=1)   # moomoo time_key = bar END
X = pd.DataFrame(dict(date=tsx.dt.strftime("%Y-%m-%d"), m=tsx.dt.hour * 60 + tsx.dt.minute, o=MM.open.values, h=MM.high.values, l=MM.low.values,
                      c=MM.close.values, v=MM.volume.values)).drop_duplicates(["date", "m"])
X = X[(X.date >= "2023-01-01") & (X.date <= "2025-12-31") & (X.m >= 570) & (X.m < 960)].sort_values(["date", "m"]).reset_index(drop=True)
import sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "anatomy")); from spy_clean_wicks_v1 import clean  # noqa: E402
X = clean(X); print("bad-print wicks clamped:", X.attrs["n_clamped"])
full = X.groupby("date").m.agg(["min", "max", "size"]); full = full[(full["min"] == 570) & (full["max"] == 959) & (full["size"] >= 385)].index
X = X[X.date.isin(full)].reset_index(drop=True); days = sorted(X.date.unique()); di = {d: i for i, d in enumerate(days)}
BY = {d: g.reset_index(drop=True) for d, g in X.groupby("date")}
spx = set(open(os.path.join(HERE, "spxday_dates.txt")).read().split())
used = {v["date"] for v in json.load(open(os.path.join(HERE, "replay_desk_key_v1.json"))).values()}
POOL = [d for d in days if d in spx and d not in used and di[d] >= 210]


def agg_day(d, w):
    g = BY[d].assign(b=(BY[d].m - 570) // w).groupby("b")
    B = pd.DataFrame(dict(o=g.o.first(), h=g.h.max(), l=g.l.min(), c=g.c.last(), v=g.v.sum())).reset_index()
    B["m"] = 570 + w * B.b; B["end"] = np.minimum(B.m + w, 960); B["date"] = d; return B[["date", "m", "end", "o", "h", "l", "c", "v"]]


CACHE = {}


def day_bars(d, w):
    k = (d, w)
    if k not in CACHE: CACHE[k] = agg_day(d, w)
    return CACHE[k]


def series(d, t, w, ndays, forming):
    i = di[d]; P = [day_bars(x, w) for x in days[max(0, i - ndays):i]]
    T = day_bars(d, w) if w != 1 else BY[d].assign(date=d, end=BY[d].m + 1)[["date", "m", "end", "o", "h", "l", "c", "v"]]
    if w == 1: T = T[T.m < t]
    else:
        T = T[T.m < t].copy()
        if forming:  # today's candle so far, from 1-minute bars before t
            last = T.m.max(); part = BY[d][(BY[d].m >= last) & (BY[d].m < t)]
            T.loc[T.m == last, ["h", "l", "c", "v"]] = [part.h.max(), part.l.min(), part.c.iloc[-1], part.v.sum()]
        else: T = T[T.end <= t]
    return pd.concat(P + [T], ignore_index=True)


def sma_cn(x, n):
    y = np.full(len(x), np.nan); p = np.nan
    for i, v in enumerate(x):
        if np.isfinite(v): p = v if not np.isfinite(p) else (v + (n - 1) * p) / n
        y[i] = p
    return y


def read_tf(B):
    """Bollinger 20/2 position, middle-line slope and cross, RSI(6), NEW0 中线, last candle pattern."""
    c, hi, lo, o = B.c.values, B.h.values, B.l.values, B.o.values
    if len(c) < 30: return None
    mid = pd.Series(c).rolling(20).mean().values; sd = pd.Series(c).rolling(20).std(ddof=0).values; up, dn = mid + 2 * sd, mid - 2 * sd
    d_ = np.r_[np.nan, np.diff(c)]; rsi = 100 * sma_cn(np.where(np.isfinite(d_), np.maximum(d_, 0), np.nan), 6) / sma_cn(np.abs(d_), 6)
    LL, HH = pd.Series(lo).rolling(21).min().values, pd.Series(hi).rolling(21).max().values; z = sma_cn((c - LL) / (HH - LL) * 100, 5)
    w = up[-1] - dn[-1]; x = c[-1]
    pos = ("above the upper band" if x >= up[-1] else "near the upper band" if x >= up[-1] - 0.15 * w else
           "below the lower band" if x <= dn[-1] else "near the lower band" if x <= dn[-1] + 0.15 * w else
           "above the middle line" if x > mid[-1] else "below the middle line")
    slope = mid[-1] - mid[-6]; sl = "rising" if slope > 0.1 * w else "falling" if slope < -0.1 * w else "flat"
    cross = ("reclaimed the middle line" if c[-1] > mid[-1] and min(c[-4:-1] - mid[-4:-1]) < 0 else
             "lost the middle line" if c[-1] < mid[-1] and max(c[-4:-1] - mid[-4:-1]) > 0 else "")
    b0, b1 = c[-2] - o[-2], c[-1] - o[-1]; body = abs(b1); rng_ = hi[-1] - lo[-1]
    pat = ""
    if b0 < 0 and b1 > 0 and c[-1] >= o[-2] and o[-1] <= c[-2] and body > abs(b0): pat = "bullish engulfing"
    elif b0 > 0 and b1 < 0 and c[-1] <= o[-2] and o[-1] >= c[-2] and body > abs(b0): pat = "bearish engulfing"
    elif rng_ > 0 and min(o[-1], c[-1]) - lo[-1] >= 2 * max(body, 1e-9) and hi[-1] - max(o[-1], c[-1]) <= body and c[-1] < c[-6]: pat = "hammer after a fall"
    elif rng_ > 0 and hi[-1] - max(o[-1], c[-1]) >= 2 * max(body, 1e-9) and min(o[-1], c[-1]) - lo[-1] <= body and c[-1] > c[-6]: pat = "shooting star after a rise"
    turn_up = c[-1] - c[-3] > 0 and c[-4] - c[-8] < 0; turn_dn = c[-1] - c[-3] < 0 and c[-4] - c[-8] > 0
    return dict(pos=pos, slope=sl, cross=cross, rsi=float(rsi[-1]), z=float(z[-1]), pat=pat, above=x > mid[-1], turn_up=turn_up, turn_dn=turn_dn,
                run_up=c[-1] > c[-2] > c[-3], run_dn=c[-1] < c[-2] < c[-3],
                dipped=bool(np.any(lo[-12:] <= mid[-12:])), popped=bool(np.any(hi[-12:] >= mid[-12:])))


def stretched_dn(r, big):
    return r["pos"] in ("below the lower band", "near the lower band") or r["rsi"] < 25 or (big and r["z"] < 20)


def stretched_up(r, big):
    return r["pos"] in ("above the upper band", "near the upper band") or r["rsi"] > 80 or (big and r["z"] > 80)


NAMES = {1: "1m", 5: "5m", 15: "15m", 60: "1h", 240: "4h", 390: "D"}


def describe(tf, r):
    s = f"{NAMES[tf]}: {r['pos']}, middle line {r['slope']}"
    if r["cross"]: s += f", {r['cross']}"
    s += f"; RSI6 {r['rsi']:.0f}" + (" (oversold)" if r["rsi"] < 25 else " (overbought)" if r["rsi"] > 80 else "")
    if tf >= 60: s += f"; NEW0 中线 {r['z']:.0f}" + (" 看底" if r["z"] < 20 else " 看顶" if r["z"] > 80 else "")
    if tf <= 5: s += "; turning up" if r["turn_up"] else "; turning down" if r["turn_dn"] else "; rising" if r["run_up"] else "; falling" if r["run_dn"] else ""
    if r["pat"]: s += f"; {r['pat']}"
    return s


def call(d, t):
    R = {1: read_tf(series(d, t, 1, 1, False)), 5: read_tf(series(d, t, 5, 3, False)), 15: read_tf(series(d, t, 15, 8, False)),
         60: read_tf(series(d, t, 60, 30, False)), 240: read_tf(series(d, t, 240, 60, True)), 390: read_tf(series(d, t, 390, 200, True))}
    if any(v is None for v in R.values()): return None
    reasons = [describe(tf, R[tf]) for tf in (390, 240, 60, 15, 5, 1)]
    D = R[390]; dn_n = sum(stretched_dn(R[tf], True) for tf in (60, 240, 390)); up_n = sum(stretched_up(R[tf], True) for tf in (60, 240, 390))
    ctx_dn = dn_n >= 2 or R[60]["z"] < 20; ctx_up = up_n >= 2 or R[60]["z"] > 80
    trig_up = R[1]["turn_up"] or R[5]["turn_up"] or R[1]["pat"] in ("bullish engulfing", "hammer after a fall") or R[5]["pat"] in ("bullish engulfing", "hammer after a fall")
    trig_dn = R[1]["turn_dn"] or R[5]["turn_dn"] or R[1]["pat"] in ("bearish engulfing", "shooting star after a rise") or R[5]["pat"] in ("bearish engulfing", "shooting star after a rise")
    d_up = D["above"] and D["slope"] == "rising"; d_dn = (not D["above"]) and D["slope"] == "falling"
    gap = BY[d].o.iloc[0] / BY[days[di[d] - 1]].c.iloc[-1] - 1; prevhi = BY[days[di[d] - 1]].h.max(); px = BY[d][BY[d].m < t].c.iloc[-1]
    if t - 570 <= 45 and abs(gap) > 0.01:
        return R, reasons, "hold", "gap", f"Hold: the day opened with a {gap * 100:+.1f}% gap less than an hour ago; I won't chase it."
    if ctx_dn and trig_up and not trig_dn:
        why = "higher frames stretched down (" + ", ".join(NAMES[tf] for tf in (60, 240, 390) if stretched_dn(R[tf], True)) + ") and 1m / 5m turning up"
        return R, reasons, "buy", "reversal", f"Buy for 60 min (reversal): {why}."
    if ctx_up and trig_dn and not trig_up and not R[1]["above"]:
        why = "higher frames stretched up (" + ", ".join(NAMES[tf] for tf in (60, 240, 390) if stretched_up(R[tf], True)) + "), 1m / 5m turning down and 1m below its middle line"
        return R, reasons, "sell", "reversal", f"Sell for 60 min (reversal): {why}."
    if d_up and R[5]["dipped"] and trig_up and not trig_dn and not (stretched_up(R[60], True) or stretched_up(R[240], True)):
        if abs(px / prevhi - 1) < 0.001: return R, reasons, "hold", "prev_high", "Hold: the daily trend is up but price is testing the previous day's high."
        return R, reasons, "buy", "pullback", "Buy for 60 min (pullback in an uptrend): daily above a rising middle line, 5m dipped to its middle line, 1m / 5m turning up."
    if d_dn and R[5]["popped"] and trig_dn and not trig_up and not (stretched_dn(R[60], True) or stretched_dn(R[240], True)):
        return R, reasons, "sell", "pullback", "Sell for 60 min (bounce in a downtrend): daily below a falling middle line, 5m bounced to its middle line, 1m / 5m turning down."
    if ctx_dn and not trig_up: return R, reasons, "hold", "no_trigger", "Hold: higher frames are stretched down, but 1m / 5m show no turn up yet (oversold can last)."
    if ctx_up and not trig_dn: return R, reasons, "hold", "no_trigger", "Hold: higher frames are stretched up, but 1m / 5m show no turn down yet (overbought can last)."
    return R, reasons, "hold", "unclear", "Hold: the higher frames and 1m / 5m do not line up; trend unclear."


OLD = json.load(open(os.path.join(HERE, "teachback_key_v1_LOCAL_ONLY.json")))   # same 30 moments, same order as v1
pick = []
for mid in sorted(OLD):
    o = call(OLD[mid]["date"], OLD[mid]["t"]); pick.append((OLD[mid]["date"], OLD[mid]["t"], o[2], o[3]))
    if (o[2], o[3]) != (OLD[mid]["dir"], OLD[mid]["setup"]): print(mid, "call changed:", OLD[mid]["dir"], OLD[mid]["setup"], "->", o[2], o[3])


def cols(df, i):
    return dict(d=[int(di[x] - i) for x in df.date], m=[int(x) for x in df.m], o=[round(float(x), 2) for x in df.o], h=[round(float(x), 2) for x in df.h],
                l=[round(float(x), 2) for x in df.l], c=[round(float(x), 2) for x in df.c], v=[int(x) for x in df.v])


def full_bars(w, d, ndays):  # earlier days only, whole candles (the page builds today's candles)
    i = di[d]; return pd.concat([day_bars(x, w) for x in days[max(0, i - ndays):i]], ignore_index=True)


index, chunk, key = [], [], {}
for k, (d, t, dirn, setup) in enumerate(pick):
    R, reasons, dirn, setup, summary = call(d, t); i = di[d]; p1 = days[i - 1]
    m1 = pd.concat([BY[p1].assign(date=p1), BY[d][BY[d].m < t].assign(date=d)], ignore_index=True)
    nxt = BY[d][(BY[d].m >= t) & (BY[d].m < t + 60)].assign(date=d)
    t15 = day_bars(d, 15); t15 = t15[t15.end <= t]; t60 = day_bars(d, 60); t60 = t60[t60.end <= t]
    mid = f"t{k:03d}"
    chunk.append(dict(id=mid, dow=pd.Timestamp(d).day_name()[:3], t=t, m1=cols(m1, i), m15=cols(pd.concat([full_bars(15, d, 8), t15]), i),
                      m60=cols(pd.concat([full_bars(60, d, 30), t60]), i), h4=cols(full_bars(240, d, 60), i), dy=cols(full_bars(390, d, 200), i),
                      next=cols(nxt, i), claude=dict(dir=dirn, h=60, setup=setup, summary=summary, reasons=reasons)))
    index.append(dict(id=mid, file=f"data/t{k // 10}.json", v1=0)); key[mid] = dict(date=d, t=t, dir=dirn, setup=setup)
    if len(chunk) == 10 or k == len(pick) - 1:
        json.dump(chunk, open(os.path.join(OUT, f"t{k // 10}.json"), "w", encoding="utf8"), separators=(",", ":"), ensure_ascii=False); chunk = []
json.dump(index, open(os.path.join(OUT, "moments.json"), "w"), separators=(",", ":"))
json.dump(key, open(os.path.join(HERE, "teachback_key_LOCAL_ONLY.json"), "w"), indent=0)
print(len(index), "moments;", {f: os.path.getsize(os.path.join(OUT, f)) // 1024 for f in sorted(os.listdir(OUT))}, "KB")
