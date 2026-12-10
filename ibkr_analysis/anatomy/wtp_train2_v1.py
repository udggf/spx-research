#!/usr/bin/env python3
"""Who trades at the turn: 1-minute OPRA volume bars (ohlcv-1m) of same-day SPY calls and puts, +/-5 whole-dollar strikes around the
parity level at t (from the quote files held), minutes t-15..t, for every labelled down-turn / falling hour on a quote day (lbl_labels_v1).
Owner 9 Dec 2026: "All approved keep going" to the narrowed test quoted at about US$40; HARD CAP US$40.00 whatever the estimate.
  estimate : FREE (get_cost only; one in five requests, scaled). Writes wtp_estimate_v1.json and the request plan.
  pull     : PAID; cost checked and reserved before every call (retries too); cap enforced; never paid twice; a broken download stops the run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore wtp_train2_v1.py <mode>"""
import fcntl, glob, json, math, os, sys, time
MODE = sys.argv[1] if len(sys.argv) > 1 else None
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.expanduser("~/fwdQ"))
import holdout_2021 as HO
import sfc_train2_v1 as C
import sfo_train2_v1 as O
import sfi_train2_v1 as I
import svs5_train2_v1 as S5
import fwd_realquotes_v1 as base
NY = "America/New_York"; QD = os.path.expanduser("~/mm/in/wtp_spy"); PLAN = os.path.join(QD, "plan.json"); SFP = os.path.join(QD, "server_failed.json")
CAP = 40.0; PER_REQ = 0.05; SCHEMA = "ohlcv-1m"; W = 2   # owner 9 Dec: trimmed to fit US$40 (quotes: full US$96.73; down-turns +/-3 US$42.54)
ts = lambda day, m: (pd.Timestamp(day, tz=NY) + pd.Timedelta(minutes=int(m))).tz_convert("UTC").isoformat()
sym = lambda exp, r, K: f"{'SPY':<6s}{exp[2:4]}{exp[5:7]}{exp[8:10]}{r}{int(round(K * 1000)):08d}"


def free_cost(cl, kw):
    """free get_cost with retries: a gateway timeout or server error is not a reason to stop (nothing is paid by this call)."""
    for i in range(5):
        try:
            return float(cl.metadata.get_cost(**kw))
        except Exception:
            if i == 4: raise
            time.sleep(20 * (i + 1))


def friend2_key():
    """owner 9 Dec 2026: paid pulls on the friend2 account only (\"as long as it dont exceed what we have left on friend 2\"); never the owner's own key."""
    sys.path.append(os.path.expanduser("~/mm/gex")); import friend2_db_key_v1 as FK
    return FK.load_key()


def make_plan():
    L = pd.read_csv(os.path.join(HERE, "lbl_labels_v1.csv")); HO.refuse(L.d.to_numpy(), "wtp labels"); L = L[L.label.isin(["C", "R", "F"]) & (L.kind == "downturn")]   # trimmed: down-turns only
    L["ds"] = L.d.astype(str).str[:4] + "-" + L.d.astype(str).str[4:6] + "-" + L.d.astype(str).str[6:8]
    files = {}
    for k, (lo, hi) in S5.SPAN.items():
        for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")):
            d = os.path.basename(f)[:10]
            if lo <= d <= hi and d not in S5.HALF: files[d] = f
    di = np.array([int(d.replace("-", "")) for d in files]); HO.refuse(di, "wtp days"); assert HO.keep(di).all(); C.FILES.clear(); C.FILES.update(files)
    keys = L[L.ds.isin(files)][["ds", "t"]].drop_duplicates(); plan = []
    for ds, g in keys.groupby("ds"):
        ts_ = sorted(set(g.t.astype(int))); Q = I.load("SPY", ds, ts_)
        for t in ts_:
            lv = O.level(Q, t)
            if lv is None: continue
            K0 = round(lv); plan.append(dict(ds=ds, t=t, K0=K0, syms=[sym(ds, r, K0 + j) for j in range(-W, W + 1) for r in "CP"]))
    return plan


