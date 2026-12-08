#!/usr/bin/env python3
"""Forward option book for Model V1 part 4 and the DIA record's hours, as SPY same-day calls (PREREG_2026-12-08_part4-and-dia-forward-option-book_v1.md).
Reads quotes after the fact; never places an order. The pricing, the cost check before every request, the ledger and the lock are the reviewed
hc_fwd_options_train2_v1 (imported, not edited). This file only: lists the hours (stored trades of hb_fwd and dia_fwd), sets this book's caps (US$0.10 for its life, as asked of the owner,
inside his "Yes 10 dollar approved" of 8 Dec 2026; US$0.05 a run), points the reviewed code at its own folder ob_fwd/, and keeps figures out of the
logs and the summary until mode look says a group has reached its count.
Modes: init | check | dry | run (as the reviewed script) | look.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore ob_fwd_options_train2_v1.py <mode>"""
import json, os, sys
MODE = sys.argv[1] if (__name__ == "__main__" and len(sys.argv) > 1) else ""
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import hc_fwd_options_train2_v1 as M
M.CAP_TOTAL, M.CAP_RUN = 0.10, 0.05
OB = os.path.join(HERE, "ob_fwd"); HOURS = os.path.join(OB, "ob_hours.csv"); SPY = os.path.join(HERE, "a17_fwd", "yahoo_SPY_1m.parquet"); FLAGS = ("spy1", "spy2", "dia1", "dia2"); NOBAR = []
SRC = ((os.path.join(HERE, "hb_fwd", "hb_trades.csv"), "U2", "spy1", "spy2"), (os.path.join(HERE, "dia_fwd", "dia_trades.csv"), "D2", "dia1", "dia2"))
FIG = ("ITM_pct", "win_pct", "usd", "ATM_pct", "ITM_exit_missing_at_zero"); _log = M.log; _save = M.save
M.log = lambda *a: _log(*[("ok" if isinstance(x, str) and x.startswith("ITM ") else x) for x in a])     # no result in the cron log
M.save = lambda path, obj: _save(path, {k: v for k, v in obj.items() if k not in FIG} if os.path.basename(path) == "hc_options_summary.json" else obj)   # figures never reach the summary file (review 8 Dec, finding 3)


def hours():
    """every stored forward trade hour of the two records, one row per (day, minute). The flags are rebuilt from the records on every run; only the entry price,
    once listed, is never changed (review 8 Dec, finding 4). An hour with no SPY bar at t+1 is not listed, is retried next run and is counted (NOBAR)."""
    os.makedirs(OB, exist_ok=True); parts = []; cols = ["d", "t", *FLAGS, "entry"]
    for path, flag, one, two in SRC:
        if os.path.exists(path):
            t = pd.read_csv(path)[["d", "t", flag]].astype(int).drop_duplicates(["d", "t"]); t[one] = 1; t[two] = t[flag]; parts.append(t[["d", "t", one, two]])
    old = pd.read_csv(HOURS) if os.path.exists(HOURS) else pd.DataFrame(columns=cols)
    if parts:
        A = parts[0]
        for p in parts[1:]: A = A.merge(p, on=["d", "t"], how="outer")
        for c in FLAGS:
            if c not in A: A[c] = 0
            A[c] = pd.to_numeric(A[c], errors="coerce").fillna(0).astype(int)
        A["d"] = A.d.astype(int); A["t"] = A.t.astype(int); frozen = dict(zip(zip(old.d.astype(int), old.t.astype(int)), old.entry.astype(float)))
        b = pd.read_parquet(SPY, columns=["date", "m", "close"]); px = dict(zip(zip(b["date"].str.replace("-", "").astype(int), b["m"].astype(int) - 1), b["close"].astype(float)))      # SPY close at t+1
        A["entry"] = [frozen.get((d, t), px.get((d, t), np.nan)) for d, t in zip(A.d, A.t)]; nopx = A[~np.isfinite(A.entry)]; NOBAR[:] = list(zip(nopx.d.tolist(), nopx.t.tolist()))
        if NOBAR: _log("hours without an SPY bar at t+1 (not listed, retried next run):", NOBAR)
        A = A[np.isfinite(A.entry)]; now = set(zip(A.d, A.t)); gone = old.loc[np.array([(int(d), int(t)) not in now for d, t in zip(old.d, old.t)], bool)]      # listed before, no longer in a record: kept as it was
        old = pd.concat([A[cols], gone[cols]], ignore_index=True).sort_values(["d", "t"]).reset_index(drop=True); old.to_csv(HOURS + ".tmp", index=False); os.replace(HOURS + ".tmp", HOURS)
    if len(old): old[["d", "t", "entry"]].to_csv(os.path.join(OB, "hc_trades.csv.tmp"), index=False); os.replace(os.path.join(OB, "hc_trades.csv.tmp"), os.path.join(OB, "hc_trades.csv"))
    return old


