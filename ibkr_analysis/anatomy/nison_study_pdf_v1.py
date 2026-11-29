"""What the bot learned (owner, 28 Nov 2026: "let it learn Nison patterns, build a PDF, I want to see what you learnt").
Descriptive study on answered moments only (96 full-screen + 470 buy / sell calls); nothing from s045-s079; frozen bots untouched.
Nison detector = the japanese-candlestick skill's candle_metrics.py (unmodified), finished candles only, last 3 candles, prior-trend context met.
Output: WHAT_THE_BOT_LEARNED_2026-11-28.pdf + nison_study_v1_signals.csv."""
import os, sys, json, glob, textwrap
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
AN = os.path.dirname(os.path.abspath(__file__)); IB = os.path.dirname(AN); sys.path.insert(0, AN)
exec(open(os.path.join(AN, "bot_v3_owner_reads_v1.py"), encoding="utf8").read().split('if __name__ == "__main__":')[0])   # data, bars, cm, v3()
au = open(os.path.join(AN, "audit_ag_task3_v1.py"), encoding="utf8").read()
exec("def knnP(" + au.split("def knnP(")[1].split("\n\n\ndef hybrid_nested(")[0])
TFS = [("1m", 1, 1), ("5m", 5, 3), ("15m", 15, 8), ("1h", 60, 30), ("4h", 240, 60), ("D", 390, 200)]
PRETTY = {"hammer": "Hammer", "hanging_man": "Hanging man", "shooting_star": "Shooting star", "inverted_hammer": "Inverted hammer",
          "bullish_engulfing": "Bullish engulfing", "bearish_engulfing": "Bearish engulfing", "dark_cloud_cover": "Dark-cloud cover",
          "piercing_pattern": "Piercing pattern", "harami": "Harami", "harami_cross": "Harami cross", "tweezers_top": "Tweezers top",
          "tweezers_bottom": "Tweezers bottom", "bullish_belt_hold": "Bullish belt-hold", "bearish_belt_hold": "Bearish belt-hold",
          "morning_star": "Morning star", "evening_star": "Evening star", "three_black_crows": "Three black crows",
          "three_white_soldiers": "Three white soldiers", "spinning_top": "Spinning top", "high_wave_candle": "High-wave candle"}


def signals(d, t, sup_d, res_d):
    out = []
    for tag, w, nd in TFS:
        B = bars(d, t, w, nd, False).iloc[-40:].reset_index(drop=True)            # finished candles only (Nison: never on a forming bar)
        if len(B) < 25: continue
        bb = [cm.Bar(i, None, float(r.o), float(r.h), float(r.l), float(r.c), float(r.v)) for i, r in enumerate(B.itertuples())]
        for s in cm.detect(bb, cm.Context(bb, dict(cm.DEFAULTS))):
            if s.bar_index < len(bb) - 3 or "window" in s.name: continue
            if s.direction in ("bullish", "bearish") and not s.context_satisfied: continue
            lvl = (s.direction == "bullish" and sup_d < 1.0) or (s.direction == "bearish" and res_d < 1.0)
            out.append(dict(tf=tag, name=s.name, dirn=s.direction, at_level=bool(lvl), pages=",".join(map(str, s.pages))))
    return out


def move60(d, t):
    T = BY[d]; c0 = float(T[T.m < t].c.iloc[-1]); after = T[(T.m >= t) & (T.m < t + 60)]
    return (float(after.c.iloc[-1]) / c0 - 1) * 100 if len(after) else np.nan


# ---- moments: 96 full-screen (buy / hold / sell) + the 470 buy / sell set (desk + his real US-hours entries; local only)
KD = json.load(open(os.path.join(IB, "paper_bots", "replay_desk_key_v1.json"))); KS = json.load(open(os.path.join(IB, "paper_bots", "spx_desk_key_LOCAL_ONLY.json")))
rows = []
for f in sorted(glob.glob(os.path.join(AN, "replay_desk_answers", "data", "users", "me", "m*.json"))):
    a = json.load(open(f, encoding="utf8"))
    if int(a["mid"][1:]) >= 69: rows.append(dict(id=a["mid"], set="96", date=KD[a["mid"]]["date"], t=KD[a["mid"]]["t"], call=a["dir"], note=a.get("note") or ""))
