#!/usr/bin/env python3
# Copyright notice and licence of the ported work
# ------------------------------------------------
# This file is a Python port of parts of "trend-workbench" (chan-market), https://github.com/nhovongoc0-max/trend-workbench
# (branch main, read 10 Dec 2026), licensed under the Apache License, Version 2.0
# (http://www.apache.org/licenses/LICENSE-2.0). Ported files (all under work/chan-market/):
#   lib/chan.ts               (inclusion merge, fractals, pens, segments, centers, MACD, structural bias score)
#   lib/confluence.ts         (MACD state, same-slot relative volume, higher-timeframe direction, side assessment)
#   lib/confluence-types.ts   (field names only)
#   lib/forecast.ts           (direction call, confirmed levels, long / short plan: zone, trigger, stop, two targets)
#   lib/timeframe-context.ts  (higherInterval map, availability rule as used here)
#   lib/direction-scorecard.ts (the 12-bar direction check, its "prior move continues" baseline, paired interval)
#   lib/forecast-validation.ts (the pre-entry confirmation rule of a frozen plan)
# Changes from the original (Apache-2.0 section 4(b)): translated to Python; display strings, ids, feed / provider identity checks,
# live (unclosed) quotes, A-share rules, historical calibration, scenarios, watch setups, divergence signals, market regime and the
# legacy trade-plans.ts chain are not ported; bars are passed in as already-closed, already-valid tuples; time is any increasing
# number. Constants are unchanged. Nothing here runs or downloads the original code.
"""twb_port_v1: direction call + plan of the trend-workbench Chan method, from OHLCV bars, causal by construction
(every function sees only the bars it is given; the caller passes bars up to and including the decision bar).

Bars are tuples (index, time, open, high, low, close, volume). Points are tuples (index, time, price).
Run `python -I -B twb_port_v1.py` for the fixture self-test (reproduces the TypeScript tests listed in SELFTEST_NOTES)."""
import math

EPS = 2.220446049250313e-16


def js_round(x):                                   # Math.round
    return math.floor(x + 0.5)


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


# ---------------------------------------------------------------- structures
class Line:
    """StructureLine: frm/to are points (index, time, price); pr = priceRange (low, high, lowPoint, highPoint) or None."""
    __slots__ = ("frm", "to", "direction", "confirmed", "confirmedAt", "pr")

    def __init__(self, frm, to, direction, confirmed, confirmedAt, pr=None):
        self.frm, self.to, self.direction, self.confirmed, self.confirmedAt, self.pr = frm, to, direction, confirmed, confirmedAt, pr

    def __repr__(self):
        return "Line(%s->%s %s c=%s at=%s)" % (self.frm, self.to, self.direction, self.confirmed, self.confirmedAt)


def lbounds(line):                                 # bounds(): (low, high)
    if line.pr is not None:
        return line.pr[0], line.pr[1]
    a, b = line.frm[2], line.to[2]
    return (a, b) if a < b else (b, a)


def overlap(a, b):                                 # a, b = (low, high)
    return max(a[0], b[0]) <= min(a[1], b[1])


def valid_range(line):
    r = line.pr
    if r is None:
        return True
    lo, hi, lp, hp = r
    f, t = line.frm, line.to
    return (math.isfinite(lo) and math.isfinite(hi) and lo > 0 and lo <= min(f[2], t[2]) and hi >= max(f[2], t[2])
            and lp[2] == lo and hp[2] == hi
            and all(p[0] >= f[0] and p[0] <= t[0] and p[1] >= f[1] and p[1] <= t[1] for p in (lp, hp)))


def constituent_range(lines, start, end):
    pts = []
    for ln in lines[start:end]:
        pts.append(ln.frm); pts.append(ln.to)
    lp = pts[0]; hp = pts[0]
    for b in pts[1:]:
        if b[2] <= lp[2]: lp = b
        if b[2] >= hp[2]: hp = b
    return (lp[2], hp[2], lp, hp)


def confirmed_runs(lines):
    runs = []; run = []
    for ln in lines:
        f, t = ln.frm, ln.to
        valid = (ln.confirmed and f[0] < t[0] and f[1] < t[1] and ln.confirmedAt >= t[0] and valid_range(ln)
                 and all(math.isfinite(p) and p > 0 for p in (f[2], t[2]))
                 and (t[2] > f[2] if ln.direction == "up" else t[2] < f[2]))
        if not valid:
            run = []; continue                     # a fresh (unpushed) run, as in the original
        prev = run[-1] if run else None
        if prev is not None and (prev.to[0] != f[0] or prev.to[1] != f[1] or prev.to[2] != f[2] or prev.direction == ln.direction):
            run = []
        if not run:
            runs.append(run)
        run.append(ln)
    return runs


def valid_closed(candles, start=0):
    """candles: dicts with time, open, high, low, close, volume, optional closed. Returns (bars, invalid count)."""
    bars = []; invalid = 0
    for i in range(start, len(candles)):
        b = candles[i]
        if b.get("closed", True) is False:
            continue
        vals = (b["time"], b["open"], b["high"], b["low"], b["close"], b["volume"])
        if (not all(isinstance(v, (int, float)) and math.isfinite(v) for v in vals) or b["low"] <= 0 or b["high"] < max(b["open"], b["close"])
                or b["low"] > min(b["open"], b["close"]) or b["volume"] < 0 or (bars and b["time"] <= bars[-1][1])):
            invalid += 1; continue
        bars.append((i, b["time"], b["open"], b["high"], b["low"], b["close"], b["volume"]))
    return bars, invalid


def contains(a, b):                                # on merged bars / features: [0]=high, [1]=low
    return (a[0] >= b[0] and a[1] <= b[1]) or (b[0] >= a[0] and b[1] <= a[1])


def merge_indexed(bars):
    """MergedBar = [high, low, highPoint, lowPoint, startIndex, endIndex, direction]"""
    out = []
    c0 = bars[0][5] if bars else 0.0
    for (idx, tm, o, h, l, c, v) in bars:
        fresh = [h, l, (idx, tm, h), (idx, tm, l), idx, idx, "up"]
        if not out:
            out.append(fresh); continue
        prev = out[-1]
        direction = prev[6]
        cont = contains(prev, fresh)
        if len(out) > 1:
            direction = "up" if prev[0] > out[-2][0] else "down"
        elif not cont:
            direction = "up" if fresh[0] > prev[0] else "down"
        else:
            direction = "up" if c >= c0 else "down"
        if cont:
            up = direction == "up"
            th = (fresh[0] >= prev[0]) if up else (fresh[0] <= prev[0])
            tl = (fresh[1] >= prev[1]) if up else (fresh[1] <= prev[1])
            out[-1] = [fresh[0] if th else prev[0], fresh[1] if tl else prev[1], fresh[2] if th else prev[2], fresh[3] if tl else prev[3],
                       prev[4], idx, direction]
        else:
            fresh[6] = "up" if fresh[0] > prev[0] else "down"
            out.append(fresh)
    return out


def merge_inclusions(candles):
    return merge_indexed(valid_closed(candles)[0])


def find_fractals(merged):
    """Fractal = dict(index, time, price, type, mergedIndex, confirmedAt)"""
    out = []
    for i in range(1, len(merged) - 1):
        a, b, c = merged[i - 1], merged[i], merged[i + 1]
        top = b[0] > a[0] and b[0] > c[0] and b[1] > a[1] and b[1] > c[1]
        bot = b[0] < a[0] and b[0] < c[0] and b[1] < a[1] and b[1] < c[1]
        if top or bot:
            p = b[2] if top else b[3]
            out.append(dict(index=p[0], time=p[1], price=p[2], type="top" if top else "bottom", mergedIndex=i, confirmedAt=c[5]))
    return out


def can_form_pen(a, b, mode="new"):
    if a["type"] == b["type"] or b["index"] <= a["index"]:
        return False
    if (b["mergedIndex"] - a["mergedIndex"] < 4) if mode == "old" else (b["mergedIndex"] - a["mergedIndex"] < 3 or b["index"] - a["index"] < 4):
        return False
    return b["price"] > a["price"] if a["type"] == "bottom" else b["price"] < a["price"]


def build_pens(fractals, mode):
    piv = []
    for f in fractals:
        if not piv:
            piv.append(f); continue
        last = piv[-1]
        if f["type"] == last["type"]:
            if (f["price"] >= last["price"]) if f["type"] == "top" else (f["price"] <= last["price"]):
                piv[-1] = f
        elif can_form_pen(last, f, mode):
            piv.append(f)
    strokes = []
    for i in range(1, len(piv)):
        a, b = piv[i - 1], piv[i]
        conf = i < len(piv) - 1
        strokes.append(Line((a["index"], a["time"], a["price"]), (b["index"], b["time"], b["price"]), "up" if b["price"] > a["price"] else "down",
                            conf, piv[i + 1]["confirmedAt"] if conf else b["confirmedAt"]))
    return strokes


# Feature = [high, low, highPoint, lowPoint, startStroke, endStroke]
def as_feature(line, i):
    up = line.to[2] > line.frm[2]
    lo, hi = lbounds(line)
    return [hi, lo, line.to if up else line.frm, line.frm if up else line.to, i, i]


def push_feature(out, nxt, initial):
    last = out[-1] if out else None
    if last is None or not contains(last, nxt):
        out.append(nxt); return
    before = out[-2] if len(out) > 1 else None
    direction = ("up" if last[0] > before[0] else "down") if before is not None else initial
    up = direction == "up"
    th = (nxt[0] >= last[0]) if up else (nxt[0] <= last[0])
    tl = (nxt[1] >= last[1]) if up else (nxt[1] <= last[1])
    out[-1] = [nxt[0] if th else last[0], nxt[1] if tl else last[1], nxt[2] if th else last[2], nxt[3] if tl else last[3], last[4], nxt[5]]


def is_feature_turn(a, b, c, d):
    if d == "up":
        return b[0] > a[0] and b[0] > c[0] and b[1] > a[1] and b[1] > c[1]
    return b[0] < a[0] and b[0] < c[0] and b[1] < a[1] and b[1] < c[1]


def reverse_feature_confirm(lines, start, d):
    fs = []
    for j in range(start + 1, len(lines), 2):
        push_feature(fs, as_feature(lines[j], j), d)
        if len(fs) >= 3 and is_feature_turn(fs[-3], fs[-2], fs[-1], d):
            return j
    return -1


def _extreme_of(remaining, d):
    e = remaining[0]
    for b in remaining[1:]:
        if d == "up":
            e = e if e.to[2] >= b.to[2] else b
        else:
            e = e if e.to[2] <= b.to[2] else b
    return e