def score(x, d):
    x = np.asarray(x, float); m = x.mean(); s = pd.Series(x - m).groupby(np.asarray(d)).sum(); return float(m / (np.sqrt((s ** 2).sum()) / len(x)))


GROUPS = (("part 4 (SPY 1 point, the traded bar: ADDENDUM_2026-12-08_part4-bar-1-point_v1.md)", lambda A: A.spy1 == 1, 15, 45), ("SPY 2 points (beside, as first written)", lambda A: A.spy2 == 1, 15, 45),
          ("DIA hours shared with SPY 1 point", lambda A: (A.dia1 == 1) & (A.spy1 == 1), 30, None), ("DIA-only hours", lambda A: (A.dia1 == 1) & (A.spy1 == 0), 30, None))


def read(groups=GROUPS):
    """figures per group, only from its count on. Review 8 Dec, finding 5: a missing exit counts at zero (the harsher figure); one row per hour; a group is read only
    up to its first hour still waiting for quotes, so the first 15 / 45 cannot change later."""
    op = os.path.join(OB, "hc_options.csv"); tp = os.path.join(OB, "hc_options_tries.json")
    if not (os.path.exists(HOURS) and os.path.exists(op)): return None
    H = pd.read_csv(HOURS).drop_duplicates(["d", "t"]).sort_values(["d", "t"]); P = pd.read_csv(op).drop_duplicates(["d", "t"]); tries = json.load(open(tp)) if os.path.exists(tp) else {}
    A = H.merge(P, on=["d", "t"], how="left", indicator=True).reset_index(drop=True); num = lambda c: pd.to_numeric(A[c], errors="coerce")   # noqa: E731
    A["x"] = num("ITM").where(np.isfinite(num("ITM")), num("ITM_at0")); A["usd_x"] = num("ITM_usd").where(np.isfinite(num("ITM_usd")), -(num("ITM_ask") + M.COMM) * 100)
    A["resolved"] = (A["_merge"] == "both").to_numpy() | np.array([int(tries.get("%d|%d" % (d, t), {}).get("n", 0)) >= M.GIVE_UP for d, t in zip(A.d, A.t)], bool); out = {}
    for gi, (nm, f, first, verdict) in enumerate(groups):
        G = A[f(A)]; r = G.resolved.to_numpy(); k = int(np.argmin(r)) if (len(r) and not r.all()) else len(r); S = G.iloc[:k]; X = S[np.isfinite(S.x)]; n = len(X); o = dict(listed=int(len(G)), settled=int(k), priced=int(n))
        if n < first: o["figures_at"] = first; out[nm] = o; continue
        N = verdict if (verdict and n >= verdict) else first; kp = os.path.join(OB, "look_keys_group%d_first%d.json" % (gi, N))      # the trades read are fixed at the first look that reaches the count (review 8 Dec round 2)
        if not os.path.exists(kp): json.dump([[int(d), int(t)] for d, t in zip(X.d.head(N), X.t.head(N))], open(kp, "w")); os.chmod(kp, 0o444)
        keys = set(map(tuple, json.load(open(kp)))); X = A[[(int(d), int(t)) in keys for d, t in zip(A.d, A.t)]]; X = X[np.isfinite(X.x)]; x = X.x.astype(float); o.update(read_on_first=int(len(X)), ITM_pct=round(float(x.mean()), 2), win_pct=round(float((x > 0).mean() * 100)), usd=round(float(X.usd_x.astype(float).mean()), 1), exits_missing=int((~np.isfinite(pd.to_numeric(X.ITM, errors="coerce"))).sum()))
        if len(X) >= 20: o["score"] = round(score(x, X.d), 2)
        if verdict and len(X) >= verdict: o["WORD"] = "HOLDS" if (x.mean() > 0 and o["score"] >= 1.0) else "FAILS"
        out[nm] = o
    return out


def look():
    o = read(); print("nothing priced yet" if o is None else json.dumps(o, indent=1)); return 0


if __name__ == "__main__":
    if MODE == "look": sys.exit(look())
    if MODE in ("dry", "run"): hours()
    rc = M.main(MODE, fwd=OB); sp = os.path.join(OB, "hc_options_summary.json")
    if MODE == "run" and os.path.exists(sp):
        s = json.load(open(sp)); H = pd.read_csv(HOURS) if os.path.exists(HOURS) else pd.DataFrame(columns=["spy1", "spy2", "dia1"])
        s.update(hours=dict(listed=int(len(H)), part4_spy_1_point=int((H.spy1 == 1).sum()), spy_2_points=int((H.spy2 == 1).sum()), dia=int((H.dia1 == 1).sum()), dia_only=int(((H.dia1 == 1) & (H.spy1 == 0)).sum()), no_spy_bar_waiting=len(NOBAR))); M.save(sp, s)
    sys.exit(rc)