def kw(p):                                                                   # bars stamped by START minute; card stamps are minute ends: t-16 .. t-1 starts = minutes into t
    return dict(dataset=base.DATASET, schema=SCHEMA, symbols=p["syms"], stype_in="raw_symbol", start=ts(p["ds"], p["t"] - 16), end=ts(p["ds"], p["t"]))


def estimate():
    import databento as db
    os.makedirs(QD, exist_ok=True); plan = make_plan(); json.dump(plan, open(PLAN, "w")); cl = db.Historical(friend2_key()); smp = plan[::5]; c = 0.0
    for p in smp:
        for i in range(4):                                                   # free call: a server error or timeout is retried
            try:
                c += float(cl.metadata.get_cost(**kw(p))); break
            except Exception as ex:
                if i == 3: raise
                time.sleep(15 * (i + 1))
    est = dict(requests=len(plan), days=len({p["ds"] for p in plan}), sampled=len(smp), sample_usd=round(c, 4), est_total_usd=round(c * len(plan) / max(len(smp), 1), 2), cap_usd=CAP)
    json.dump(est, open(os.path.join(HERE, "wtp_estimate_v1.json"), "w"), indent=1); print(json.dumps(est))


def pull():
    import databento as db
    lk = open(os.path.join(QD, ".lock"), "w"); fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    lp = os.path.join(QD, "spend.json"); L = json.load(open(lp)) if os.path.exists(lp) else dict(total_usd=0.0, requests=[])
    plan = json.load(open(PLAN)); cl = db.Historical(friend2_key())

    def reserve(cost, what):
        if not (math.isfinite(cost) and 0 <= cost <= PER_REQ): raise SystemExit(f"STOP {what}: cost {cost} outside the per-request limit; nothing sent")
        if L["total_usd"] + cost > CAP: raise SystemExit(f"STOP: cap ${CAP} would be passed (spent ${L['total_usd']:.4f}); nothing sent")
        L["total_usd"] += cost; L["requests"].append(dict(at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), usd=cost, what=what))
        json.dump(L, open(lp + ".tmp", "w")); os.replace(lp + ".tmp", lp)
    SF = {(x["ds"], x["t"]) for x in json.load(open(SFP))} if os.path.exists(SFP) else set()
    for p in plan:
        fp = os.path.join(QD, f"{p['ds']}_{p['t']}.parquet"); raw = fp + ".dbn"
        if os.path.exists(fp) or (p["ds"], p["t"]) in SF: continue
        if os.path.exists(raw + ".part"): raise SystemExit(f"STOP {raw}.part: a paid download broke off; a person decides")
        if not os.path.exists(raw):
            k = kw(p); cost = free_cost(cl, k); got = False
            for i in range(3):
                reserve(cost, f"{p['ds']} {p['t']}" + (f" retry {i}" if i else ""))
                try:
                    cl.timeseries.get_range(**k, path=raw + ".part"); os.replace(raw + ".part", raw); got = True; break
                except db.BentoServerError as ex:
                    if os.path.exists(raw + ".part"): os.remove(raw + ".part")
                    if i == 2:
                        S = json.load(open(SFP)) if os.path.exists(SFP) else []; S.append(dict(ds=p["ds"], t=p["t"], err=repr(ex)[:80])); json.dump(S, open(SFP + ".tmp", "w")); os.replace(SFP + ".tmp", SFP)
                    else: time.sleep(20 if i == 0 else 60)
            if not got: continue
        q = db.DBNStore.from_file(raw).to_df().reset_index(); keep = [c for c in ("ts_event", "symbol", "volume", "close") if c in q.columns]
        q[keep].to_parquet(fp + ".tmp"); os.replace(fp + ".tmp", fp)
    print(json.dumps(dict(spent_usd=round(L["total_usd"], 4), requests=len(L["requests"]))))


if __name__ == "__main__":
    {"estimate": estimate, "pull": pull}[MODE]()
