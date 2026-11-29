"""Teach-back round 2 (owner 27 Nov 2026: "yes build round 2"). Claude's v2 reading of the owner's process, after his round-1 grades
(anatomy/OWNER_PROCESS_2026-11-27_from-replay-notes_v1.md, "Teach-back round 1 result"):
1. holding time is dynamic: start ~15 min, stay while 1m closes stay on the trade's side of the 1m middle line, out on the first 1m close back
   across it (after at least 3 minutes), at most 60 min;
2. entries wait for confirmation on 1m: a buy needs a higher high (above the previous 5 one-minute highs), a close above the 1m middle line
   and a white last candle (sell mirrored); a turn without that is a HOLD ("wait one more candle");
3. a range is not a trend: if the 1m close has crossed its middle line >= 4 times in the last 30 minutes and moved < 0.10% net, HOLD;
4. higher-frame candles are read: the last closed 1h candle and the last closed 4h candle (engulfing / hammer / shooting star / colour);
5. a clear uptrend (D above a rising middle line, 4h and 1h above their middle lines) is a buy on a confirmed 1m turn even while 5m pulls back
   (downtrend mirrored);
6. no buy with 1m or 5m at / above the upper band (no sell at / below the lower band): HOLD, "chasing"; a > 0.5% gap in the first 45 min: HOLD.
Moments: 30 new ones on SPX-quote days (Jan 2024 - Oct 2025) not used in Replay Desk 1 or teach-back round 1; 10 reversal, 10 trend, 10 hold.
Candles: moomoo SPY 1m through spy_clean_wicks_v1.clean. Claude's dynamic exit is computed from the next 60 minutes (shown only after the grade).
  py -3.14 -I -X utf8 teachback_r2_data_v1.py"""
import glob, json, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); AN = os.path.join(os.path.dirname(HERE), "anatomy")
sys.path.insert(0, AN); from spy_clean_wicks_v1 import clean  # noqa: E402
OUT = os.path.join(AN, "teachback_r2_src"); os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(20261128)
MM = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(r"D:\0dte\market_data\moomoo\1m\SPY\*.parquet"))], ignore_index=True)
tsx = pd.to_datetime(MM.time_key) - pd.Timedelta(minutes=1)
X = pd.DataFrame(dict(date=tsx.dt.strftime("%Y-%m-%d"), m=tsx.dt.hour * 60 + tsx.dt.minute, o=MM.open.values, h=MM.high.values, l=MM.low.values,
                      c=MM.close.values, v=MM.volume.values)).drop_duplicates(["date", "m"])
X = X[(X.date >= "2023-01-01") & (X.date <= "2025-12-31") & (X.m >= 570) & (X.m < 960)]
full = X.groupby("date").m.agg(["min", "max", "size"]); full = full[(full["min"] == 570) & (full["max"] == 959) & (full["size"] >= 385)].index
X = clean(X[X.date.isin(full)]); print("bad-print wicks clamped:", X.attrs["n_clamped"])
days = sorted(X.date.unique()); di = {d: i for i, d in enumerate(days)}; BY = {d: g.reset_index(drop=True) for d, g in X.groupby("date")}
spx = set(open(os.path.join(HERE, "spxday_dates.txt")).read().split())
used = {v["date"] for v in json.load(open(os.path.join(HERE, "replay_desk_key_v1.json"))).values()}
used |= {v["date"] for v in json.load(open(os.path.join(HERE, "teachback_key_v1_LOCAL_ONLY.json"))).values()}
POOL = [d for d in days if d in spx and d not in used and di[d] >= 210]
CACHE = {}


