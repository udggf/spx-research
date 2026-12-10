"""PREREG_2026-12-07_crypto-trailing-side_v1.md: buy the side BEHIND at minute 10 (|lead| >= 5 bp), priced at the highest BUY print in the next 30 s.
Reuses window() from crypto_inwindow_newrule_v1.py (same folder). Public data only. Run on the VPS:
  nice -n 10 ~/crypto_lab/venv/bin/python crypto_trailing_side_v1.py A        # test A: 1 - 30 Nov 2026 (+ description 1 - 6 Dec)
  nice -n 10 ~/crypto_lab/venv/bin/python crypto_trailing_side_v1.py B        # test B: from 7 Dec 2026 (score once >= 300 trades)"""
import json, math, os, sys, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from crypto_inwindow_newrule_v1 import window, fee

HOME = os.path.expanduser("~"); OUT = os.path.join(HOME, "trailing_side_v1"); os.makedirs(OUT, exist_ok=True)
ts = lambda *a: int(datetime(*a, tzinfo=timezone.utc).timestamp())             # noqa: E731
SAMPLES = {"A": (ts(2026, 11, 1), ts(2026, 11, 30, 23, 45)), "description 1-6 Dec": (ts(2026, 12, 1), ts(2026, 12, 6, 23, 45)), "B": (ts(2026, 12, 7), 4102444800)}
COINS, M, THR, PLO, PHI, MIN_B = ("BTC", "ETH"), 10, 5.0, 0.03, 0.97, 300


def trade(w):
    sec = [s for s in range(w["t0"] - 60, w["t0"]) if s in w["closes"]]
    if len(sec) < 50: return "no start bars"
    s0 = sum(w["closes"][s] for s in sec) / len(sec); t = w["t0"] + 60 * M
    if t - 1 not in w["closes"]: return "no decision bar"
    L = (w["closes"][t - 1] - s0) * 1e4
    if abs(L) < THR: return "small lead"
    buy_up = L < 0; tok = w["tok_up"] if buy_up else w["tok_dn"]                 # the side behind
    p = [pr for (ti, tk, pr) in w["buys"] if tk == tok and t <= ti < t + 30]
    if not p: return "no print"
    p = max(p)
    if p <= PLO or p >= PHI: return "price outside 0.03 - 0.97"
    win = int(w["up"] == int(buy_up)); return ((1 / (p + fee(p)) - 1) if win else -1.0, p, win)


def line(R):
    n = len(R)
    if n < 2: return dict(n=n)
    x = [r[0] for r in R]; mu = sum(x) / n; sd = math.sqrt(sum((v - mu) ** 2 for v in x) / (n - 1))
    return dict(n=n, mean_per_dollar=round(mu, 4), t=round(mu / sd * math.sqrt(n), 2) if sd > 0 else None, win_rate=round(sum(r[2] for r in R) / n, 3),
                avg_price=round(sum(r[1] for r in R) / n, 3), total_per_1_dollar_stakes=round(sum(x), 2))


def run(names):
    now = int(time.time()); res = {}
    for nm in names:
        a, b = SAMPLES[nm]; jobs = [(c, t0) for t0 in range(a, min(b, now - 900 - 600) + 1, 900) for c in COINS]
        cf = os.path.join(OUT, f"windows_{nm.split()[0]}.json"); W = {}
        if os.path.exists(cf): W = {(w["coin"], w["t0"]): w for w in json.load(open(cf))}
        todo = [j for j in jobs if j not in W or "err" in W[j]]
        print(f"{nm}: {len(jobs)} windows, {len(todo)} to fetch", flush=True)
        with ThreadPoolExecutor(6) as ex:
            for i, w in enumerate(ex.map(lambda j: window(*j), todo)):
                W[(w["coin"], w["t0"])] = w
                if i % 500 == 0: print(f"  {i}/{len(todo)}", flush=True)
        json.dump([{**w, "closes": {str(k): v for k, v in w.get("closes", {}).items()}} for w in W.values()], open(cf, "w"))
        errs, why, R = {}, {}, {c: [] for c in COINS}; wording = {}
        for w in W.values():
            if "err" in w: errs[w["err"]] = errs.get(w["err"], 0) + 1; continue
            wording[w["wording"]] = wording.get(w["wording"], 0) + 1
            w["closes"] = {int(k): v for k, v in w["closes"].items()}
            r = trade(w)
            if isinstance(r, str): why[r] = why.get(r, 0) + 1
            else: R[w["coin"]].append(r)
        al, bt, et = line(R["BTC"] + R["ETH"]), line(R["BTC"]), line(R["ETH"])
        reading = ("description only" if nm.startswith("description") else "too few trades yet (needs 300)" if nm == "B" and al["n"] < MIN_B else
                   "FAIL" if al.get("mean_per_dollar", 0) <= 0 else
                   "PASS" if (al.get("t") or 0) >= 2.0 and bt.get("mean_per_dollar", 0) > 0 and et.get("mean_per_dollar", 0) > 0 else "UNCLEAR")
        res[nm] = {"BTC+ETH": al, "BTC": bt, "ETH": et, "not traded": why, "errors": errs, "wording": wording, "READING": reading}
        print(nm, json.dumps(res[nm]), flush=True)
    json.dump(res, open(os.path.join(OUT, f"result_{'_'.join(n.split()[0] for n in names)}_v1.json"), "w"), indent=1)


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "A": run(["A", "description 1-6 Dec"])
    elif arg == "B": run(["B"])
    else: sys.exit(__doc__)
