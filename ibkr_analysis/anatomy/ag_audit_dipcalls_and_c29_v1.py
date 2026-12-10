#!/usr/bin/env python3
"""Independent audit of Direction A (`~/dipq/out/`) and Cycle 29 / Direction B (`cycle29_dipdays_0dte_1dte_v1.py`).
Run on train2 only (`nice -n 10 ~/mm/venv/bin/python ag_audit_dipcalls_and_c29_v1.py`), zero spend, no pull.
"""
import glob, hashlib, json, math, os, sys
import numpy as np
import pandas as pd

H = os.path.expanduser("~")
DIPQ = os.path.join(H, "dipq")
OUT_A = os.path.join(DIPQ, "out")
QD_A = os.path.join(DIPQ, "quotes")
sys.path.insert(0, f"{H}/fwdV")
from fwd_v20_tracker_v1 import signals  # noqa: E402


def plain_t(v):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    if len(v) < 2:
        return float("nan")
    return float(v.mean() / (v.std(ddof=1) / math.sqrt(len(v))))


def audit_direction_a():
    print("=== AUDIT OF DIRECTION A (`~/dipq/out/`) ===")
    h = hashlib.sha256(open(os.path.join(DIPQ, "dipcalls_qqq_dia_v1_1.py"), "rb").read()).hexdigest()
    spend = json.load(open(os.path.join(DIPQ, "spend.json")))
    failed = json.load(open(os.path.join(DIPQ, "pull_failed.json")))
    plan = json.load(open(os.path.join(DIPQ, "plan.json")))
    res = json.load(open(os.path.join(OUT_A, "result.json")))
    print(f"SHA256: {h} | spend={spend} | pull_failed={len(failed)} | plan_entries={len(plan)}")

    eq_files = [f for f in sorted(os.listdir(OUT_A)) if f.startswith("equity_")]
    tr_files = [f for f in sorted(os.listdir(OUT_A)) if f.startswith("trades_")]
    nan_eq = sum(
        1 for ef in eq_files
        if pd.read_csv(os.path.join(OUT_A, ef), index_col=0).iloc[:, 0].isna().any()
        or not np.all(np.isfinite(pd.read_csv(os.path.join(OUT_A, ef), index_col=0).iloc[:, 0].to_numpy()))
    )
    min_eq = min(float(pd.read_csv(os.path.join(OUT_A, ef), index_col=0).iloc[:, 0].min()) for ef in eq_files)
    max_acct_diff = max(
        abs(float(pd.read_csv(os.path.join(OUT_A, f"equity_{tf[7:-4]}.csv"), index_col=0).iloc[:, 0].iloc[-1])
            - (5000.0 + float(pd.read_csv(os.path.join(OUT_A, tf))["pnl_usd"].sum())))
        for tf in tr_files
    )
    print(f"Equity CSVs: {len(eq_files)} | NaN/Inf: {nan_eq} | min equity: ${min_eq:.2f} | max accounting diff: ${max_acct_diff:.2f}")

    # Forensic check on all 27 exit_no_quote_zero trades
    T3 = pd.read_csv(os.path.join(OUT_A, "trades_3fund_ask_bid_frac_fee.csv"))
    z_tr = T3[T3["prem_out"] == 0.0]
    z_cats = {"worthless_bid0_ask_pos": 0, "no_symbol_rows_in_window": 0, "positive_bid_dropped_for_bad_ask": 0, "both_zero_or_nan": 0}
    for r in z_tr.itertuples():
        pq = os.path.join(QD_A, f"{r.exit}.parquet")
        if not os.path.exists(pq):
            z_cats["no_symbol_rows_in_window"] += 1; continue
        df = pd.read_parquet(pq)
        if not len(df):
            z_cats["no_symbol_rows_in_window"] += 1; continue
        sub = df[df["symbol"].astype(str).str.replace(" ", "", regex=False) == r.symbol]
        if not len(sub):
            z_cats["no_symbol_rows_in_window"] += 1; continue
        ts = pd.to_datetime(sub.ts_recv, utc=True).dt.tz_convert("America/New_York")
        m = ts.dt.hour * 60 + ts.dt.minute
        sub_w = sub[((m >= 945) & (m <= 955)) | ((m >= 765) & (m <= 775))]
        if not len(sub_w):
            z_cats["no_symbol_rows_in_window"] += 1; continue
        last = sub_w.iloc[-1]
        b, a = float(last.bid_px_00), float(last.ask_px_00)
        if np.isfinite(b) and b > 0 and (not np.isfinite(a) or a <= 0):
            z_cats["positive_bid_dropped_for_bad_ask"] += 1
        elif (not np.isfinite(b) or b <= 0) and (np.isfinite(a) and a > 0):
            z_cats["worthless_bid0_ask_pos"] += 1
        else:
            z_cats["both_zero_or_nan"] += 1
    print("Exit_no_quote_zero breakdown:", z_cats)

    # Per-trade post-$1.40-commission returns & causal vs ex-post overlap
    T_spy = pd.read_csv(os.path.join(OUT_A, "trades_SPY_ask_bid_frac_fee.csv"))
    all_dates = pd.read_csv(os.path.join(OUT_A, "equity_3fund_ask_bid_frac.csv"), index_col=0).index.tolist()
    spy_hold_days = {d for r in T_spy.itertuples() for d in all_dates if r.entry <= d <= r.exit}
    spy_open_or_trig = {d for r in T_spy.itertuples() for d in all_dates if r.entry <= d < r.exit} | set(T_spy["entry"])

    for f in ("SPY", "QQQ", "DIA"):
        Tf = pd.read_csv(os.path.join(OUT_A, f"trades_{f}_ask_bid_frac_fee.csv"))
        fee_sh = 0.007 + np.where(Tf["prem_out"] > 0, 0.007, 0.0)
        Tf["net_pct"] = ((Tf["prem_out"] - Tf["prem_in"] - fee_sh) / Tf["prem_in"]) * 100.0
        print(f"{f} ALL (n={len(Tf)}): pre_fee={Tf['ret_pct'].mean():+.2f}% (t={plain_t(Tf['ret_pct']):+.2f}) | post_$1.40_fee={Tf['net_pct'].mean():+.2f}% (t={plain_t(Tf['net_pct']):+.2f})")
        if f != "SPY":
            expost_ov = [any(d in spy_hold_days for d in all_dates if r.entry <= d <= r.exit) for r in Tf.itertuples()]
            causal_ov = Tf["entry"].isin(spy_open_or_trig)
            print(f"  {f} ex-post NO overlap [entry..exit]: n={int((~np.array(expost_ov)).sum())}, pre_fee={Tf.loc[~np.array(expost_ov),'ret_pct'].mean():+.1f}%")
            print(f"  {f} CAUSAL SPY flat at entry: n={int((~causal_ov).sum())}, pre_fee={Tf.loc[~causal_ov,'ret_pct'].mean():+.1f}%, post_fee={Tf.loc[~causal_ov,'net_pct'].mean():+.2f}% (t={plain_t(Tf.loc[~causal_ov,'net_pct']):+.2f})")
            print(f"  {f} CAUSAL SPY open/trig at entry: n={int(causal_ov.sum())}, pre_fee={Tf.loc[causal_ov,'ret_pct'].mean():+.1f}%, post_fee={Tf.loc[causal_ov,'net_pct'].mean():+.2f}% (t={plain_t(Tf.loc[causal_ov,'net_pct']):+.2f})")
        sigs = [p for p in plan.values() if p["fund"] == f]
        in_pos = sum(1 for p in sigs if any(row.entry < p["date"] <= row.exit for row in Tf.itertuples()))
        notes = res[f"{f} alone | ask_bid | fractional"]["notes"]
        print(f"  {f} drop reconcile: {len(sigs)} == {len(Tf)} trades + {in_pos} in_pos + {sum(v for k,v in notes.items() if k!='exit_no_quote_zero')} drops")


