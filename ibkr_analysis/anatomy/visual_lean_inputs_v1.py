"""Quiet Instruments: one specimen per lean input (VISUAL_2026-11-26_lean-inputs_philosophy.md). Laptop:
py -3.14 -I -X utf8 visual_lean_inputs_v1.py <profile json> <fonts dir> <out png>"""
import json, math, sys
from PIL import Image, ImageDraw, ImageFont

JS, FD, OUTP = sys.argv[1:4]; D = json.load(open(JS, encoding="utf-8"))
S = 2                                                     # supersampling factor
W, H = 3000 * S, 4000 * S
PAPER, INK, GREY, FAINT, UP, DOWN = (243, 239, 230), (35, 33, 30), (150, 144, 134), (214, 208, 196), (43, 110, 103), (176, 74, 51)
F = lambda name, px: ImageFont.truetype(f"{FD}/{name}", px * S)  # noqa: E731
f_title, f_sub, f_name, f_unit, f_lab, f_tiny, f_leg = (F("InstrumentSerif-Regular.ttf", 74), F("GeistMono-Regular.ttf", 21), F("InstrumentSans-Regular.ttf", 33),
                                                        F("GeistMono-Regular.ttf", 18), F("GeistMono-Regular.ttf", 19), F("GeistMono-Regular.ttf", 16), F("InstrumentSans-Regular.ttf", 23))
img = Image.new("RGB", (W, H), PAPER); dr = ImageDraw.Draw(img)
M = 190 * S; HZ = [("15m", "15 min"), ("60m", "60 min"), ("close", "close")]
SC = {}
for k, _ in HZ:                                           # one scale per horizon, shared by all specimens
    v = sorted(abs(b[f"mean_{k}"]) for i in D["inputs"] for b in i["bins"] if b[f"mean_{k}"] == b[f"mean_{k}"])
    SC[k] = v[int(0.98 * (len(v) - 1))]


def text(xy, s, font, fill=INK, anchor="la"):
    dr.text(xy, s, font=font, fill=fill, anchor=anchor)


def hline(x0, x1, y, col=FAINT, w=1):
    dr.line([(x0, y), (x1, y)], fill=col, width=w * S)


def dot(cx, cy, r, fill=None, outline=None, w=1):
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=outline, width=w * S)


# ---- title block
text((M, M), "Quiet Instruments", f_title)
text((M, M + 108 * S), f"SPY  ·  sixteen inputs  ·  {D['rows']:,} decision points on {D['days']:,} days  ·  2016 – 2023", f_sub, GREY)
for (x, y) in ((W - M, M + 18 * S), (W - M, M + 108 * S)):        # register marks
    dr.line([(x - 18 * S, y), (x + 0, y)], fill=INK, width=1 * S); dr.line([(x - 9 * S, y - 9 * S), (x - 9 * S, y + 9 * S)], fill=INK, width=1 * S)
