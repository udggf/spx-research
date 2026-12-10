#!/usr/bin/env python3
"""AMENDMENT 3 of PREREG_2026-12-10_n6-reserved-year-read_v1.md: the NON-CALM word, computed AFTER the read from its own outputs.
Reads ~/mm/ag_work/n6_reserved/n6_reserved_trades.csv (the frozen rule's stretch trades) and scores/<date>.npz (full-precision u).
Word: trades with u >= 0.8 (u = the decision row's volatility unit / frozen median_dec_vol_train, known before the session),
9 cents a trade, stretch alone. CONFIRMED: mean after cost > 0 AND one-sided weekly bootstrap p <= 0.05; CONTRADICTED: mean + 1.96 x
day-clustered se < 0; else NOT CONFIRMED. boot_p / se_cluster / week_of copied verbatim from n6_reserved_read_v1.py (same seed 20261203).
Refuses to run before the read's result file exists; writes n6_reserved_noncalm_result_v1.json once, read-only."""
import glob, hashlib, json, os, sys
import numpy as np
import pandas as pd

RES = os.path.expanduser("~/mm/ag_work/n6_reserved"); OUT = os.path.join(RES, "n6_reserved_noncalm_result_v1.json")
COST = 9.0; SEED = 20261203; CUT = 0.8


def week_of(d): return pd.to_datetime(pd.Series(np.asarray(d)).astype(str)).dt.strftime("%G%V").to_numpy()


def boot_p(net, weeks, rng):
    net = np.asarray(net, float); wsum = pd.Series(net - net.mean()).groupby(np.asarray(weeks)).sum().to_numpy() / len(net)
    return float(((rng.choice([-1.0, 1.0], size=(10000, len(wsum))) @ wsum) >= net.mean()).mean())


def se_cluster(v, g):
    v = np.asarray(v, float); s = pd.Series(v - v.mean()).groupby(np.asarray(g)).sum().to_numpy(); G = len(s)
    return float(np.sqrt((s ** 2).sum()) / len(v) * np.sqrt(G / (G - 1))) if len(v) > 1 and G > 1 else float("nan")


def word(T):
    v = (T["result_c"].to_numpy(float) - COST); n = len(v); d = T["date"].to_numpy(); wk = week_of(d)
    p = boot_p(v, wk, np.random.default_rng(SEED)) if n > 1 and len(np.unique(wk)) > 1 else float("nan")
    m = float(v.mean()) if n else float("nan"); se = se_cluster(v, d) if n > 1 else float("nan")
    conf = bool(n > 0 and m > 0 and p == p and p <= 0.05); contra = bool(n > 1 and se == se and m + 1.96 * se < 0)
    return {"word": "CONFIRMED" if conf else ("CONTRADICTED" if contra else "NOT CONFIRMED"), "trades": n, "days": int(len(np.unique(d))),
            "mean_after_cost_c": m, "se_day_c": se, "range95_c": [m - 1.96 * se, m + 1.96 * se] if se == se else None, "weekly_bootstrap_p": p}


def main(folder=RES, out=OUT):
    if not glob.glob(os.path.join(folder, "n6_reserved_read_result_v1.json")) and folder == RES: sys.exit("the read has not run: nothing computed")
    if os.path.exists(out): sys.exit("already computed")
    T = pd.read_csv(os.path.join(folder, "n6_reserved_trades.csv"))
    ufull, const = {}, 0
    for f in sorted(glob.glob(os.path.join(folder, "scores", "*.npz"))):
        z = np.load(f); day = int(os.path.basename(f)[:8]); u = z["u"].astype(float)
        const += int(np.ptp(u) < 1e-12)                                         # u is a day-level input: constant within a session
        for t, x in zip(z["tm"], u): ufull[(day, int(t))] = float(x)
    T["u_full"] = [ufull.get((int(d), int(t)), np.nan) for d, t in zip(T["date"], T["tm"])]
    assert T["u_full"].notna().all(), "a trade with no score row"
    nc = T[T["u_full"] >= CUT]; calm = T[T["u_full"] < CUT]
    res = {"rule": "PREREG_2026-12-10_n6-reserved-year-read_v1.md AMENDMENT 3", "script_sha256": hashlib.sha256(open(__file__, "rb").read()).hexdigest(),
           "cut_u": CUT, "cost_c": COST, "seed": SEED, "sessions_with_constant_u": const, "score_files": len(glob.glob(os.path.join(folder, "scores", "*.npz"))),
           "blocked_entries": "0 by construction when u is constant within every session (a calm session has no non-calm row)",
           "NON_CALM": word(nc), "shown_calm_trades": word(calm) if len(calm) > 1 else {"trades": int(len(calm))}, "shown_all_trades": word(T)}
    json.dump(res, open(out, "w"), indent=1); os.chmod(out, 0o444); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "selftest":
        import tempfile
        d = tempfile.mkdtemp(); os.makedirs(os.path.join(d, "scores")); rng = np.random.default_rng(1); rows = []
        for i, day in enumerate(pd.bdate_range("2026-01-05", periods=60).strftime("%Y%m%d").astype(int)):
            u = 0.5 if i % 3 == 0 else 1.2; tms = np.arange(600, 900, 5)
            np.savez(os.path.join(d, "scores", f"{day}.npz"), tm=tms, u=np.full(len(tms), u))
            rows.append(dict(date=day, tm=650, action="call_target", u=round(u, 3), result_c=(30.0 if u > 0.8 else -20.0) + rng.normal(0, 5)))
        pd.DataFrame(rows).to_csv(os.path.join(d, "n6_reserved_trades.csv"), index=False)
        main(d, os.path.join(d, "out.json"))
    else:
        main()
