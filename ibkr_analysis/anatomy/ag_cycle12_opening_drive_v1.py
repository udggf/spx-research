"""Cycle 12 Stage 1: First-15-Minutes (09:36 / 09:41 / 09:46) Opening-Drive Breakout + Multi-TA/Trend/VIX-Term-Structure + Free-Spread Scaling.
Pre-registration: PREREG_2026-12-01_cycle12-opening-drive-0935-0950_v1.md (filed 2026-12-01 10:39 AEST).
Data: Stage 1 ONLY (2016-2023 SPY 0DTE quotes on train2, 1,204 days). Zero 2024-26 data touched.
  ~/mm/venv/bin/python -u ~/mm/z15/ag_cycle12_opening_drive_v1.py"""
import os, json
import numpy as np
import pandas as pd

MM = os.path.expanduser("~/mm")
OPTD = os.path.join(MM, "in", "opra_0dte")
OUT = os.path.join(MM, "z15")
NS = 392
COMM_LEG = 0.70  # $0.70/contract/leg


def load_opra(date):
    f = os.path.join(OPTD, f"{date}.parquet")
    if not os.path.exists(f):
        return None
    q = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"])
    if not len(q):
        return None
    ts = q.index.tz_convert("America/New_York")
    si = (ts.hour * 60 + ts.minute).values.astype(int) - 570
    sym = q["symbol"].astype(str)
    typ = np.where(sym.str[12].values == "C", 0, 1)
    k1000 = sym.str[13:21].astype(int).values
    ok = (si >= 0) & (si < NS) & (k1000 % 1000 == 0)
    if not ok.any():
        return None
    K = np.unique(k1000[ok] // 1000)
    ki = np.searchsorted(K, k1000[ok] // 1000)
    B = np.full((2, len(K), NS), np.nan)
    A = np.full((2, len(K), NS), np.nan)
    H = np.zeros((2, len(K), NS), dtype=bool)
    B[typ[ok], ki, si[ok]] = q["bid_px_00"].values[ok].astype(float)
    A[typ[ok], ki, si[ok]] = q["ask_px_00"].values[ok].astype(float)
    H[typ[ok], ki, si[ok]] = True
    return dict(K=K, B=B, A=A, H=H)


def atm_idx(Q, si):
    ca, cb = Q["A"][0, :, si], np.nan_to_num(Q["B"][0, :, si], nan=0.0)
    pa, pb = Q["A"][1, :, si], np.nan_to_num(Q["B"][1, :, si], nan=0.0)
    ok = np.isfinite(ca) & (ca > 0) & np.isfinite(pa) & (pa > 0)
    if not ok.any():
        return None
    dlt = np.where(ok, np.abs((ca + cb) / 2.0 - (pa + pb) / 2.0), 1e18)
    return int(np.argmin(dlt))


def sim_exit(Q, si_ent, side, exit_mode):
    kx = atm_idx(Q, si_ent)
    if kx is None:
        return None
    r = 0 if side > 0 else 1
    a0 = float(Q["A"][r, kx, si_ent])
    if not (np.isfinite(a0) and a0 >= 0.15):
        return None

    avail = np.nonzero(Q["H"][r, kx, si_ent + 1:386])[0] + (si_ent + 1)
    if not len(avail):
        return None

    if exit_mode in ("TIME_30M", "TIME_60M"):
        H_min = 30 if exit_mode == "TIME_30M" else 60
        target = min(si_ent + H_min, 385)
        sub = avail[avail >= target]
        s_ex = int(sub[0]) if len(sub) else int(avail[-1])
        b1 = float(np.nan_to_num(Q["B"][r, kx, s_ex], nan=0.0))
        usd = (b1 - a0) * 100.0 - 2 * COMM_LEG
        return dict(cost=a0 * 100.0, usd=usd, ret=usd / (a0 * 100.0) * 100.0)

    if exit_mode == "CLOCK_10M_RUN60":
        # Check at si_ent + 10: if bid <= a0, cut immediately; else hold to si_ent + 60 (or -15% trail from peak)
        peak = a0
        checked_10 = False
        target = min(si_ent + 60, 385)
        for s in avail:
            s = int(s)
            b = float(np.nan_to_num(Q["B"][r, kx, s], nan=0.0))
            if b > peak:
                peak = b
            if not checked_10 and s >= si_ent + 10:
                checked_10 = True
                if b <= a0:
                    usd = (b - a0) * 100.0 - 2 * COMM_LEG
                    return dict(cost=a0 * 100.0, usd=usd, ret=usd / (a0 * 100.0) * 100.0)
            if checked_10 and peak > a0 * 1.05 and b <= peak * 0.85:
                usd = (b - a0) * 100.0 - 2 * COMM_LEG
                return dict(cost=a0 * 100.0, usd=usd, ret=usd / (a0 * 100.0) * 100.0)
            if s >= target:
                usd = (b - a0) * 100.0 - 2 * COMM_LEG
                return dict(cost=a0 * 100.0, usd=usd, ret=usd / (a0 * 100.0) * 100.0)
        b = float(np.nan_to_num(Q["B"][r, kx, int(avail[-1])], nan=0.0))
        usd = (b - a0) * 100.0 - 2 * COMM_LEG
        return dict(cost=a0 * 100.0, usd=usd, ret=usd / (a0 * 100.0) * 100.0)

    if exit_mode == "LOCK_SPREAD_25":
        # If long leg bid >= 1.25 * a0 before si_ent+60, sell $1 OTM leg at bid and hold vertical to 15:55
        k_long = Q["K"][kx]
        k_short = k_long + 1 if side > 0 else k_long - 1
        j_sh = np.searchsorted(Q["K"], k_short)
        has_sh = j_sh < len(Q["K"]) and Q["K"][j_sh] == k_short
        target = min(si_ent + 60, 385)
        for s in avail:
            s = int(s)
            b = float(np.nan_to_num(Q["B"][r, kx, s], nan=0.0))
            if has_sh and b >= a0 * 1.25 and s < 380:
                b_sh = float(np.nan_to_num(Q["B"][r, j_sh, s], nan=0.0))
                if b_sh > 0.01:
                    # Short leg sold at b_sh; close spread at 15:55 (or last avail <= 385)
                    s_ex = int(avail[-1])
                    b_l_ex = float(np.nan_to_num(Q["B"][r, kx, s_ex], nan=0.0))
                    a_s_ex = float(Q["A"][r, j_sh, s_ex]) if Q["H"][r, j_sh, s_ex] and np.isfinite(Q["A"][r, j_sh, s_ex]) else b_l_ex
                    sp_ex = min(max(b_l_ex - a_s_ex, 0.0), 1.0)
                    usd = (sp_ex + b_sh - a0) * 100.0 - 4 * COMM_LEG
                    return dict(cost=a0 * 100.0, usd=usd, ret=usd / (a0 * 100.0) * 100.0)
            if s >= target:
                usd = (b - a0) * 100.0 - 2 * COMM_LEG
                return dict(cost=a0 * 100.0, usd=usd, ret=usd / (a0 * 100.0) * 100.0)
        b = float(np.nan_to_num(Q["B"][r, kx, int(avail[-1])], nan=0.0))
        usd = (b - a0) * 100.0 - 2 * COMM_LEG
        return dict(cost=a0 * 100.0, usd=usd, ret=usd / (a0 * 100.0) * 100.0)
    return None


def eval_c12(df, label):
    if len(df) < 10:
        return dict(label=label, n=int(len(df)))
    r = df["ret"].values
    yrs = df["year"].values
    rng = np.random.default_rng(11)
    idx = rng.integers(0, len(r), size=(4000, len(r)))
    b95 = float(np.quantile(r[idx].mean(axis=1), 0.05))
    h1 = float(r[yrs < 2020].mean()) if (yrs < 2020).any() else float("nan")
    h2 = float(r[yrs >= 2020].mean()) if (yrs >= 2020).any() else float("nan")
    ym = df.groupby("year")["ret"].mean()
    yp = int((ym > 0).sum()); ny = int(len(ym))
    wo2_parts = [np.sort(g.ret.values)[:-2] for _, g in df.groupby("year") if len(g) > 2]
    wo2 = float(np.concatenate(wo2_parts).mean()) if wo2_parts else float("nan")
    c_m = float(df[df.side > 0].ret.mean()) if (df.side > 0).any() else float("nan")
    p_m = float(df[df.side < 0].ret.mean()) if (df.side < 0).any() else float("nan")
    return dict(
        label=label, n=int(len(df)), win=round(float((r > 0).mean() * 100), 1),
        mean=round(float(r.mean()), 2), b95=round(b95, 2), wo2yr=round(wo2, 2),
        h1=round(h1, 2), h2=round(h2, 2), yrs_pos=f"{yp}/{ny}",
        calls=round(c_m, 2), puts=round(p_m, 2),
    )


def main():
    print("Loading 2016-2023 SPY 1m panel + VIX term structure...", flush=True)
    # Use confluence_v1 SPY 1m panel on train2
    P = pd.read_parquet(os.path.join(MM, "in", "spy_1m_2016_2023_panel.parquet"))
    # Detect columns
    print("Panel cols:", list(P.columns)[:12], "shape:", P.shape, flush=True)
    # Standardize panel format
    if "date" in P.columns and "m" in P.columns:
        S = P
    else:
        # Handle context_lib Panel format (date, minute, open/high/low/close/volume)
        colmap = {"d": "date", "open": "o", "high": "h", "low": "l", "close": "c", "volume": "v", "minute": "m"}
        S = P.rename(columns={k: v for k, v in colmap.items() if k in P.columns})
        if "date" not in S.columns and isinstance(S.index, pd.MultiIndex):
            S = S.reset_index()
        S["date"] = S["date"].astype(str).str[:10]
        if S["m"].max() < 400:
            S["m"] = S["m"].astype(int) + 570
    S = S[(S.m >= 570) & (S.m < 960)].sort_values(["date", "m"]).reset_index(drop=True)

    # Daily close & prior 20-day EMA (strictly lagged!)
    D = S.groupby("date").agg(do=("o", "first"), dh=("h", "max"), dl=("l", "min"), dc=("c", "last")).reset_index().sort_values("date")
    D["ema20_prev"] = D["dc"].ewm(span=20, adjust=False).mean().shift(1)
    D["prev_c"] = D["dc"].shift(1)
    d_map = D.set_index("date")[["do", "ema20_prev", "prev_c"]].to_dict("index")

    # VIX term structure (prior close, lagged 1 trading day!)
    vix = pd.read_csv(os.path.join(OUT, "VIX_daily.csv")).sort_values("date").reset_index(drop=True)
    v9 = pd.read_csv(os.path.join(OUT, "VIX9D_daily.csv")).sort_values("date").reset_index(drop=True)
    v3 = pd.read_csv(os.path.join(OUT, "VIX3M_daily.csv")).sort_values("date").reset_index(drop=True)
    vm = vix[["date", "close"]].rename(columns={"close": "vix"}).merge(
        v9[["date", "close"]].rename(columns={"close": "vix9d"}), on="date", how="left"
    ).merge(v3[["date", "close"]].rename(columns={"close": "vix3m"}), on="date", how="left").sort_values("date")
    vm["prev_vix"] = vm["vix"].shift(1)
    vm["prev_ratio"] = (vm["vix9d"] / vm["vix3m"]).shift(1)
    v_map = vm.set_index("date")[["prev_vix", "prev_ratio"]].to_dict("index")

    # Compute opening-bar stats per day for 5m (570..574 -> ent 576), 10m (570..579 -> ent 581), 15m (570..584 -> ent 586)
    open_stats = {}
    day_list = sorted(S.date.unique())
    vol_hist = {5: [], 10: [], 15: []}
    SG = {d: g for d, g in S.groupby("date")}
    for d in day_list:
        g = SG[d]
        dm = d_map[d]
        for w, si_ent in ((5, 6), (10, 11), (15, 16)):
            sub = g[(g.m >= 570) & (g.m < 570 + w)]
            if len(sub) < w - 1:
                continue
            o0, h0, l0, c0, v0 = float(sub.o.iloc[0]), float(sub.h.max()), float(sub.l.min()), float(sub.c.iloc[-1]), float(sub.v.sum())
            rg = max(h0 - l0, 1e-4)
            body_frac = (c0 - o0) / rg
            med_v = float(np.median(vol_hist[w][-20:])) if len(vol_hist[w]) >= 10 else np.nan
            vol_hist[w].append(v0)
            v_ok = bool(np.isfinite(med_v) and v0 >= med_v)
            gap = (o0 - dm["prev_c"]) / dm["prev_c"] if np.isfinite(dm["prev_c"]) else np.nan
            above_ema = bool(np.isfinite(dm["ema20_prev"]) and c0 > dm["ema20_prev"])
            below_ema = bool(np.isfinite(dm["ema20_prev"]) and c0 < dm["ema20_prev"])
            open_stats[(d, w)] = dict(
                si_ent=si_ent, body_frac=body_frac, v_ok=v_ok, gap=gap,
                above_ema=above_ema, below_ema=below_ema,
                # Drive signal: solid directional opening bar (>=0.55 body) + volume surge + trend/gap alignment
                drive_raw=1 if (body_frac >= 0.55 and v_ok) else (-1 if (body_frac <= -0.55 and v_ok) else 0),
                drive_trend=1 if (body_frac >= 0.55 and v_ok and above_ema and np.isfinite(gap) and gap >= -0.002)
                            else (-1 if (body_frac <= -0.55 and v_ok and below_ema and np.isfinite(gap) and gap <= 0.002) else 0),
            )

    opra_days = sorted(f[:-8] for f in os.listdir(OPTD) if f.endswith(".parquet") and "2016-01-01" <= f[:-8] <= "2023-12-31")
    print(f"OPRA 2016-2023 expiry days: {len(opra_days)}", flush=True)
    rng = np.random.default_rng(7)

    rows = []
    for i, d in enumerate(opra_days):
        Q = load_opra(d)
        if Q is None:
            continue
        yr = int(d[:4])
        vm_d = v_map.get(d, {})
        pvix = vm_d.get("prev_vix", np.nan)
        pratio = vm_d.get("prev_ratio", np.nan)
        for w in (5, 10, 15):
            st = open_stats.get((d, w))
            if st is None:
                continue
            si_ent = st["si_ent"]
            # Price both Call (+1) and Put (-1) across all 4 exits so we can score signal & random-side control cleanly
            rside = int(rng.choice([-1, 1]))
            for exm in ("TIME_30M", "TIME_60M", "CLOCK_10M_RUN60", "LOCK_SPREAD_25"):
                for sd in (1, -1):
                    res = sim_exit(Q, si_ent, sd, exm)
                    if res is None:
                        continue
                    rows.append(dict(
                        date=d, year=yr, w=w, exm=exm, side=sd,
                        is_rand=(sd == rside),
                        is_raw=(st["drive_raw"] == sd),
                        is_trend=(st["drive_trend"] == sd),
                        prev_vix=pvix, prev_ratio=pratio,
                        **res,
                    ))
        if (i + 1) % 300 == 0:
            print(f"  processed {i + 1}/{len(opra_days)} days...", flush=True)

    DF = pd.DataFrame(rows)
    out = {}
    for w in (5, 10, 15):
        print(f"\n==================== OPENING DRIVE {w}m (entry 09:{31+w:02d} NY, 2016-2023) ====================")
        out[str(w)] = []
        Dw = DF[DF.w == w]
        for exm in ("TIME_30M", "TIME_60M", "CLOCK_10M_RUN60", "LOCK_SPREAD_25"):
            De = Dw[Dw.exm == exm]
            r_ctrl = eval_c12(De[De.is_rand], f"RAND {exm}")
            out[str(w)].append(r_ctrl)
            print(f"  {r_ctrl['label']:32s} | n={r_ctrl['n']:4d} win={r_ctrl.get('win',0):4.1f}% mean={r_ctrl.get('mean',0):+6.2f}% b95={r_ctrl.get('b95',0):+6.2f}% H1/H2={r_ctrl.get('h1',0):+5.2f}/{r_ctrl.get('h2',0):+5.2f} yrs+={r_ctrl.get('yrs_pos','-')}")
            for sig_name, sig_col in (("DRIVE_RAW", "is_raw"), ("DRIVE_TREND", "is_trend")):
                Ds = De[De[sig_col]]
                regimes = [
                    ("ALL", np.ones(len(Ds), bool)),
                    ("CONTANGO", (Ds.prev_ratio < 0.95).values),
                    ("BACKWARD", (Ds.prev_ratio >= 1.00).values),
                    ("VIX>=20",  (Ds.prev_vix >= 20.0).values),
                ]
                for rnm, msk in regimes:
                    s = eval_c12(Ds[msk], f"{sig_name} {rnm} {exm}")
                    s["vs_rand"] = round(s.get("mean", float("nan")) - r_ctrl.get("mean", float("nan")), 2)
                    out[str(w)].append(s)
                    if rnm == "ALL" or (s.get("n", 0) >= 60 and s.get("mean", -99) > 0):
                        print(f"    {s['label']:34s} | n={s['n']:4d} win={s.get('win',0):4.1f}% mean={s.get('mean',0):+6.2f}% (vsR {s['vs_rand']:+5.2f}) b95={s.get('b95',0):+6.2f}% wo2={s.get('wo2yr',0):+5.2f}% H1/H2={s.get('h1',0):+5.2f}/{s.get('h2',0):+5.2f} yrs+={s.get('yrs_pos','-')} C/P={s.get('calls',0):+5.1f}/{s.get('puts',0):+5.1f}")

    with open(os.path.join(OUT, "cycle12_stage1_results.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("\nDONE. Saved cycle12_stage1_results.json", flush=True)


if __name__ == "__main__":
    main()
