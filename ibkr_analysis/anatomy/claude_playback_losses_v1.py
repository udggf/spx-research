"""Where did the owner lose (SPY move, his own exits) on Playback charts? Totals only, local."""
import json, glob, numpy as np, pandas as pd
K = json.load(open("../paper_bots/playback_key_LOCAL_ONLY.json"))
m = pd.read_parquet("ag_colab_chart_encoder_v1/upload_to_colab/spy_1m_clean_2016_2026.parquet")
BY = {}
for d, g in m.groupby("date"):
    tp = (g.h + g.l + g.c) / 3; BY[d] = (dict(zip(g.m.astype(int), range(len(g)))), g.c.to_numpy(), (np.cumsum(tp * g.v) / np.cumsum(g.v)).to_numpy(), g.o.to_numpy()[0])
rows = []
for f in glob.glob("playback_db_LOCAL_ONLY/data/users/me/p*.json"):
    r = json.load(open(f, encoding="utf8")); r = r.get("data", r)
    if r.get("excluded") or r["mid"] == "p008": continue
    tr = sorted([x for x in r.get("trades", []) if not x.get("excluded") and not x.get("practice") and x["exit_m"] != x["m"]], key=lambda x: x["m"])
    prev = None
    for i, x in enumerate(tr):
        d = K[r["mid"]]["date"]; ix, c, vw, op = BY[d]; k = ix.get(int(x["m"]) - 1); k0 = ix.get(int(x["m"]) - 31)
        s = int(x["side"]); tr30 = np.sign(c[k] - c[k0]) if k is not None and k0 is not None else 0
        rows.append(dict(chart=r["mid"], side="Call" if s > 0 else "Put", move=float(x["move"]), hold=int(x["exit_m"]) - int(x["m"]),
                         auto=bool(x.get("auto")), nth=i + 1, after_loss=prev is not None and prev < 0, hour=int(x["m"]) // 60,
                         with30=(s * tr30 > 0), vw_side=(s * (c[k] - vw[k]) > 0) if k is not None else None))
        prev = float(x["move"])
T = pd.DataFrame(rows)
print(f"{len(T)} trades on {T.chart.nunique()} charts | total {T.move.sum():+.2f}% SPY | avg {T.move.mean():+.3f}% | win {(T.move>0).mean():.0%}")
def show(title, key, order=None):
    g = T.groupby(key).move.agg(["size", "sum", "mean", lambda s: (s > 0).mean()]); g.columns = ["n", "total", "avg", "win"]
    if order: g = g.reindex([o for o in order if o in g.index])
    print(f"\n{title}"); print(g.round(3).to_string())
T["hold_band"] = pd.cut(T.hold, [0, 5, 15, 30, 60, 999], labels=["1-5m", "6-15m", "16-30m", "31-60m", ">60m"])
show("By how long you held", "hold_band")
T["ending"] = np.where(T.auto, "held to chart end (16:00)", "you exited")
show("By how it ended", "ending")
show("Call vs put", "side")
T["dir30"] = np.where(T.with30, "with last 30 min", "against last 30 min"); show("With or against the last 30 minutes", "dir30")
T["vwap"] = T.vw_side.map({True: "right side of VWAP", False: "wrong side of VWAP"}); show("Side of VWAP at entry", "vwap")
T["nth_b"] = T.nth.clip(upper=4).map({1: "1st", 2: "2nd", 3: "3rd", 4: "4th+"}); show("Trade number in the chart", "nth_b", ["1st", "2nd", "3rd", "4th+"])
T["prev"] = np.where(T.after_loss, "right after a loss", "first / after a win"); show("Right after a losing trade?", "prev")
show("Hour (New York)", "hour")
L = T.sort_values("move").head(8)[["side", "hold", "auto", "nth", "dir30", "vwap", "move"]]; print("\nYour 8 biggest losers:"); print(L.round(3).to_string(index=False))
print(f"\nBiggest 8 losers = {L.move.sum():+.2f}% of the {T[T.move<0].move.sum():+.2f}% total lost")