for i in range(45):
    j = json.load(open(os.path.join(AN, "spx_desk_answers", "data", "users", "me", f"s{i:03d}.json"), encoding="utf8")); a = j.get("data", j)
    rows.append(dict(id=a["mid"], set="96", date=KS[a["mid"]]["date"], t=KS[a["mid"]]["t"], call=a["dir"], note=a.get("note") or ""))
src = open(os.path.join(AN, "candle_shape_copy_v1.py"), encoding="utf8").read()
exec(src.split("# ---- examples")[1].split("S, F = [], []")[0])                                  # E (470)
seen = {(r["date"], r["t"]) for r in rows}
for r in E.itertuples():
    if (r.date, r.t) not in seen: rows.append(dict(id=f"x{r.Index}", set="470", date=r.date, t=int(r.t), call="buy" if r.y == 1 else "sell", note=""))
Mo = pd.DataFrame(rows)
SIG, RD = [], []
for r in Mo.itertuples():
    f = v3(r.date, r.t); sup_d, res_d = f[7], f[8]; mv = move60(r.date, r.t)
    RD.append(f)
    for s in signals(r.date, r.t, sup_d, res_d): SIG.append(dict(id=r.id, set=r.set, call=r.call, move60=mv, **s))
S = pd.DataFrame(SIG); Mo["move60"] = [move60(r.date, r.t) for r in Mo.itertuples()]; S.to_csv(os.path.join(AN, "nison_study_v1_signals.csv"), index=False)
X = np.array(RD, float)
base_buy = np.mean(Mo.call == "buy"); base_sell = np.mean(Mo.call == "sell")

# ---- tables
D = S[S.dirn != "indecision"].copy()
D["follows"] = np.where(D.dirn == "bullish", D.call == "buy", D.call == "sell")
D["mkt_follows"] = np.where(D.dirn == "bullish", D.move60 > 0, D.move60 < 0)
g = D.groupby(["name", "dirn"]).agg(n=("id", "size"), you=("follows", "mean"), mkt=("mkt_follows", "mean")).reset_index().sort_values("n", ascending=False)
g = g[g.n >= 8]
lv = D.groupby("at_level").agg(n=("id", "size"), you=("follows", "mean"), mkt=("mkt_follows", "mean"))
tf = D.groupby("tf").agg(n=("id", "size"), you=("follows", "mean"), mkt=("mkt_follows", "mean")).reindex([t_ for t_, *_ in TFS])
ind = S[S.dirn == "indecision"]; ind_hold = np.mean(ind[ind.set == "96"].call == "hold") if len(ind) else np.nan
hold96 = np.mean(Mo[Mo.set == "96"].call == "hold")
print(g.to_string()); print(lv); print(tf)

# ---- v3 weights (the frozen bot's logistic half, refit the same way on its training rows)
FZ = json.load(open(os.path.join(AN, "FROZEN_2026-11-28_bot-v3.json"))); Xf, yf = np.array(FZ["train_X"]), np.array(FZ["train_y"])
mu, sd = Xf.mean(0), Xf.std(0) + 1e-9; Z = (Xf - mu) / sd; n = len(yf)
cw = np.sqrt((n / 3) / np.maximum(np.bincount(yf, minlength=3), 1)); sw = cw[yf] / cw[yf].mean(); Y = np.eye(3)[yf]; W = np.zeros((Z.shape[1], 3)); b = np.zeros(3)
for _ in range(500):
    L = Z @ W + b; L -= L.max(1, keepdims=True); P = np.exp(L); P /= P.sum(1, keepdims=True); gg = (P - Y) * sw[:, None]; W -= 0.12 * (Z.T @ gg / n + 1.5 * W); b -= 0.12 * gg.mean(0)