def audit_cycle29():
    print("\n=== AUDIT OF CYCLE 29 / DIRECTION B ===")
    R = pd.read_csv(f"{H}/mm/conf_v1/cycle29_sessions_v1.csv").set_index("date")
    DAYS = list(R.index)
    PREV = {DAYS[i + 1]: DAYS[i] for i in range(len(DAYS) - 1)}
    sig = R[R["tg"].notna()].copy()
    print(f"Sessions={len(R)} | sig={len(sig)} | f1_n={sig['f1'].notna().sum()}")

    FILES = {}
    for sub in ("friend2_spx", "friend_spx"):
        for f in glob.glob(os.path.join(H, "mm", "gex", sub, "*.cbbo.parquet")):
            FILES[os.path.basename(f)[:10]] = f

    # 1) 16:00 NY post-SPY-close SPXW curbside entry check
    f1_at_960 = []
    for x in sig.index:
        d = PREV.get(x)
        if not d or d not in FILES or x not in FILES:
            continue
        qd = pd.read_parquet(FILES[d], columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"])
        qd["qm"] = (qd.ts_recv.dt.tz_convert("America/New_York").dt.hour * 60 + qd.ts_recv.dt.tz_convert("America/New_York").dt.minute).astype(int)
        s_str = qd.symbol.astype(str)
        exp_osi = x[2:4] + x[5:7] + x[8:10]
        q960 = qd[(s_str.str[:6].str.strip() == "SPXW") & (qd["qm"] == 960) & (s_str.str[6:12] == exp_osi)].copy()
        if not len(q960):
            continue
        s9 = q960.symbol.astype(str)
        q960["cp"] = s9.str[12]; q960["K"] = s9.str[13:21].astype(int) / 1000
        q960 = q960.drop_duplicates(["cp", "K"])
        c = q960[q960.cp == "C"].set_index("K"); p = q960[q960.cp == "P"].set_index("K")
        ks = c.index.intersection(p.index)
        if not len(ks):
            continue
        diff = ((c.bid_px_00.reindex(ks) + c.ask_px_00.reindex(ks)) / 2 - (p.bid_px_00.reindex(ks) + p.ask_px_00.reindex(ks)) / 2).abs().dropna()
        if not len(diff):
            continue
        K_in = diff.idxmin(); ask_in = float(c.ask_px_00[K_in])
        if not (np.isfinite(ask_in) and ask_in > 0):
            continue
        qx = pd.read_parquet(FILES[x], columns=["ts_recv", "symbol", "bid_px_00"])
        qx["qm"] = (qx.ts_recv.dt.tz_convert("America/New_York").dt.hour * 60 + qx.ts_recv.dt.tz_convert("America/New_York").dt.minute).astype(int)
        sx = qx.symbol.astype(str)
        qx = qx[(sx.str[:6].str.strip() == "SPXW") & (sx.str[6:12] == exp_osi) & (sx.str[12] == "C") & (sx.str[13:21].astype(int) / 1000 == K_in) & (qx.qm >= 955) & (qx.qm <= 958)]
        if len(qx):
            b_raw = float(qx.sort_values("qm").bid_px_00.iloc[0])
            b_out = b_raw if (np.isfinite(b_raw) and b_raw > 0) else 0.0
            f1_at_960.append((b_out - ask_in - 0.026) / ask_in * 100.0)
    arr960 = np.array(f1_at_960)
    print(f"F1 entered at 16:00 NY (post-SPY-close, n={len(arr960)}): mean={arr960.mean():+.2f}%, t={plain_t(arr960):+.2f}")

    # 2) Causal 15:55 SPY signal check
    S_df = pd.read_csv(f"{H}/fwdD/data/SPY_daily_current.csv"); S_df["date"] = S_df.date.astype(str).str[:10]
    dv_df = pd.read_csv(f"{H}/fwdD/data/SPY_div_current.csv")
    VX = pd.read_csv(f"{H}/mm/oos/VIX_History_ext.csv"); VX["date"] = pd.to_datetime(VX.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
    vm = VX.set_index("date").CLOSE; v_arr = np.array([vm.get(x, np.nan) for x in S_df.date.values])
    d_idx = {d: i for i, d in enumerate(S_df.date.values)}
    m1_map = {}
    for mf in sorted(glob.glob(f"{H}/mm/in/moomoo/1m/SPY/*.parquet")):
        if os.path.basename(mf)[:7] < "2022-04":
            continue
        df1 = pd.read_parquet(mf, columns=["time_key", "high", "low", "close"])
        ts = pd.to_datetime(df1["time_key"])
        df1["d"] = ts.dt.strftime("%Y-%m-%d"); df1["m"] = ts.dt.hour * 60 + ts.dt.minute
        for d_k, g in df1[(df1["m"] >= 571) & (df1["m"] <= 955)].groupby("d"):
            m1_map[d_k] = (float(g["high"].max()), float(g["low"].min()), float(g["close"].iloc[-1]))

    causal_x = []
    for x in R.index:
        d = PREV.get(x)
        if not d or d not in m1_map or d not in d_idx:
            continue
        idx = d_idx[d]
        sub_S = S_df.iloc[:idx + 1].copy()
        sub_S.iloc[-1, sub_S.columns.get_loc("high")], sub_S.iloc[-1, sub_S.columns.get_loc("low")], sub_S.iloc[-1, sub_S.columns.get_loc("close")] = m1_map[d]
        G_c = signals(sub_S, dv_df, v_arr[:idx + 1])
        if any(G_c[tg][-1] for tg in ("A", "B", "C")):
            causal_x.append(x)
    f1_c = R.loc[causal_x, "f1"].dropna()
    print(f"F1 with 15:55 causal SPY signal (n={len(f1_c)}): mean={f1_c.mean():+.2f}%, t={plain_t(f1_c):+.2f}")


if __name__ == "__main__":
    audit_direction_a()
    audit_cycle29()
