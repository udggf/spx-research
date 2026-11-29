"""Forward paper record of lead Z6: the same-day call on the morning after a fear dip (PREREG_2026-11-26_forward-paper-z6_v1.md).
Reads ~/fwdV/out/v20_fear_signal_days.csv (written by the v2.0 tracker; never writes to it) and pulls, after the fact, the Databento OPRA cbbo-1m
quotes of the trade day: the same-day chain near the open at 09:35-09:38 (to get SPY's price from put-call parity, the strike and the entry ask),
then the chosen call at 12:00 and at 15:55 (12:55 on a 13:00-close day). What is bought is kept in state.json, so a later failure never buys it
twice; at most 9 paid requests are ever sent for one trade day. No valid exit quote = counted as a total loss and flagged.

It uses the SAME spend ledger, lock and limits as fwd_realquotes_v1.py (imported): US$1.00 for the life of the records, US$0.05 a run, US$0.01 a
request; the cost is written to the ledger before each paid request and never refunded; after a paid failure nothing more is paid in that run.
It never creates the ledger. A dry run sends only free calls and writes nothing but the log.
train2:  cd ~/fwdQ && ~/mm/venv/bin/python -I fwd_z6_recorder_v1.py [--dry-run]
Exit 0 = clean, 1 = something failed or needs a look (see out/real.log and out/z6/z6_summary.json), 2 = refused to start."""
import argparse, json, math, os, sys, time
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fwd_realquotes_v1 as base  # noqa: E402  (reviewed: Budget, load_key, save_json, load_json, log, refuse, caps)

OUT = base.OUT; Z = os.path.join(OUT, "z6"); SIGF = os.path.join(base.HOME, "fwdV", "out", "v20_fear_signal_days.csv")
CO = 0.007; FIRST_DAY, FORWARD_FROM = "2026-11-23", "2026-11-26"; HALF_WIDTH = 12; FAIL_LIMIT = 5; NOLIST_LIMIT = 3; MAX_PAID_PER_DAY = 9
NY = "America/New_York"; DATASET, SCHEMA = base.DATASET, base.SCHEMA
STOP = object()
log = lambda *a: base.log("[z6]", *a)  # noqa: E731


class FreeError(Exception):
    """a free call failed: nothing was sent, nothing is counted"""


class TooMany(Exception):
    """the hard bound of paid requests for one trade day is reached"""


def ts(day, hm):
    return pd.Timestamp(f"{day} {hm}", tz=NY).tz_convert("UTC")


def occ(day, right, K):
    return f"{'SPY':<6s}{day[2:4]}{day[5:7]}{day[8:10]}{right}{int(round(float(K) * 1000)):08d}"


def frame(df):
    """valid quotes -> columns hm (New York stamp), symbol, bid, ask"""
    if df is None or not len(df):
        return pd.DataFrame(columns=["hm", "symbol", "bid", "ask"])
    x = df.reset_index(); t = pd.to_datetime(x["ts_recv"], utc=True).dt.tz_convert(NY)
    y = pd.DataFrame(dict(hm=t.dt.strftime("%H:%M"), symbol=x["symbol"].astype(str), bid=x["bid_px_00"].astype(float), ask=x["ask_px_00"].astype(float)))
    return y[y.bid.notna() & y.ask.notna() & (y.ask > 0) & (y.bid >= 0) & (y.bid <= y.ask)].sort_values(["hm", "symbol"])