def day_bars(d, w):
    if (d, w) not in CACHE:
        g = BY[d].assign(b=(BY[d].m - 570) // w).groupby("b")
        B = pd.DataFrame(dict(o=g.o.first(), h=g.h.max(), l=g.l.min(), c=g.c.last(), v=g.v.sum())).reset_index()
        B["m"] = 570 + w * B.b; B["end"] = np.minimum(B.m + w, 960); B["date"] = d; CACHE[(d, w)] = B[["date", "m", "end", "o", "h", "l", "c", "v"]]
    return CACHE[(d, w)]


def series(d, t, w, ndays, forming):
    i = di[d]; P = [day_bars(x, w) for x in days[max(0, i - ndays):i]]
    if w == 1: T = BY[d].assign(date=d, end=BY[d].m + 1)[["date", "m", "end", "o", "h", "l", "c", "v"]]; T = T[T.m < t]
    else:
        T = day_bars(d, w); T = T[T.m < t].copy()
        if forming:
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


def pattern(o, h, l, c):
    b0, b1 = c[-2] - o[-2], c[-1] - o[-1]; body = abs(b1); r = h[-1] - l[-1]
    if b0 < 0 and b1 > 0 and c[-1] >= o[-2] and o[-1] <= c[-2] and body > abs(b0): return "bullish engulfing"
    if b0 > 0 and b1 < 0 and c[-1] <= o[-2] and o[-1] >= c[-2] and body > abs(b0): return "bearish engulfing"
    if r > 0 and min(o[-1], c[-1]) - l[-1] >= 2 * max(body, 1e-9) and h[-1] - max(o[-1], c[-1]) <= body and c[-1] < c[-6]: return "hammer after a fall"
    if r > 0 and h[-1] - max(o[-1], c[-1]) >= 2 * max(body, 1e-9) and min(o[-1], c[-1]) - l[-1] <= body and c[-1] > c[-6]: return "shooting star after a rise"
    return ""


def read_tf(B):
    c, hi, lo, o = B.c.values, B.h.values, B.l.values, B.o.values
    if len(c) < 35: return None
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
    s = np.sign(c[-30:] - mid[-30:]); crosses = int(np.sum(s[1:] != s[:-1]))
    return dict(pos=pos, slope=sl, cross=cross, rsi=float(rsi[-1]), z=float(z[-1]), pat=pattern(o, hi, lo, c), above=x > mid[-1],
                turn_up=c[-1] - c[-3] > 0 and c[-4] - c[-8] < 0, turn_dn=c[-1] - c[-3] < 0 and c[-4] - c[-8] > 0,
                hh=hi[-1] > hi[-6:-1].max(), ll=lo[-1] < lo[-6:-1].min(), white=c[-1] > o[-1], black=c[-1] < o[-1],
                crosses=crosses, net30=abs(c[-1] / c[-30] - 1), hi30=hi[-31:-1].max(), lo30=lo[-31:-1].min(), x=x,
                dipped=bool(np.any(lo[-12:] <= mid[-12:])), popped=bool(np.any(hi[-12:] >= mid[-12:])), col="white" if c[-1] > o[-1] else "black")


S_DN = ("below the lower band", "near the lower band"); S_UP = ("above the upper band", "near the upper band")
NAMES = {1: "1m", 5: "5m", 15: "15m", 60: "1h", 240: "4h", 390: "D"}
st_dn = lambda r: r["pos"] in S_DN or r["rsi"] < 25 or r["z"] < 20   # noqa: E731
st_up = lambda r: r["pos"] in S_UP or r["rsi"] > 80 or r["z"] > 80   # noqa: E731


def describe(tf, r, closed=None):
    s = f"{NAMES[tf]}: {r['pos']}, middle line {r['slope']}" + (f", {r['cross']}" if r["cross"] else "")
    s += f"; RSI6 {r['rsi']:.0f}" + (" (oversold)" if r["rsi"] < 25 else " (overbought)" if r["rsi"] > 80 else "")
    if tf >= 60: s += f"; NEW0 中线 {r['z']:.0f}" + (" 看底" if r["z"] < 20 else " 看顶" if r["z"] > 80 else "")
    if closed is not None: s += f"; last closed candle {closed['col']}" + (f" ({closed['pat']})" if closed["pat"] else "")
    if tf == 1:
        s += "; " + ("higher high" if r["hh"] else "lower low" if r["ll"] else "no new high / low") + f", last candle {r['col']}"
        if r["crosses"] >= 4: s += f", crossed its middle line {r['crosses']}x in 30 min"
    elif tf == 5 and r["pat"]: s += f"; {r['pat']}"
    return s


PLAN = {1: "Start with about 15 min; stay in while 1m closes stay above the 1m middle line; get out on the first 1m close below it; up to 60 min.",
        -1: "Start with about 15 min; stay in while 1m closes stay below the 1m middle line; get out on the first 1m close above it; up to 60 min."}


def call(d, t):
    R = {1: read_tf(series(d, t, 1, 1, False)), 5: read_tf(series(d, t, 5, 3, False)), 15: read_tf(series(d, t, 15, 8, False)),
         60: read_tf(series(d, t, 60, 30, False)), 240: read_tf(series(d, t, 240, 60, True)), 390: read_tf(series(d, t, 390, 200, True))}
    C4 = read_tf(series(d, t, 240, 60, False))
    if any(v is None for v in list(R.values()) + [C4]): return None
    reasons = [describe(390, R[390]), describe(240, R[240], C4), describe(60, R[60], R[60]), describe(15, R[15]), describe(5, R[5]), describe(1, R[1])]
    m1, m5, h1, h4, D = R[1], R[5], R[60], R[240], R[390]
    conf_up = m1["hh"] and m1["above"] and m1["white"]; conf_dn = m1["ll"] and (not m1["above"]) and m1["black"]
    dn_n = sum(st_dn(R[k]) for k in (60, 240, 390)); up_n = sum(st_up(R[k]) for k in (60, 240, 390))
    ctx_dn, ctx_up = dn_n >= 2 or h1["z"] < 20, up_n >= 2 or h1["z"] > 80
    trend_up = D["above"] and D["slope"] == "rising" and h4["above"] and h1["above"]
    trend_dn = (not D["above"]) and D["slope"] == "falling" and (not h4["above"]) and (not h1["above"])
    gap = BY[d].o.iloc[0] / BY[days[di[d] - 1]].c.iloc[-1] - 1
    chase_up = m1["pos"] in S_UP[:1] or m5["pos"] in S_UP; chase_dn = m1["pos"] in S_DN[:1] or m5["pos"] in S_DN
    in_range = m1["crosses"] >= 4 and m1["net30"] < 0.001 and m1["lo30"] <= m1["x"] <= m1["hi30"]
    H = lambda kind, txt: (R, reasons, "hold", kind, "Hold: " + txt, "")   # noqa: E731
    if t - 570 <= 45 and abs(gap) > 0.005: return H("gap", f"the day opened with a {gap * 100:+.1f}% gap less than 45 min ago; let it settle.")
    if in_range: return H("range", "1m has gone sideways for 30 min (crossing its middle line again and again); a move inside a range is not a trend.")
    if ctx_dn and (m1["turn_up"] or m1["hh"]) and not conf_up:
        return H("wait", "higher frames stretched down and 1m is turning up, but not confirmed yet (needs a higher high, a white candle and a close above the 1m middle line); wait one more candle.")
    if ctx_up and (m1["turn_dn"] or m1["ll"]) and not conf_dn:
        return H("wait", "higher frames stretched up and 1m is turning down, but not confirmed yet (needs a lower low, a black candle and a close below the 1m middle line); wait one more candle.")
    if ctx_dn and conf_up:
        if chase_up: return H("chase", "the reversal is confirmed but 1m / 5m are already at the upper band; too late, would be chasing.")
        why = ", ".join(NAMES[k] for k in (60, 240, 390) if st_dn(R[k])) or "1h 看底"
        return (R, reasons, "buy", "reversal", f"Buy (reversal): higher frames stretched down ({why}) and 1m confirmed the turn (higher high, white candle, above its middle line).", PLAN[1])
    if ctx_up and conf_dn:
        if chase_dn: return H("chase", "the turn down is confirmed but 1m / 5m are already at the lower band; too late, would be chasing.")
        why = ", ".join(NAMES[k] for k in (60, 240, 390) if st_up(R[k])) or "1h 看顶"
        return (R, reasons, "sell", "reversal", f"Sell (reversal): higher frames stretched up ({why}) and 1m confirmed the turn (lower low, black candle, below its middle line).", PLAN[-1])
    if trend_up and conf_up:
        if chase_up: return H("chase", "clear uptrend, but 1m / 5m are at the upper band; wait for a pullback.")
        return (R, reasons, "buy", "trend", "Buy (uptrend): daily above a rising middle line, 4h and 1h above theirs; 1m confirmed a turn up" +
                (" after 5m pulled back to its middle line." if m5["dipped"] else "."), PLAN[1])
    if trend_dn and conf_dn:
        if chase_dn: return H("chase", "clear downtrend, but 1m / 5m are at the lower band; wait for a bounce.")
        return (R, reasons, "sell", "trend", "Sell (downtrend): daily below a falling middle line, 4h and 1h below theirs; 1m confirmed a turn down" +
                (" after 5m bounced to its middle line." if m5["popped"] else "."), PLAN[-1])
    if ctx_dn or ctx_up: return H("wait", "higher frames are stretched but 1m has not turned yet (" + ("oversold" if ctx_dn else "overbought") + " can last).")
    return H("unclear", "the higher frames do not show a clear trend or stretch, and 1m gives no confirmed signal.")


def dyn_exit(d, t, sgn):
    """1m closes after the decision; out on the first close on the wrong side of the 1m middle line (20 closes) after >= 3 min, else at 60."""
    hist = series(d, t, 1, 1, False).c.tolist(); p0 = hist[-1]
    nxt = BY[d][(BY[d].m >= t) & (BY[d].m < t + 60)].c.tolist(); cl = hist[:]
    for k, c in enumerate(nxt, 1):
        cl.append(c); mid = np.mean(cl[-20:])
        if k >= 3 and sgn * (c - mid) < 0: return k, sgn * (c / p0 - 1) * 100
    return len(nxt), sgn * (nxt[-1] / p0 - 1) * 100 if nxt else 0.0


cat = lambda o: o[2] if o[2] == "hold" else o[3]   # noqa: E731
want = {"reversal": 10, "trend": 10, "hold": 10}; pick = []; seen_hold = {}
for d in rng.permutation(POOL):
    if all(sum(cat(p[2]) == k for p in pick) >= n for k, n in want.items()): break
    opts = {}
    for t in np.arange(600, 901, 10):
        o = call(str(d), int(t))
        if o: opts.setdefault(cat(o), []).append((int(t), o))
    for k in ("reversal", "trend", "hold"):
        if k in opts and sum(cat(p[2]) == k for p in pick) < want[k]:
            cand = opts[k]
            if k == "hold":   # spread the hold reasons
                cand = sorted(cand, key=lambda x: seen_hold.get(x[1][3], 0)); best = seen_hold.get(cand[0][1][3], 0); cand = [x for x in cand if seen_hold.get(x[1][3], 0) == best]
            t, o = cand[int(rng.integers(len(cand)))]
            if k == "hold": seen_hold[o[3]] = seen_hold.get(o[3], 0) + 1
            pick.append((str(d), t, o)); break
print("picked:", {k: sum(cat(p[2]) == k for p in pick) for k in want}, "hold reasons:", seen_hold)
pick = [pick[i] for i in rng.permutation(len(pick))]


def cols(df, i):
    return dict(d=[int(di[x] - i) for x in df.date], m=[int(x) for x in df.m], o=[round(float(x), 2) for x in df.o], h=[round(float(x), 2) for x in df.h],
                l=[round(float(x), 2) for x in df.l], c=[round(float(x), 2) for x in df.c], v=[int(x) for x in df.v])


def full_bars(w, d, nd): i = di[d]; return pd.concat([day_bars(x, w) for x in days[max(0, i - nd):i]], ignore_index=True)


index, chunk, key = [], [], {}
for k, (d, t, o) in enumerate(pick):
    R, reasons, dirn, setup, summary, plan = o; i = di[d]; p1 = days[i - 1]; sgn = 1 if dirn == "buy" else -1 if dirn == "sell" else 0
    ex = dyn_exit(d, t, sgn) if sgn else (None, None)
    m1 = pd.concat([BY[p1].assign(date=p1), BY[d][BY[d].m < t].assign(date=d)], ignore_index=True)
    nxt = BY[d][(BY[d].m >= t) & (BY[d].m < t + 60)].assign(date=d)
    t15 = day_bars(d, 15); t15 = t15[t15.end <= t]; t60 = day_bars(d, 60); t60 = t60[t60.end <= t]
    mid = f"r{k:03d}"
    chunk.append(dict(id=mid, dow=pd.Timestamp(d).day_name()[:3], t=t, m1=cols(m1, i), m15=cols(pd.concat([full_bars(15, d, 8), t15]), i),
                      m60=cols(pd.concat([full_bars(60, d, 30), t60]), i), h4=cols(full_bars(240, d, 60), i), dy=cols(full_bars(390, d, 200), i),
                      next=cols(nxt, i), claude=dict(dir=dirn, h=60, setup=setup, summary=summary, plan=plan, reasons=reasons,
                                                       exit_min=ex[0], exit_ret=None if ex[1] is None else round(float(ex[1]), 4))))
    index.append(dict(id=mid, file=f"data/r{k // 10}.json", v1=0)); key[mid] = dict(date=d, t=t, dir=dirn, setup=setup)
    if len(chunk) == 10 or k == len(pick) - 1:
        json.dump(chunk, open(os.path.join(OUT, f"r{k // 10}.json"), "w", encoding="utf8"), separators=(",", ":"), ensure_ascii=False); chunk = []
json.dump(index, open(os.path.join(OUT, "moments.json"), "w"), separators=(",", ":"))
json.dump(key, open(os.path.join(HERE, "teachback_r2_key_LOCAL_ONLY.json"), "w"), indent=0)
T = [c for f in sorted(glob.glob(os.path.join(OUT, "r[0-9].json"))) for c in json.load(open(f, encoding="utf8"))]
tr = [c["claude"] for c in T if c["claude"]["dir"] != "hold"]
print(len(index), "moments; Claude trades:", len(tr), "| dynamic exit: right way", sum(x["exit_ret"] > 0 for x in tr), "avg %", round(np.mean([x["exit_ret"] for x in tr]), 3),
      "avg minutes", round(np.mean([x["exit_min"] for x in tr]), 1))
