"""Owner 30 Nov 2026: after a call FAILS, do my next calls (buying lower, 'catching the knife') lose? Totals only, local."""
import json, glob, numpy as np, pandas as pd
K = json.load(open("paper_bots/playback_key_LOCAL_ONLY.json"))
m = pd.read_parquet("anatomy/ag_colab_chart_encoder_v1/upload_to_colab/spy_1m_clean_2016_2026.parquet")
PX = {(d, int(t)): float(c) for d, t, c in zip(m.date, m.m, m.c)}
def run(T, who):
    T = T.sort_values(["date", "t"]).reset_index(drop=True); T["px"] = [PX.get((d, t - 1), np.nan) for d, t in zip(T.date, T.t)]
    out = []
    for d, g in T.groupby("date"):
        fail = None; streak = 0                      # last failed call on this day (its entry price) and how many failed calls in a row
        for r in g.itertuples():
            if r.side > 0 and fail is not None:
                out.append(dict(ret=r.ret, lower=r.px < fail, streak=streak, gap=r.t - last_t))
            if r.side > 0:
                if r.ret < 0: fail = r.px if fail is None else min(fail, r.px); streak += 1
                else: fail = None; streak = 0
            last_t = r.t
    O = pd.DataFrame(out); A = T[T.side > 0]
    print(f"\n===== {who}: all calls n={len(A)} avg {A.ret.mean():+.3f}% win {(A.ret>0).mean():.0%}")
    for nm, s in [("call again after a failed call (same day)", O.ret == O.ret), ("  ...bought LOWER than the failed call", O.lower), ("  ...bought higher (price recovered first)", ~O.lower),
                  ("  ...within 10 min of the last trade", O.gap <= 10), ("  ...after 2+ failed calls in a row", O.streak >= 2), ("  ...lower AND after 2+ fails", O.lower & (O.streak >= 2))]:
        g = O[s]
        if len(g): print(f"  {nm:46s} n={len(g):3d} | avg SPY {g.ret.mean():+.3f}% | win {(g.ret>0).mean():.0%} | total {g.ret.sum():+.2f}%")
rows = []
for f in glob.glob("anatomy/playback_db_LOCAL_ONLY/data/users/me/p*.json"):
    r = json.load(open(f, encoding="utf8")); r = r.get("data", r)
    if r.get("excluded") or r["mid"] in ("p008", "p117", "p397", "p296"): continue
    for x in r.get("trades", []):
        if x.get("excluded") or x.get("practice") or x["exit_m"] == x["m"]: continue
        rows.append(dict(date=r["mid"], d=K[r["mid"]]["date"], t=int(x["m"]), side=int(x["side"]), ret=float(x["move"])))
Pb = pd.DataFrame(rows); Pb["px_date"] = Pb.d
PX2 = PX
T = Pb.rename(columns={"date": "chart"}).rename(columns={"d": "date"}); T = T.assign(date=T.date)
run(T[["date", "t", "side", "ret"]], "PLAYBACK")
P = pd.read_csv("anatomy/owner_real_trades_decompose_v2.csv"); P = P[(P.zone == "US hours") & (P.m > 570)]
R = P.drop_duplicates(["date", "m"]); R = pd.DataFrame(dict(date=R.date.values, t=R.m.astype(int).values, side=np.where(R.dr.values > 0, 1, -1), ret=R.his.values))
run(R.dropna(), "REAL TRADES")
