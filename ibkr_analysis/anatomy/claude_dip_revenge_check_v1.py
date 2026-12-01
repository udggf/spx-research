"""Owner 30 Nov 2026: 'I keep buying the dip in a downtrend after getting it wrong' - check on Playback trades and real trades (totals only, local)."""
import json, glob, numpy as np, pandas as pd
K = json.load(open("paper_bots/playback_key_LOCAL_ONLY.json"))
m = pd.read_parquet("anatomy/ag_colab_chart_encoder_v1/upload_to_colab/spy_1m_clean_2016_2026.parquet")
BY = {}
for d, g in m.groupby("date"):
    tp = (g.h + g.l + g.c) / 3; BY[d] = (dict(zip(g.m.astype(int), range(len(g)))), g.c.to_numpy(), (np.cumsum(tp * g.v) / np.cumsum(g.v)).to_numpy())
def trend(d, t):
    if d not in BY: return "?"
    ix, c, vw = BY[d]; k = ix.get(t - 1); k0 = ix.get(t - 61)
    if k is None or k0 is None: return "?"
    if c[k] < vw[k] and c[k] < c[k0]: return "down"
    if c[k] > vw[k] and c[k] > c[k0]: return "up"
    return "mixed"
def table(T, who):
    T = T.copy(); T["trend"] = [trend(d, t) for d, t in zip(T.date, T.t)]
    T["call"] = T.side > 0; T = T.sort_values(["date", "t"])
    T["prev_loss_call"] = T.groupby("date").apply(lambda g: ((g.side.shift(1) > 0) & (g.ret.shift(1) < 0))).reset_index(level=0, drop=True)
    print(f"\n===== {who}: {len(T)} trades on {T.date.nunique()} days/charts")
    for nm, s in [("calls in a DOWNtrend", T.call & (T.trend == "down")), ("calls in an UPtrend", T.call & (T.trend == "up")), ("calls, mixed", T.call & (T.trend == "mixed")),
                  ("puts in a DOWNtrend", ~T.call & (T.trend == "down")), ("puts in an UPtrend", ~T.call & (T.trend == "up")),
                  ("call right after a LOSING call", T.call & T.prev_loss_call), ("  ...and in a downtrend", T.call & T.prev_loss_call & (T.trend == "down")),
                  ("call after a losing call, 2nd+ in a row", T.call & T.prev_loss_call & T.groupby("date").prev_loss_call.shift(1).fillna(False).astype(bool)),
                  ("all other trades", ~(T.call & T.prev_loss_call))]:
        g = T[s]
        if len(g): print(f"  {nm:40s} n={len(g):4d} | avg SPY {g.ret.mean():+.3f}% | win {(g.ret>0).mean():.0%} | total {g.ret.sum():+.2f}%")
# Playback (fixed comparison: SPY move over the owner's own hold)
rows = []
for f in glob.glob("anatomy/playback_db_LOCAL_ONLY/data/users/me/p*.json"):
    r = json.load(open(f, encoding="utf8")); r = r.get("data", r)
    if r.get("excluded") or r["mid"] == "p008": continue
    for x in r.get("trades", []):
        if x.get("excluded") or x.get("practice") or x["exit_m"] == x["m"]: continue
        rows.append(dict(date=K[r["mid"]]["date"], t=int(x["m"]), side=int(x["side"]), ret=float(x["move"])))
table(pd.DataFrame(rows), "PLAYBACK (your exits)")
P = pd.read_csv("anatomy/owner_real_trades_decompose_v2.csv"); P = P[(P.zone == "US hours") & (P.m > 570)]
R = P.drop_duplicates(["date", "m"]).rename(columns={"m": "t"}); R["side"] = np.where(R.dr > 0, 1, -1)
table(R[["date", "t", "side", "his"]].rename(columns={"his": "ret"}).dropna(), "REAL TRADES (your exits, SPY move)")
