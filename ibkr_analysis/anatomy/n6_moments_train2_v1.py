#!/usr/bin/env python3
"""Plan N6, the frozen model's strategy in plain words, and chart moments (`n6_moments_train2_v1.py`). Descriptive only.
Uses SPY 10 Jan 2022 - 19 Nov 2025 (all already seen); no reserved period; nothing fitted except a small description tree.
  1. Scores every SPY decision of those years with the frozen model, marks the moments that clear the entry bar (top 2% of the
     previous 60 sessions, call target or put target), and fits a depth-3 description tree to those marks: the rules it uses.
  2. How often the gate entries are a push WITH the move (candle, band position and RSI all on the side of the trade).
  3. An HTML page with 5-minute candle charts of the six best and six worst gate trades (before cost), the within-day 100-minute
     band the model reads, entry and exit marked, and the model's main readings at entry. Written to n6_out/n6_moments_v1.html."""
import json, os, pickle, sys
import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier, export_text

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H
import n6_inputs_lib as L

P = lambda *a: print(*a, flush=True)  # noqa: E731
D = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); Z = np.load(os.path.join(HERE, "ag_n6_inputs.npz"))
dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); sym = D["dec_sym"].astype(int); H.refuse(dt, "N6 moments")
X1 = Z["X1"].astype(np.float64); NAMES = list(L.STAGE1)
PRM = pickle.load(open(os.path.join(HERE, "n6_out", "frozen_v1", "params.pkl"), "rb")); S1 = PRM["stage1"]
C_ = {"C1": 0, "C2": 1, "C3": 2, "C4": 3, "C5": 4, "C6": 5, "C7": 6, "C8": 7}; M_ = {"M1": 8, "M2": 9, "M3": 10, "M4": 11, "M5": 12, "M6": 13}
PAIRS = [tuple(x) for x in PRM["pairs"]]; ST = S1["standardise"]; KN = S1["knots"]


def z(a, k): mu, sd = ST[k]; ok = sd > 1e-9; return np.where(ok, (a - mu) / np.where(ok, sd, 1.0), 0.0)


def predict_units(X):
    s = np.searchsorted(S1["q6"], X[:, 19]).astype(np.float64) - 1.0
    Bz = {j: z(np.column_stack([X[:, j]] + [np.maximum(X[:, j] - k, 0.0) for k in KN[j]]), ("b", j)) for j in range(14)}
    blocks = [np.column_stack([Bz[j] for j in range(14)] + [z(np.column_stack([(s == -1.0).astype(float), (s == 1.0).astype(float)]), "s6")])]
    zr = z(X[:, :14], "raw"); md = z(np.column_stack([X[:, 14], X[:, 15], X[:, 16], X[:, 17], X[:, 18], s]), "mods")
    for i, (ch, c, m) in enumerate(PAIRS): blocks.append(z(np.column_stack([Bz[C_[c]][:, a] * Bz[M_[m]][:, k] for a in range(4) for k in range(4)]), ("t", i)))
    for i, (ch, c, m) in enumerate(PAIRS):
        pp = z(np.column_stack([zr[:, C_[c]] * zr[:, M_[m]], np.abs(zr[:, C_[c]]) * zr[:, M_[m]]]), ("p", i))
        blocks.append(z(np.column_stack([pp[:, a] * md[:, k] for a in range(2) for k in range(6)]), ("m", i)))
    return np.column_stack(blocks) @ S1["beta"] + S1["intercept"]


rows = np.where((sym == 0) & (dt >= 20220110) & (dt <= 20251119))[0]; rows = rows[np.lexsort((tm[rows], dt[rows]))]
pu = np.vstack([predict_units(X1[rows[i:i + 20000]]) for i in range(0, len(rows), 20000)])[:, [1, 5]]
su = pu.max(axis=1); side = np.where(pu[:, 0] >= pu[:, 1], 1, 2); d = dt[rows]; days = np.unique(d); byday = {x: np.where(d == x)[0] for x in days}
fire = np.zeros(len(rows), int)
for i, x in enumerate(days):
    if i < 20: continue
    thr = float(np.quantile(np.concatenate([su[byday[y]] for y in days[max(0, i - 60):i]]), 0.98)); j = byday[x]
    ok = (su[j] >= thr) & (su[j] > 0); fire[j[ok]] = side[j[ok]]
