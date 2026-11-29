"""Charts for the owner's Q1 / Q2 examples (SPX desk s001 and s005, both already answered; nothing from s045-s079).
Colours as on his desk: up candles red, down candles green. Output: q1q2_examples\\s001.png, s005.png."""
import os, sys, json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
AN = os.path.dirname(os.path.abspath(__file__)); IB = os.path.dirname(AN); sys.path.insert(0, AN)
src = open(os.path.join(AN, "candle_shape_copy_v1.py"), encoding="utf8").read(); exec(src.split("# ---- examples")[0])
KS = json.load(open(os.path.join(IB, "paper_bots", "spx_desk_key_LOCAL_ONLY.json"))); OUT = os.path.join(AN, "q1q2_examples"); os.makedirs(OUT, exist_ok=True)
UP, DN = "#e5484d", "#30a46c"
TFS = [("1m", 1, 1, False, 120), ("5m", 5, 3, False, 90), ("15m", 15, 8, False, 90), ("1h", 60, 30, False, 80), ("4h", 240, 60, True, 60), ("D", 390, 200, True, 60)]


def hm(m): return f"{m // 60:02d}:{m % 60:02d}"


def pivots_lo(l, upto):
    return [i for i in range(5, upto) if l[i] == l[i - 5:i + 6].min()]


def draw(ax, B, title, marks=()):
    n = len(B); x = np.arange(n); c = B.c.values
    mid = pd.Series(c).rolling(20).mean().values; sd = pd.Series(c).rolling(20).std(ddof=0).values
    for i, r in enumerate(B.itertuples()):
        col = UP if r.c >= r.o else DN
        ax.plot([i, i], [r.l, r.h], color=col, lw=0.8)
        ax.add_patch(plt.Rectangle((i - 0.35, min(r.o, r.c)), 0.7, max(abs(r.c - r.o), 1e-6), color=col))
    ax.plot(x, mid, color="#9aa0a6", lw=1); ax.plot(x, mid + 2 * sd, color="#d4a72c", lw=0.9); ax.plot(x, mid - 2 * sd, color="#3b82f6", lw=0.9)
    for y, lab, col, ls in marks:
        ax.axhline(y, color=col, ls=ls, lw=1.2); ax.text(1, y, " " + lab, color=col, fontsize=8, va="bottom")
    bp = (c[-1] - mid[-1]) / max(2 * sd[-1], 1e-9)
    ax.set_title(f"{title}   band position {bp:+.2f}", fontsize=10, loc="left")
    ax.set_xlim(-1, n + 1); ax.tick_params(labelsize=7); ax.set_facecolor("#fbfbfb")
    if "m" in B.columns and title.startswith(("1m", "5m", "15m")):
        ticks = np.linspace(0, n - 1, 5).astype(int); ax.set_xticks(ticks); ax.set_xticklabels([hm(int(B.m.values[k])) for k in ticks])
    else: ax.set_xticks([])


def chart(mid_, header, extra):
    d, t = KS[mid_]["date"], KS[mid_]["t"]
    fig, axs = plt.subplots(3, 2, figsize=(11, 12)); fig.suptitle(header + "\nBand position: 0 = middle line, +1 = upper band, -1 = lower band. Up candles red, down green (as on your desk).", fontsize=10, x=0.01, ha="left")
    for ax, (tag, w, nd, fm, n) in zip(axs.ravel(), TFS):
        B = bars(d, t, w, nd, fm).iloc[-n:].reset_index(drop=True)
        draw(ax, B, f"{tag}" + (" (today so far)" if fm else "") + (f"  - now {hm(t)}" if tag == "1m" else ""), extra.get(tag, ()))
    fig.tight_layout(rect=(0, 0, 1, 0.97)); p = os.path.join(OUT, f"{mid_}.png"); fig.savefig(p, dpi=110); plt.close(fig); return p


# s001: "trend unclear"
p1 = chart("s001", "Moment 2 (your call: HOLD) - note: \"trend unclear, not near high in 1m, 15m no broken high, same hourly\"", {})

# s005: which low? his 13:08 1m low vs the bot's "most recent swing low"
d, t = KS["s005"]["date"], KS["s005"]["t"]; T = BY[d]
low1308 = float(T[T.m == 13 * 60 + 8].l.iloc[0])
B1 = bars(d, t, 1, 1, False).iloc[-100:].reset_index(drop=True); pl = pivots_lo(B1.l.values, len(B1) - 5); bot1 = float(B1.l.values[pl[-1]]); bot1_m = int(B1.m.values[pl[-1]])
B15 = bars(d, t, 15, 8, False).iloc[-100:].reset_index(drop=True); pl15 = pivots_lo(B15.l.values, len(B15) - 5); bot15 = float(B15.l.values[pl15[-1]])
day_lo = float(T[T.m < t].l.min())
extra = {"1m": [(low1308, "your 13:08 low (= today's low so far)", "#7c3aed", "-"), (bot1, f"bot's 'recent swing low' ({hm(bot1_m)})", "#111111", "--")],
         "15m": [(bot15, "bot's 'recent swing low'", "#111111", "--"), (day_lo, "today's low (13:08)", "#7c3aed", "-")]}
p2 = chart("s005", "Moment 6 (your call: HOLD) - note: \"15m has not broken previous low yet, acting as support... 1m not broken the 1m low 13:08\"", extra)
print(p1, p2, "| 13:08 low", low1308, "| bot 1m swing low", bot1, "at", hm(bot1_m), "| bot 15m swing low", bot15, "| today's low", day_lo, "| last 1m close", float(B1.c.values[-1]))
