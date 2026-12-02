"""Forward paper record of F1: the overnight call after a dip-buy v2.0 signal. Frozen rule: CYCLE_LOG_0dte_v1.md, "F1 forward paper: the frozen
rule" (git 20ebffc, 2 Dec 2026). Paper only: it reads quotes after the fact and never places an order.
Signal days: dip-buy v2.0 triggers A / B / C on SPY at the daily close, computed with fwd_v20_tracker_v1.signals on the tracker's own files.
For each signal day D with next session X, two books (SPY = the headline, SPX beside it):
  entry  the call expiring X, at-the-money by put-call parity, at the 16:01 New York ask on D (13:01 on a 13:00 close); also the 15:55 entry
  exit   the 15:55 bid on X (12:55 on a 13:00 close); missing / NaN / <= 0 bid = $0;  $1.40 (SPY) or $2.60 (SPX) a contract round trip
At most 2 paid requests per book and day (the entry chain, then the exit); what was bought is kept in state.json so it is never bought twice.
It uses the SAME spend ledger, lock and limits as fwd_realquotes_v1.py (owner's yes 2 Dec 2026): US$1.00 for the life of the records,
US$0.05 a run, US$0.01 a request; the cost is written to the ledger before each paid request and never refunded. It never creates the ledger.
Signal days from 2026-12-02 count; earlier ones (from 2026-11-20) are recorded with the outcome already known and do not count.
train2:  cd ~/fwdQ && ~/mm/venv/bin/python -I fwd_f1_recorder_v1.py [--dry-run]      (a dry run sends only free calls and writes nothing but the log)"""
import argparse, fcntl, math, os, sys, time
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.expanduser("~"), "fwdV"))
import fwd_realquotes_v1 as base  # noqa: E402
import fwd_v20_tracker_v1 as trk  # noqa: E402

OUT = base.OUT; F1 = os.path.join(OUT, "f1"); NY = "America/New_York"; DATASET, SCHEMA = base.DATASET, base.SCHEMA
FIRST_DAY, FORWARD_FROM = "2026-11-20", "2026-12-02"; FAIL_LIMIT = 5; MAX_PAID_PER_DAY = 16; REVIEW_AT = 10
# widths widened 2 Dec 2026 (after cycle 33) so the strikes 1% and 2% in the money are requested too
BOOKS = dict(SPY=dict(root="SPY", mult=1.0, step=1.0, width=18, comm=0.014), SPX=dict(root="SPXW", mult=10.04, step=5.0, width=34, comm=0.026))
STOP = object()
log = lambda *a: base.log("[f1]", *a)  # noqa: E731


def ts(day, hm):
    return pd.Timestamp(f"{day} {hm}", tz=NY).tz_convert("UTC")


def sym(root, exp, right, K):
    return f"{root:<6s}{exp[2:4]}{exp[5:7]}{exp[8:10]}{right}{int(round(float(K) * 1000)):08d}"


def frame(df):
    if df is None or not len(df):
        return pd.DataFrame(columns=["hm", "symbol", "bid", "ask"])
    x = df.reset_index(); t = pd.to_datetime(x["ts_recv"], utc=True).dt.tz_convert(NY)
    y = pd.DataFrame(dict(hm=t.dt.strftime("%H:%M"), symbol=x["symbol"].astype(str), bid=x["bid_px_00"].astype(float), ask=x["ask_px_00"].astype(float)))
    return y.sort_values(["hm", "symbol"]).drop_duplicates(["hm", "symbol"])


def atm(q, lo, hi, off=0.0):
    """[strike, call ask, stamp] by put-call parity at the first stamp in lo..hi that has a valid call and put at one strike, or None"""
    v = q[(q.ask > 0) & (q.bid >= 0) & (q.bid <= q.ask) & (q.hm >= lo) & (q.hm <= hi)]
    for hm in sorted(v.hm.unique()):
        g = v[v.hm == hm]; c = {s[13:21]: (b, a) for s, b, a in zip(g.symbol, g.bid, g.ask) if s[12] == "C"}
        p = {s[13:21]: (b, a) for s, b, a in zip(g.symbol, g.bid, g.ask) if s[12] == "P"}
        both = sorted(set(c) & set(p), key=lambda k: abs(sum(c[k]) / 2 - sum(p[k]) / 2))
        if both:
            k0 = both[0]
            if off:                                                             # the call strike nearest to `off` below the forward (in the money); none within 0.3% = no trade in this form
                F = int(k0) / 1000 + sum(c[k0]) / 2 - sum(p[k0]) / 2; k0 = min(c, key=lambda k: abs(int(k) / 1000 - F * (1 - off)))
                if abs(int(k0) / 1000 - F * (1 - off)) > 0.003 * F:
                    return None
            return [int(k0) / 1000, float(c[k0][1]), hm]
    return None


