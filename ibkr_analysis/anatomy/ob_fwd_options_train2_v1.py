#!/usr/bin/env python3
"""Forward option book for Model V1 part 4 and the DIA record's hours, as SPY same-day calls (PREREG_2026-12-08_part4-and-dia-forward-option-book_v1.md).
Reads quotes after the fact; never places an order. The pricing, the cost check before every request, the ledger and the lock are the reviewed
hc_fwd_options_train2_v1 (imported, not edited). This file only: lists the hours (stored trades of hb_fwd and dia_fwd), sets this book's caps (US$1.00 for its life,
inside the owner's "Yes 10 dollar approved" of 8 Dec 2026; US$0.05 a run), points the reviewed code at its own folder ob_fwd/, and keeps figures out of the
logs and the summary until mode look says a group has reached its count.
Modes: init | check | dry | run (as the reviewed script) | look.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore ob_fwd_options_train2_v1.py <mode>"""
import json, os, sys
MODE = sys.argv[1] if (__name__ == "__main__" and len(sys.argv) > 1) else ""
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import hc_fwd_options_train2_v1 as M
M.CAP_TOTAL, M.CAP_RUN = 1.00, 0.05
OB = os.path.join(HERE, "ob_fwd"); HOURS = os.path.join(OB, "ob_hours.csv"); SPY = os.path.join(HERE, "a17_fwd", "yahoo_SPY_1m.parquet")
FIG = ("ITM_pct", "win_pct", "usd", "ATM_pct", "ITM_exit_missing_at_zero"); _log = M.log
M.log = lambda *a: _log(*[("ok" if isinstance(x, str) and x.startswith("ITM ") else x) for x in a])     # no result in the cron log


def hours():
    """every stored forward trade hour of the two records, one row per (day, minute); rows already listed are never changed"""
    os.makedirs(OB, exist_ok=True); parts = []
    for path, flag, one, two in ((os.path.join(HERE, "hb_fwd", "hb_trades.csv"), "U2", "spy1", "spy2"), (os.path.join(HERE, "dia_fwd", "dia_trades.csv"), "D2", "dia1", "dia2")):
        if os.path.exists(path):
            t = pd.read_csv(path)[["d", "t", flag]].astype(int); t[one] = 1; t[two] = t[flag]; parts.append(t[["d", "t", one, two]])
    old = pd.read_csv(HOURS) if os.path.exists(HOURS) else pd.DataFrame(columns=["d", "t", "spy1", "spy2", "dia1", "dia2", "entry"])
    if parts:
        A = parts[0]
        for p in parts[1:]: A = A.merge(p, on=["d", "t"], how="outer")
        for c in ("spy1", "spy2", "dia1", "dia2"): A[c] = (A[c] if c in A else 0); A[c] = pd.to_numeric(A[c], errors="coerce").fillna(0).astype(int)
        b = pd.read_parquet(SPY, columns=["date", "m", "close"]); b["d"] = b["date"].str.replace("-", "").astype(int); b["t"] = b["m"].astype(int) - 1      # SPY close at t+1
        A = A.merge(b[["d", "t", "close"]].rename(columns=dict(close="entry")), on=["d", "t"], how="left"); nopx = A[~np.isfinite(A.entry)]
        if len(nopx): _log("hours without an SPY bar at t+1 (not listed, retried next run):", list(zip(nopx.d, nopx.t)))
        A = A[np.isfinite(A.entry)]; have = set(zip(old.d.astype(int), old.t.astype(int))); new = A[[(d, t) not in have for d, t in zip(A.d, A.t)]]
        if len(new): old = pd.concat([old, new[old.columns]], ignore_index=True).sort_values(["d", "t"]); old.to_csv(HOURS + ".tmp", index=False); os.replace(HOURS + ".tmp", HOURS)
    if len(old): old[["d", "t", "entry"]].to_csv(os.path.join(OB, "hc_trades.csv.tmp"), index=False); os.replace(os.path.join(OB, "hc_trades.csv.tmp"), os.path.join(OB, "hc_trades.csv"))
    return old


def score(x, d):
    x = np.asarray(x, float); m = x.mean(); s = pd.Series(x - m).groupby(np.asarray(d)).sum(); return float(m / (np.sqrt((s ** 2).sum()) / len(x)))


def look():
    if not (os.path.exists(HOURS) and os.path.exists(os.path.join(OB, "hc_options.csv"))): print("nothing priced yet"); return 0
    A = pd.read_csv(HOURS).merge(pd.read_csv(os.path.join(OB, "hc_options.csv")), on=["d", "t"], how="inner"); A = A[np.isfinite(pd.to_numeric(A.ITM, errors="coerce"))].sort_values(["d", "t"]); out = {}
    for nm, m, first, verdict in (("part 4 (SPY 1 point, the traded bar since the addendum of 8 Dec 2026)", A.spy1 == 1, 15, 45), ("SPY 2 points (beside, as first written)", A.spy2 == 1, 15, 45), ("DIA hours shared with SPY 1 point", (A.dia1 == 1) & (A.spy1 == 1), 30, None), ("DIA-only hours", (A.dia1 == 1) & (A.spy1 == 0), 30, None)):
        X = A[m]; n = len(X)
        if n < first: out[nm] = dict(priced=int(n), figures_at=first); continue
        X = X.head(verdict if (verdict and n >= verdict) else first); x = X.ITM.astype(float); o = dict(priced=int(n), read_on_first=int(len(X)), ITM_pct=round(float(x.mean()), 2), win_pct=round(float((x > 0).mean() * 100)), usd=round(float(X.ITM_usd.astype(float).mean()), 1))
        if len(X) >= 20: o["score"] = round(score(x, X.d), 2)
        if verdict and n >= verdict: o["WORD"] = "HOLDS" if (x.mean() > 0 and o["score"] >= 1.0) else "FAILS"
        out[nm] = o
    print(json.dumps(out, indent=1)); return 0


if __name__ == "__main__":
    if MODE == "look": sys.exit(look())
    if MODE in ("dry", "run"): hours()
    rc = M.main(MODE, fwd=OB); sp = os.path.join(OB, "hc_options_summary.json")
    if MODE == "run" and os.path.exists(sp):
        s = json.load(open(sp)); s = {k: v for k, v in s.items() if k not in FIG}; H = pd.read_csv(HOURS) if os.path.exists(HOURS) else pd.DataFrame(columns=["spy1", "spy2", "dia1"])
        s.update(hours=dict(listed=int(len(H)), part4=int((H.spy2 == 1).sum()), spy_1_point=int((H.spy1 == 1).sum()), dia=int((H.dia1 == 1).sum()), dia_only=int(((H.dia1 == 1) & (H.spy1 == 0)).sum()))); M.save(sp, s)
    sys.exit(rc)
