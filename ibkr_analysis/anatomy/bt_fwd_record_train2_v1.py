#!/usr/bin/env python3
"""Forward rows of the big-tech vote (PREREG_2026-12-08_big-tech-confirmed-sell-forward-paper_v1.md). Modes: parity | freeze | record.
parity: the forward measure function on history files (Oct-Dec 2023) against hov_train2_v1.measures. freeze: cuts, slots, weights, script hashes (once). record: append new sessions."""
import glob, hashlib, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
DIR = os.path.join(HERE, "bt_fwd"); FROZEN = os.path.join(HERE, "bt_frozen_v1.json"); ROWS = os.path.join(DIR, "bt_rows.csv"); FIRST = 20261208; SLOTS = (635, 695, 755, 815, 875)
BIG = ("AAPL", "AMZN", "GOOGL", "META", "MSFT", "NVDA", "TSLA"); SPY_STORE = os.path.join(HERE, "a17_fwd", "yahoo_SPY_1m.parquet")


def h1_table(raw, days):
    """raw: di, m, close. One-hour return at each slot: close on the minute grid (missing minute filled from the last close within 5 minutes), c[t] / c[t-60] - 1."""
    raw = raw[raw.di.isin(days) & (raw.m >= 571) & (raw.m <= 960)].drop_duplicates(["di", "m"]); days = sorted(days)
    c = raw.set_index(["di", "m"]).close.astype(float).reindex(pd.MultiIndex.from_product([days, range(571, 961)], names=["di", "m"])).groupby(level=0).ffill(limit=5).unstack("m")
    return pd.DataFrame({t: c[t] / c[t - 60] - 1.0 for t in SLOTS}, index=days)


def small_rows(px, days, cuts):
    """px: symbol -> raw frame (di, m, close) for SPY, QQQ and the seven stocks."""
    H1 = {s: h1_table(px[s], days) for s in px}; out = []
    for d in sorted(days):
        for t in SLOTS:
            b = float(np.mean([H1[s].at[d, t] for s in BIG]) - H1["SPY"].at[d, t]); q = float(H1["QQQ"].at[d, t] - H1["SPY"].at[d, t]); ok = np.isfinite(b) and np.isfinite(q)
            s = (0.5 * (b > cuts["big7"][1]) - 0.25 * (b < cuts["big7"][0]) - 0.25 * (q < cuts["qqq"][0])) if ok else np.nan; out.append(dict(d=int(d), t=int(t), big7=b, qqq=q, small=s))
    return pd.DataFrame(out)


def cuts_filed():
    C = json.load(open(os.path.join(HERE, "hov_result_v1.json")))["cuts_build"]; return dict(big7=C["biggest 7 stocks minus SPY, last hour"], qqq=C["QQQ minus SPY, last hour"])


def di_m(df): ts = pd.to_datetime(df.time_key.astype(str)); return pd.DataFrame(dict(di=(ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64), m=(ts.dt.hour * 60 + ts.dt.minute).astype(np.int64), close=df.close.astype(float)))