def build_segments(strokes):
    runs = confirmed_runs(strokes)
    lines = runs[0] if runs else []
    L = len(lines)
    out = []
    st = {"start": 0}
    bootstrapping = True
    first = None
    by_from = {ln.frm[0]: k for k, ln in enumerate(lines)}          # from-indices are strictly increasing in a connected run
    rfc_cache = {}

    def rfc(end, d):
        key = (end, d)
        if key not in rfc_cache:
            rfc_cache[key] = reverse_feature_confirm(lines, end, d)
        return rfc_cache[key]

    def developing():
        start = st["start"]
        d = lines[start].direction
        remaining = [x for x in lines[start:] if x.direction == d]
        if not remaining:
            return
        extreme = _extreme_of(remaining, d)
        frm = lines[start].frm
        if (extreme.to[2] <= frm[2]) if d == "up" else (extreme.to[2] >= frm[2]):
            return
        k = next(i for i, x in enumerate(lines) if x is extreme)
        out.append(Line(frm, extreme.to, d, False, lines[-1].confirmedAt, constituent_range(lines, start, k + 1)))

    def init_overlap_bad(s):
        b3 = [lbounds(x) for x in lines[s:s + 3]]
        return max(x[0] for x in b3) > min(x[1] for x in b3)

    while bootstrapping or st["start"] + 2 < L:
        if st["start"] + 2 >= L:
            bootstrapping = False
            if first is None:
                st["start"] = 0
                while st["start"] + 2 < L:
                    s = st["start"]
                    if init_overlap_bad(s):
                        st["start"] += 1; continue
                    d = lines[s].direction; frm = lines[s].frm[2]
                    remaining = [x for x in lines[s:] if x.direction == d]
                    extreme = _extreme_of(remaining, d)
                    extent = [x for x in lines[s:] if x.to[0] <= extreme.to[0]]
                    if not all((lbounds(x)[0] >= frm) if d == "up" else (lbounds(x)[1] <= frm) for x in extent):
                        st["start"] += 1; continue
                    developing(); break
                break
            st["start"] = first[0]
        start = st["start"]
        if init_overlap_bad(start):
            if out:
                developing(); break
            st["start"] += 1; continue
        d = lines[start].direction
        cands = []
        fs = []
        for j in range(start + 1, L, 2):
            push_feature(fs, as_feature(lines[j], j), d)
            if len(fs) < 3:
                continue
            a, b, c = fs[-3], fs[-2], fs[-1]
            if not is_feature_turn(a, b, c, d):
                continue
            pivot = b[2] if d == "up" else b[3]
            end = by_from.get(pivot[0], -1)
            if end <= start:
                end = -1
            if end < start + 3 or (end - start) % 2 != 1:
                continue
            if overlap((a[1], a[0]), (b[1], b[0])):
                cands.append((end, j))
            else:
                rd = "down" if d == "up" else "up"
                known = rfc(end, rd)
                if known < 0:
                    continue
                if d == "up":
                    breached = any(max(x.frm[2], x.to[2]) > pivot[2] for x in lines[end:known + 1])
                else:
                    breached = any(min(x.frm[2], x.to[2]) < pivot[2] for x in lines[end:known + 1])
                if not breached:
                    cands.append((end, known))
        # Lesson 71 (complete reverse three-pen break)
        end = start + 3
        if end + 2 < L:
            mx = -math.inf; mn = math.inf
            for x in lines[start:end]:
                mx = max(mx, x.frm[2], x.to[2]); mn = min(mn, x.frm[2], x.to[2])
            while end + 2 < L:
                f1, f3, pr = lines[end], lines[end + 2], lines[end - 2]
                if f1.direction != d and not ((f1.frm[2] < mx) if d == "up" else (f1.frm[2] > mn)):
                    if d == "up":
                        strong = f1.to[2] < lbounds(pr)[0] and f3.to[2] < f1.to[2]
                    else:
                        strong = f1.to[2] > lbounds(pr)[1] and f3.to[2] > f1.to[2]
                    rv = [lbounds(x) for x in lines[end:end + 3]]
                    if strong and max(x[0] for x in rv) <= min(x[1] for x in rv):
                        cands.append((end, end + 2))
                for x in lines[end:end + 2]:
                    mx = max(mx, x.frm[2], x.to[2]); mn = min(mn, x.frm[2], x.to[2])
                end += 2
        cands.sort(key=lambda c: (c[1], c[0]))
        nxt = None
        for (ce, ck) in cands:
            frm = lines[start].frm[2]; to = lines[ce].frm[2]
            if (to <= frm) if d == "up" else (to >= frm):
                continue
            ok = True
            for ln in lines[start:ce]:
                lo, hi = lbounds(ln)
                if d == "up":
                    if not (hi <= to and (len(out) > 0 or lo >= frm)): ok = False; break
                else:
                    if not (lo >= to and (len(out) > 0 or hi <= frm)): ok = False; break
            if ok:
                nxt = (ce, ck); break
        if bootstrapping:
            if nxt is not None:
                ca = max(x.confirmedAt for x in lines[start:nxt[1] + 1])
                if first is None or ca < first[1]:
                    first = (start, ca)
            st["start"] += 1; continue
        if nxt is not None:
            frm = lines[start].frm; to = lines[nxt[0]].frm
            ca = max([out[-1].confirmedAt if out else 0] + [x.confirmedAt for x in lines[start:nxt[1] + 1]])
            out.append(Line(frm, to, d, True, ca, constituent_range(lines, start, nxt[0])))
            st["start"] = nxt[0]
        else:
            developing(); break
    return out


def build_centers(segments):
    centers, signals = [], []
    for lines in confirmed_runs(segments):
        i = 0
        while i + 2 < len(lines):
            g = [lbounds(x) for x in lines[i:i + 3]]
            low = max(x[0] for x in g); high = min(x[1] for x in g)
            if low >= high:
                i += 1; continue
            j = i + 3
            while j < len(lines) and overlap((low, high), lbounds(lines[j])):
                j += 1
            broken = j < len(lines)
            centers.append(dict(startIndex=lines[i].frm[0], endIndex=lines[j - 1].to[0], low=low, high=high, status="broken" if broken else "active"))
            if broken:
                rt = lines[j]; blo, bhi = lbounds(rt)
                if blo > high and rt.direction == "down":
                    signals.append(dict(index=rt.to[0], time=rt.to[1], price=rt.to[2], side="long", type="third-buy-candidate"))
                if bhi < low and rt.direction == "up":
                    signals.append(dict(index=rt.to[0], time=rt.to[1], price=rt.to[2], side="short", type="third-sell-candidate"))
                i = j
            else:
                break
    return centers, signals


def calculate_macd(bars):
    fast = bars[0][5] if bars else 0.0
    if not fast:
        fast = 0.0
    slow = fast; dea = 0.0; out = []
    for b in bars:
        c = b[5]
        fast += 2 / 13 * (c - fast); slow += 2 / 27 * (c - slow)
        dif = fast - slow; dea += 2 / 10 * (dif - dea)
        out.append((b[1], dif, dea, 2 * (dif - dea)))
    return out


def core(bars, mode="new"):
    """chan.ts core(): structure and the structural bias score (long 10..90; 50 when fewer than 35 bars)."""
    merged = merge_indexed(bars)
    fractals = find_fractals(merged)
    strokes = build_pens(fractals, mode)
    segments = build_segments(strokes)
    centers, signals = build_centers(segments)
    macd = calculate_macd(bars)
    current = bars[-1] if bars else None
    last = macd[-1] if macd else None
    recent = None
    for s in reversed(strokes):
        if s.confirmed: recent = s; break
    segment = None
    for s in reversed(segments):
        if s.confirmed: segment = s; break
    center = centers[-1] if centers else None
    price = (current[5] if current else 0) or 0
    position = (1 if price > center["high"] else -1 if price < center["low"] else 0) if center else 0
    momentum = last[3] / price if (last and price) else 0
    mb = 0 if abs(momentum) < 0.0002 else 1 if momentum > 0 else -1
    sd = (1 if recent.direction == "up" else -1) if recent else 0
    factors = [position * 18, (12 if segment.direction == "up" else -12) if segment else 0, sd * 7, js_round(clamp(momentum * 15000, -10, 10))]
    n = len(bars)
    lg = 50 if n < 35 else js_round(clamp(50 + sum(factors), 10, 90))
    label = "short-history" if n < 35 else "long" if lg >= 60 else "short" if lg <= 40 else "balanced"
    return dict(fractals=fractals, strokes=strokes, segments=segments, centers=centers, signals=signals, macd=macd,
                bias=dict(long=lg, short=100 - lg, label=label, factors=factors), state=[position, sd, mb])


def analyze(candles, mode="new"):
    """Structure-only analyze() on dict candles (fixtures); no context."""
    bars, invalid = valid_closed(candles)
    s = core(bars, mode)
    s["bars"] = bars; s["invalid"] = invalid
    return s


def higher_structural_direction(higher_bars, mode="new"):
    """chan.ts analyze() callback for the higher timeframe: center/segment/stroke factors only, +-7 cut."""
    s = core(higher_bars, mode)
    structural = sum(s["bias"]["factors"][:3])
    return "long" if structural >= 7 else "short" if structural <= -7 else "neutral"


# ---------------------------------------------------------------- confluence
def _direction(v, tol=0.0):
    return "long" if v > tol else "short" if v < -tol else "neutral"


def evaluate_macd_confluence(points, price):
    valid = [p for p in points if all(math.isfinite(x) for x in p)]
    last = valid[-1] if valid else None
    earlier = valid[-4:-1]
    empty = dict(status="insufficient", direction="neutral", momentum="flat", samples=len(valid))
    if len(valid) < 35 or last is None or not math.isfinite(price) or price <= 0:
        return empty
    tol = max(price * 0.00001, EPS)
    trend = _direction(last[1], tol); impulse = _direction(last[3], tol)
    avg = sum(abs(p[3]) for p in earlier) / len(earlier)
    change = abs(last[3]) - avg
    mom = "strengthening" if change > tol else "weakening" if change < -tol else "flat"
    return dict(status="ready", direction=trend if trend == impulse else "neutral", momentum=mom, samples=len(valid))


def evaluate_relative_volume(last_volume, last_open, last_close, history_volumes, slot_based=True):
    """history_volumes: the benchmark rows already chosen by the caller (same clock slot on earlier dates for stock intraday,
    one per date, oldest first; else the previous bars). The last 20 are used; needs 5 (slot) or 20 (rolling)."""
    pdir = _direction(last_close - last_open)
    h = list(history_volumes)[-20:]
    res = dict(status="insufficient", ratio=None, participation="unknown", priceDirection=pdir, samples=len(h))
    if len(h) < (5 if slot_based else 20):
        return res
    if last_volume <= 0 or any(v <= 0 for v in h):
        return res
    avg = sum(h) / len(h)
    if avg <= 0:
        return res
    r = last_volume / avg
    return dict(status="ready", ratio=r, participation="expanded" if r >= 1.2 else "low" if r < 0.8 else "normal", priceDirection=pdir, samples=len(h))


