"""v4 Part 1: Market-Only Candidate Tests on Clean Pool D (141 days, 120 with 0DTE quotes).

Pre-registered in PREREG_2026-11-30_v4_part1_market_poolD_v1.md (2026-11-30 22:46 AEST).
Local execution only. Zero owner trade rows printed or saved.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time

import numpy as np
import pandas as pd

AN = os.path.dirname(os.path.abspath(__file__))
os.chdir(AN)
sys.path.insert(0, AN)

import claude_spy0dte_quotes_v1 as Q  # noqa: E402

# Load FastMarketSimulator from ag_midline_test_v1.py
G = {"np": np, "math": math, "pd": pd}
_s2 = open(os.path.join(AN, "ag_midline_test_v1.py"), encoding="utf8").read()
exec(_s2.split("def norm_cdf")[1].split("def eval_part1_rule")[0].replace("(z):", "def norm_cdf(z):", 1), G)
FastMarketSimulator = G["FastMarketSimulator"]

FLAT_UNIT = 2305.0
GRID_MINS = np.arange(575, 935, 5, dtype=np.int32)  # 575, 580, ..., 930 (72 points/day)


def day_clustered_t(days_arr: np.ndarray, rets_arr: np.ndarray) -> tuple[float, float]:
    n = len(rets_arr)
    if n < 3:
        return float("nan"), float("nan")
    mu = float(np.mean(rets_arr))
    df = pd.DataFrame({"d": days_arr, "e": rets_arr - mu})
    s_d = df.groupby("d")["e"].sum().to_numpy(dtype=np.float64)
    g = len(s_d)
    if g < 2:
        return mu, float("nan")
    var_mu = (g / (g - 1.0)) * float(np.sum(s_d ** 2)) / (n ** 2)
    se = math.sqrt(max(var_mu, 1e-16))
    return mu, mu / se


def build_pools(spy: pd.DataFrame) -> tuple[list[str], list[str]]:
    post_days = sorted([d for d in spy["date"].unique() if d >= "2025-10-13"])
    P = pd.read_csv(os.path.join(AN, "owner_real_trades_decompose_v2.csv"), usecols=["date", "m", "zone"])
    v3_37 = set(P[(P.zone == "US hours") & (P.m > 570) & (P.date >= "2025-10-13")]["date"])

    spx_k = json.load(open(os.path.join(AN, "..", "paper_bots", "spx_desk_key_LOCAL_ONLY.json"), encoding="utf8"))
    s45_79 = {v["date"] for k, v in spx_k.items() if "s045" <= k <= "s079"}
    pb_k = json.load(open(os.path.join(AN, "..", "paper_bots", "playback_key_LOCAL_ONLY.json"), encoding="utf8"))
    pb_400 = {v["date"] for v in pb_k.values()}

    pool_D = [d for d in post_days if d not in (v3_37 | s45_79 | pb_400)]

    other_desk = {v["date"] for k, v in spx_k.items() if k < "s045"}
    for fn in ("replay_desk_key_v1.json", "teachback_key_v1_LOCAL_ONLY.json", "botcheck_key_LOCAL_ONLY.json"):
        fp = os.path.join(AN, "..", "paper_bots", fn)
        if os.path.exists(fp):
            kd = json.load(open(fp, encoding="utf8"))
            other_desk |= {v["date"] for v in (kd.values() if isinstance(kd, dict) else kd)}
    pool_strict = [d for d in pool_D if d not in other_desk]
    return pool_D, pool_strict


def precompute_day_features_and_exits(spy: pd.DataFrame, sim: FastMarketSimulator, pool_D: list[str]) -> dict:
    # Also compute 5m ATR20 across continuous SPY history for M3b
    spy_s = spy.sort_values(["date", "m"]).reset_index(drop=True)
    spy_s["b5"] = (spy_s["m"] // 5) * 5
    b5 = spy_s.groupby(["date", "b5"], sort=False).agg(
        o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last")
    ).reset_index()
    prev_c5 = b5["c"].shift(1)
    tr5 = np.maximum(b5["h"] - b5["l"], np.maximum((b5["h"] - prev_c5).abs(), (b5["l"] - prev_c5).abs()))
    b5["atr20"] = tr5.rolling(20, min_periods=10).mean().shift(1)  # strictly prior 20 closed 5m bars!
    b5_map = {(r.date, int(r.b5) + 5): (float(r.o), float(r.h), float(r.l), float(r.c), float(r.atr20) if np.isfinite(r.atr20) else 1.0)
              for r in b5.itertuples(index=False)}

    n_d = len(pool_D)
    n_g = len(GRID_MINS)
    # Exits: 0=E2_15, 1=f10, 2=f5; Sides: 0=Long(+1), 1=Short(-1)
    ret_grid = np.full((n_d, n_g, 3, 2), np.nan, dtype=np.float64)
    exm_grid = np.zeros((n_d, n_g, 3, 2), dtype=np.int32)

    day_feats = {}
    auction_flags = []

    for di, d in enumerate(pool_D):
        m_arr, o_arr, h_arr, l_arr, c_arr, v_arr = sim.by[d]
        m2i = sim.m2idx[d]
        hod = np.maximum.accumulate(h_arr)
        lod = np.minimum.accumulate(l_arr)

        # Flag closing-auction jumps >= 0.25% on final bar m=959 vs m=958
        if 959 in m2i and 958 in m2i:
            j_auc = abs(c_arr[m2i[959]] / c_arr[m2i[958]] - 1.0) * 100.0
            if j_auc >= 0.25:
                auction_flags.append((d, round(float(j_auc), 3)))

        pos_rng = np.full(n_g, np.nan)
        rng_so_far = np.full(n_g, np.nan)
        d30 = np.full(n_g, np.nan)
        imp5_sgn = np.zeros(n_g, dtype=np.int32)
        s0_px = np.full(n_g, np.nan)

        # Opening 5m move (570..574) known at t=575
        open5_sgn = 0
        if 570 in m2i and 574 in m2i:
            diff_o5 = float(c_arr[m2i[574]] - o_arr[m2i[570]])
            open5_sgn = 1 if diff_o5 > 0 else (-1 if diff_o5 < 0 else 0)

        for gi, t in enumerate(GRID_MINS):
            t_int = int(t)
            k = m2i.get(t_int - 1)
            if k is None:
                continue
            px = float(c_arr[k])
            s0_px[gi] = px
            rg = float(hod[k] - lod[k])
            rng_so_far[gi] = rg
            pos_rng[gi] = (px - float(lod[k])) / max(rg, 1e-6)
            k30 = m2i.get(t_int - 31)
            if k30 is not None:
                d30[gi] = px - float(c_arr[k30])

            b5_tup = b5_map.get((d, t_int))
            if b5_tup is not None:
                o5, h5, l5, c5, a5 = b5_tup
                r5 = max(h5 - l5, 1e-6)
                if (c5 - o5) >= 1.5 * a5 and (c5 - l5) / r5 >= 0.75:
                    imp5_sgn[gi] = 1
                elif (o5 - c5) >= 1.5 * a5 and (h5 - c5) / r5 >= 0.75:
                    imp5_sgn[gi] = -1

            for si, sgn in enumerate((1, -1)):
                ex_e2 = min(int(sim.e2_exit_min(d, t_int, sgn, cap=15)), 958)
                ex_10 = min(t_int + 10, 958)
                ex_05 = min(t_int + 5, 958)
                for ei, exm in enumerate((ex_e2, ex_10, ex_05)):
                    exm_grid[di, gi, ei, si] = exm
                    ret_grid[di, gi, ei, si] = sim.signed_ret(d, t_int, sgn, exm)

        day_feats[d] = dict(
            di=di, open5_sgn=open5_sgn, pos_rng=pos_rng, rng=rng_so_far, d30=d30, imp5_sgn=imp5_sgn, s0_px=s0_px
        )

    return dict(ret_grid=ret_grid, exm_grid=exm_grid, day_feats=day_feats, auction_flags=auction_flags)


def generate_rule_trades(pool_days: list[str], data: dict, rule_name: str, exit_idx: int) -> list[tuple]:
    """Sequential flat-only execution per day: returns list of (di, d, gi, t, sgn, exm, ret, s0)."""
    ret_grid = data["ret_grid"]
    exm_grid = data["exm_grid"]
    df_map = data["day_feats"]
    trades = []

    for d in pool_days:
        f = df_map[d]
        di = f["di"]
        free_at = 0

        if rule_name in ("M3a_open5m_mom", "B3a_open5m_fade"):
            sgn = f["open5_sgn"]
            if rule_name == "B3a_open5m_fade":
                sgn = -sgn
            if sgn != 0 and np.isfinite(f["s0_px"][0]):
                si = 0 if sgn > 0 else 1
                exm = int(exm_grid[di, 0, exit_idx, si])
                r = float(ret_grid[di, 0, exit_idx, si])
                if np.isfinite(r):
                    trades.append((di, d, 0, int(GRID_MINS[0]), sgn, exm, r, float(f["s0_px"][0])))
            continue

        for gi, t in enumerate(GRID_MINS):
            t_int = int(t)
            if t_int < free_at or not np.isfinite(f["s0_px"][gi]):
                continue

            sgn = 0
            if rule_name == "M1_put_bot3rd":
                if t_int >= 600 and f["rng"][gi] >= 0.20 and f["pos_rng"][gi] < (1.0 / 3.0):
                    sgn = -1
            elif rule_name == "B1_put_midtop":
                if t_int >= 600 and f["rng"][gi] >= 0.20 and f["pos_rng"][gi] >= (1.0 / 3.0):
                    sgn = -1
            elif rule_name == "M2a_call_10_11":
                if 600 <= t_int <= 655:
                    sgn = +1
            elif rule_name == "B2_call_other_hrs":
                if t_int < 600 or t_int >= 660:
                    sgn = +1
            elif rule_name == "M2b_call_10_11_with30m":
                if 600 <= t_int <= 655 and np.isfinite(f["d30"][gi]) and f["d30"][gi] > 0:
                    sgn = +1
            elif rule_name == "M2c_call_10_11_against30m":
                if 600 <= t_int <= 655 and np.isfinite(f["d30"][gi]) and f["d30"][gi] <= 0:
                    sgn = +1
            elif rule_name == "M3b_imp5m_cont":
                if t_int >= 600 and f["imp5_sgn"][gi] != 0:
                    sgn = int(f["imp5_sgn"][gi])
            elif rule_name == "B3b_imp5m_fade":
                if t_int >= 600 and f["imp5_sgn"][gi] != 0:
                    sgn = -int(f["imp5_sgn"][gi])
            else:
                raise ValueError(rule_name)

            if sgn != 0:
                si = 0 if sgn > 0 else 1
                exm = int(exm_grid[di, gi, exit_idx, si])
                r = float(ret_grid[di, gi, exit_idx, si])
                if np.isfinite(r):
                    trades.append((di, d, gi, t_int, sgn, exm, r, float(f["s0_px"][gi])))
                    free_at = exm  # cannot enter again until open trade closes!

    return trades


def eval_trades_full(
    trades: list[tuple],
    base_trades: list[tuple],
    pool_days: list[str],
    data: dict,
    exit_idx: int,
    q_cache: dict[str, pd.DataFrame | None],
    n_shift: int = 2000,
    seed: int = 20261130,
) -> dict:
    if not trades:
        return dict(n=0)

    ret_grid = data["ret_grid"]
    df = pd.DataFrame(trades, columns=["di", "date", "gi", "t", "sgn", "exm", "ret", "s0"])
    n = len(df)
    mu, t_cl = day_clustered_t(df["date"].values, df["ret"].values)
    win = float((df["ret"] > 0).mean() * 100.0)

    # Halves H1 / H2
    mid_i = len(pool_days) // 2
    h1_set = set(pool_days[:mid_i])
    r_h1 = df[df["date"].isin(h1_set)]["ret"]
    r_h2 = df[~df["date"].isin(h1_set)]["ret"]
    mu_h1 = float(r_h1.mean()) if len(r_h1) else float("nan")
    mu_h2 = float(r_h2.mean()) if len(r_h2) else float("nan")

    # Always-Long and Always-Short at the exact same (di, gi) minutes
    al_rets = np.array([ret_grid[r.di, r.gi, exit_idx, 0] for r in df.itertuples(index=False)], dtype=np.float64)
    as_rets = np.array([ret_grid[r.di, r.gi, exit_idx, 1] for r in df.itertuples(index=False)], dtype=np.float64)
    mu_al = float(np.nanmean(al_rets))
    mu_as = float(np.nanmean(as_rets))

    # Day-block circular-shift timing null across the 72 grid points (575..930)
    n_g = len(GRID_MINS)
    rng = np.random.default_rng(seed)
    by_day = [(int(d_i), grp["gi"].to_numpy(np.int32), np.where(grp["sgn"].to_numpy() > 0, 0, 1))
              for d_i, grp in df.groupby("di")]
    null_means = np.empty(n_shift, dtype=np.float64)
    for b in range(n_shift):
        s_sum = 0.0
        s_cnt = 0
        for d_i, gis, sis in by_day:
            k_sh = int(rng.integers(1, n_g))
            sh_gis = (gis + k_sh) % n_g
            vals = ret_grid[d_i, sh_gis, exit_idx, sis]
            ok = np.isfinite(vals)
            s_sum += float(vals[ok].sum())
            s_cnt += int(ok.sum())
        null_means[b] = s_sum / max(s_cnt, 1)
    p_shift = float((null_means >= mu).mean())

    # Without best 2 days & symmetric trim (drop best 2 days & worst 2 days)
    day_sums = df.groupby("date")["ret"].sum().sort_values()
    if len(day_sums) > 4:
        drop_top2 = set(day_sums.index[-2:])
        drop_sym4 = set(day_sums.index[:2]) | set(day_sums.index[-2:])
        df_ex2 = df[~df["date"].isin(drop_top2)]
        df_sym = df[~df["date"].isin(drop_sym4)]
        mu_ex2, t_ex2 = day_clustered_t(df_ex2["date"].values, df_ex2["ret"].values)
        mu_sym = float(df_sym["ret"].mean())
    else:
        mu_ex2, t_ex2, mu_sym = float("nan"), float("nan"), float("nan")

    # Day-level paired difference vs baseline (across all Pool D days where at least one is active, 0 on inactive side, AND common active days)
    b_df = pd.DataFrame(base_trades, columns=["di", "date", "gi", "t", "sgn", "exm", "ret", "s0"]) if base_trades else pd.DataFrame()
    if len(b_df) > 0:
        d_var_m = df.groupby("date")["ret"].mean()
        d_bas_m = b_df.groupby("date")["ret"].mean()
        common = d_var_m.index.intersection(d_bas_m.index)
        if len(common) >= 5:
            diff_c = (d_var_m.loc[common] - d_bas_m.loc[common]).to_numpy(dtype=np.float64)
            p_diff = float(diff_c.mean())
            p_t = float(p_diff / (diff_c.std(ddof=1) / math.sqrt(len(diff_c)))) if diff_c.std(ddof=1) > 1e-12 else 0.0
        else:
            # Unpaired Welch difference of day means if disjoint days
            a_v = d_var_m.to_numpy(dtype=np.float64)
            b_v = d_bas_m.to_numpy(dtype=np.float64)
            p_diff = float(a_v.mean() - b_v.mean())
            se_w = math.sqrt(a_v.var(ddof=1) / max(len(a_v), 1) + b_v.var(ddof=1) / max(len(b_v), 1))
            p_t = float(p_diff / max(se_w, 1e-12))
    else:
        p_diff, p_t = float("nan"), float("nan")

    # Real Databento SPY 0DTE ATM options (lag=0 on-time and lag=1 1-min late)
    opt_out = {}
    for lag in (0, 1):
        o_rets = []
        o_days = set()
        for r in df.itertuples(index=False):
            q = q_cache.get(r.date)
            if q is None:
                continue
            rt = "C" if r.sgn > 0 else "P"
            p = Q.price(q, int(r.t) + lag, min(int(r.exm) + lag, 959), rt, float(r.s0))
            if p is not None and np.isfinite(p["ret"]):
                o_rets.append(float(p["ret"]))
                o_days.add(r.date)
        arr = np.array(o_rets, dtype=np.float64)
        if len(arr) >= 4:
            arr_s = np.sort(arr)
            ex3 = float(arr_s[:-3].mean())
            flat_tot = float((arr / 100.0 * FLAT_UNIT).sum())
            opt_out[f"lag{lag}"] = dict(
                n=int(len(arr)), days=int(len(o_days)),
                mean=round(float(arr.mean()), 2), med=round(float(np.median(arr)), 2),
                win=round(float((arr > 0).mean() * 100.0), 1),
                ex3=round(ex3, 2), flat_usd=round(flat_tot, 0),
                flat_avg=round(flat_tot / len(arr), 1),
            )
        else:
            opt_out[f"lag{lag}"] = dict(n=int(len(arr)), mean=float("nan"), ex3=float("nan"), flat_usd=0.0)

    return dict(
        n=int(n), days=int(df["date"].nunique()),
        spy_mean=round(mu, 4), win=round(win, 1), t_cl=round(t_cl, 2),
        shift_null=round(float(null_means.mean()), 4), p_shift=round(p_shift, 4),
        h1=round(mu_h1, 4), h2=round(mu_h2, 4),
        always_long=round(mu_al, 4), always_short=round(mu_as, 4),
        paired_diff=round(p_diff, 4), paired_t=round(p_t, 2),
        ex_best2d=round(mu_ex2, 4), t_ex2d=round(t_ex2, 2), sym_trim2d=round(mu_sym, 4),
        opt_lag0=opt_out["lag0"], opt_lag1=opt_out["lag1"],
    )


def main() -> None:
    t0 = time.time()
    spy = pd.read_parquet(os.path.join(AN, "ag_colab_chart_encoder_v1", "upload_to_colab", "spy_1m_clean_2016_2026.parquet"))
    pool_D, pool_strict = build_pools(spy)
    sim = FastMarketSimulator(spy)
    print(f"Pool D exact: {len(pool_D)} days ({pool_D[0]} .. {pool_D[-1]}) | Ultra-strict: {len(pool_strict)} days", flush=True)

    data = precompute_day_features_and_exits(spy, sim, pool_D)
    print(f"Precomputed exits & features in {time.time() - t0:.1f}s | Flagged >=0.25% closing-auction days in Pool D: {data['auction_flags']}", flush=True)

    print("Loading Databento SPY 0DTE option quotes for Pool D days (>= 2025-11-03)...", flush=True)
    q_cache: dict[str, pd.DataFrame | None] = {}
    for i, d in enumerate(pool_D):
        q_cache[d] = Q.load_day(d) if d >= "2025-11-03" else None
        if (i + 1) % 35 == 0 or (i + 1) == len(pool_D):
            n_ok = sum(1 for v in q_cache.values() if v is not None)
            print(f"  0DTE quotes checked {i+1}/{len(pool_D)} (available: {n_ok}) [{time.time() - t0:.1f}s]", flush=True)

    candidates = [
        ("M1_put_bot3rd",             "B1_put_midtop"),
        ("M2a_call_10_11",            "B2_call_other_hrs"),
        ("M2b_call_10_11_with30m",    "M2c_call_10_11_against30m"),
        ("M2c_call_10_11_against30m", "M2b_call_10_11_with30m"),
        ("M3a_open5m_mom",            "B3a_open5m_fade"),
        ("M3b_imp5m_cont",            "B3b_imp5m_fade"),
    ]
    exits = [(0, "E2_15"), (1, "f10"), (2, "f5")]

    results = {}
    look_count = 0
    print("\n================ PART 1: MARKET-ONLY POOL D (141 DAYS, 18 PRE-REGISTERED LOOKS) ================", flush=True)
    hdr = f"{'Rule':26s} {'Exit':5s} | {'N':>4s} {'SPY%':>7s} {'t_cl':>5s} {'pShf':>6s} {'H1%':>7s} {'H2%':>7s} {'AlwL%':>7s} {'PairD':>7s} {'Ex2d%':>7s} | {'Opt0%':>6s} {'Ex3_0':>6s} {'Opt1%':>6s} {'Ex3_1':>6s} {'Flat$1':>8s}"
    print(hdr)
    print("-" * len(hdr))

    for rule_nm, base_nm in candidates:
        results[rule_nm] = {}
        for ei, ex_nm in exits:
            look_count += 1
            tr = generate_rule_trades(pool_D, data, rule_nm, ei)
            bs = generate_rule_trades(pool_D, data, base_nm, ei)
            st = eval_trades_full(tr, bs, pool_D, data, ei, q_cache)
            results[rule_nm][ex_nm] = st
            o0, o1 = st["opt_lag0"], st["opt_lag1"]
            print(
                f"{rule_nm:26s} {ex_nm:5s} | {st['n']:4d} {st['spy_mean']:+7.4f} {st['t_cl']:+5.2f} {st['p_shift']:6.3f} "
                f"{st['h1']:+7.4f} {st['h2']:+7.4f} {st['always_long']:+7.4f} {st['paired_diff']:+7.4f} {st['ex_best2d']:+7.4f} | "
                f"{o0['mean']:+6.1f} {o0['ex3']:+6.1f} {o1['mean']:+6.1f} {o1['ex3']:+6.1f} ${o1['flat_usd']:+7.0f}",
                flush=True,
            )

    # Also check ultra-strict 112-day subset on primary E2_15 & f5 for the 3 main heads
    strict_res = {}
    for rule_nm, base_nm in [("M1_put_bot3rd", "B1_put_midtop"), ("M2a_call_10_11", "B2_call_other_hrs"), ("M3a_open5m_mom", "B3a_open5m_fade")]:
        tr = generate_rule_trades(pool_strict, data, rule_nm, 0)
        bs = generate_rule_trades(pool_strict, data, base_nm, 0)
        strict_res[rule_nm] = eval_trades_full(tr, bs, pool_strict, data, 0, q_cache)

    out_fp = os.path.join(AN, "ag_v4_part1_results_v1.json")
    with open(out_fp, "w", encoding="utf8") as f:
        json.dump(dict(
            pool_D_days=len(pool_D),
            pool_D_opt_days=sum(1 for v in q_cache.values() if v is not None),
            pool_strict_days=len(pool_strict),
            auction_flags=data["auction_flags"],
            total_looks=look_count,
            results=results,
            strict_112_e2_15=strict_res,
        ), f, indent=2)
    print(f"\nSaved {out_fp} (total_looks={look_count}) in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
