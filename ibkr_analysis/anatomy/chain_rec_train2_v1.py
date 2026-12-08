#!/usr/bin/env python3
"""Nightly record of the SPY and SPX same-day option chains (RULE_2026-12-08_spy-spx-0dte-chain-recorder_v1.md). Stores quotes only: no result, no order, no trade path.
Spend guard = the reviewed Budget / ledger of hc_fwd_options_train2_v1 (imported, not edited), with this recorder's own ledger and caps.
Modes: init | dry | run.   train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore chain_rec_train2_v1.py <mode>"""
import fcntl, hashlib, json, math, os, sys, time
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import hc_fwd_options_train2_v1 as M
M.CAP_TOTAL, M.CAP_RUN = 9.00, 0.10; MAX_REQ = 0.05; FIRST = 20261203; MAX_DAYS_RUN = 6
OUT = os.path.join(os.path.expanduser("~"), "mm", "in", "chain_0dte_rec"); LEDGER = os.path.join(OUT, "spend.json"); BARS = os.path.join(HERE, "a17_fwd", "yahoo_SPY_1m.parquet"); DATASET, SCHEMA = "OPRA.PILLAR", "cbbo-1m"


def strikes(root, lo, hi, w):
    return range(int(math.floor(lo)) - w, int(math.ceil(hi)) + w + 1) if root == "SPY" else range(int(math.floor((lo * 10.03 - w) / 5) * 5), int(math.ceil((hi * 10.03 + w) / 5) * 5) + 5, 5)


def symbols(root, day, lo, hi, part=""):
    ymd = day[2:4] + day[5:7] + day[8:10]; core = strikes(root, lo, hi, 10 if root == "SPY" else 125)
    ks = core if not part else [k for k in strikes(root, lo, hi, 40 if root == "SPY" else 400) if k not in core]   # part "_otm" = the outer strikes only (rule addition 1)
    return ["%-6s%s%s%08d" % (root, ymd, cp, k * 1000) for k in ks for cp in "CP"]


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("init", "dry", "run"): sys.exit("mode: init | dry | run")
    os.makedirs(OUT, exist_ok=True); lk = open(os.path.join(OUT, ".lock"), "w")
    try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: M.log("another copy is running: nothing sent"); sys.exit(2)
    if mode == "init":
        assert not os.path.exists(LEDGER), "the ledger exists: not created"; M.save(LEDGER, dict(total_usd=0.0, requests=[])); M.log("spend ledger created at $0"); sys.exit(0)
    B = M.Budget(LEDGER); import databento as db; import friend2_db_key_v1 as FK; client = db.Historical(FK.load_key())
    b = pd.read_parquet(BARS, columns=["date", "m", "low", "high"]); b = b[(b.m >= 571) & (b.m <= 960)]; rng = b.groupby("date").agg(lo=("low", "min"), hi=("high", "max"), last=("m", "max"), n=("m", "size"))
    r = client.metadata.get_dataset_range(dataset=DATASET); avail = pd.Timestamp(((r.get("schema") or {}).get(SCHEMA) or {}).get("end") or r["end"]); avail = avail.tz_localize("UTC") if avail.tzinfo is None else avail.tz_convert("UTC"); done = 0; rc = 0
    for day, g in rng.iterrows():
        if int(day.replace("-", "")) < FIRST: continue
        end = pd.Timestamp(day + " 16:15", tz=M.NY).tz_convert("UTC"); start = pd.Timestamp(day + " 09:30", tz=M.NY).tz_convert("UTC")
        if end > avail: M.log(day, "quotes not published yet"); break
        if not (np.isfinite(g.lo) and np.isfinite(g.hi) and 0 < g.hi / g.lo < 1.15 and g.n >= 180): M.log(day, "SPY bars unusable for the strike window: skipped"); continue
        for root, part in (("SPY", ""), ("SPXW", ""), ("SPY", "_otm"), ("SPXW", "_otm")):
            path = os.path.join(OUT, root, day + part + ".parquet")
            if os.path.exists(path): continue
            if done >= 4 * MAX_DAYS_RUN: break
            kw = dict(dataset=DATASET, schema=SCHEMA, stype_in="raw_symbol", symbols=symbols(root, day, float(g.lo), float(g.hi), part), start=start.isoformat(), end=end.isoformat())
            try:
                cost = float(client.metadata.get_cost(**kw))
                if not (math.isfinite(cost) and 0 <= cost <= MAX_REQ): raise RuntimeError("cost check $%s is outside the per-request limit: not sent" % cost)
                if not B.can(cost): M.log("STOP: $%.5f not sent (total $%.5f of $%s, this run $%.5f of $%s)" % (cost, B.d["total_usd"], M.CAP_TOTAL, B.run, M.CAP_RUN)); rc = 1; break
                if mode == "dry": M.log("dry:", day, root + part, len(kw["symbols"]), "symbols would cost $%.5f" % cost); done += 1; continue
                B.add(cost, "%s %s%s chain" % (day, root, part)); df = client.timeseries.get_range(**kw).to_df().reset_index()
                if not len(df): M.log(day, root, "no rows returned: nothing stored"); rc = 1; continue
                os.makedirs(os.path.dirname(path), exist_ok=True); df.to_parquet(path + ".tmp", index=False); os.replace(path + ".tmp", path); os.chmod(path, 0o444)
                h = hashlib.sha256(open(path, "rb").read()).hexdigest(); open(os.path.join(OUT, "hashes.log"), "a").write("%s %s/%s%s.parquet rows=%d symbols=%d sha256=%s\n" % (time.strftime("%FT%TZ", time.gmtime()), root, day, part, len(df), df["symbol"].nunique(), h))
                M.log(day, root + part, "stored", len(df), "rows,", int(df["symbol"].nunique()), "contracts, $%.5f" % cost); done += 1
            except Exception as e: M.log(day, root, "failed:", repr(e)[:200]); rc = 1; break
        if rc: break
    M.log("done | spent in all $%.5f of $%s" % (B.d["total_usd"], M.CAP_TOTAL)); sys.exit(rc)
