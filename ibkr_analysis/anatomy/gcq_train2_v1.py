#!/usr/bin/env python3
"""INFO_2026-12-07_goal-case-v1-plus-ecr_v1.md Amendment 2: SPY next-day calls for the goal-case days.
  pull  : PAID Databento requests (owner's yes 7 Dec 2026, quoted $0.043; hard cap CAP below; own ledger; cost check + reserve before each call; resumable)
  price : reads the saved quotes, writes gcq_result_v1.json"""
import os, sys, json, math, time, fcntl
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
for p in ("~/mm/conf_v1", "~/fwdQ", "~/fwdV"): sys.path.insert(0, os.path.expanduser(p))
import hss_train2_v1 as S
import cycle38_exit_time_v1 as c38
import fwd_realquotes_v1 as base
import fwd_v20_tracker_v1 as trk
import fwd_qe_recorder_v1 as rec                                                   # frame(), atm(): the recorder's own quote handling
H = os.path.expanduser("~"); NY = "America/New_York"; QD = os.path.join(H, "mm", "in", "gcq_spy"); CAP = 0.05; COMM = 0.014
iso = lambda x: f"{x // 10000}-{x // 100 % 100:02d}-{x % 100:02d}"
ts = lambda day, hm: pd.Timestamp(f"{day} {hm}", tz=NY).tz_convert("UTC").isoformat()
sym = lambda exp, r, K: f"{'SPY':<6s}{exp[2:4]}{exp[5:7]}{exp[8:10]}{r}{int(round(K * 1000)):08d}"


def day_sets():
    P = json.load(open(os.path.join(H, "dipq", "plan.json"))); F1 = {v["date"] for v in P.values() if v["fund"] == "SPY"}
    S1 = set(json.load(open(os.path.join(H, "mm", "conf_v1", "setup1_call_result_v1.json")))["signal_days"])
    EC = {iso(t["d"]) for t in json.load(open(os.path.join(HERE, "ecr_result_v1.json")))["trade_list"]}
    days = [d for d in c38.DAYS[:-1] if "2022-05-02" <= d <= "2025-11-18" and c38.NEXT[d] <= "2025-11-19" and d in (F1 | S1 | EC)
            and d not in c38.HALF and c38.NEXT[d] not in c38.HALF and int(c38.NEXT[d].replace("-", "")) == S.NEXT_SES.get(int(d.replace("-", "")))]
    return days, F1, S1, EC


def pull():
    import databento as db
    os.makedirs(QD, exist_ok=True); lk = open(os.path.join(QD, ".lock"), "w"); fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)   # review: one pull at a time
    lp = os.path.join(QD, "spend.json"); L = json.load(open(lp)) if os.path.exists(lp) else dict(total_usd=0.0, requests=[])
    days, *_ = day_sets(); Y = trk.yahoo_close("SPY", start="2022-04-01"); CL = dict(zip(Y.date, Y.close)); cl = db.Historical(base.load_key()); nosym = []
    for d in days:
        X = c38.NEXT[d]; K0 = round(CL[d])
        for tag, syms, a, b, day in (("entry", [sym(X, r, K0 + j) for j in range(-18, 19) for r in "CP"], "15:55", "16:04", d),
                                     ("morning", [sym(X, "C", K0 + j) for j in range(-5, 6)], "09:36", "12:04", X), ("close", [sym(X, "C", K0 + j) for j in range(-5, 6)], "15:55", "15:59", X)):
            fp = os.path.join(QD, f"{d}_{tag}.parquet"); raw = fp + ".dbn"

            def save():                                                             # review: convert from the paid file on disk; atomic write
                q = rec.frame(db.DBNStore.from_file(raw).to_df()); q.to_parquet(fp + ".tmp"); os.replace(fp + ".tmp", fp)
            if os.path.exists(fp): continue
            if os.path.exists(raw): save(); continue                                # paid on an earlier run: never paid twice
            kw = dict(dataset=base.DATASET, schema=base.SCHEMA, symbols=syms, stype_in="raw_symbol", start=ts(day, a), end=ts(day, b))
            try:
                cost = float(cl.metadata.get_cost(**kw))
            except Exception as e:
                if "symbology" in repr(e) and tag == "entry": nosym.append(d); break   # no SPY expiry the next session: nothing sent for this day
                raise                                                               # review: after a paid entry request an error stops the run loudly
            if not (math.isfinite(cost) and 0 <= cost <= 0.002): raise SystemExit(f"STOP {d} {tag}: cost {cost} outside the per-request limit; nothing sent")
            if L["total_usd"] + cost > CAP: raise SystemExit(f"STOP: cap ${CAP} would be passed (spent ${L['total_usd']:.6f}); nothing sent")
            L["total_usd"] += cost; L["requests"].append(dict(at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), usd=cost, what=f"{d} {tag}"))
            tmp = lp + ".tmp"; json.dump(L, open(tmp, "w")); os.replace(tmp, lp)   # reserved BEFORE the paid call; never refunded
            cl.timeseries.get_range(**kw, path=raw); save()
    json.dump(sorted(set(nosym)), open(os.path.join(QD, "no_spy_expiry.json"), "w"))
    print(json.dumps(dict(days=len(days), no_spy_expiry=sorted(set(nosym)), spent_usd=round(L["total_usd"], 6), requests=len(L["requests"]))))


