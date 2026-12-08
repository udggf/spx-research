#!/usr/bin/env python3
"""PREREG_2026-12-08_busy-hour-buy-next-expiry-call_v1.md: the busy-hour buy as a next-expiry SPY call, paired with the filed same-day call. ONE run."""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs8_train2_v1 as H
import hen_train2_v1 as E
RES = os.path.join(HERE, "hbn_result_v1.json"); QD = os.path.join(os.path.expanduser("~"), "mm", "in", "opra_spy_nextexp_busy"); COMM = 0.013; NY = "America/New_York"; PER = ("early", "check", "build")


def price(day_rows, Q, lv):
    out = []
    for r in day_rows.itertuples():
        o = dict(d=int(r.d), t=int(r.t), why=None); out.append(o); t0 = int(r.t); level = lv.get((int(r.d), t0), np.nan)
        if not np.isfinite(level): o["why"] = "no_level"; continue
        g = Q[(Q.qm >= t0 + 1) & (Q.qm <= t0 + 3) & (Q.ask > 0) & (Q.bid <= Q.ask)]
        if not len(g): o["why"] = "no_entry_quotes"; continue
        ks = np.array(sorted(g.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - level)))])
        if abs(K - level) >= 1.0: o["why"] = "atm_strike_not_next_to_level"; continue
        for nm, k in (("NATM", K), ("NITM", K - 2.0)):
            gg = Q[Q.K == k]; e = gg[(gg.qm >= t0 + 1) & (gg.qm <= t0 + 3) & (gg.ask > 0) & (gg.bid <= gg.ask)].sort_values("qm", kind="stable"); x = gg[(gg.qm >= t0 + 61) & (gg.qm <= t0 + 64)].sort_values("qm", kind="stable")
            if not len(e): o[nm + "_miss"] = "entry"; continue
            a = float(e.ask.iloc[0]); o[nm + "_ask"] = a; o[nm + "_spread"] = float((a - e.bid.iloc[0]) / a * 100)
            if not len(x): o[nm + "_miss"] = "exit"; continue
            b = float(x.bid.iloc[0]); o[nm] = (b - a - COMM) / a * 100; o[nm + "_usd"] = (b - a - COMM) * 100
        o["dte"] = int(Q.dte.iloc[0])
    return out


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    T = pd.read_csv(os.path.join(HERE, "hbq_trades_v1.csv")); assert len(T) == 200; lv = {}
    for p in PER:
        b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[b.di.isin(set(T.d[T.p == p]))]; lv.update({(int(a), int(m)): float(c) for a, m, c in zip(b.di, b.m, b.close)})
    res = []; nofile = 0; alld = np.sort(np.unique(np.concatenate([E.bars_of(V.PERIODS[p]).reset_index().di.unique() for p in PER])))
    for ds, g in T.groupby("ds"):
        f = os.path.join(QD, ds + ".parquet")
        if not os.path.exists(f): nofile += len(g); res += [dict(d=int(r.d), t=int(r.t), why="no_file") for r in g.itertuples()]; continue
        Q = pd.read_parquet(f).rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"}); s = Q.symbol.astype(str); ok = (s.str[:6].str.strip() == "SPY") & (s.str.len() == 21) & (s.str[12] == "C"); Q = Q[ok].copy(); s = s[ok]
        tt = pd.to_datetime(Q.ts_recv, utc=True).dt.tz_convert(NY); Q["qm"] = (tt.dt.hour * 60 + tt.dt.minute).astype(int); Q["exp"] = 20000000 + s.str[6:12].astype(int); Q["K"] = s.str[13:21].astype(int) / 1000.0; Q["bid"] = np.nan_to_num(Q.bid.to_numpy(float), nan=0.0)
        d = int(g.d.iloc[0]); later = Q.exp[Q.exp > d]
        if not len(later): res += [dict(d=int(r.d), t=int(r.t), why="no_later_expiry") for r in g.itertuples()]; continue
        ex = int(later.min()); Q = Q[Q.exp == ex].drop_duplicates(["K", "qm"]).copy(); Q["dte"] = int(((alld > d) & (alld <= ex)).sum()) if ex <= alld.max() else -1; res += price(g, Q, lv)
    R = pd.DataFrame(res).reindex(columns=["d", "t", "why", "dte", "NITM", "NITM_usd", "NITM_ask", "NITM_spread", "NITM_miss", "NATM", "NATM_usd", "NATM_ask", "NATM_miss"]); A = T.merge(R, on=["d", "t"], how="left", validate="1:1", suffixes=("", "_n")); A.to_csv(os.path.join(HERE, "hbn_trades_v1.csv"), index=False)

    def cell(X):
        x = X[np.isfinite(X.NITM) & np.isfinite(X.ITM)]
        if not len(x): return dict(signals=int(len(X)), paired=0)
        df = (x.NITM - x.ITM).to_numpy(); lose = x[x.rem <= 0]; win = x[x.rem > 0]
        return dict(signals=int(len(X)), paired=int(len(x)), next_pct=round(float(x.NITM.mean()), 2), same_pct=round(float(x.ITM.mean()), 2), next_win=round(float((x.NITM > 0).mean() * 100)), same_win=round(float((x.ITM > 0).mean() * 100)),
                    next_usd=round(float(x.NITM_usd.mean()), 1), same_usd=round(float(x.ITM_usd.mean()), 1), next_price_usd=round(float(x.NITM_ask.median() * 100)), same_price_usd=round(float(x.ITM_ask.median() * 100)), next_spread=round(float(x.NITM_spread.median()), 2),
                    next_score=round(H.score(x.NITM.to_numpy(), x.d.to_numpy()), 2) if len(x) >= 20 else None, same_score=round(H.score(x.ITM.to_numpy(), x.d.to_numpy()), 2) if len(x) >= 20 else None, diff_pct=round(float(df.mean()), 2), diff_score=round(H.score(df, x.d.to_numpy()), 2) if len(x) >= 20 else None,
                    next_on_down_hour=round(float(lose.NITM.mean()), 1) if len(lose) else None, same_on_down_hour=round(float(lose.ITM.mean()), 1) if len(lose) else None, next_on_up_hour=round(float(win.NITM.mean()), 1) if len(win) else None, same_on_up_hour=round(float(win.ITM.mean()), 1) if len(win) else None,
                    next_atm=round(float(x.NATM.mean()), 2) if x.NATM.notna().any() else None, dte=x.dte.value_counts().to_dict())
    out = dict(no_file_trades=nofile, why=A.why.fillna("ok").value_counts().to_dict(), miss=A.NITM_miss.fillna("none").value_counts().to_dict(), forms={})
    for nm, bar in (("2 points", 2.0), ("1 point", 1.0)):
        X = A[A.net >= bar - 1e-9]; pooled = cell(X); per = {p: cell(X[X.p == p]) for p in PER}; pos = all(per[p].get("paired", 0) > 0 and per[p]["next_pct"] > 0 for p in PER)
        word = "TOO FEW" if (nm == "2 points" and pooled.get("paired", 0) < 60) else "BETTER" if (pos and pooled["diff_pct"] > 0 and (pooled["diff_score"] or 0) >= 1.5) else "STEADIER" if (pos and (pooled["next_score"] or 0) >= (pooled["same_score"] or 0) + 0.5) else "NO GAIN"
        out["forms"][nm] = dict(WORD=word, pooled=pooled, period=per, mid_slots=cell(X[X.t.isin([695, 755, 815])]), slot_875=cell(X[X.t == 875]), slot_635=cell(X[X.t == 635]))
        print(nm, word, json.dumps(out["forms"][nm]))
    print("why", out["why"], "miss", out["miss"], "no file", nofile); json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