hline(M, W - M, M + 170 * S, INK)
# ---- grid
top, bot = M + 230 * S, H - M - 430 * S; cols, rows, gx, gy = 4, 4, 64 * S, 70 * S
cw = (W - 2 * M - (cols - 1) * gx) / cols; ch = (bot - top - (rows - 1) * gy) / rows
RMAX = 18 * S; RU0, RU1 = 0.46, 0.56
for n, inp in enumerate(D["inputs"]):
    x0 = M + (n % cols) * (cw + gx); y0 = top + (n // cols) * (ch + gy)
    text((x0, y0), inp["name"], f_name)
    text((x0 + cw, y0 + 8 * S), inp["unit"], f_unit, GREY, "ra")
    hline(x0, x0 + cw, y0 + 54 * S, FAINT)
    bins = inp["bins"]; nb = len(bins); ax0, ax1 = x0 + 104 * S, x0 + cw - 192 * S; rx0, rx1 = x0 + cw - 150 * S, x0 + cw
    for r_, (k, lab) in enumerate(HZ):
        cy = y0 + (150 + r_ * 172) * S
        text((x0, cy), lab, f_lab, GREY, "lm")
        hline(ax0 - 10 * S, ax1 + 10 * S, cy, FAINT)
        for j, b in enumerate(bins):
            cx = ax0 + (ax1 - ax0) * (j / (nb - 1) if nb > 1 else 0.5); v = b[f"mean_{k}"]
            if v != v:
                continue
            r = RMAX * math.sqrt(min(abs(v) / SC[k], 1.0))
            if r < 2.2 * S:
                dot(cx, cy, 1.6 * S, fill=GREY)
            else:
                dot(cx, cy, r, fill=UP if v > 0 else DOWN)
        # ruler: stand-alone direction score, 0.46 .. 0.56; centre tick at 0.50
        hline(rx0, rx1, cy, GREY)
        xm = rx0 + (rx1 - rx0) * (0.50 - RU0) / (RU1 - RU0); dr.line([(xm, cy - 11 * S), (xm, cy + 11 * S)], fill=INK, width=1 * S)
        for t in (0.48, 0.52, 0.54):
            xt = rx0 + (rx1 - rx0) * (t - RU0) / (RU1 - RU0); dr.line([(xt, cy - 4 * S), (xt, cy + 4 * S)], fill=GREY, width=1 * S)
        a1, a2 = inp["auc"].get(f"{k}|2016-19"), inp["auc"].get(f"{k}|2020-23")
        if a1 is not None and a2 is not None:
            p1 = rx0 + (rx1 - rx0) * (min(max(a1, RU0), RU1) - RU0) / (RU1 - RU0); p2 = rx0 + (rx1 - rx0) * (min(max(a2, RU0), RU1) - RU0) / (RU1 - RU0)
            dr.line([(p1, cy - 17 * S), (p2, cy - 17 * S)], fill=GREY, width=1 * S)
            dot(p1, cy - 17 * S, 5.5 * S, fill=PAPER, outline=INK, w=2); dot(p2, cy - 17 * S, 5.5 * S, fill=INK)
    yb = y0 + (150 + 2 * 172 + 58) * S
    if inp["unit"] == "state":
        for j, b in enumerate(bins):
            cx = ax0 + (ax1 - ax0) * (j / (nb - 1) if nb > 1 else 0.5); text((cx, yb), b["label"], f_tiny, GREY, "ma")
    else:
        text((ax0, yb), "low", f_tiny, GREY, "ma"); text((ax1, yb), "high", f_tiny, GREY, "ma")
    text((rx0 + (rx1 - rx0) * (0.50 - RU0) / (RU1 - RU0), yb), "0.50", f_tiny, GREY, "ma")
# ---- legend
ly = H - M - 330 * S; hline(M, W - M, ly - 40 * S, INK)
lx = M; cy = ly + 34 * S
for j, (v, c) in enumerate([(0.15, UP), (0.45, UP), (0.9, UP), (0.0, None), (0.5, DOWN), (1.0, DOWN)]):
    cx = lx + j * 46 * S
    if c is None:
        dot(cx, cy, 1.6 * S, fill=GREY)
    else:
        dot(cx, cy, RMAX * math.sqrt(v), fill=c)
text((lx, cy + 46 * S), "Average SPY move after the reading, for each tenth of the input's range,", f_leg)
text((lx, cy + 82 * S), "low on the left, high on the right.  Sea-green: up.  Vermilion: down.", f_leg)
text((lx, cy + 118 * S), "Dot area grows with the move; one scale per row across all sixteen.", f_leg, GREY)
lx2 = M + (W - 2 * M) * 0.56; rx0, rx1 = lx2, lx2 + 260 * S
hline(rx0, rx1, cy, GREY); xm = rx0 + (rx1 - rx0) * 0.4; dr.line([(xm, cy - 11 * S), (xm, cy + 11 * S)], fill=INK, width=1 * S)
p1, p2 = rx0 + (rx1 - rx0) * 0.25, rx0 + (rx1 - rx0) * 0.62
dr.line([(p1, cy - 17 * S), (p2, cy - 17 * S)], fill=GREY, width=1 * S); dot(p1, cy - 17 * S, 5.5 * S, fill=PAPER, outline=INK, w=2); dot(p2, cy - 17 * S, 5.5 * S, fill=INK)
text((lx2, cy + 46 * S), "Stand-alone direction score, 0.46 to 0.56.  Centre line 0.50 = a coin flip.", f_leg)
text((lx2, cy + 82 * S), "Open mark 2016-19, filled mark 2020-23.  A long line = it changed.", f_leg)
text((lx2, cy + 118 * S), "The owner's bar for a money test is 0.60, beyond the right edge.", f_leg, GREY)
text((W - M, H - M), "descriptive · nothing fitted · one decision every five minutes, 10:00 – 15:00", f_tiny, GREY, "rs")
text((M, H - M), "plate 1 / 1", f_tiny, GREY, "ls")
img = img.resize((W // S, H // S), Image.LANCZOS); img.save(OUTP, optimize=True); print("saved", OUTP)