def sim(R, f, whole):
    eq = 5000.0; peak = eq; dd = 0.0; yr = {}; skipped = 0; n_tr = 0
    for d, ask, bid in R:
        y = d[:4]; yr.setdefault(y, [eq, eq]); n = f * eq / (ask * 100)
        if whole: n = math.floor(n)
        if n <= 0: skipped += 1; continue
        eq += n * 100 * (bid - ask) - n * 100 * COMM; n_tr += 1; yr[y][1] = eq; peak = max(peak, eq); dd = min(dd, eq / peak - 1)
    return dict(end=round(eq), worst_drop_pct=round(dd * 100, 1), year_multiple={y: round(b / a, 2) for y, (a, b) in yr.items()}, trades=n_tr, skipped_zero_contracts=skipped)


def price():
    days, F1, S1, EC = day_sets(); rows = []; drop = dict(no_spy_expiry=0, files_missing=0, no_entry=0, entry_parity_gap_over_1usd=0, strike_outside_exit_pull=0); zero = 0; zero55 = 0
    NOS = set(json.load(open(os.path.join(QD, "no_spy_expiry.json"))))
    for d in days:
        fe, fm, fc = (os.path.join(QD, f"{d}_{t}.parquet") for t in ("entry", "morning", "close"))
        if d in NOS: drop["no_spy_expiry"] += 1; continue
        if not all(os.path.exists(f) for f in (fe, fm, fc)): drop["files_missing"] += 1; continue
        qe = pd.read_parquet(fe); e = rec.atm(qe, "16:01", "16:03")
        if e is None: drop["no_entry"] += 1; continue
        K, ask, hm0 = e; X = c38.NEXT[d]; s_ = sym(X, "C", K)
        c0 = qe[(qe.hm == hm0) & (qe.symbol == s_)]; p0 = qe[(qe.hm == hm0) & (qe.symbol == sym(X, "P", K))]                       # review: the strike must really be at the money
        if not (len(c0) and len(p0)) or abs((c0.bid.iloc[0] + c0.ask.iloc[0]) / 2 - (p0.bid.iloc[0] + p0.ask.iloc[0]) / 2) > 1.0: drop["entry_parity_gap_over_1usd"] += 1; continue
        qx = pd.concat([pd.read_parquet(fm), pd.read_parquet(fc)]); qx["bid"] = qx.bid.astype(float); g = qx[qx.symbol == s_]
        if not len(g): drop["strike_outside_exit_pull"] += 1; continue
        r = dict(d=d, ask=ask, K=K, entry_stamp=hm0, part="S1" if d in S1 else ("F1" if d in F1 else "ECR"))
        for xn, lo, hi in (("X0936", "09:36", "09:39"), ("X1030", "10:30", "10:33"), ("X1555", "15:55", "15:58")):
            gg = g[(g.hm >= lo) & (g.hm <= hi) & np.isfinite(g.bid) & (g.bid > 0)].sort_values("hm"); r[xn] = float(gg.bid.iloc[0]) if len(gg) else 0.0
        r["bid"] = r[dict(S1="X1030", F1="X1555", ECR="X0936")[r["part"]]]; zero += r["bid"] == 0.0; r["bid_ecr1555"] = r["X1555"] if r["part"] == "ECR" else r["bid"]; zero55 += r["bid_ecr1555"] == 0.0
        r["ret"] = (r["bid"] - ask - COMM) / ask * 100; rows.append(r)
    T = pd.DataFrame(rows)
    out = dict(days=len(days), priced=int(len(T)), dropped=drop, exit_bid_zero_on_the_exit_used=int(zero), exit_bid_zero_with_ecr_at_1555=int(zero55),
               note="SPY days are fewer than the 90 SPX days (no SPY expiry the next session on some 2022 days): the two simulations are not like for like", n_by_part=T.part.value_counts().to_dict(),
               mean_ret_pct_by_part={p: round(float(g.ret.mean()), 1) for p, g in T.groupby("part")}, win_by_part={p: round(float((g.ret > 0).mean()), 2) for p, g in T.groupby("part")},
               ecr_only_1555_mean=round(float(((T[T.part == "ECR"].X1555 - T[T.part == "ECR"].ask - COMM) / T[T.part == "ECR"].ask * 100).mean()), 1),
               median_ask_usd_a_contract=round(float(T.ask.median() * 100)))
    V1 = [(d, a, b) for d, a, b, p in zip(T.d, T.ask, T.bid, T.part) if p != "ECR"]; ALL = list(zip(T.d, T.ask, T.bid)); A55 = list(zip(T.d, T.ask, T.bid_ecr1555))
    out["sim"] = {f"f{int(f * 100)}": {w: dict(V1=sim(V1, f, w == "whole"), V1_plus_ECR_0936=sim(ALL, f, w == "whole"), V1_plus_ECR_1555=sim(A55, f, w == "whole")) for w in ("whole", "fractional")}
                  for f in (0.10, 0.20, 0.30, 0.50)}
    json.dump(out, open(os.path.join(HERE, "gcq_result_v1.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    {"pull": pull, "price": price}[sys.argv[1]]()
