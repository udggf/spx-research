"""Cycle 4 first look (TUNE only): real long-straddle results by the transformer's move forecast against the straddle's price."""
import numpy as np, pandas as pd
S = pd.read_parquet("confluence_v4_straddle_tune.parquet"); P = pd.read_parquet("confluence_v3_preds.parquet"); F = pd.read_parquet("confluence_v1_feats.parquet", columns=["date", "e", "c", "P_est", "L_tclose", "L_vol60", "L_rng_adr"])
S["e"] = S.e.astype("int16"); M = S.merge(P[["date", "e", "s_mv"]], on=["date", "e"]).merge(F, on=["date", "e"])
M["fc_pct"] = M.s_mv * (M.P_est / 0.398942) / M.c * 100          # forecast of the largest move in the next hour, % of price
M["imp_pct"] = M.cost / M.K * 100                                 # straddle cost, % of price (covers the rest of the day)
M["ratio"] = M.fc_pct / M.imp_pct
print(f"rows {len(M):,} days {M.date.nunique()} | base straddle at bid: 15m {M.ret_15.mean():+.2f}% 30m {M.ret_30.mean():+.2f}% 60m {M.ret_60.mean():+.2f}% close {M.ret_close.mean():+.2f}% tp15 {M.ret_tp15.mean():+.2f}% | at mid: 30m {M.mid_30.mean():+.2f}% 60m {M.mid_60.mean():+.2f}% close {M.mid_close.mean():+.2f}%")
for key in ("ratio", "s_mv", "imp_pct"):
    M["dec"] = pd.qcut(M[key], 10, labels=False, duplicates="drop") + 1
    g = M.groupby("dec").agg(lo=(key, "min"), n=("ret_60", "size"), r30=("ret_30", "mean"), r60=("ret_60", "mean"), rclose=("ret_close", "mean"), tp15=("ret_tp15", "mean"), mid60=("mid_60", "mean"),
                             r60_2024=("ret_60", lambda s: s[M.loc[s.index, "date"] < "2025"].mean()), r60_2025=("ret_60", lambda s: s[M.loc[s.index, "date"] >= "2025"].mean()))
    print(f"\nby decile of {key} (10 = highest):\n" + g.round(2).to_string())
M["hour"] = M.e // 60; print("\nby hour:\n" + M.groupby("hour").agg(n=("ret_60", "size"), r30=("ret_30", "mean"), r60=("ret_60", "mean"), rclose=("ret_close", "mean"), mid60=("mid_60", "mean")).round(2).to_string())
# no-forced-trade book: one straddle at a time, hold 60 min, only when the ratio clears a bar
for col, xm in (("ret_60", "xm_60"), ("ret_tp15", "xm_tp15"), ("ret_close", "xm_close")):
    for bar in (0.25, 0.35, 0.45, 0.6):
        out = []
        for d, g in M[M.ratio >= bar].sort_values(["date", "e"]).groupby("date"):
            busy = -1
            for e, r, x in zip(g.e.values, g[col].values, g[xm].values):
                if e <= busy or not np.isfinite(r): continue
                busy = x; out.append((d, r))
        T = pd.DataFrame(out, columns=["date", "ret"])
        if len(T) > 5:
            rr = np.sort(T.ret.values); print(f"book {col:9s} ratio>={bar:.2f}: n {len(T):4d} days {T.date.nunique():3d} win {(T.ret>0).mean()*100:3.0f}% mean {T.ret.mean():+5.2f}% | 2024 {T[T.date<'2025'].ret.mean():+5.2f}% 2025 {T[T.date>='2025'].ret.mean():+5.2f}% | w/o best 3 {rr[:-3].mean():+5.2f}%")
