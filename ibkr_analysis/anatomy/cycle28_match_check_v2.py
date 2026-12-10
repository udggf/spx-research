"""Cycle 28 IBKR clock check (LOCAL ONLY, aggregates only). All IBKR positions (any session), shifted -60 / 0 / +60 min, split by US daylight
saving (EDT vs EST) and by the recorded session; share of fills inside [bid, ask] +-10% of the fill. Also: the raw UTC offset text in the file."""
import os, re, numpy as np, pandas as pd
NY = "America/New_York"; QD = r"D:\0dte\market_data\spx_cbbo_friend"; AN = os.path.dirname(os.path.abspath(__file__))
I = pd.read_csv(os.path.join(AN, "owner_ibkr_positions_v1.csv"))
print("offset text in et:", I.et.str[-6:].value_counts().to_dict(), "| opened_brisbane pattern:", I.opened_brisbane.astype(str).map(lambda s: re.sub(r"\d", "9", s)).value_counts().head(2).to_dict())
I["t"] = pd.to_datetime(I.et, utc=True).dt.tz_convert(NY); I["date"] = I.t.dt.strftime("%Y-%m-%d"); I["m"] = I.t.dt.hour * 60 + I.t.dt.minute
I["dst"] = np.where(I.t.dt.tz_convert(NY).map(lambda x: bool(x.dst())), "EDT", "EST")
k = I.contract.str.split(); I["sym"] = [f"SPXW  {e}{c}{int(round(float(s) * 1000)):08d}" for e, c, s in zip(k.str[0], k.str[1], k.str[2])]
acc = []
for d, g in I.groupby("date"):
    f = next((os.path.join(QD, s, f"{d}.cbbo.parquet") for s in ("friend_spx", "friend2_spx") if os.path.exists(os.path.join(QD, s, f"{d}.cbbo.parquet"))), None)
    if f is None: continue
    Q = pd.read_parquet(f, columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]); Q["symbol"] = Q.symbol.astype(str)
    Q = Q[Q.symbol.isin(set(g.sym))]; Q["qm"] = (Q.ts_recv.dt.tz_convert(NY).dt.hour * 60 + Q.ts_recv.dt.tz_convert(NY).dt.minute).astype(int)
    G = {s: x.set_index("qm") for s, x in Q.groupby("symbol")}
    for _, r in g.iterrows():
        if r.sym not in G: continue
        q = G[r.sym]
        for o in (-60, 0, 60):
            mm = r.m + o
            if mm in q.index:
                b, a = float(np.nan_to_num(q.bid_px_00[mm], nan=0.0)), float(q.ask_px_00[mm]); tol = 0.10 * r.px_in
                acc.append(dict(o=o, dst=r.dst, sess=r.session, ok=float(b - tol <= r.px_in <= a + tol)))
A = pd.DataFrame(acc); print(A.pivot_table(index=["dst", "sess"], columns="o", values="ok", aggfunc=["mean", "count"]).round(2).to_string())