wbs = W[:, 0] - W[:, 2]; whold = W[:, 1] - 0.5 * (W[:, 0] + W[:, 2])
LABEL = {"solid1": "Solid 1m candle (colour)", "solid5": "Solid 5m candle (colour)", "star1": "1m star / small body", "short_dir": "1m + 5m direction",
         "long_dir": "1h + 4h + D direction", "long_pos": "1h / 4h / D band position", "rev_setup": "Reversal setup (short vs long)",
         "sup_d": "Distance to your support", "res_d": "Distance to your resistance", "sup_broken": "Support just broken", "res_broken": "Resistance just broken",
         "unclear": "'Unclear' (coded)", "D_body": "Daily candle body", "D_tails": "Daily tails (lower - upper)", "4h_body": "4h candle body",
         "4h_tails": "4h tails (lower - upper)", "1h_body": "1h candle body", "1h_tails": "1h tails (lower - upper)", "nison15": "Nison pattern at your level (15m)",
         "nison1h": "Nison pattern at your level (1h)", "m1_band": "1m band position", "gap": "Opening gap"}

# ---- PDF
UP, DN = "#e5484d", "#30a46c"; OUT = os.path.join(AN, "WHAT_THE_BOT_LEARNED_2026-11-28.pdf")
def text_page(pdf, title, paras, size=11):
    fig = plt.figure(figsize=(8.27, 11.69)); fig.text(0.07, 0.95, title, fontsize=17, weight="bold", va="top"); y = 0.90
    for p in paras:
        bold = p.startswith("**"); p = p.strip("*")
        for line in textwrap.wrap(p, 88 if size <= 11 else 80) or [""]:
            fig.text(0.07, y, line, fontsize=size, weight="bold" if bold else "normal", va="top"); y -= 0.022
        y -= 0.012
    pdf.savefig(fig); plt.close(fig)