PLAIN = {"c_body5m": "5-min candle body", "c_body_persist3": "last 3 one-min bodies", "c_wick_asym": "tail balance (lower minus upper)", "c_range_exp3": "bar size vs normal",
         "c_up_prog15": "new highs vs prior 15 min", "c_dn_prog15": "new lows vs prior 15 min", "c_mid_min4": "lowest stretch from 1-min middle line", "c_mid_max4": "highest stretch from 1-min middle line",
         "m_b1_pos": "1-min band position", "m_b5_pos": "5-min band position", "m_b15_pos": "15-min band position", "m_slp5": "5-min middle-line slope", "m_accel3_10": "acceleration", "m_rsi6_5m": "5-min RSI",
         "s_vol_tod5m": "volume vs same minute of past days", "s_bw5_r": "band width vs normal", "s_dist_sup15": "room down to support", "s_dist_res15": "room up to resistance", "s_frac_day": "time of day", "s_htf_raw": "daily and 4-hour side"}
XX = X1[rows]; pct = {}
for j, nm in enumerate(NAMES): pct[nm] = np.sort(XX[:, j])
def pc(nm, v): return 100.0 * np.searchsorted(pct[nm], v, side="right") / len(pct[nm])
Xp = np.column_stack([pc(nm, XX[:, j]) for j, nm in enumerate(NAMES)])                 # percentiles: rules read as "top 10%" etc.
tree = DecisionTreeClassifier(max_depth=3, min_samples_leaf=300, class_weight="balanced", random_state=0).fit(Xp, fire)
pred = tree.predict(Xp); out = {"moments": int(len(rows)), "fires": {"call": int((fire == 1).sum()), "put": int((fire == 2).sum())}}
for k, nm in ((1, "call"), (2, "put")):
    hit = (pred == k) & (fire == k); out["tree_" + nm] = {"captured_pct": round(100 * float(hit.sum() / max((fire == k).sum(), 1)), 1), "precision_pct": round(100 * float(hit.sum() / max((pred == k).sum(), 1)), 1)}
rules = export_text(tree, feature_names=[PLAIN[n] + " (percentile)" for n in NAMES], decimals=0, class_names=["no trade", "CALL", "PUT"])
out["tree_rules"] = rules; P("== description tree of the frozen model's entries (inputs as percentiles of all SPY moments, 2022 - Nov 2025)"); P(rules); P(json.dumps({k: v for k, v in out.items() if k != "tree_rules"}))

# 2. how often a gate entry is a push WITH the move
T = pd.read_csv(os.path.join(HERE, "n6_out", "n6_gate_trades_v1.csv")); key = pd.Series(np.arange(len(dt)), index=pd.MultiIndex.from_arrays([sym, dt, tm]))
ti = key.reindex(pd.MultiIndex.from_arrays([np.zeros(len(T), int), T["date"], T["tm"]])).to_numpy().astype(np.int64)
T["entm"] = D["dec_entm"].astype(np.int64)[ti]; T["exm"] = D["Y_exm"].astype(np.int64)[ti, T["action"].to_numpy()]; sg = np.where(T["action"] == 1, 1.0, -1.0)
Xt = X1[ti]; J = {n: i for i, n in enumerate(NAMES)}
withp = (sg * Xt[:, J["c_body5m"]] > 0) & (sg * Xt[:, J["m_b5_pos"]] > 0) & (sg * Xt[:, J["m_rsi6_5m"]] > 0)
strong = withp & (np.abs(Xt[:, J["m_b5_pos"]]) >= 1.0) & (np.abs(Xt[:, J["m_rsi6_5m"]]) >= 0.6)
net = T["result_c"].to_numpy() - 9.0
out["push_with"] = {"share_pct": round(100 * float(withp.mean()), 1), "after_cost_c": round(float(net[withp].mean()), 1), "strong_share_pct": round(100 * float(strong.mean()), 1), "strong_after_cost_c": round(float(net[strong].mean()), 1),
                    "against_share_pct": round(100 * float((~withp).mean()), 1), "against_after_cost_c": round(float(net[~withp].mean()), 1)}
P("== push WITH the move at entry (5-min candle, 5-min band position and 5-min RSI all on the trade's side): %s" % out["push_with"])

# 3. chart page
RP = pd.read_csv(os.path.join(HERE, "n6_out", "n6_option_reprice_trades_v1.csv")); opt = dict(zip(zip(RP["date"], RP["tm"]), RP.get("A_ret", pd.Series(np.nan, index=RP.index))))
bars = L.load_rth("SPY"); bars["di"] = L.date_int(bars["date"])
pick = list(T.sort_values("result_c", ascending=False).index[:6]) + list(T.sort_values("result_c").index[:6])