def first_at_or_after(q, sym, hm):
    g = q[(q.symbol == sym) & (q.hm >= hm)]
    return None if not len(g) else (str(g.hm.iloc[0]), float(g.bid.iloc[0]), float(g.ask.iloc[0]))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dry-run", action="store_true"); a = ap.parse_args(); dry = a.dry_run
    os.makedirs(Z, exist_ok=True)
    import fcntl
    lk = open(os.path.join(OUT, ".lock"), "w")
    try:
        fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("another copy (or the closing-quote recorder) is running"); sys.exit(2)
    spath = os.path.join(OUT, "spend.json")
    if not os.path.exists(spath):
        base.refuse("[z6] spend ledger missing: this script never creates it (it belongs to fwd_realquotes_v1.py)")
    B = base.Budget(spath)
    if not os.path.exists(SIGF) or os.path.getsize(SIGF) == 0:
        log("signal-day file missing or empty (", SIGF, "): run skipped"); sys.exit(1)
    try:
        SG = pd.read_csv(SIGF, dtype=str)
        need = {"signal_day", "vix", "trade_day", "trade_day_open"}
        if not need <= set(SG.columns):
            raise ValueError("columns " + str(list(SG.columns)))
    except Exception as e:
        log("signal-day file not readable:", repr(e)[:120], ": run skipped"); sys.exit(1)
    rpath, stpath = os.path.join(Z, "z6_record.csv"), os.path.join(Z, "state.json")
    try:
        REC = pd.read_csv(rpath, dtype={"trade_day": str, "signal_day": str}) if os.path.exists(rpath) else pd.DataFrame()
    except Exception as e:
        base.refuse(f"[z6] z6_record.csv is unreadable ({repr(e)[:80]}): nothing sent")
    ST = base.load_json(stpath, {})
    for k_ in ("fail", "final", "pending", "nolist", "paid_n"):
        ST.setdefault(k_, {})
    done = set(REC.trade_day) if len(REC) else set()
    todo = [r for r in SG.itertuples() if isinstance(r.trade_day, str) and r.trade_day >= FIRST_DAY and r.trade_day not in done and r.trade_day not in ST["final"]
            and int((ST["fail"].get(r.trade_day) or {}).get("n", 0)) < FAIL_LIMIT]
    errors = []; flags = dict(stopped_by_cap=False)
    gone = sorted(set(REC.signal_day) - set(SG.signal_day)) if len(REC) else []
    if gone:
        errors.append(f"recorded trades whose signal day is no longer in the tracker file: {gone}"); log("WARNING signal days gone from the tracker file:", gone)

    def finish(code):
        if not dry:
            write_summary(REC, B, ST, errors, flags)
        sys.exit(code)

    if not todo:
        log("nothing to record"); finish(1 if errors else 0)
    try:
        import databento as db
        client = db.Historical(base.load_key())
        rng = client.metadata.get_dataset_range(dataset=DATASET)
        end_s = ((rng.get("schema") or {}).get(SCHEMA) or {}).get("end") or rng["end"]; avail_end = pd.Timestamp(end_s)
        if avail_end.tzinfo is None:
            avail_end = avail_end.tz_localize("UTC")
    except Exception as ex_:
        errors.append("start-up: " + repr(ex_)[:160]); log("start-up failed:", repr(ex_)[:160]); finish(1)

    def save_state():
        if not dry:
            base.save_json(stpath, ST)

    def fail(day, why):
        errors.append(f"{day}: {why}")
        if dry:
            log("dry run: failure", day, why, "(not counted)"); return
        e = ST["fail"].get(day) or dict(n=0, last=None); today = base.utc_day()
        if e["last"] != today:
            e = dict(n=e["n"] + 1, last=today)
        ST["fail"][day] = e; save_state(); log("FAILED", day, why, f"(failure {e['n']} of {FAIL_LIMIT})")

    def final(day, why):
        log(day, why, "(final)")
        if not dry:
            ST["final"][day] = why; ST["pending"].pop(day, None); save_state()

    def paid(day, kw, what):
        """cost check, reserve, paid call. Returns the frame; STOP if a limit stopped it; None in a dry run. Raises FreeError if the free cost
        check failed (nothing sent), TooMany at the per-day bound, and any other exception if the paid call itself failed."""
        try:
            cost = float(client.metadata.get_cost(**kw))
        except Exception as ex_:
            raise FreeError(repr(ex_)[:140])
        if not (math.isfinite(cost) and 0 <= cost <= base.MAX_REQ_USD):
            raise FreeError(f"cost check {cost} outside the per-request limit: not sent")
        if not B.can(cost):
            flags["stopped_by_cap"] = True
            log(f"STOP: request ${cost:.6f} not sent (total ${B.d['total_usd']:.6f} of ${base.CAP_TOTAL}, this run ${B.run:.6f} of ${base.CAP_RUN})"); return STOP
        if dry:
            log("dry run:", what, f"would cost ${cost:.8f}"); return None
        n_ = int(ST["paid_n"].get(day, 0))
        if n_ >= MAX_PAID_PER_DAY:
            raise TooMany(f"{n_} paid requests already sent for this trade day")
        ST["paid_n"][day] = n_ + 1; save_state()                             # counted BEFORE the paid call: a hard bound per trade day
        B.add(cost, "z6 " + what)                                            # reserve BEFORE the paid call; never refunded
        return frame(client.timeseries.get_range(**kw).to_df())

    for r in todo:
        N = r.trade_day
        half = N in base.HALF_DAYS; x0, x1 = ("12:55", "12:58") if half else ("15:55", "15:58")
        if ts(N, "13:05" if half else "15:58") > avail_end:
            log(N, "not published yet"); continue
        try:
            pend = ST["pending"].get(N)
            if pend is None:
                try:
                    op = float(r.trade_day_open); k0 = int(round(op)); strikes = list(range(k0 - HALF_WIDTH, k0 + HALF_WIDTH + 1))
                    syms = [occ(N, right, K) for K in strikes for right in ("C", "P")]
                    res = client.symbology.resolve(dataset=DATASET, symbols=syms, stype_in="raw_symbol", stype_out="instrument_id", start_date=N,
                                                   end_date=(pd.Timestamp(N) + pd.Timedelta(days=1)).strftime("%Y-%m-%d"))
                    ok = [s for s in syms if s in (res.get("result") or {})]
                except Exception as ex_:                                     # free calls: nothing spent, try again on a later run
                    errors.append(f"{N} free check: {repr(ex_)[:120]}"); log(N, "free symbol check failed:", repr(ex_)[:160]); continue
                if len(ok) < 10:                                             # SPY lists an expiry every trading day: a fault until seen on 3 separate days
                    errors.append(f"{N}: only {len(ok)} of {len(syms)} same-day symbols listed")
                    log(N, f"only {len(ok)} same-day symbols listed near the open")
                    if not dry:
                        e_ = ST["nolist"].get(N) or dict(n=0, last=None); today = base.utc_day()
                        if e_["last"] != today:
                            e_ = dict(n=e_["n"] + 1, last=today)
                        ST["nolist"][N] = e_; save_state()
                        if e_["n"] >= NOLIST_LIMIT:
                            final(N, f"no same-day SPY expiry listed on {NOLIST_LIMIT} separate days: no trade")
                    continue
                q = paid(N, dict(dataset=DATASET, symbols=ok, schema=SCHEMA, stype_in="raw_symbol", start=ts(N, "09:35").isoformat(), end=ts(N, "09:39").isoformat()), f"{N} chain 09:35")
                if q is STOP:
                    break
                if q is None:                                                # dry run: cost-check the two exit requests on the nearest strike, then the next day
                    for t0, t1 in (("12:00", "12:03"), (x0, x1)):
                        paid(N, dict(dataset=DATASET, symbols=[occ(N, "C", k0)], schema=SCHEMA, stype_in="raw_symbol", start=ts(N, t0).isoformat(), end=ts(N, t1).isoformat()), f"{N} call {t0}")
                    continue
                g = q[q.hm == "09:35"]; c = {x.symbol[13:21]: (x.bid + x.ask) / 2 for x in g.itertuples() if x.symbol[12] == "C"}
                p = {x.symbol[13:21]: (x.bid + x.ask) / 2 for x in g.itertuples() if x.symbol[12] == "P"}
                both = sorted(set(c) & set(p), key=lambda k: abs(c[k] - p[k]))
                if not both:
                    final(N, "no price from put-call parity at 09:35: no trade"); continue
                S = int(both[0]) / 1000 + c[both[0]] - p[both[0]]
                K = float(round(S)); sym = occ(N, "C", K); e = first_at_or_after(q[q.hm <= "09:38"], sym, "09:36")
                if e is None or e[2] < 0.05:
                    final(N, f"no entry quote for {sym} at 09:36-09:38: no trade"); continue
                pend = dict(row=dict(trade_day=N, signal_day=r.signal_day, vix_signal=float(r.vix), forward=bool(r.signal_day >= FORWARD_FROM), half_day=bool(half),
                                     spy_0935=round(S, 2), strike=K, symbol=sym, entry_stamp=e[0], entry_bid=e[1], entry_ask=e[2]), got=[])
                ST["pending"][N] = pend; save_state()                        # the entry is kept: a later failure never buys the chain again
            row = pend["row"]; sym = row["symbol"]; ask = float(row["entry_ask"]); stop = False
            for nm, t0, t1 in (("1200", "12:00", "12:03"), ("1555", x0, x1)):
                if nm in pend["got"]:
                    continue
                qx = paid(N, dict(dataset=DATASET, symbols=[sym], schema=SCHEMA, stype_in="raw_symbol", start=ts(N, t0).isoformat(), end=ts(N, t1).isoformat()), f"{N} {sym} {t0}")
                if qx is STOP or qx is None:
                    stop = True; break
                x = first_at_or_after(qx, sym, t0)
                row.update({f"bid_{nm}": x[1] if x else None, f"stamp_{nm}": x[0] if x else None, f"ret_{nm}_pct": round(100 * (x[1] - ask - 2 * CO) / ask, 1) if x else None})
                pend["got"].append(nm); save_state()
            if stop:
                break
            row["status"] = "ok"
            if row.get("bid_1555") is None:                                  # no valid exit quote: counted as a total loss (the conservative reading), and flagged
                row["status"] = "no_exit_quote_counted_as_total_loss"; row["ret_1555_pct"] = round(100 * (0.0 - ask - 2 * CO) / ask, 1)
                errors.append(f"{N}: no exit quote for {sym}; counted as a total loss")
            NEW = pd.concat([REC, pd.DataFrame([row])], ignore_index=True)
            with open(rpath + ".tmp", "w", newline="") as f:
                NEW.to_csv(f, index=False); f.flush(); os.fsync(f.fileno())
            os.replace(rpath + ".tmp", rpath); REC = NEW
            ST["pending"].pop(N, None); save_state()
            log("recorded", N, sym, "paid", ask, "sold 12:00", row.get("bid_1200"), "exit", row.get("bid_1555"), f"= {row['ret_1555_pct']:+.1f}%", row["status"])
        except FreeError as ex_:                                             # the free cost check failed: nothing sent, not counted, try again on a later run
            errors.append(f"{N} cost check: {ex_}"); log(N, "cost check failed, nothing sent:", ex_); continue
        except TooMany as ex_:
            errors.append(f"{N}: {ex_}"); final(N, f"given up: {ex_}"); continue
        except Exception as ex_:                                             # a paid step failed: count it and send nothing more that is paid in this run
            fail(N, repr(ex_)[:140]); break
    if dry:
        log("dry run finished: nothing paid, nothing saved"); sys.exit(1 if errors else 0)
    finish(1 if errors else 0)