with PdfPages(OUT) as pdf:
    m96 = Mo.set == "96"
    text_page(pdf, "What the bot learned from you - 28 Nov 2026", [
        f"Built from your answered moments only: 96 full-screen desk moments (Buy / Hold / Sell) and 470 Buy / Sell calls. Nothing from SPX desk moments 46-80, which stay a clean test. The three frozen bots were not changed.",
        "**1. Your own reads are what the bot learned best.**",
        "A solid 1m or 5m candle in the trade's direction, the tails of the daily / 4h / 1h candle, and your reversal setup (1m / 5m turning against 1h / 4h / daily) separate your buys from your sells more strongly than anything we measured before (page 2).",
        "**2. Nison patterns on their own: neither you nor the market follow them much.**",
        f"The bot found {len(S)} pattern signals (finished candles, prior trend as Nison requires) across your {len(Mo)} moments, about {len(S) / len(Mo):.0f} per moment over six timeframes, so a pattern is almost always present somewhere. Your call went the pattern's way "
        f"{lv.loc[False, 'you']:.0%} of the time away from your levels and {lv.loc[True, 'you']:.0%} at your levels; SPY went the pattern's way over the next 60 minutes "
        f"{lv.loc[False, 'mkt']:.0%} / {lv.loc[True, 'mkt']:.0%} - a coin flip. A few stand out (piercing pattern, bullish harami), but with about 27 patterns checked, a couple of "
        "standouts are expected by luck. Nison himself says a pattern needs the right trend and location and that candles give no targets; what you add is the context "
        "(solid confirmation, your levels, the higher-timeframe shape), which is exactly what the bot learned in point 1. Pages 3-4 have the detail.",
        "**3. Where it still is not you.**",
        "It cannot yet sense 'unclear, so wait' (its coded version fires as often when you trade as when you hold), and it reads your exits worse than you do. Your sure calls match about 4 in 5; your close calls stay near a coin flip.",
        "**4. Scoreboard (agreement with you: 0 = chance, 1 = you)**",
        "Start of today 0.25 | Claude bot v3 (your reads) 0.29 (0.32 on unedited calls) | Antigravity hybrid 0.33 (0.34). The last 35 SPX moments decide which, if any, is real.",
    ])
    # page 2: your reads
    fig, axs = plt.subplots(2, 1, figsize=(8.27, 11.69), gridspec_kw=dict(height_ratios=[3, 2]))
    fig.suptitle("Your reads: what pushes the bot to Buy (red) or Sell (green)", fontsize=14, weight="bold", x=0.07, ha="left")
    o = np.argsort(np.abs(wbs))[::-1][:14][::-1]
    axs[0].barh([LABEL[NAMES[k]] for k in o], wbs[o], color=[UP if v > 0 else DN for v in wbs[o]])
    axs[0].axvline(0, color="#555"); axs[0].set_xlabel("weight in the frozen bot v3 (standardised; + = Buy, - = Sell)", fontsize=9); axs[0].tick_params(labelsize=9)
    o2 = np.argsort(np.abs(whold))[::-1][:8][::-1]
    axs[1].barh([LABEL[NAMES[k]] for k in o2], whold[o2], color=["#6b7280" if v > 0 else "#93c5fd" for v in whold[o2]])
    axs[1].axvline(0, color="#555"); axs[1].set_title("What makes it Wait (grey = more likely to wait)", fontsize=11, loc="left"); axs[1].tick_params(labelsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.96)); pdf.savefig(fig); plt.close(fig)
    # page 3: Nison patterns table
    fig = plt.figure(figsize=(8.27, 11.69)); fig.text(0.07, 0.95, "Nison patterns in your moments", fontsize=15, weight="bold", va="top")
    fig.text(0.07, 0.915, "Each row: a pattern seen at least 8 times (any timeframe, last 3 finished candles, prior trend met).\n"
             f"'You followed' = your call went the pattern's way (bullish -> Buy, bearish -> Sell); your overall rates are Buy {base_buy:.0%} / Sell {base_sell:.0%}.\n"
             "'Market followed' = SPY moved the pattern's way over the next 60 minutes (about 50% would be chance).", fontsize=8.5, va="top")
    ax = fig.add_axes([0.05, 0.08, 0.9, 0.80]); ax.axis("off")
    cells = [[PRETTY.get(r.name, r.name.replace("_", " ").replace("dark cloud cover failed midpoint", "dark-cloud (weak)").capitalize()), r.dirn, int(r.n), f"{r.you:.0%}", f"{r.mkt:.0%}"] for r in g.itertuples()]
    tb = ax.table(cellText=cells, colLabels=["Pattern", "Nison says", "Times seen", "You followed", "Market followed"], loc="upper center", cellLoc="center", colWidths=[0.34, 0.15, 0.15, 0.16, 0.2])
    tb.auto_set_font_size(False); tb.set_fontsize(9); tb.scale(1, 1.5)
    pdf.savefig(fig); plt.close(fig)
    # page 4: location + timeframe
    fig, axs = plt.subplots(2, 1, figsize=(8.27, 11.69))
    fig.suptitle("Location matters (Nison): at your levels vs elsewhere, and by timeframe", fontsize=12, weight="bold", x=0.07, ha="left")
    lab = ["elsewhere", "at your level"]; xs = np.arange(2)
    axs[0].bar(xs - 0.18, [lv.loc[False, "you"], lv.loc[True, "you"]], 0.35, color="#f59e0b", label="you followed")
    axs[0].bar(xs + 0.18, [lv.loc[False, "mkt"], lv.loc[True, "mkt"]], 0.35, color="#3b82f6", label="market followed (60 min)")
    axs[0].set_xticks(xs); axs[0].set_xticklabels([f"{l}\n(n = {int(lv.loc[k, 'n'])})" for l, k in zip(lab, (False, True))]); axs[0].axhline(0.5, color="#999", ls="--"); axs[0].set_ylim(0, 1); axs[0].legend(fontsize=9)
    xs = np.arange(len(tf))
    axs[1].bar(xs - 0.18, tf.you.values, 0.35, color="#f59e0b", label="you followed"); axs[1].bar(xs + 0.18, tf.mkt.values, 0.35, color="#3b82f6", label="market followed (60 min)")
    axs[1].set_xticks(xs); axs[1].set_xticklabels([f"{i}\n(n = {int(v)})" for i, v in zip(tf.index, tf.n.fillna(0))]); axs[1].axhline(0.5, color="#999", ls="--"); axs[1].set_ylim(0, 1); axs[1].legend(fontsize=9)
    fig.text(0.07, 0.015, f"Indecision candles (doji / spinning top / high wave) at the decision: you held on {ind_hold:.0%} of them, " f"against {hold96:.0%} overall (96 full-screen moments).", fontsize=9)
    fig.tight_layout(rect=(0, 0.03, 1, 0.96)); pdf.savefig(fig); plt.close(fig)
    # pages 5-6: examples from the 96 (Nison pattern at his level, with his note)
    ex = S[(S.set == "96") & S.at_level & (S.dirn != "indecision") & S.tf.isin(["15m", "1h"])].drop_duplicates("id").head(4)
    for k0 in range(0, len(ex), 2):
        fig, axs = plt.subplots(2, 1, figsize=(8.27, 11.69))
        for ax, r in zip(axs, ex.iloc[k0:k0 + 2].itertuples()):
            m = Mo[Mo.id == r.id].iloc[0]; w, nd = {"15m": (15, 8), "1h": (60, 30)}[r.tf]; B = bars(m.date, m.t, w, nd, False).iloc[-45:].reset_index(drop=True)
            for i, q in enumerate(B.itertuples()):
                col = UP if q.c >= q.o else DN; ax.plot([i, i], [q.l, q.h], color=col, lw=0.8); ax.add_patch(plt.Rectangle((i - 0.35, min(q.o, q.c)), 0.7, max(abs(q.c - q.o), 1e-6), color=col))
            ax.axvspan(len(B) - 3.5, len(B) - 0.5, color="#fde68a", alpha=0.5)
            ttl = f"{r.id}: {PRETTY.get(r.name, r.name)} ({r.dirn}) on {r.tf}, at your level - your call: {m.call.upper()}"
            ax.set_title(ttl + "\n" + textwrap.fill("Your note: " + (m.note or "(none)"), 95), fontsize=9, loc="left"); ax.set_xticks([]); ax.tick_params(labelsize=8)
        fig.suptitle("Examples: a Nison pattern at one of your levels (yellow = the last 3 candles)", fontsize=12, weight="bold", x=0.07, ha="left")
        fig.tight_layout(rect=(0, 0, 1, 0.96)); pdf.savefig(fig); plt.close(fig)
    text_page(pdf, "What is next", [
        "**The test that decides:** you answer SPX desk moments 46-80; the three frozen bots are scored once (agreement with you, and money on real SPX option prices with the E2 exit and fixed 60).",
        "**If one passes:** forward paper trading on new days, no money, with that bot frozen.",
        "**If none passes:** stop copying the click; work on what makes money: your exits and your 4h / daily calls.",
        "**Still to teach the bot:** your 'unclear, so wait' (it needs a better definition than the coded one), and your exits (best learned from forward paper, not from descriptions).",
        "Files: nison_study_pdf_v1.py (this PDF), nison_study_v1_signals.csv (every pattern found), OWNER_PROCESS_2026-11-27_from-replay-notes_v1.md (your clarifications 1-11).",
    ])
print("PDF:", OUT)