def md5(p): return hashlib.md5(open(p, "rb").read()).hexdigest()


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "parity":
        import svs_train2_v1 as V, svs4_train2_v1 as W, svs8_train2_v1 as H, hov_train2_v1 as O
        Fb0 = V.load(*V.PERIODS["build"])[1]
        for nm, (j, how, sg) in W.NEW.items():
            if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
        D = H.load(*V.PERIODS["build"])[0]; D = D[(D.d >= 20231002) & (D.d <= 20231229) & D.t.isin(SLOTS)].reset_index(drop=True); kind, lo, hi, m0, m1, blo = V.PERIODS["build"]; h1, op = O.measures(D, V.PERIODS["build"])
        ref = pd.DataFrame(dict(d=D.d, t=D.t, big7_ref=np.mean([h1[s] for s in BIG], axis=0) - h1["SPY"], qqq_ref=h1["QQQ"] - h1["SPY"])); days = set(int(x) for x in D.d.unique()); cuts = cuts_filed()
        px = {"SPY": O.G["load_bars"](m0, m1, blo, hi)[["di", "m", "close"]]}
        for s in BIG + ("QQQ",): px[s] = di_m(pd.concat([pd.read_parquet(f, columns=["time_key", "close"]) for f in sorted(glob.glob(os.path.join(O.MOO, s, "2023-1*.parquet")))], ignore_index=True))
        M = small_rows(px, days, cuts).merge(ref, on=["d", "t"], how="right"); rs = 0.5 * (M.big7_ref > cuts["big7"][1]) - 0.25 * (M.big7_ref < cuts["big7"][0]) - 0.25 * (M.qqq_ref < cuts["qqq"][0])
        o = dict(rows=int(len(M)), days=len(days), max_abs_big7=float(np.nanmax(np.abs(M.big7 - M.big7_ref))), max_abs_qqq=float(np.nanmax(np.abs(M.qqq - M.qqq_ref))), nan_mismatch=int((M.big7.isna() != M.big7_ref.isna()).sum()), small_diff=int((M.small.fillna(-9) != rs.where(M.big7_ref.notna() & M.qqq_ref.notna(), -9)).sum()), small_counts=M.small.value_counts().to_dict())
        o["PARITY"] = bool(o["max_abs_big7"] < 1e-12 and o["max_abs_qqq"] < 1e-12 and o["nan_mismatch"] == 0 and o["small_diff"] == 0 and o["rows"] > 250); print(json.dumps(o)); json.dump(o, open(os.path.join(HERE, "bt_parity_v1.json"), "w"), indent=1)
    elif mode == "freeze":
        assert not os.path.exists(FROZEN), "frozen already"; assert json.load(open(os.path.join(HERE, "bt_parity_v1.json")))["PARITY"], "parity has not passed"
        fz = dict(first=FIRST, slots=list(SLOTS), big=list(BIG), cuts=cuts_filed(), weights=dict(big7_leading=0.5, big7_lagging=-0.25, qqq_lagging=-0.25), md5={f: md5(os.path.join(HERE, f)) for f in ("bt_fwd_record_train2_v1.py", "bt_fetch_bars_train2_v1.py", "hov_result_v1.json")})
        json.dump(fz, open(FROZEN, "w"), indent=1); os.chmod(FROZEN, 0o444); print("frozen", fz["cuts"])
    elif mode == "record":
        fz = json.load(open(FROZEN)); assert fz["md5"]["bt_fwd_record_train2_v1.py"] == md5(os.path.abspath(__file__)), "the recorder differs from the frozen one"; old = pd.read_csv(ROWS) if os.path.exists(ROWS) else None
        px = {"SPY": di_m(pd.read_parquet(SPY_STORE, columns=["time_key", "close"]))}
        for s in BIG + ("QQQ",):
            p = os.path.join(DIR, "yahoo_%s_1m.parquet" % s)
            if not os.path.exists(p): raise SystemExit("[bt record] no store for %s yet" % s)
            px[s] = di_m(pd.read_parquet(p, columns=["time_key", "close"]))
        spy_days = set(int(x) for x in px["SPY"].di.unique() if x >= fz["first"]); done = set(int(x) for x in old.d.unique()) if old is not None else set(); ready = sorted(d for d in spy_days - done if all(d in set(px[s].di.unique()) for s in px)); wait = sorted(spy_days - done - set(ready))
        if wait: print("[bt record] WAITING for bars of some symbol (LOST if it stays):", wait, flush=True)
        if not ready: print("[bt record] nothing new; sessions stored", len(done), flush=True); sys.exit(0)
        new = small_rows(px, set(ready), fz["cuts"]); allr = new if old is None else pd.concat([old, new], ignore_index=True); assert not allr.duplicated(["d", "t"]).any(); allr.to_csv(ROWS + ".tmp", index=False); os.replace(ROWS + ".tmp", ROWS)
        print("[bt record] stored sessions", ready, "| rows", len(new), "| sessions in all", allr.d.nunique(), flush=True)