def signal_days():
    S = pd.read_csv(os.path.join(trk.SRC, "SPY_daily_current.csv")); S["date"] = S.date.astype(str).str[:10]
    dv = pd.read_csv(os.path.join(trk.SRC, "SPY_div_current.csv"))
    V = trk.yahoo_close("%5EVIX"); vmap = dict(zip(V.date, V.close)); vix = np.array([vmap.get(x, np.nan) for x in S.date.values])
    G = trk.signals(S, dv, vix); d, n = list(G["d"]), int(G["n"]); idx = [t for t in range(n) if any(G[k][t] for k in "ABC")]
    out = [dict(day=d[t], tg=next(k for k in "ABC" if G[k][t]), close=float(G["c"][t]), x=(d[t + 1] if t + 1 < n else None),
                first=bool(j == 0 or t - idx[j - 1] > 5)) for j, t in enumerate(idx)]       # a new episode: more than 5 sessions since the last signal
    return [o for o in out if o["day"] >= FIRST_DAY]


def write_summary(REC, B, errors, capped):
    S = dict(as_of=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), review_at=REVIEW_AT, spent_usd_all_records=round(B.d["total_usd"], 8), cap_usd=base.CAP_TOTAL,
             stopped_by_cap=bool(capped), errors=errors, note="forward = signal days from 2026-12-02; headline = SPY book, 16:01 entry; earlier rows do not count")
    if len(REC):
        f = REC[(REC.forward.astype(str) == "True") & (REC.book == "SPY")]; r = pd.to_numeric(f.ret_1601_pct, errors="coerce").dropna(); fi = f.first_of_episode.astype(str).reindex(r.index) == "True"
        S.update(rows=int(len(REC)), forward_spy_trades=int(len(r)), forward_spy_mean_ret_pct=(round(float(r.mean()), 1) if len(r) else None),
                 first_of_episode=[int(fi.sum()), round(float(r[fi].mean()), 1) if fi.any() else None], follow_on=[int((~fi).sum()), round(float(r[~fi].mean()), 1) if (~fi).any() else None])
    base.save_json(os.path.join(F1, "f1_summary.json"), S)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dry-run", action="store_true"); dry = ap.parse_args().dry_run
    os.makedirs(F1, exist_ok=True); lk = open(os.path.join(OUT, ".lock"), "w")
    try:
        fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("another recorder is running"); sys.exit(2)
    spath = os.path.join(OUT, "spend.json")
    if not os.path.exists(spath):
        base.refuse("[f1] spend ledger missing: this script never creates it")
    B = base.Budget(spath); rpath, stpath = os.path.join(F1, "f1_record.csv"), os.path.join(F1, "state.json")
    try:
        REC = pd.read_csv(rpath, dtype=str) if os.path.exists(rpath) else pd.DataFrame()
    except Exception as e:
        base.refuse(f"[f1] f1_record.csv is unreadable ({repr(e)[:80]}): nothing sent")
    ST = base.load_json(stpath, {}); [ST.setdefault(k, {}) for k in ("fail", "paid_n", "entry")]
    errors = []; capped = False
    try:
        SG = signal_days()
    except Exception as e:
        log("signal days not computed:", repr(e)[:160], ": run skipped"); sys.exit(1)
    done = set(zip(REC.signal_day, REC.book)) if len(REC) else set()
    todo = [(s, b) for s in SG for b in BOOKS if s["x"] and (s["day"], b) not in done and int((ST["fail"].get(f"{s['day']}|{b}") or {}).get("n", 0)) < FAIL_LIMIT]
    if not todo:
        log("nothing to record"); (None if dry else write_summary(REC, B, errors, capped)); sys.exit(0)
    try:
        import databento as db
        client = db.Historical(base.load_key()); rng = client.metadata.get_dataset_range(dataset=DATASET)
        avail_end = pd.Timestamp(((rng.get("schema") or {}).get(SCHEMA) or {}).get("end") or rng["end"])
        avail_end = avail_end.tz_localize("UTC") if avail_end.tzinfo is None else avail_end
    except Exception as e:
        log("start-up failed:", repr(e)[:160]); sys.exit(1)

    def save_state():
        if not dry:
            base.save_json(stpath, ST)

    def paid(day, kw, what):
        """cost check, reserve, paid call -> frame; STOP if a limit stopped it; None in a dry run"""
        cost = float(client.metadata.get_cost(**kw))
        if not (math.isfinite(cost) and 0 <= cost <= base.MAX_REQ_USD):
            raise RuntimeError(f"cost check {cost} outside the per-request limit: not sent")
        if not B.can(cost):
            log(f"STOP: request ${cost:.6f} not sent (total ${B.d['total_usd']:.6f} of ${base.CAP_TOTAL}, this run ${B.run:.6f} of ${base.CAP_RUN})"); return STOP
        if dry:
            log("dry run:", what, f"would cost ${cost:.8f}"); return None
        n_ = int(ST["paid_n"].get(day, 0))
        if n_ >= MAX_PAID_PER_DAY:
            raise RuntimeError(f"{n_} paid requests already sent for {day}")
        ST["paid_n"][day] = n_ + 1; save_state(); B.add(cost, "f1 " + what)      # counted and reserved BEFORE the paid call; never refunded
        return frame(client.timeseries.get_range(**kw).to_df())

    for s, b in todo:
        D, X, key, cfg = s["day"], s["x"], f"{s['day']}|{b}", BOOKS[b]; hd, hx = (12 if D in base.HALF_DAYS else 15), (12 if X in base.HALF_DAYS else 15)
        if ts(X, f"{hx + 1}:05") > avail_end:
            log(key, "next session not published yet"); continue
        try:
            e = ST["entry"].get(key)
            if e is None:
                K0 = round(cfg["mult"] * s["close"] / cfg["step"]) * cfg["step"]
                syms = [sym(cfg["root"], X, r, K0 + j * cfg["step"]) for j in range(-cfg["width"], cfg["width"] + 1) for r in "CP"]
                q = paid(D, dict(dataset=DATASET, symbols=syms, schema=SCHEMA, stype_in="raw_symbol", start=ts(D, f"{hd}:55").isoformat(), end=ts(D, f"{hd + 1}:04").isoformat()), f"{key} chain {hd}:55")
                if q is STOP:
                    capped = True; break
                if q is None:
                    continue
                e = dict(a1601=atm(q, f"{hd + 1}:01", f"{hd + 1}:03"), a1555=atm(q, f"{hd}:55", f"{hd}:57"),
                         aitm1=atm(q, f"{hd + 1}:01", f"{hd + 1}:03", 0.01), aitm2=atm(q, f"{hd + 1}:01", f"{hd + 1}:03", 0.02)); ST["entry"][key] = e; save_state()
            row = dict(signal_day=D, trade_day=X, book=b, trigger=s["tg"], first_of_episode=s["first"], forward=bool(D >= FORWARD_FROM), spy_close=round(s["close"], 2))
            ks = sorted({v[0] for v in e.values() if v})
            if ks:
                qx = paid(X, dict(dataset=DATASET, symbols=[sym(cfg["root"], X, "C", k) for k in ks], schema=SCHEMA, stype_in="raw_symbol", start=ts(X, f"{hx}:55").isoformat(), end=ts(X, f"{hx}:59").isoformat()), f"{key} exit {hx}:55")
                if qx is STOP:
                    capped = True; break
                if qx is None:
                    continue
                # cycle 38 (2 Dec 2026): the morning exits are recorded beside the 15:55 exit: the bid at 09:36, 10:30 and 12:00 (first row within 3 minutes)
                qa = paid(X, dict(dataset=DATASET, symbols=[sym(cfg["root"], X, "C", k) for k in ks], schema=SCHEMA, stype_in="raw_symbol", start=ts(X, "09:36").isoformat(), end=ts(X, "12:04").isoformat()), f"{key} morning 09:36-12:03")
                if qa is STOP:
                    capped = True; break
                for nm in ("1601", "itm1", "itm2"):
                    v = e.get("a" + nm)
                    if not v or qa is None:
                        continue
                    ga = qa[qa.symbol == sym(cfg["root"], X, "C", v[0])]
                    for xn, lo_, hi_ in (("0936", "09:36", "09:39"), ("1030", "10:30", "10:33"), ("1200", "12:00", "12:03")):
                        gg = ga[(ga.hm >= lo_) & (ga.hm <= hi_)]
                        if len(gg):
                            bb = float(gg.bid.iloc[0]); bb = bb if math.isfinite(bb) and bb > 0 else 0.0; row[f"ret_{nm}_x{xn}_pct"] = round((bb - v[1] - cfg["comm"]) / v[1] * 100, 2)
                for nm in ("1601", "1555", "itm1", "itm2"):
                    v = e.get("a" + nm)
                    if not v:
                        continue
                    g = qx[qx.symbol == sym(cfg["root"], X, "C", v[0])]; bid = float(g.bid.iloc[0]) if len(g) else float("nan"); bid = bid if math.isfinite(bid) and bid > 0 else 0.0
                    row.update({f"strike_{nm}": v[0], f"entry_stamp_{nm}": v[2], f"entry_ask_{nm}": v[1], f"exit_bid_{nm}": bid, f"exit_row_{nm}": bool(len(g)),
                                f"ret_{nm}_pct": round((bid - v[1] - cfg["comm"]) / v[1] * 100, 2)})
            else:
                row["note"] = "no valid entry quote: no trade"
            REC = pd.concat([REC, pd.DataFrame([row])], ignore_index=True); tmp = rpath + ".tmp"; REC.to_csv(tmp, index=False); os.replace(tmp, rpath)
            ST["entry"].pop(key, None); save_state(); log("recorded", key, {k: v for k, v in row.items() if k.startswith("ret_") or k == "note"})
        except Exception as ex:
            errors.append(f"{key}: {repr(ex)[:160]}"); log("FAILED", key, repr(ex)[:160])
            if not dry:
                f = ST["fail"].get(key) or dict(n=0, last=None)
                if f["last"] != base.utc_day():
                    ST["fail"][key] = dict(n=f["n"] + 1, last=base.utc_day()); save_state()
    if not dry:
        write_summary(REC, B, errors, capped)
    sys.exit(1 if errors or capped else 0)


if __name__ == "__main__":
    main()