def svg_chart(day, r):
    b = bars[bars["di"] == day].reset_index(drop=True); c = b["close"].to_numpy(float)
    ma = pd.Series(c).rolling(100, min_periods=10).mean().to_numpy(); sd = pd.Series(c).rolling(100, min_periods=10).std(ddof=0).to_numpy()
    b["ma"] = ma; b["up"] = ma + 2 * sd; b["dn"] = ma - 2 * sd; b["g"] = (b["m"] - 571) // 5
    lo_m = max(571, int(r["entm"]) - 90); hi_m = min(960, int(r["exm"]) + 30); w = b[(b["m"] >= lo_m) & (b["m"] <= hi_m)]
    k = w.groupby("g").agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), m=("m", "last"), ma=("ma", "last"), up=("up", "last"), dn=("dn", "last")).reset_index(drop=True)
    W, Hh, padl, padr, padt, padb = 360.0, 190.0, 6.0, 44.0, 10.0, 20.0; n = len(k); cw = (W - padl - padr) / max(n, 1)
    ylo = float(np.nanmin([k["l"].min(), np.nanmin(k["dn"])])); yhi = float(np.nanmax([k["h"].max(), np.nanmax(k["up"])])); yr = max(yhi - ylo, 1e-6)
    Y = lambda v: padt + (yhi - v) / yr * (Hh - padt - padb)  # noqa: E731
    X = lambda mm: padl + ((mm - lo_m) / 5.0) * cw  # noqa: E731
    s = ['<svg viewBox="0 0 %d %d" width="100%%" role="img" aria-label="5-minute candles around the trade">' % (W, Hh)]
    for lab in ("up", "ma", "dn"):
        pts = " ".join("%.1f,%.1f" % (padl + (i + 0.5) * cw, Y(v)) for i, v in enumerate(k[lab]) if v == v)
        s.append('<polyline points="%s" fill="none" stroke="var(--band)" stroke-width="%s" %s/>' % (pts, "1" if lab == "ma" else "0.8", "" if lab == "ma" else 'stroke-dasharray="3 3"'))
    for i, q in k.iterrows():
        x = padl + i * cw; up = q["c"] >= q["o"]; col = "var(--up)" if up else "var(--dn)"
        s.append('<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="%s" stroke-width="1"/>' % (x + cw / 2, x + cw / 2, Y(q["h"]), Y(q["l"]), col))
        y0, y1 = sorted((Y(q["o"]), Y(q["c"]))); s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" rx="1"/>' % (x + cw * 0.18, y0, cw * 0.64, max(y1 - y0, 0.8), col))
    pin = float(bars[(bars["di"] == day) & (bars["m"] == r["entm"])]["close"].iloc[0]); pout = float(bars[(bars["di"] == day) & (bars["m"] == r["exm"])]["close"].iloc[0])
    for mm, pr, lab in ((r["entm"], pin, "in"), (r["exm"], pout, "out")):
        x = X(mm); s.append('<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="var(--mark)" stroke-width="1" stroke-dasharray="2 2"/>' % (x, x, padt, Hh - padb))
        s.append('<circle cx="%.1f" cy="%.1f" r="3.2" fill="var(--mark)"/>' % (x, Y(pr))); s.append('<text x="%.1f" y="%.1f" class="lab" text-anchor="middle">%s</text>' % (x, Hh - 6, lab))
    for v in (yhi, (yhi + ylo) / 2, ylo): s.append('<text x="%.1f" y="%.1f" class="ax">%.2f</text>' % (W - padr + 4, Y(v) + 4, v))
    s.append('<text x="%.1f" y="%.1f" class="ax">%s</text>' % (padl, Hh - 6, "%d:%02d" % (lo_m // 60, lo_m % 60)))
    s.append("</svg>"); return "".join(s)


cards = []
for n_i, ix in enumerate(pick):
    r = T.loc[ix]; i = int(ti[ix]); x = X1[i]; side_w = "CALL" if r["action"] == 1 else "PUT"; hm = lambda mm: "%d:%02d" % (int(mm) // 60, int(mm) % 60)  # noqa: E731
    dts = pd.to_datetime(str(int(r["date"]))).strftime("%a %d %b %Y"); o = opt.get((int(r["date"]), int(r["tm"])), np.nan)
    reads = [("5-min RSI", pc("m_rsi6_5m", x[J["m_rsi6_5m"]])), ("5-min band position", pc("m_b5_pos", x[J["m_b5_pos"]])), ("5-min candle body", pc("c_body5m", x[J["c_body5m"]])),
             ("new highs vs prior 15 min", pc("c_up_prog15", x[J["c_up_prog15"]])), ("new lows vs prior 15 min", pc("c_dn_prog15", x[J["c_dn_prog15"]])), ("volume vs normal", pc("s_vol_tod5m", x[J["s_vol_tod5m"]]))]
    rd = "".join("<li>%s: <b>%d</b>th percentile</li>" % (a, round(v)) for a, v in reads)
    grp = "Best" if n_i < 6 else "Worst"
    cards.append('<section class="card"><div class="tag %s">%s %d</div><h3>%s &middot; %s &middot; %s to %s (%d min)</h3><p class="res">SPY move for the trade: <b>%+.0f cents</b> before cost &middot; as an option: <b>%s</b></p>%s<ul>%s</ul></section>'
                 % (grp.lower(), grp, (n_i % 6) + 1, dts, side_w, hm(r["entm"]), hm(r["exm"]), int(r["exm"] - r["entm"]), r["result_c"], ("%+.0f%% of premium" % o) if o == o else "not priced", svg_chart(int(r["date"]), r), rd))
pw = out["push_with"]; tc = out["tree_call"]; tp = out["tree_put"]
html = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>N6 trade moments</title>
<style>
:root{--bg:#fbfaf7;--fg:#24231f;--mut:#6b6a64;--card:#fff;--line:#e3e1da;--up:#1d9e75;--dn:#d85a30;--band:#9a988f;--mark:#534ab7}
@media (prefers-color-scheme:dark){:root{--bg:#1c1c1a;--fg:#ecebe6;--mut:#a3a29b;--card:#262624;--line:#3a3a37;--up:#5dcaa5;--dn:#f0997b;--band:#888780;--mark:#afa9ec}}
body{margin:0;padding:16px;background:var(--bg);color:var(--fg);font:15px/1.55 system-ui,-apple-system,sans-serif}h1{font-size:20px;font-weight:500;margin:4px 0 8px}h2{font-size:17px;font-weight:500;margin:22px 0 6px}
h3{font-size:14px;font-weight:500;margin:6px 0 2px}.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px;margin:12px 0}.res{margin:2px 0 6px;color:var(--mut);font-size:13px}
ul{margin:6px 0 0;padding-left:18px;font-size:13px;color:var(--mut)}.tag{display:inline-block;font-size:12px;padding:1px 8px;border-radius:10px}.best{background:#e1f5ee;color:#085041}.worst{background:#faece7;color:#712b13}
@media (prefers-color-scheme:dark){.best{background:#085041;color:#e1f5ee}.worst{background:#712b13;color:#faece7}}
.ax,.lab{font-size:10px;fill:var(--mut)}p{margin:6px 0}.note{font-size:13px;color:var(--mut)}
</style></head><body>
<h1>What the frozen model trades</h1>
<p class="note">SPY 2022 to 19 Nov 2025, already-seen years. Description only: nothing here changes the frozen model.</p>
<h2>The strategy in one line</h2>
<p><b>Ride a short, strong push at the edge of the bands.</b> When the 5-minute candle and the last few 1-minute candles drive hard one way, price is at the top (or bottom) of the 1-, 5- and 15-minute bands, the 5-minute RSI is extreme and volume is above normal, it buys the call (or put) at the next minute's close, expecting a little more.</p>
<p><b>Exit (the "target" style):</b> take profit at about one 15-minute range in the trade's favour (less if a wall is close); stop when two closes break the low of the last 15 bars (high, for a put) by a margin; a time stop after 20 minutes if it has gone nowhere and price is back through the 100-minute middle line; flat by 15:54. Median hold 23 minutes.</p>
<p>%.0f%% of its 907 gate trades were a push <i>with</i> the move on all three of candle, band and RSI (after cost %+.1f cents a trade); the other %.0f%% made %+.1f.</p>
<h2>Its entry rules, as a small tree</h2>
<p class="note">A depth-3 tree fitted to the moments the model chose (inputs as percentiles of all SPY moments). It captures %.0f%% of its call entries and %.0f%% of its put entries; precision %.0f%% and %.0f%%, so it is a sketch, not the model.</p>
<pre style="font-size:11px;white-space:pre-wrap;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px">%s</pre>
<h2>The six best and six worst trades</h2>
<p class="note">5-minute candles; dashed lines are the 100-minute band the model reads (middle line solid); purple marks the entry and exit. "Percentile" compares each reading at entry with all SPY moments of 2022 to 2025 (50 is ordinary).</p>
%s
</body></html>""" % (pw["share_pct"], pw["after_cost_c"], pw["against_share_pct"], pw["against_after_cost_c"], tc["captured_pct"], tp["captured_pct"], tc["precision_pct"], tp["precision_pct"], rules.replace("<", "&lt;"), "".join(cards))
open(os.path.join(HERE, "n6_out", "n6_moments_v1.html"), "w").write(html); json.dump(out, open(os.path.join(HERE, "n6_out", "n6_moments_v1.json"), "w"), indent=1)
P("MOMENTS_END")
