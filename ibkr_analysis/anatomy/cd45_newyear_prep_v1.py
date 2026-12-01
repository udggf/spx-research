"""Cycle 23 step 1 (laptop): inputs for scoring the frozen CD45 on 3 Nov 2025 - 30 Oct 2026. Design in CYCLE_LOG_0dte_v1.md. No score is computed here.
Writes into <work>: spy_1m_newyear_moomoo.parquet (d, m start-stamped, open, high, low, close, volume), dividends_2024_2026.csv, spy_daily_cut.csv, VIX_History_cut.csv.
Usage: py -3.14 -X utf8 cd45_newyear_prep_v1.py <work dir>"""
import sys, os, glob, numpy as np, pandas as pd
WORK = sys.argv[1]; os.makedirs(WORK, exist_ok=True); T0, T1 = "2025-11-03", "2026-10-30"
MOO = r"D:\0dte\market_data\moomoo"; MM = r"D:\0dte\ibkr_analysis\minute_matrix"
x = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]) for f in sorted(glob.glob(MOO + r"\1m\SPY\202[56]-*.parquet"))])
t = pd.to_datetime(x.time_key) - pd.Timedelta(minutes=1)                                       # moomoo stamps the END of the bar; the panel stamps the start
x["d"] = t.dt.strftime("%Y-%m-%d"); x["m"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
N = x[(x.d >= T0) & (x.d <= T1) & (x.m >= 570) & (x.m <= 959)][["d", "m", "open", "high", "low", "close", "volume"]].astype({"open": float, "high": float, "low": float, "close": float, "volume": float}).sort_values(["d", "m"]).reset_index(drop=True)
print(f"moomoo new-year minutes: {len(N):,} rows, {N.d.nunique()} sessions, {N.d.min()} .. {N.d.max()}; minutes a session: median {int(N.groupby('d').m.size().median())}, min {int(N.groupby('d').m.size().min())}")
V = pd.read_parquet(MM + r"\holdout_work_massive\spy_1m_20251103_20260709_SEALED.parquet", columns=["d", "m", "close", "volume"]); V["d"] = V.d.astype(str); V = V[(V.m >= 570) & (V.m <= 959)]
J = N.merge(V, on=["d", "m"], suffixes=("", "_v")); dc = (J.close - J.close_v).abs()
print(f"overlap with the earlier vendor file ({J.d.min()} .. {J.d.max()}, {len(J):,} minutes): closes within 1 cent {float((dc <= 0.0101).mean()) * 100:.1f}%, within 5 cents {float((dc <= 0.0501).mean()) * 100:.1f}%, largest gap ${dc.max():.2f}; "
      f"median daily volume ratio moomoo / vendor {float((J.groupby('d').volume.sum() / J.groupby('d').volume_v.sum()).median()):.3f}; sessions only in one file: {sorted(set(V.d) ^ set(N[N.d <= V.d.max()].d))[:6]}")
LB = pd.read_parquet(MM + r"\lockbox_open_2024_25\spy_1m_lockbox_with_volume.parquet"); assert N.d.min() > str(LB.d.max())
N.to_parquet(os.path.join(WORK, "spy_1m_newyear_moomoo.parquet"), index=False)
# dividends: the file on disk ends at June 2026; the September 2026 one is read off moomoo's adjusted / unadjusted daily closes, and the method is checked on the known ones first
D = pd.read_csv(r"D:\0dte\market_data\hf_gemini\batch3\spy_dividends_2024_20260709_v1.csv"); print("dividend file columns:", D.columns.tolist(), "| last rows:", D.tail(2).values.tolist())
a = pd.read_parquet(MOO + r"\daily\SPY_none.parquet"); q = pd.read_parquet(MOO + r"\daily\SPY_qfq.parquet")
a["d"] = pd.to_datetime(a.time_key).dt.strftime("%Y-%m-%d"); q["d"] = pd.to_datetime(q.time_key).dt.strftime("%Y-%m-%d"); Z = a[["d", "close"]].merge(q[["d", "close"]], on="d", suffixes=("", "_adj")).sort_values("d").reset_index(drop=True)
Z["f"] = Z.close_adj / Z.close; Z["jump"] = Z.f / Z.f.shift(1) - 1; Z["div"] = (1 - Z.f.shift(1) / Z.f) * Z.close.shift(1)
ex = Z[(Z.jump.abs() > 5e-4) & (Z.d >= "2024-01-01")][["d", "div"]]; print("ex-dates read off moomoo since 2024 (date, implied dividend):", [(r.d, round(r['div'], 3)) for _, r in ex.iterrows()])
dcol, acol = D.columns[0], D.columns[1]; known = dict(zip(D[dcol].astype(str), D[acol].astype(float)))
chk = [(d, round(v, 3), round(known[d], 3)) for d, v in zip(ex.d, ex["div"]) if d in known]; print("check against the file (date, implied, file):", chk[-4:])
new = ex[(ex.d > max(known)) & (ex.d <= T1)]
out = pd.concat([D, pd.DataFrame({dcol: new.d.values, acol: new["div"].values, **({D.columns[2]: "implied from moomoo adjusted vs unadjusted daily closes"} if len(D.columns) > 2 else {})})], ignore_index=True)
out.to_csv(os.path.join(WORK, "dividends_2024_2026.csv"), index=False); print("dividends added:", new.values.tolist())
dl = pd.read_csv(r"D:\0dte\ibkr_analysis\anatomy\ext\spy_daily.csv"); dl[dl.date <= T1].to_csv(os.path.join(WORK, "spy_daily_cut.csv"), index=False)
vx = pd.read_csv(r"D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv"); vd = pd.to_datetime(vx.iloc[:, 0], format="%m/%d/%Y"); vx[vd <= pd.Timestamp(T1)].to_csv(os.path.join(WORK, "VIX_History_cut.csv"), index=False)
print("daily cut to", dl[dl.date <= T1].date.max(), "| VIX cut to", vd[vd <= pd.Timestamp(T1)].max().date(), "| written to", WORK)