def assess_confluence_side(side, macd, volume, higher):
    if macd["status"] != "ready": m = "insufficient", "macd-insufficient"
    elif macd["direction"] == "neutral": m = "mixed", "macd-mixed"
    elif macd["direction"] != side: m = "opposed", "macd-opposed"
    elif macd["momentum"] == "weakening": m = "mixed", "macd-weakening"
    else: m = "aligned", "macd-aligned"
    if volume["status"] != "ready": v = "insufficient", "volume-insufficient"
    elif volume["participation"] == "low": v = "mixed", "volume-low"
    elif volume["participation"] != "expanded" or volume["priceDirection"] == "neutral": v = "mixed", "volume-normal"
    elif volume["priceDirection"] == side: v = "aligned", "volume-aligned"
    else: v = "opposed", "volume-opposed"
    if higher["status"] != "ready": h = "insufficient", "higher-" + higher["status"]
    elif higher["direction"] == "neutral": h = "mixed", "higher-neutral"
    elif higher["direction"] == side: h = "aligned", "higher-aligned"
    else: h = "opposed", "higher-opposed"
    ev = [m, v, h]
    if any(e[0] == "insufficient" for e in ev): status = "insufficient"
    elif all(e[0] == "aligned" for e in ev): status = "aligned"
    elif m[0] == "opposed" and h[0] == "opposed": status = "opposed"
    else: status = "mixed"
    return dict(status=status, codes=[e[1] for e in ev])


HIGHER = {"1m": "5m", "5m": "15m", "15m": "1h", "30m": "4h", "1h": "4h", "4h": "1d", "1d": "1w", "1w": "1M", "1M": None}   # us / crypto
DURATION = {"1m": 60, "5m": 300, "15m": 900, "30m": 1800, "1h": 3600, "4h": 14400, "1d": 86400, "1w": 604800, "1M": 2678400}


def evaluate_higher(n_bars, latest_available, as_of, stale, derive, interval):
    """evaluateHigherConfluence after feed checks: n_bars eligible completed higher bars (available <= as_of), at least 35,
    not stale, then the structural direction (derive() is only called when ready)."""
    base = dict(interval=interval, status="insufficient", direction="neutral", bars=n_bars, asOf=latest_available)
    if interval is None:
        return dict(base, status="none", asOf=None)
    if n_bars < 35 or latest_available is None:
        return base
    if stale:
        return dict(base, status="stale")
    return dict(base, status="ready", direction=derive())


def crypto_stale(latest, as_of, interval):
    return as_of - latest > DURATION[interval] * (5 if interval == "1d" else 2)


# ---------------------------------------------------------------- forecast (direction call + plan)
def atr14_forecast(bars):
    first = max(0, len(bars) - 14); n = min(14, len(bars)); tot = 0.0
    for i in range(first, len(bars)):
        b = bars[i]
        prev = bars[i - 1][5] if i >= 1 else b[2]          # bars[first+i-1]?.close ?? c.open
        tot += max(b[3] - b[4], abs(b[3] - prev), abs(b[4] - prev)) / n
    return tot


def _pos(v):
    return isinstance(v, (int, float)) and math.isfinite(v) and v > 0


def confirmed_levels(bars, an):
    """Levels = dict(price, source, index, time, confirmedAt, estimated). bars: the closed prefix (tuples)."""
    by = {b[0]: b for b in bars}
    last = bars[-1]
    levels = []

    def pv(p):
        b = by.get(p[0])
        return b is not None and p[1] == b[1] and _pos(p[2]) and p[2] >= b[4] and p[2] <= b[3]

    def add(p, source, ca, act=None):
        act = p[0] if act is None else act
        if not pv(p) or ca not in by or ca < p[0] or act < last[0] - 160:
            return
        levels.append(dict(price=p[2], time=p[1], index=p[0], confirmedAt=ca, source=source, estimated=False))

    for f in an["fractals"]:
        if f["confirmedAt"] > f["index"]:
            add((f["index"], f["time"], f["price"]), "confirmed-fractal", f["confirmedAt"])

    def range_valid(ln):
        r = ln.pr
        if r is None: return True
        lo, hi, lp, hp = r
        return (_pos(lo) and _pos(hi) and lo <= min(ln.frm[2], ln.to[2]) and hi >= max(ln.frm[2], ln.to[2]) and lp[2] == lo and hp[2] == hi
                and all(pv(p) and p[0] >= ln.frm[0] and p[0] <= ln.to[0] and p[1] >= ln.frm[1] and p[1] <= ln.to[1] for p in (lp, hp)))

    def eligible(ln):
        return ln.confirmed and ln.confirmedAt in by and ln.confirmedAt >= ln.to[0] and pv(ln.frm) and pv(ln.to) and range_valid(ln)

    for ln in an["strokes"]:
        if eligible(ln):
            add(ln.frm, "confirmed-stroke", ln.confirmedAt); add(ln.to, "confirmed-stroke", ln.confirmedAt)
    segs = [s for s in an["segments"] if eligible(s)]

    def rng(s):
        return (s.pr[0], s.pr[1]) if s.pr is not None else (min(s.frm[2], s.to[2]), max(s.frm[2], s.to[2]))

    for c in an["centers"]:
        if c["endIndex"] > last[0] or c["endIndex"] < last[0] - 160 or not (c["low"] < c["high"]):
            continue
        g = [s for s in segs if s.frm[0] >= c["startIndex"] and s.to[0] <= c["endIndex"]]
        if len(g) < 3 or g[0].frm[0] != c["startIndex"] or g[-1].to[0] != c["endIndex"]:
            continue
        bad = False
        for i, s in enumerate(g):
            if (s.frm[0] >= s.to[0] or ((s.frm[2] >= s.to[2]) if s.direction == "up" else (s.frm[2] <= s.to[2]))
                    or (i > 0 and (g[i - 1].direction == s.direction or g[i - 1].to[0] != s.frm[0] or g[i - 1].to[1] != s.frm[1] or g[i - 1].to[2] != s.frm[2]))):
                bad = True; break
        if bad:
            continue
        low = max(rng(s)[0] for s in g[:3]); high = min(rng(s)[1] for s in g[:3])
        if low != c["low"] or high != c["high"]:
            continue
        if any(rng(s)[0] > high or rng(s)[1] < low for s in g[3:]):
            continue
        known = max(s.confirmedAt for s in g)
        for price in (low, high):
            pts = []
            for s in g:
                pts += [s.frm, s.to, s.pr[2], s.pr[3]] if s.pr is not None else [s.frm, s.to]
            pts = [p for p in pts if p[2] == price]
            if pts:
                p = sorted(pts, key=lambda p: -p[0])[0]
                add(p, "confirmed-center", known, c["endIndex"])
    pref = {"confirmed-center": 0, "confirmed-stroke": 1, "confirmed-fractal": 2, "atr-reference": 3}
    levels.sort(key=lambda l: (pref[l["source"]], -(l["index"] or 0)))
    seen = set(); out = []
    for l in levels:
        if l["price"] in seen: continue
        seen.add(l["price"]); out.append(l)
    return out


def estimated(price):
    return dict(price=price, source="atr-reference", estimated=True, time=None, index=None, confirmedAt=None)


def ready_side(side, price, vol, direction, support, resistance, levels):
    buy = side == "long"
    ref = support if buy else resistance
    retest = direction == side and not ref["estimated"] and abs(ref["price"] - price) <= vol * 1.5
    anchor = (support if buy else resistance) if retest else (resistance if buy else support)
    kind = ("pullback" if retest else "breakout") if buy else ("rebound" if retest else "breakdown")
    a = anchor["price"]
    zl = a - vol * .12 if retest else (a + vol * .1 if buy else a - vol * .35)
    zh = a + vol * .12 if retest else (a + vol * .35 if buy else a - vol * .1)
    trig = a if retest else (zl if buy else zh)
    inv = a + (-1 if buy else 1) * vol * (.55 if retest else .45)
    ce = zh if buy else zl
    risk = abs(ce - inv)
    tl = [l for l in levels if (l["price"] > ce + vol * .3 if buy else l["price"] < ce - vol * .3) and abs(l["price"] - ce) <= vol * 8]
    tl.sort(key=lambda l: l["price"] if buy else -l["price"])
    first = tl[0] if tl else estimated(ce + (1 if buy else -1) * max(risk * 1.5, vol))
    second = None
    for l in tl:
        if (l["price"] > first["price"] + vol * .25) if buy else (l["price"] < first["price"] - vol * .25):
            second = l; break
    if second is None:
        second = estimated(max(ce + risk * 2.5, first["price"] + vol) if buy else min(ce - risk * 2.5, first["price"] - vol))
    rule = ("touch-then-close-above" if retest else "close-above") if buy else ("touch-then-close-below" if retest else "close-below")
    return dict(side=side, status="ready", kind=kind, zoneLow=zl, zoneHigh=zh, triggerPrice=trig, invalidationPrice=inv,
                targets=[first, second], anchor=anchor, triggerRule=rule)


def valid_geometry(s):
    if not all(_pos(x) for x in (s["zoneLow"], s["zoneHigh"], s["triggerPrice"], s["invalidationPrice"], s["targets"][0]["price"], s["targets"][1]["price"])):
        return False
    if s["zoneLow"] > s["zoneHigh"] or s["triggerPrice"] < s["zoneLow"] or s["triggerPrice"] > s["zoneHigh"]:
        return False
    t0, t1 = s["targets"][0]["price"], s["targets"][1]["price"]
    if s["side"] == "long":
        return s["invalidationPrice"] < s["zoneLow"] and s["zoneHigh"] < t0 and t0 < t1
    return s["invalidationPrice"] > s["zoneHigh"] and s["zoneLow"] > t0 and t0 > t1


def assess_timeframes(conf, has_higher, as_of, current_direction, current_ready):
    base = dict(status="unavailable", currentDirection=current_direction, higherDirection=None, reason="current-unavailable")
    if not current_ready or as_of is None:
        return base
    if not has_higher:
        return dict(base, reason="no-higher-timeframe")
    if conf is None:
        return dict(base, reason="higher-unavailable")
    if conf["asOf"] != as_of:
        return dict(base, reason="snapshot-mismatch")
    h = conf["higher"]
    if h["status"] != "ready" or h["asOf"] is None or not math.isfinite(h["asOf"]) or h["asOf"] <= 0 or h["bars"] < 35:
        return dict(base, reason="higher-unavailable")
    if h["interval"] != conf.get("expectedInterval", h["interval"]):
        return dict(base, reason="interval-mismatch")
    if h["asOf"] > as_of:
        return dict(base, reason="future-higher")
    cd, hd = current_direction, h["direction"]
    st = "mixed" if cd == "neutral" or hd == "neutral" else "aligned" if cd == hd else "countertrend"
    return dict(base, status=st, higherDirection=hd, reason="ready")


