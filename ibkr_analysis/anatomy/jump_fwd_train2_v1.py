#!/usr/bin/env python3
"""PREREG_2026-12-03_forward-slices-and-jump-continuation_v1.md, JC. Modes: parity (must reproduce the stored J rows 2022-2024) | forward."""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); MM = os.path.expanduser("~/mm"); OUT = os.path.join(HERE, "jump_fwd"); os.makedirs(OUT, exist_ok=True)
FOMC = {x.strip() for x in open(os.path.join(HERE, "a16_inputs", "fomc_decision_days.txt")) if x.strip()}
EARLY = {"2026-11-27", "2026-12-24", "2027-11-26"}; MODE = sys.argv[1] if len(sys.argv) > 1 else ""


def bars(forward):
    fs = sorted(glob.glob(os.path.join(MM, "in", "moomoo", "1m", "SPY", "*.parquet")))
    fs = [f for f in fs if "2018-11" <= os.path.basename(f)[:7] <= ("2026-11" if forward else "2025-11")]
    raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "close"]) for f in fs], ignore_index=True)
    ts = pd.to_datetime(raw["time_key"]); raw["date"] = ts.dt.strftime("%Y-%m-%d"); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(int)
    if forward:
        y = pd.read_parquet(os.path.join(HERE, "a17_fwd", "yahoo_SPY_1m.parquet"), columns=["date", "m", "open", "close"])
        raw = pd.concat([raw[raw["date"] <= "2026-11-25"], y[y["date"] > "2026-11-25"]], ignore_index=True)       # moomoo frozen at 25 Nov; Yahoo after
    else:
        raw = raw[raw["date"] < "2025-11-20"]
    r = raw[(raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["date", "m"]).sort_values(["date", "m"])
    nb = r.groupby("date")["m"].size(); full = [d for d in nb.index if nb[d] >= 380 and d not in EARLY]
    return r[r["date"].isin(full)]


def jumps(r, first, last):
    piv = r.pivot_table(index="date", columns="m", values="close").sort_index(); op = r[r["m"] == 571].set_index("date")["open"].reindex(piv.index)
    M = piv.columns.to_numpy(); ends = [m for m in M if (m - 570) % 15 == 0]; ci = [int(np.where(M == m)[0][0]) for m in ends]
    C15 = np.c_[op.to_numpy(float), piv.to_numpy(float)[:, ci]]; r15 = np.diff(np.log(C15), axis=1)
    Z = r15 / (pd.DataFrame(np.abs(r15)).rolling(20, min_periods=15).median().shift(1).to_numpy() / 0.6745)   # audit: 15 so one missing Yahoo bar does not blank a slot for 20 sessions
    rows = []
    for i, d in enumerate(piv.index):
        if not (first <= d <= last): continue
        for q, m in enumerate(ends):
            if m > 900 or not np.isfinite(Z[i, q]) or abs(Z[i, q]) < 4: continue
            if m == 615 or (d in FOMC and m in (855, 870)): continue
            sg = float(np.sign(Z[i, q])); v = sg * (C15[i, q + 5] / C15[i, q + 1] - 1)
            if np.isfinite(v): rows.append({"date": d, "m": int(m), "sg": sg, "z": round(float(Z[i, q]), 3), "r60_with": v})
    return pd.DataFrame(rows, columns=["date", "m", "sg", "z", "r60_with"]), list(piv.index)


if MODE == "parity":
    import holdout_2021 as H  # noqa: E402
    J, _ = jumps(bars(False), "2022-01-10", "2024-12-31")
    S = pd.read_csv(os.path.join(HERE, "n6_out", "vbj_jumps_v1.csv")); S = S[(~S["sched"]) & (S["D"] >= 20220110) & (S["D"] <= 20241231)]
    ok = len(J) == len(S) and np.allclose(np.sort(J["r60_with"].to_numpy()), np.sort(-S["r60"].to_numpy()), atol=1e-12)
    print("JC PARITY", "PASS" if ok else "FAIL", len(J), len(S)); sys.exit(0 if ok else 1)
elif MODE == "forward":
    dpath = os.path.join(OUT, "days.csv"); jpath = os.path.join(OUT, "jumps.csv")
    done = set(pd.read_csv(dpath)["date"]) if os.path.exists(dpath) else set()
    J, days = jumps(bars(True), "2026-12-03", "2999-12-31")
    new = [d for d in days if d >= "2026-12-03" and d not in done]                # a day is computed once and never again
    if new:
        Jn = J[J["date"].isin(new)]
        old = pd.read_csv(jpath) if os.path.exists(jpath) else Jn.iloc[0:0]
        pd.concat([old, Jn]).to_csv(jpath + ".tmp", index=False); os.replace(jpath + ".tmp", jpath)
        oldd = pd.read_csv(dpath) if os.path.exists(dpath) else pd.DataFrame(columns=["date", "jumps"])
        pd.concat([oldd, pd.DataFrame({"date": new, "jumps": [int((Jn["date"] == d).sum()) for d in new]})]).to_csv(dpath + ".tmp", index=False); os.replace(dpath + ".tmp", dpath)
    A = pd.read_csv(jpath) if os.path.exists(jpath) else pd.DataFrame(columns=["date", "r60_with"])
    summ = {"days": len(done) + len(new), "jumps": len(A), "mean_pct": round(100 * float(A["r60_with"].mean()), 4) if len(A) else None, "read_due": len(A) >= 60}
    if len(A) >= 60:
        w = pd.to_datetime(A["date"]).dt.strftime("%G%V").to_numpy(); weeks, idx = np.unique(w, return_inverse=True); x = A["r60_with"].to_numpy(float); d0 = x.mean()
        t = np.bincount(idx, weights=(x - d0) / len(x), minlength=len(weeks)); fl = np.random.default_rng(20261203).choice([-1.0, 1.0], size=(10000, len(weeks))) @ t
        summ["p"] = float((fl >= d0).mean()); summ["pass"] = bool(d0 > 0 and summ["p"] <= 0.05)
    json.dump(summ, open(os.path.join(OUT, "summary.json"), "w"), indent=1); print("[JC forward]", "new days", new, summ)
else:
    raise SystemExit("usage: jump_fwd_train2_v1.py parity | forward")
