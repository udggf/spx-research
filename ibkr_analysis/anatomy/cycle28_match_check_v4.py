"""Cycle 28 IBKR clock check 4 (opened_brisbane read as SYDNEY time) (LOCAL ONLY, aggregates only): rebuild each IBKR entry time from opened_brisbane (Brisbane = UTC+10, no DST),
compare with the et column, and re-check the fill-vs-quote match at the rebuilt time (offsets -1 / 0 / +1 min)."""
import os, numpy as np, pandas as pd
NY = "America/New_York"; QD = r"D:\0dte\market_data\spx_cbbo_friend"; AN = os.path.dirname(os.path.abspath(__file__))
I = pd.read_csv(os.path.join(AN, "owner_ibkr_positions_v1.csv"))
I["t_et"] = pd.to_datetime(I.et, utc=True); I["t_bne"] = pd.to_datetime(I.opened_brisbane).dt.tz_localize("Australia/Sydney", ambiguous="NaT", nonexistent="NaT").dt.tz_convert("UTC")
I["dst"] = np.where(I.t_bne.dt.tz_convert("Australia/Sydney").map(lambda x: bool(x.dst()) if pd.notna(x) else False), "AEDT", "AEST") + "|" + np.where(I.t_bne.dt.tz_convert(NY).map(lambda x: bool(x.dst()) if pd.notna(x) else False), "EDT", "EST")
I["gap"] = ((I.t_et - I.t_bne).dt.total_seconds() / 60).round()
print("et minus Brisbane-derived time (min), by season:", I.groupby("dst").gap.value_counts().to_dict())
I["t"] = I.t_bne.dt.tz_convert(NY); I["date"] = I.t.dt.strftime("%Y-%m-%d"); I["m"] = I.t.dt.hour * 60 + I.t.dt.minute
print("rebuilt regular-hours (09:30-15:59) count:", int(((I.m >= 570) & (I.m < 960)).sum()), "| by et column:",
      int(((I.t_et.dt.tz_convert(NY).dt.hour * 60 + I.t_et.dt.tz_convert(NY).dt.minute).between(570, 959)).sum()))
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
        for o in (-1, 0, 1):
            mm = r.m + o
            if mm in G[r.sym].index:
                b, a = float(np.nan_to_num(G[r.sym].bid_px_00[mm], nan=0.0)), float(G[r.sym].ask_px_00[mm]); tol = 0.10 * r.px_in
                acc.append(dict(o=o, dst=r.dst, ok=float(b - tol <= r.px_in <= a + tol)))
A = pd.DataFrame(acc); print(A.pivot_table(index="dst", columns="o", values="ok", aggfunc=["mean", "count"]).round(2).to_string())