def build_forecast(bars, an, as_of=None, has_higher=True):
    """buildForecast() on a closed prefix. bars: closed tuples; an: core() output (+ optional 'confluence').
    as_of: the structure availability time of the last bar (compared with the confluence snapshot)."""
    res = dict(status="insufficient", mode="insufficient", direction="neutral", reasonCodes=["history-insufficient"], notices=[],
               support=None, resistance=None, long=None, short=None, atr=None, buffer=None, score=an["bias"]["long"])
    if not bars or len(bars) < 14:
        res["notices"].append("short-history"); return res
    price = bars[-1][5]
    atr = atr14_forecast(bars)
    vol = max(price * .002, min(atr, price * .08))
    if not _pos(vol) or not math.isfinite(atr):
        return res
    res["atr"] = atr; res["buffer"] = vol
    if vol != atr:
        res["notices"].append("bounded-volatility")
    levels = confirmed_levels(bars, an)
    near = [l for l in levels if abs(l["price"] - price) >= vol * .15 and abs(l["price"] - price) <= vol * 3]
    below = sorted([l for l in near if l["price"] < price], key=lambda l: -l["price"])
    above = sorted([l for l in near if l["price"] > price], key=lambda l: l["price"])
    support = below[0] if below else estimated(price - vol)
    resistance = above[0] if above else estimated(price + vol)
    res["support"] = support; res["resistance"] = resistance
    res["mode"] = "volatility" if support["estimated"] and resistance["estimated"] else "structure"
    b = an["bias"]
    valid_bias = all(math.isfinite(x) and 0 <= x <= 100 for x in (b["long"], b["short"])) and abs(b["long"] + b["short"] - 100) < .001
    direction = "neutral"; reasons = []
    if res["mode"] != "structure": reasons.append("structure-insufficient")
    elif len(bars) < 35 or not valid_bias: reasons.append("direction-unavailable")
    elif b["long"] >= 60: direction = "long"; reasons.append("bias-long")
    elif b["short"] >= 60: direction = "short"; reasons.append("bias-short")
    else: reasons.append("balanced")
    conf = an.get("confluence")
    ta = assess_timeframes(conf, has_higher, as_of, direction, res["mode"] == "structure" and len(bars) >= 35 and valid_bias)
    if direction != "neutral" and conf is not None and ta["status"] != "unavailable":
        st = conf[direction]["status"]
        if st == "opposed" and ta["status"] == "countertrend":
            direction = "neutral"; reasons.append("confluence-opposed")
        elif st == "aligned" and ta["status"] == "aligned":
            reasons.append("confluence-aligned")
    res["timeframe"] = ta
    lg = ready_side("long", price, vol, direction, support, resistance, levels)
    sh = ready_side("short", price, vol, direction, support, resistance, levels)
    if not valid_geometry(lg) or not valid_geometry(sh):
        return dict(res, mode="insufficient", reasonCodes=["history-insufficient"])
    return dict(res, status="ready", direction=direction, reasonCodes=reasons, long=lg, short=sh)


# ---------------------------------------------------------------- frozen plan: pre-entry confirmation (forecast-validation.ts)
def plan_confirmation(plan, reference_close, later):
    """later: iterable of (high, low, close) of the primary bars after publication, in order (the caller stops it at its own
    window end). Returns (status, k) with k = position in `later` of the confirming bar for status 'triggered'."""
    buy = plan["side"] == "long"
    prev = reference_close; observed = 0
    zl, zh, tp, inv, t1 = plan["zoneLow"], plan["zoneHigh"], plan["triggerPrice"], plan["invalidationPrice"], plan["targets"][0]["price"]
    touch_rule = plan["triggerRule"].startswith("touch-then")
    for k, (h, l, c) in enumerate(later):
        observed += 1
        stopped = l <= inv if buy else h >= inv
        target1 = h >= t1 if buy else l <= t1
        crossed = (prev < tp and c >= tp) if buy else (prev > tp and c <= tp)
        touched = l <= zh if buy else h >= zl
        cond = (touched and (c >= tp if buy else c <= tp)) if touch_rule else crossed
        inside = zl <= c <= zh
        if cond and (stopped or target1): return "ambiguous-confirmation", k
        if stopped: return "invalidated-before-entry", k
        if (cond and not inside) or target1: return "missed-condition", k
        if cond and inside: return "triggered", k
        if observed >= 12: return "expired", k
        prev = c
    return "untriggered", None


# ---------------------------------------------------------------- direction scorecard (direction-scorecard.ts)
DIRECTION_HORIZON = 12


def sdir(end, start):
    return "long" if end > start else "short" if end < start else "neutral"


def scorecard_baseline(closes, k, adjacent):
    """'The prior move continues': sign of close[k] - close[k-12], only if the 13 bars k-12..k are adjacent; else None."""
    if k - DIRECTION_HORIZON < 0:
        return None
    if not all(adjacent(i - 1, i) for i in range(k - DIRECTION_HORIZON + 1, k + 1)):
        return None
    return sdir(closes[k], closes[k - DIRECTION_HORIZON])


def scorecard_outcome(opens, closes, k, first, adjacent, n):
    """Settle a call anchored at bar k: bars first..first+11 (first = first bar starting at or after publication), all adjacent
    from k on. Returns ('matured', outcome, first, end) / ('gap',) / None (not yet)."""
    for i in range(k + 1, n):
        if not adjacent(i - 1, i):
            return ("gap",)
        if i >= first and i - first + 1 == DIRECTION_HORIZON:
            return ("matured", sdir(closes[i], opens[first]), first, i)
    return None


def new_book():
    return dict(matured=0, gap=0, abstained=0, calls=0, hits=0, pairs=0, pairedHits=0, baselineHits=0, separateThrough=-math.inf,
                separatePairs=0, winsOnly=0, lossesOnly=0)


def tally(book, row):
    """row: dict(status, prediction, baseline, outcome, firstTime, endTime)"""
    if row["status"] == "gap":
        book["gap"] += 1; return
    book["matured"] += 1
    if row["prediction"] == "neutral":
        book["abstained"] += 1; return
    book["calls"] += 1
    hit = int(row["prediction"] == row["outcome"]); book["hits"] += hit
    if not row["baseline"] or row["baseline"] == "neutral":
        return
    base = int(row["baseline"] == row["outcome"])
    book["pairs"] += 1; book["pairedHits"] += hit; book["baselineHits"] += base
    if row["firstTime"] <= book["separateThrough"]:
        return
    book["separateThrough"] = row["endTime"]; book["separatePairs"] += 1
    if hit > base: book["winsOnly"] += 1
    if hit < base: book["lossesOnly"] += 1


def paired_direction_interval(book):
    n = book["separatePairs"]
    if n < 30:
        return None

    def bounds(k):
        z = 2.2414; p = k / n; den = 1 + z * z / n
        c = (p + z * z / (2 * n)) / den; r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
        return max(0, c - r), min(1, c + r)
    lw, hw = bounds(book["winsOnly"]); ll, hl = bounds(book["lossesOnly"])
    return ((lw - hl) * 100, (hw - ll) * 100)


# ================================================================= fixture self-test
SELFTEST_NOTES = """Reproduced (TypeScript test -> Python check), all from work/chan-market/tests:
chan.test.ts: upward inclusion; downward inclusion; canFormPen new/old; feature sequence case 1 (confirmedAt 35); case 2 (60);
  one-pen break; symmetric down; stronger same-type fractal revises pen ([[4,12,T],[12,18,T],[18,24,F]], confirmedAt 19);
  unfinished candle cannot change structure / bias / MACD; invalid records keep raw indices; bias sums to 100 and is 50 under 35 bars;
  empty data gives bias 50.
chan-centers.test.ts: all 15 (segments, centers, bootstrap, knowledge time, constituent ranges, left-truncated daily windows).
confluence.test.ts: MACD mixed; MACD weakening / short history; US same-slot volume across DST (needs zoneinfo); CN same-day;
  rolling relative volume; higher availability (35 bars, last = start+34*4h); stale / short higher; all groups must agree.
direction-scorecard.test.ts: registration (ready call, baseline long, duplicate / insufficient / revised price refused);
  12 bars strictly after publication (no hit on zero move); neutral abstention and missing / revised / late gaps; flat baseline
  excluded; same-sample comparison, separate pairs, paired interval null under 30 and inside bounds at 100/50/10, gap baseline null.
forecast.test.ts: nearest confirmed levels and real targets; short rebound; pullback / rebound width; neutral stays neutral;
  current confluence veto and future confluence excluded; cached verdict cannot veto (error / insufficient / wrong interval / future /
  neutral / same side); timeframe aligned / countertrend / mixed; unavailable higher snapshots (7 statuses + 5 mutations); vetoed
  outlook is neutral + countertrend; flat history = volatility references; short history insufficient + invalid candles excluded;
  zero ranges / sub-cent / severe gaps keep ordered geometry and buffer bounds; replay prefix excludes later confirmation and
  provisional stroke; center needs completed segments; complex center ranges; extended center keeps fixed boundaries (and ages out
  after 160 bars); most recent boundary touch; disconnected / wrong direction / broken / future extensions refused.
Not reproduced, and why: chan.test.ts historical calibration (3 tests) and scenario retests (not part of the call or the plan);
  chan-setups.test.ts (watch setups, not the plan); confluence tests 7-9, 13-15 and forecast tests on provider / symbol / adjustment
  identity, live unclosed quotes, China / Eastmoney labels, display copy, regime, availability timestamps and legacy tradePlans
  (feed metadata, live display and the legacy plan chain are not ported); trade-plans.test.ts (legacy plan chain, not used by the
  current forecast or by the workbench's own validation, which says 'legacy tradePlans disabled')."""