def write_summary(REC, B, ST, errors, flags):
    x = REC[REC.forward.astype(str).str.lower() == "true"] if len(REC) else REC
    r = x["ret_1555_pct"].dropna().astype(float) if len(x) else pd.Series(dtype=float)
    S = dict(as_of=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), trades_recorded=int(len(REC)), forward_trades=int(len(r)),
             forward_mean_ret_pct=round(float(r.mean()), 1) if len(r) else None, forward_winners=int((r > 0).sum()) if len(r) else 0,
             review_at=10, spent_usd_all_records=round(B.d["total_usd"], 8), cap_usd=base.CAP_TOTAL, errors=errors, stopped_by_cap=bool(flags.get("stopped_by_cap")),
             no_trade_days=ST.get("final", {}), failing_days=ST.get("fail", {}), given_up_days=[k for k, v in ST.get("fail", {}).items() if v.get("n", 0) >= FAIL_LIMIT],
             half_bought_days=sorted(ST.get("pending", {})), not_listed_days=ST.get("nolist", {}),
             note="forward = signal days from 2026-11-26; earlier rows are recorded with the direction already known and do not count")
    base.save_json(os.path.join(Z, "z6_summary.json"), S)
    log(f"record: {S['trades_recorded']} trades, {S['forward_trades']} forward; ledger ${S['spent_usd_all_records']:.8f} of ${base.CAP_TOTAL}" + (f"; {len(errors)} ERRORS" if errors else ""))


if __name__ == "__main__":
    main()