def _selftest():
    import datetime as _dt
    ok = []

    def check(name, cond):
        if not cond:
            raise AssertionError(name)
        ok.append(name)

    # ---------------- chan.test.ts
    def bar(i, low, high, close=None):
        close = (low + high) / 2 if close is None else close
        return dict(time=1700000000 + i * 3600, open=close, close=close, low=low, high=high, volume=1000, closed=True)

    def waves(n):
        out = []
        for i in range(n):
            c = 100 + i * .015 + math.sin(i / 7) * 9 + math.sin(i / 29) * 14
            out.append(bar(i, c - 1, c + 1, c))
        return out

    def pens(v):
        return [Line((i * 5, 1700000000 + i * 300, v[i]), ((i + 1) * 5, 1700000000 + (i + 1) * 300, p), "up" if p > v[i] else "down", True, (i + 2) * 5)
                for i, p in enumerate(v[1:])]

    m = merge_inclusions([bar(0, 1, 3), bar(1, 2, 4), bar(2, 1.5, 5), bar(3, 3, 6)])
    check("chan: upward inclusion", [[x[1], x[0]] for x in m] == [[1, 3], [2, 5], [3, 6]] and m[1][2][0] == 2 and m[1][3][0] == 1 and m[1][5] == 2)
    m = merge_inclusions([bar(0, 5, 8), bar(1, 4, 7), bar(2, 3, 8), bar(3, 2, 6)])
    check("chan: downward inclusion", [[x[1], x[0]] for x in m] == [[5, 8], [3, 7], [2, 6]] and m[1][2][0] == 1 and m[1][3][0] == 2)
    a = dict(type="bottom", mergedIndex=1, index=1, price=10); b = dict(type="top", mergedIndex=4, index=5, price=20)
    check("chan: canFormPen", can_form_pen(a, b, "new") and not can_form_pen(a, b, "old") and not can_form_pen(a, dict(b, index=4), "new")
          and not can_form_pen(a, dict(b, mergedIndex=3), "new") and can_form_pen(a, dict(b, mergedIndex=5, index=6), "old")
          and not can_form_pen(a, dict(b, price=9), "new"))
    p = pens([10, 20, 15, 25, 18, 23, 14]); s = build_segments(p)
    check("chan: feature case 1", s[0].confirmed and s[0].frm[2] == 10 and s[0].to[2] == 25 and s[0].confirmedAt > s[0].to[0]
          and len([x for x in build_segments(p[:4]) if x.confirmed]) == 0 and s[0].confirmedAt == 35)
    p = pens([10, 18, 14, 25, 21, 23, 19, 22, 16, 20, 17, 24])
    s = build_segments(p)
    check("chan: feature case 2", len([x for x in build_segments(p[:6]) if x.confirmed]) == 0 and s[0].confirmed and s[0].to[2] == 25 and s[0].confirmedAt == 60)
    check("chan: one-pen break", len([x for x in build_segments(pens([10, 20, 15, 25, 9])) if x.confirmed]) == 0)
    ng = build_segments(pens([40 - x for x in [10, 20, 15, 25, 18, 23, 14]]))
    gp = build_segments(pens([40 - x for x in [10, 18, 14, 25, 21, 23, 19, 22, 16, 20, 17, 24]]))
    check("chan: symmetric", ng[0].direction == "down" and ng[0].to[2] == 15 and ng[0].confirmedAt == 35 and gp[0].direction == "down"
          and gp[0].to[2] == 15 and gp[0].confirmedAt == 60)
    prices = [20, 18, 15, 12, 10, 12, 14, 16, 20, 18, 17, 19, 22, 20, 18, 16, 13, 10, 8, 10, 12, 14, 17, 21, 24, 22, 20]
    an = analyze([bar(i, v - .1, v + .1, v) for i, v in enumerate(prices)])
    check("chan: stronger fractal revises", [[x.frm[0], x.to[0], x.confirmed] for x in an["strokes"]] == [[4, 12, True], [12, 18, True], [18, 24, False]]
          and an["strokes"][0].confirmedAt == 19)
    c = waves(220); base = analyze(c)
    app = analyze(c + [dict(bar(220, 1, 10000, 9999), closed=False)])
    same = (base["fractals"] == app["fractals"] and [repr(x) for x in base["strokes"]] == [repr(x) for x in app["strokes"]]
            and [repr(x) for x in base["segments"]] == [repr(x) for x in app["segments"]] and base["centers"] == app["centers"]
            and base["bias"] == app["bias"] and base["macd"] == app["macd"])
    check("chan: unfinished candle ignored", same)
    c = waves(150); c[20] = dict(c[20], closed=False); c[25] = dict(c[25], high=float("nan")); an = analyze(c)
    good = all(f["time"] == c[f["index"]]["time"] and f["confirmedAt"] > f["index"] for f in an["fractals"])
    good &= all(x.frm[1] == c[x.frm[0]]["time"] and x.to[1] == c[x.to[0]]["time"] and x.confirmedAt >= x.to[0] for x in an["strokes"])
    check("chan: raw indices kept, invalid counted", good and an["invalid"] == 1)
    a4 = analyze(waves(400)); check("chan: bias sums to 100; 50 under 35", a4["bias"]["long"] + a4["bias"]["short"] == 100 and analyze(waves(20))["bias"]["long"] == 50)
    check("chan: empty", analyze([])["bias"]["long"] == 50)

    # ---------------- chan-centers.test.ts
    def lines(values, offset=0):
        return [Line((offset + i * 5, 1700000000 + (offset + i * 5) * 60, values[i]), (offset + (i + 1) * 5, 1700000000 + (offset + (i + 1) * 5) * 60, p),
                     "up" if p > values[i] else "down", True, offset + (i + 2) * 5) for i, p in enumerate(values[1:])]

    def connected(segs):
        return all(segs[i].frm == segs[i - 1].to and segs[i].direction != segs[i - 1].direction for i in range(1, len(segs)))

    def cl(L_, **kw):
        out = []
        for i, x in enumerate(L_):
            d = dict(frm=x.frm, to=x.to, direction=x.direction, confirmed=x.confirmed, confirmedAt=x.confirmedAt, pr=x.pr)
            out.append(d)
        return out

    def mk(d):
        return Line(d["frm"], d["to"], d["direction"], d["confirmed"], d["confirmedAt"], d["pr"])

    vals = [100, 120, 105, 122, 118, 120, 103, 121, 114, 117, 105, 135, 125, 142, 122, 133, 123, 156]
    good = True
    for pts in (vals, [300 - x for x in vals]):
        sg = build_segments(lines(pts))
        good &= connected(sg) and len([x for x in sg if x.confirmed]) == 1 and sg[0].to[0] == 15 and not sg[1].confirmed and sg[1].frm == sg[0].to and sg[1].to[0] == 30
        good &= build_centers(sg) == ([], [])
    check("centers: invalid turn cannot skip endpoint", good)
    vals = [100, 118, 105, 110, 104, 117, 108, 112, 107, 129]; good = True
    for pts in (vals, [300 - x for x in vals]):
        sg = build_segments(lines(pts)); good &= len([x for x in sg if x.confirmed]) == 0 and not sg[0].confirmed and sg[0].to[2] == pts[-1]
    check("centers: endpoint is the directional extreme", good)
    pp = lines([10, 20, 15, 25, 18, 23, 14])
    unf = [mk(dict(d, confirmed=False)) if i == 2 else mk(d) for i, d in enumerate(cl(pp))]
    gap = [mk(d) if i < 3 else mk(dict(d, frm=(d["frm"][0] + 50, d["frm"][1] + 3000, d["frm"][2]), to=(d["to"][0] + 50, d["to"][1] + 3000, d["to"][2]), confirmedAt=d["confirmedAt"] + 50))
           for i, d in enumerate(cl(pp))]
    check("centers: discontinuity / provisional pen", len([x for x in build_segments(unf) if x.confirmed]) == 0 and len([x for x in build_segments(gap) if x.confirmed]) == 0)
    two = lines([10, 30, 20])
    prov = [mk(dict(d, confirmed=False)) if i == 1 else mk(d) for i, d in enumerate(cl(lines([10, 30, 20, 40])))]
    check("centers: three connected segments", len(build_centers(two)[0]) == 0 and len(build_centers(two + lines([18, 28], 50))[0]) == 0
          and len(build_centers(lines([10, 30, 35, 20]))[0]) == 0 and len(build_centers(prov)[0]) == 0)
    bs = lines([10, 30, 20, 40]); good = True
    for ch in ("time", "price"):
        d = cl(bs); f = d[1]["frm"]; d[1]["frm"] = (f[0], f[1] + 1, f[2]) if ch == "time" else (f[0], f[1], f[2] + 1)
        good &= len(build_centers([mk(x) for x in d])[0]) == 0
    check("centers: endpoint identity", good)
    cs, _ = build_centers(lines([10, 30, 20]) + lines([18, 28, 20, 30], 50))
    check("centers: fresh group after a gap", cs == [dict(startIndex=50, endIndex=65, low=20, high=28, status="active")])
    cs, sg_ = build_centers(lines([10, 30, 20, 40, 25, 35, 21, 50]))
    check("centers: extension keeps ZD/ZG", cs == [dict(startIndex=0, endIndex=35, low=20, high=30, status="active")] and len(sg_) == 0)
    good = True
    for rt in (20, 25):
        cs, sg_ = build_centers(lines([0.1, 30, 10, 25, 15, 40, rt])); good &= cs[0]["status"] == "active" and [cs[0]["low"], cs[0]["high"]] == [10, 25] and not sg_
    check("centers: return inside ZG extends", good)
    vals = [1, 30, 10, 25, 15, 40, 30, 50, 35]; r = build_centers(lines(vals))
    mi = build_centers(lines([100 - x for x in vals]))
    wt = build_centers([mk(dict(d, confirmed=False)) if i == 5 else mk(d) for i, d in enumerate(cl(lines(vals[:7])))])
    check("centers: outside return breaks, new group", r[0] == [dict(startIndex=0, endIndex=25, low=10, high=25, status="broken"), dict(startIndex=25, endIndex=40, low=35, high=40, status="active")]
          and r[1][0]["type"] == "third-buy-candidate" and r[1][0]["index"] == 30 and mi[1][0]["type"] == "third-sell-candidate"
          and [[x["low"], x["high"], x["status"]] for x in mi[0]] == [[75, 90, "broken"], [60, 65, "active"]] and wt[0][0]["status"] == "active" and not wt[1])
    prs = [6075.3, 68996.6, 14886, 126126, 57829.4]; ix = [1, 98, 153, 302, 340]; kn = [139, 195, 334, 357]
    sgm = [Line((ix[i], 1700000000 + ix[i] * 604800, prs[i]), (ix[i + 1], 1700000000 + ix[i + 1] * 604800, prs[i + 1]), "up" if prs[i + 1] > prs[i] else "down", i < 3, kn[i]) for i in range(4)]
    check("centers: BTC weekly", build_centers(sgm)[0] == [dict(startIndex=1, endIndex=302, low=14886, high=68996.6, status="active")])
    prs = [2627.88, 1946.8, 2320, 1525.5, 1949.95, 1735, 2216.96, 1593, 2077, 1333, 1935, 1618, 1935, 1616.25, 1794.76, 1555.55, 1749.1, 1634.03, 1777.8]
    ix = [506, 511, 520, 532, 540, 544, 550, 561, 576, 593, 604, 622, 631, 641, 647, 654, 661, 665, 669]; good = True
    for akn in (677, 689):
        kn = [522, 535, 542, 545, 551, 567, 577, 594, 605, 625, 632, 644, 648, 656, 663, 667, 671, akn]
        pn = [Line((ix[i], 1700000000 + ix[i] * 604800, prs[i]), (ix[i + 1], 1700000000 + ix[i + 1] * 604800, prs[i + 1]), "up" if prs[i + 1] > prs[i] else "down", True, kn[i]) for i in range(18)]
        conf = [x for x in build_segments(pn) if x.confirmed]
        good &= [[x.frm[0], x.to[0], x.confirmedAt] for x in conf if x.frm[0] >= 550] == [[550, 593, akn], [593, 631, akn], [631, 654, akn]]
        early = build_segments([x for x in pn if x.confirmedAt <= 663])
        good &= not any(x.confirmed and x.frm[0] == 593 and x.to[0] == 631 for x in early)
        for i, sx in enumerate(conf):
            if i: good &= sx.confirmedAt >= conf[i - 1].confirmedAt
            av = build_segments([x for x in pn if x.confirmedAt <= sx.confirmedAt])
            good &= any(q.confirmed and q.frm[0] == sx.frm[0] and q.to[0] == sx.to[0] and q.confirmedAt == sx.confirmedAt for q in av)
    check("centers: knowledge time of shared turn (Moutai)", good)
    vals = [100, 104, 90, 108, 104, 106, 98, 118, 116, 126, 123, 134, 114, 129, 127, 141, 138, 155, 148, 155, 142, 161, 152, 159, 144, 151]; good = True
    for pts in (vals, [300 - x for x in vals]):
        pn = lines(pts); e = next(x for x in build_segments(pn[:9]) if x.confirmed)
        good &= [e.frm[0], e.to[0], e.confirmedAt] == [15, 30, 50]
        for cnt in range(10, len(pn) + 1):
            f = next(x for x in build_segments(pn[:cnt]) if x.confirmed); good &= repr(f) == repr(e) and f.pr == e.pr
    check("centers: bootstrap picks first knowable turn", good)
    good = True
    for v in ([10, 20, 15, 25], [30, 20, 25, 15]):
        sg = build_segments(lines(v)); good &= len(sg) == 1 and not sg[0].confirmed and sg[0].frm[2] == v[0] and sg[0].to[2] == v[-1] and build_centers(sg) == ([], [])
    check("centers: developing bootstrap segment", good)

    def synthetic_daily(count=800):
        def price(i): return 1000 + 90 * math.sin(i / 65) + 45 * math.sin(i / 14) + 21 * math.sin(i / 3)
        out = []
        for i in range(count):
            o, c_ = price(i - 1), price(i)
            out.append(dict(time=1704067200 + i * 86400, open=o, close=c_, high=max(o, c_) + 2, low=min(o, c_) - 2, volume=100 + i % 31, closed=True))
        return out
    daily = synthetic_daily()
    pn = lines([10, 20, 15, 25, 18, 23, 9, 50, 4]); e = build_segments(pn[:6])[0]; lt = build_segments(pn)[0]
    good = e.confirmed and e.pr == (10, 25, e.frm, e.to) and lt.pr == e.pr
    anl = analyze(daily)
    for sgx in [x for x in anl["segments"] if x.confirmed]:
        vis = next(x for x in analyze(daily[:sgx.confirmedAt + 1])["segments"] if x.confirmed and x.frm[0] == sgx.frm[0] and x.to[0] == sgx.to[0])
        good &= vis.pr == sgx.pr
        pts = [q for x in anl["strokes"] if x.confirmed and x.frm[0] >= sgx.frm[0] and x.to[0] <= sgx.to[0] and x.confirmedAt <= sgx.confirmedAt for q in (x.frm, x.to)]
        good &= sgx.pr[0] == min(q[2] for q in pts) and sgx.pr[1] == max(q[2] for q in pts)
        good &= any(q[0] == sgx.pr[2][0] and q[2] == sgx.pr[0] for q in pts) and any(q[0] == sgx.pr[3][0] and q[2] == sgx.pr[1] for q in pts)
    check("centers: segment ranges from constituent pens only", good)
    g0 = lines([100, 80, 105, 85]); g0[0].pr = (80, 110, g0[0].to, (30, 1700000000 + 30 * 60, 110))
    check("centers: invalid range anchors refused", build_centers(g0) == ([], []))
    good = True
    for mode in ("new", "old"):
        for off in (0, 20, 26, 50, 230, len(daily) - 12):
            cd = daily[off:]; anl = analyze(cd, mode); conf = [x for x in anl["segments"] if x.confirmed]
            good &= connected(anl["segments"])
            for i, sgx in enumerate(conf):
                ins = [q for x in anl["strokes"] if x.frm[0] >= sgx.frm[0] and x.to[0] <= sgx.to[0] for q in (x.frm[2], x.to[2])]
                good &= sgx.to[2] == (max(ins) if sgx.direction == "up" else min(ins))
                if i == 0: good &= sgx.frm[2] == (min(ins) if sgx.direction == "up" else max(ins))
                if i: good &= sgx.confirmedAt >= conf[i - 1].confirmedAt
                vis = analyze(cd[:sgx.confirmedAt + 1], mode)["segments"]
                good &= any(q.confirmed and q.frm[0] == sgx.frm[0] and q.to[0] == sgx.to[0] and q.frm[2] == sgx.frm[2] and q.to[2] == sgx.to[2] for q in vis)
            for cc in anl["centers"]:
                st_ = next((i for i, x in enumerate(conf) if x.frm[0] == cc["startIndex"]), -1); good &= st_ >= 0
                frm3 = conf[st_:st_ + 3]; good &= len(frm3) == 3 and connected(frm3)
                good &= cc["low"] == max(min(x.frm[2], x.to[2]) for x in frm3) and cc["high"] == min(max(x.frm[2], x.to[2]) for x in frm3)
                en = next((i for i, x in enumerate(conf) if x.to[0] == cc["endIndex"]), -1)
                for ex in conf[st_ + 3:en + 1]:
                    good &= min(ex.frm[2], ex.to[2]) <= cc["high"] and max(ex.frm[2], ex.to[2]) >= cc["low"]
            if len(cd) == 12: good &= len(conf) < 3
            if len(conf) < 3: good &= len(anl["centers"]) == 0
            if off == 0: good &= len(anl["centers"]) > 0
    check("centers: causal connected centers on left-truncated daily windows (new/old)", good)

    # ---------------- confluence.test.ts
    st0 = 1767225600
    pts = [(st0 + i * 3600, -2, -2.5, 1) for i in range(40)]
    mc = evaluate_macd_confluence(pts, 100)
    rv = dict(status="ready", ratio=1.5, participation="expanded", priceDirection="long", samples=20)
    rh = dict(interval="4h", status="ready", direction="long", bars=100, asOf=st0)
    rm = dict(status="ready", direction="long", momentum="strengthening")
    asd = assess_confluence_side("long", mc, rv, rh)
    check("confluence: MACD below zero is mixed", mc["status"] == "ready" and mc["direction"] == "neutral" and asd["status"] == "mixed" and asd["codes"][0] == "macd-mixed")
    pts = [(st0 + i * 3600, 2, 1, .5 if i == 39 else 2) for i in range(40)]
    mc = evaluate_macd_confluence(pts, 100)
    check("confluence: MACD weakening; <35 insufficient", mc["direction"] == "long" and mc["momentum"] == "weakening"
          and assess_confluence_side("long", mc, rv, rh)["codes"][0] == "macd-weakening" and evaluate_macd_confluence(pts[-34:], 100)["status"] == "insufficient")
    try:
        from zoneinfo import ZoneInfo
        ny = ZoneInfo("America/New_York")

        def ep(s): return _dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()

        def clock(t):
            d = _dt.datetime.fromtimestamp(t, ny); return d.strftime("%Y-%m-%d"), d.hour * 60 + d.minute
        dates = ["2026-02-23", "2026-02-24", "2026-02-25", "2026-02-26", "2026-02-27"]
        cand = []
        for d in dates:
            cand += [(ep(d + "T14:30:00Z"), 10000), (ep(d + "T15:30:00Z"), 100)]
        cand += [(ep("2026-03-09T13:30:00Z"), 10000), (ep("2026-03-09T14:30:00Z"), 150)]
        lt_ = cand[-1]; cd_, cm_ = clock(lt_[0]); seen = set(); hist = []
        for t, v in cand[:-1]:
            dd, mm = clock(t)
            if dd >= cd_ or mm != cm_ or dd in seen: continue
            seen.add(dd); hist.append(v)
        vv = evaluate_relative_volume(lt_[1], 100, 101, hist, True)
        check("confluence: US same-slot volume across DST", vv["samples"] == 5 and vv["ratio"] == 1.5 and vv["participation"] == "expanded")
        sh = ZoneInfo("Asia/Shanghai"); t0 = ep("2026-02-24T01:30:00Z")
        cl_ = [(t0 + i * 60) for i in range(40)]
        cdd = _dt.datetime.fromtimestamp(cl_[-1], sh).strftime("%Y-%m-%d")
        hist = [1 for t in cl_[:-1] if _dt.datetime.fromtimestamp(t, sh).strftime("%Y-%m-%d") < cdd]
        vv = evaluate_relative_volume(100, 100, 101, hist, True)
        check("confluence: CN same-day cannot fill", vv["status"] == "insufficient" and vv["samples"] == 0 and vv["ratio"] is None)
    except Exception as e:                                                 # zoneinfo / tzdata missing on this machine
        if isinstance(e, AssertionError): raise
        print("SKIP (no tz database here):", e)
    vols = [100] * 20
    vv = evaluate_relative_volume(200, 100, 101, vols, False)
    v0 = evaluate_relative_volume(0, 100, 101, [0] * 20, False)
    v4 = evaluate_relative_volume(200, 100, 101, [0 if i == 4 else 100 for i in range(20)], False)
    check("confluence: rolling relative volume", vv["ratio"] == 2 and vv["samples"] == 20 and v0["status"] == "insufficient" and v4["ratio"] is None)
    times = [st0 + i * 14400 for i in range(40)]; asof = st0 + 35 * 14400
    elig = [t for t in times if t + 14400 <= asof]
    hv = evaluate_higher(len(elig), elig[-1] + 14400, asof, crypto_stale(elig[-1] + 14400, asof, "4h"), lambda: "long", "4h")
    check("confluence: higher availability", hv["status"] == "ready" and hv["bars"] == 35 and elig[-1] == st0 + 34 * 14400 and hv["asOf"] == asof)
    times = [st0 + i * 14400 for i in range(35)]
    a1 = st0 + 40 * 14400; e1 = [t for t in times if t + 14400 <= a1]
    a2 = st0 + 34 * 14400; e2 = [t for t in times if t + 14400 <= a2]
    h1 = evaluate_higher(len(e1), e1[-1] + 14400, a1, crypto_stale(e1[-1] + 14400, a1, "4h"), lambda: (_ for _ in ()).throw(RuntimeError()), "4h")
    h2 = evaluate_higher(len(e2), e2[-1] + 14400, a2, crypto_stale(e2[-1] + 14400, a2, "4h"), lambda: (_ for _ in ()).throw(RuntimeError()), "4h")
    check("confluence: stale / short higher", h1["status"] == "stale" and h2["status"] == "insufficient")
    check("confluence: all groups must agree", assess_confluence_side("long", rm, rv, rh)["status"] == "aligned"
          and assess_confluence_side("long", rm, dict(rv, participation="normal"), rh)["status"] == "mixed"
          and assess_confluence_side("long", rm, rv, dict(rh, direction="short"))["status"] == "mixed"
          and assess_confluence_side("long", dict(rm, direction="short"), rv, dict(rh, direction="short"))["status"] == "opposed"
          and assess_confluence_side("long", rm, rv, dict(rh, status="error"))["status"] == "insufficient")

    # ---------------- forecast.test.ts
    fst = 1735689600

    def candle(i, close=100, low=99, high=101):
        return dict(time=fst + i * 3600, open=close, high=high, low=low, close=close, volume=100, closed=True)

    def flat(n=50, price=100):
        return [candle(i, price, price * .99, price * 1.01) for i in range(n)]

    def fc(cands, an_, as_of=None, has_higher=True):
        bars, _ = valid_closed(cands)
        return build_forecast(bars, an_, as_of, has_higher)

    def structured(lg=70):
        bs = flat(); bs[30] = candle(30, 100, 99, 107); bs[36] = candle(36, 100, 98, 101); bs[37] = candle(37, 100, 99, 102)
        a_ = analyze(bs)
        a_["fractals"] = [dict(index=30, time=bs[30]["time"], price=107, type="top", confirmedAt=32), dict(index=36, time=bs[36]["time"], price=98, type="bottom", confirmedAt=38),
                          dict(index=37, time=bs[37]["time"], price=102, type="top", confirmedAt=39)]
        a_["strokes"] = []; a_["segments"] = []; a_["centers"] = []; a_["bias"] = dict(a_["bias"], long=lg, short=100 - lg)
        return bs, a_

    def geom(s_):
        if not all(_pos(x) for x in (s_["zoneLow"], s_["zoneHigh"], s_["triggerPrice"], s_["invalidationPrice"], s_["targets"][0]["price"], s_["targets"][1]["price"])): return False
        if not (s_["zoneLow"] <= s_["triggerPrice"] <= s_["zoneHigh"]): return False
        if s_["side"] == "long": return s_["invalidationPrice"] < s_["zoneLow"] <= s_["zoneHigh"] < s_["targets"][0]["price"] < s_["targets"][1]["price"]
        return s_["invalidationPrice"] > s_["zoneHigh"] >= s_["zoneLow"] > s_["targets"][0]["price"] > s_["targets"][1]["price"]

    def ready(f):
        return f["status"] == "ready" and geom(f["long"]) and geom(f["short"])

    TA = fst + 50 * 3600  # the structure availability time of the last fixture bar (crypto: bar time + 1 h)
    bs, a_ = structured(); f = fc(bs, a_)
    L_, S_ = f["long"], f["short"]
    check("forecast: nearest confirmed levels, real targets", ready(f) and f["support"]["price"] == 98 and f["resistance"]["price"] == 102 and f["direction"] == "long"
          and L_["kind"] == "pullback" and L_["triggerRule"] == "touch-then-close-above" and L_["zoneHigh"] < 100 and L_["targets"][0]["price"] == 102
          and L_["targets"][1]["price"] == 107 and all(not t["estimated"] and t["source"] == "confirmed-fractal" for t in L_["targets"])
          and S_["kind"] == "breakdown" and S_["triggerRule"] == "close-below" and S_["zoneHigh"] < 100)
    bs, a_ = structured(30); f = fc(bs, a_)
    check("forecast: short rebound above price", ready(f) and f["direction"] == "short" and f["short"]["kind"] == "rebound" and f["short"]["triggerRule"] == "touch-then-close-below"
          and f["short"]["zoneLow"] > 100 and f["long"]["kind"] == "breakout" and f["long"]["zoneLow"] > 100)
    good = True
    for bias in (70, 30):
        bs, a_ = structured(bias); f = fc(bs, a_); pl = f["long"] if bias == 70 else f["short"]
        good &= pl["zoneLow"] < pl["triggerPrice"] < pl["zoneHigh"] and pl["triggerPrice"] == pl["anchor"]["price"]
    check("forecast: retest width", good)

    def conf_obj(asof, hstatus="ready", hdir="long", hbars=50, hasof=None, interval="4h", lst="mixed", sst="mixed"):
        return dict(asOf=asof, higher=dict(interval=interval, status=hstatus, direction=hdir, bars=hbars, asOf=asof - 7200 if hasof is None else hasof),
                    long=dict(status=lst), short=dict(status=sst), expectedInterval="4h")
    bs, a_ = structured(50); a_["confluence"] = conf_obj(TA, lst="aligned"); f = fc(bs, a_, TA)
    check("forecast: neutral stays neutral with aligned auxiliary", ready(f) and f["direction"] == "neutral" and f["reasonCodes"] == ["balanced"]
          and f["support"]["source"] == "confirmed-fractal" and f["resistance"]["source"] == "confirmed-fractal")
    bs, a_ = structured(70); a_["confluence"] = conf_obj(TA, hdir="short", lst="opposed")
    op = fc(bs, a_, TA); a_["confluence"]["asOf"] += 3600; fu = fc(bs, a_, TA)
    check("forecast: current confluence veto; future excluded", op["direction"] == "neutral" and "confluence-opposed" in op["reasonCodes"] and fu["direction"] == "long"
          and "confluence-opposed" not in fu["reasonCodes"])
    good = True
    for hv_ in ("error", "insufficient", "wrong-interval", "future", "neutral", "same-side"):
        bs, a_ = structured(70); c_ = conf_obj(TA, hdir="short", lst="opposed")
        if hv_ in ("error", "insufficient"): c_["higher"]["status"] = hv_
        if hv_ == "wrong-interval": c_["higher"]["interval"] = "1d"
        if hv_ == "future": c_["higher"]["asOf"] = c_["asOf"] + 1
        if hv_ == "neutral": c_["higher"]["direction"] = "neutral"
        if hv_ == "same-side": c_["higher"]["direction"] = "long"
        a_["confluence"] = c_; f = fc(bs, a_, TA); good &= f["direction"] == "long" and "confluence-opposed" not in f["reasonCodes"]
    check("forecast: cached verdict cannot veto (6 cases)", good)
    good = True
    for lg in (70, 30):
        for hd in ("long", "short", "neutral"):
            bs, a_ = structured(lg); plain = fc(bs, a_, TA); a_["confluence"] = conf_obj(TA, hdir=hd); f = fc(bs, a_, TA); cur = "long" if lg == 70 else "short"
            good &= f["direction"] == cur and f["long"] == plain["long"] and f["short"] == plain["short"]
            good &= f["timeframe"]["status"] == ("mixed" if hd == "neutral" else "aligned" if hd == cur else "countertrend") and f["timeframe"]["higherDirection"] == hd
    check("forecast: timeframe aligned / countertrend / mixed", good)
    good = True
    for stt in ("loading", "error", "none", "imported", "insufficient", "stale", "mismatch"):
        bs, a_ = structured(); a_["confluence"] = conf_obj(TA); a_["confluence"]["higher"]["status"] = stt; f = fc(bs, a_, TA)
        good &= f["timeframe"]["status"] == "unavailable" and f["timeframe"]["higherDirection"] is None
    for mut, reason in (("asof", "snapshot-mismatch"), ("future", "future-higher"), ("interval", "interval-mismatch"), ("bars", "higher-unavailable"), ("none", "higher-unavailable")):
        bs, a_ = structured(); c_ = conf_obj(TA)
        if mut == "asof": c_["asOf"] += 3600
        if mut == "future": c_["higher"]["asOf"] = c_["asOf"] + 1
        if mut == "interval": c_["higher"]["interval"] = "1d"
        if mut == "bars": c_["higher"]["bars"] = 34
        if mut == "none": c_["higher"]["asOf"] = None
        a_["confluence"] = c_; f = fc(bs, a_, TA); good &= f["timeframe"]["reason"] == reason and f["timeframe"]["status"] == "unavailable"
    bs, a_ = structured(); a_["confluence"] = conf_obj(TA); f = fc(bs, a_, TA, has_higher=False)
    good &= f["timeframe"]["reason"] == "no-higher-timeframe"
    check("forecast: unavailable higher snapshots", good)
    bs, a_ = structured(70); a_["confluence"] = conf_obj(TA, hdir="short", lst="opposed"); v_ = fc(bs, a_, TA)
    bs, a_ = structured(50); a_["confluence"] = conf_obj(TA, hdir="long"); n_ = fc(bs, a_, TA)
    check("forecast: vetoed outlook neutral + countertrend", v_["direction"] == "neutral" and v_["timeframe"]["status"] == "countertrend"
          and v_["timeframe"]["currentDirection"] == "long" and n_["direction"] == "neutral" and n_["timeframe"]["status"] == "mixed")
    bs = flat(); a_ = analyze(bs); a_["bias"] = dict(a_["bias"], long=90, short=10); f = fc(bs, a_)
    check("forecast: flat history -> volatility references", ready(f) and f["mode"] == "volatility" and f["direction"] == "neutral" and "structure-insufficient" in f["reasonCodes"]
          and all(p_["estimated"] and p_["source"] == "atr-reference" and p_["time"] is None for p_ in [f["support"], f["resistance"]] + f["long"]["targets"] + f["short"]["targets"]))
    good = True
    for bs in ([], flat(13), flat(13) + [dict(candle(13), closed=False)]):
        f = fc(bs, analyze(bs)); good &= f["status"] == "insufficient" and f["direction"] == "neutral" and f["long"] is None
    bs = flat() + [dict(candle(50), high=float("nan")), dict(candle(51), low=-1)]
    bars_, inv_ = valid_closed(bs); f = build_forecast(bars_, analyze(bs)); good &= ready(f) and bars_[-1][1] == candle(49)["time"] and inv_ == 2
    check("forecast: short history; invalid candles excluded", good)
    good = True
    for price in (1e-7, .001, 1, 69000, 1e9):
        for rg in (0, .01, 100):
            bs = [candle(i, price, price * .1 if rg else price, price * (1 + rg)) for i in range(50)]
            f = fc(bs, analyze(bs)); good &= ready(f) and f["buffer"] <= price * .08 and f["buffer"] >= price * .002
    check("forecast: zero ranges / sub-cent / severe gaps", good)
    bs, a_ = structured(); exp = fc(bs, a_)
    a_["fractals"].append(dict(index=48, time=bs[48]["time"], price=100.5, type="top", confirmedAt=53))
    a_["strokes"].append(Line((45, bs[45]["time"], 99), (48, bs[48]["time"], 100.5), "up", False, 49))
    check("forecast: replay prefix excludes later confirmation / provisional stroke", fc(bs, a_) == exp)

    def setbars(vs):
        bs = flat()
        for ix_, pr_ in vs: bs[ix_] = candle(ix_, 100, min(99, pr_), max(101, pr_))
        return bs
    bs = setbars([[10, 96], [15, 104], [20, 98], [25, 106]])

    def P(i, pr_): return (i, bs[i]["time"], pr_)
    segs = [Line(P(10, 96), P(15, 104), "up", True, 30), Line(P(15, 104), P(20, 98), "down", True, 31), Line(P(20, 98), P(25, 106), "up", True, 32)]
    a_ = analyze(bs); a_["fractals"] = []; a_["strokes"] = []; a_["segments"] = segs; a_["centers"] = [dict(startIndex=10, endIndex=25, low=98, high=104, status="active")]
    f = fc(bs, a_); ok1 = ready(f) and f["support"]["source"] == "confirmed-center" and f["support"]["price"] == 98 and f["support"]["index"] == 20 and f["support"]["confirmedAt"] == 32
    a_["segments"] = segs[:2] + [Line(P(20, 98), P(25, 106), "up", False, 32)]
    check("forecast: center needs completed segments", ok1 and fc(bs, a_)["mode"] == "volatility")
    bs = setbars([[10, 100], [12, 104], [15, 96], [20, 106], [25, 98]])
    segs = [Line(P(10, 100), P(15, 96), "down", True, 30, (96, 104, P(15, 96), P(12, 104))), Line(P(15, 96), P(20, 106), "up", True, 31), Line(P(20, 106), P(25, 98), "down", True, 32)]
    a_ = analyze(bs); a_["fractals"] = []; a_["strokes"] = []; a_["segments"] = segs; a_["centers"] = [dict(startIndex=10, endIndex=25, low=98, high=104, status="active")]
    f = fc(bs, a_)
    ok1 = ready(f) and f["resistance"]["source"] == "confirmed-center" and f["resistance"]["price"] == 104 and f["resistance"]["index"] == 12 and f["resistance"]["confirmedAt"] == 32
    fb = [dict(x) for x in bs]; fb[40] = candle(40, 100, 99, 104)
    fut = dict(a_); fut["segments"] = [Line(P(10, 100), P(15, 96), "down", True, 30, (96, 104, P(15, 96), (40, bs[40]["time"], 104)))] + segs[1:]
    mis = dict(a_); mis["segments"] = [Line(P(10, 100), P(15, 96), "down", True, 30, (96, 104, P(15, 96), (12, bs[12]["time"], 103)))] + segs[1:]
    check("forecast: complex center ranges", ok1 and fc(fb, fut)["mode"] == "volatility" and fc(bs, mis)["mode"] == "volatility")

    def extended(retest):
        bs_ = flat(220)
        vx = [[0, 96], [10, 104], [20, 98], [80, 106], [120, 98], [160, 104], [200, 99]] if retest else [[0, 96], [10, 104], [20, 98], [80, 106], [120, 99], [160, 105], [200, 100]]
        for ix_, pr_ in vx: bs_[ix_] = candle(ix_, 100, min(99, pr_), max(101, pr_))
        pp_ = [(ix_, bs_[ix_]["time"], pr_) for ix_, pr_ in vx]
        sg = [Line(pp_[i], pp_[i + 1], "up" if pp_[i + 1][2] > pp_[i][2] else "down", True, pp_[i + 1][0] + 2) for i in range(len(pp_) - 1)]
        a2_ = analyze(bs_); a2_["fractals"] = []; a2_["strokes"] = []; a2_["segments"] = sg; a2_["centers"] = [dict(startIndex=0, endIndex=200, low=98, high=104, status="active")]
        return bs_, a2_
    bs, a_ = extended(False); f = fc(bs, a_)
    older = bs + [dict(candle(220 + i), time=candle(220 + i)["time"]) for i in range(150)]
    check("forecast: extended center keeps fixed boundaries; ages out", ready(f) and f["support"]["source"] == "confirmed-center" and f["support"]["price"] == 98
          and f["support"]["index"] == 20 and f["resistance"]["price"] == 104 and f["resistance"]["index"] == 10 and f["support"]["confirmedAt"] == 202
          and fc(older, a_)["mode"] == "volatility")
    bs, a_ = extended(True); f = fc(bs, a_)
    check("forecast: most recent boundary touch", ready(f) and f["support"]["index"] == 120 and f["resistance"]["index"] == 160)
    bs, a_ = extended(False); good = True
    d1 = dict(a_); d1["segments"] = list(a_["segments"]); s2 = d1["segments"][2]; d1["segments"][2] = Line((21, bs[21]["time"], 99), s2.to, s2.direction, True, s2.confirmedAt)
    good &= fc(bs, d1)["mode"] == "volatility"
    d2 = dict(a_); d2["segments"] = list(a_["segments"]); s1 = d2["segments"][1]; d2["segments"][1] = Line(s1.frm, s1.to, "up", True, s1.confirmedAt)
    good &= fc(bs, d2)["mode"] == "volatility"
    ot = [dict(x) for x in bs]; ot[120] = candle(120, 105, 104, 106); ot[160] = candle(160, 106, 105, 107)
    d3 = dict(a_); sgl = list(a_["segments"])
    sgl[3] = Line(sgl[3].frm, (sgl[3].to[0], sgl[3].to[1], 105), sgl[3].direction, True, sgl[3].confirmedAt)
    sgl[4] = Line((sgl[4].frm[0], sgl[4].frm[1], 105), (sgl[4].to[0], sgl[4].to[1], 106), sgl[4].direction, True, sgl[4].confirmedAt)
    sgl[5] = Line((sgl[5].frm[0], sgl[5].frm[1], 106), sgl[5].to, sgl[5].direction, True, sgl[5].confirmedAt)
    d3["segments"] = sgl; good &= fc(ot, d3)["mode"] == "volatility"
    d4 = dict(a_); sgl = list(a_["segments"]); sgl[-1] = Line(sgl[-1].frm, sgl[-1].to, sgl[-1].direction, True, 230); d4["segments"] = sgl
    good &= fc(bs, d4)["mode"] == "volatility"
    check("forecast: disconnected / wrong direction / broken / future extensions", good)

    # ---------------- direction-scorecard.test.ts (crypto 1h fixture; adjacency = next bar exactly 3600 s later)
    span = 3600; dst = 1767225600

    def data(n):
        return [dict(time=dst + i * span, open=100 + i, close=101 + i, high=102 + i, low=99 + i, volume=1000, closed=True) for i in range(n)]

    def fcast(cands):
        bars, _ = valid_closed(cands); return build_forecast(bars, core(bars), None, False)

    def adj(c):
        return lambda i, j: c[j]["time"] == c[i]["time"] + span

    def register(cands, f, book_last=None, published=None):
        """freeze(): returns observation dict or None"""
        if f["status"] != "ready": return None
        last = cands[-1]
        if book_last is not None and last["time"] <= book_last: return None
        k = len(cands) - 1
        return dict(anchor=last["time"], anchorClose=last["close"], k=k, prediction=f["direction"],
                    baseline=scorecard_baseline([c["close"] for c in cands], k, adj(cands)), published=published if published is not None else last["time"] + span)

    def settle(obs, cands):
        pos = {c["time"]: i for i, c in enumerate(cands)}
        at = pos.get(obs["anchor"])
        if at is None: return dict(status="gap") if cands[0]["time"] > obs["anchor"] else None
        if cands[at]["close"] != obs["anchorClose"]: return dict(status="gap")
        first = next((i for i in range(at + 1, len(cands)) if cands[i]["time"] >= obs["published"]), len(cands))
        r_ = scorecard_outcome([c["open"] for c in cands], [c["close"] for c in cands], at, first, adj(cands), len(cands))
        if r_ is None: return None
        if r_[0] == "gap": return dict(status="gap")
        return dict(status="matured", outcome=r_[1], firstTime=cands[r_[2]]["time"], endTime=cands[r_[3]]["time"])

    d = data(80); f = fcast(d); o = register(d, f)
    check("scorecard: registration", f["status"] == "ready" and o["prediction"] == f["direction"] and o["baseline"] == "long"
          and register(d, f, book_last=o["anchor"]) is None and register(d, dict(f, status="insufficient")) is None)
    o = register(d, dict(f, direction="long"), published=dst + 80 * span + 1)
    nx = data(93); nx[92]["close"] = nx[81]["open"]; nx[92]["low"] = nx[92]["close"]
    r_ = settle(o, nx); bk = new_book(); row = dict(r_, prediction=o["prediction"], baseline=o["baseline"]); tally(bk, row)
    check("scorecard: 12 bars strictly after publication; zero move no hit", settle(o, data(92)) is None and bk["calls"] == 1 and bk["hits"] == 0
          and bk["pairedHits"] == 0 and bk["baselineHits"] == 0 and r_["firstTime"] == nx[81]["time"] and r_["endTime"] == nx[92]["time"])
    o = register(d, dict(f, direction="neutral")); bk = new_book(); tally(bk, dict(settle(o, data(92)), prediction="neutral", baseline=o["baseline"]))
    good = bk["abstained"] == 1 and bk["calls"] == 0 and bk["pairs"] == 0
    for mode in ("missing", "revised", "late"):
        nx = data(94)
        if mode == "missing": del nx[87]
        if mode == "revised": nx[79]["close"] += 1
        if mode == "late": nx = nx[80:]
        bk = new_book(); tally(bk, dict(settle(o, nx), prediction="neutral", baseline=o["baseline"])); good &= bk["gap"] == 1 and bk["matured"] == 0 and bk["hits"] == 0
    check("scorecard: neutral abstains; missing / revised / late are gaps", good)
    d = data(80); d[67] = dict(d[79], time=d[67]["time"]); o = register(d, dict(fcast(d), direction="long"))
    bk = new_book(); tally(bk, dict(settle(o, data(92)), prediction="long", baseline=o["baseline"]))
    check("scorecard: flat baseline excluded", o["baseline"] == "neutral" and bk["hits"] == 1 and bk["pairs"] == 0)
    d = data(80); f = fcast(d); o1 = register(d, dict(f, direction="short")); d2_ = data(81); o2 = register(d2_, dict(fcast(d2_), direction="long"), book_last=o1["anchor"])
    nx = data(93); bk = new_book()
    for ob in (o1, o2):
        tally(bk, dict(settle(ob, nx), prediction=ob["prediction"], baseline=ob["baseline"]))
    lo_, hi_ = paired_direction_interval(dict(bk, separatePairs=100, winsOnly=50, lossesOnly=10))
    un = data(80); del un[75]
    ub = scorecard_baseline([c["close"] for c in un], len(un) - 1, adj(un))
    check("scorecard: same-sample comparison and paired interval", bk["calls"] == 2 and bk["hits"] == 1 and bk["baselineHits"] == 2 and bk["separatePairs"] == 1
          and bk["lossesOnly"] == 1 and bk["winsOnly"] == 0 and paired_direction_interval(bk) is None and 0 < lo_ < 40 and 40 < hi_ <= 100 and ub is None)
    return ok


if __name__ == "__main__":
    names = _selftest()
    print("self-test: %d checks passed" % len(names))
    for n in names:
        print("  ok", n)
    print(SELFTEST_NOTES)
