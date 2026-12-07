"""Forward paper record of the EXHAUSTION CLOSE REVERSAL (PREREG_2026-12-07_exhaustion-close-forward-paper_v1.md; candidate third part of Trading Model V1):
at 15:56 ET SPY above its 200-day average (or VIX previous close > 28), IBS to 15:56 <= 0.15, and (below the previous low and <= -0.75% on the day, or the lowest
close of 7 sessions), no FOMC / CPI / NFP the next session. Same option books, ledger and limits as the setup-1 recorder (copied; only the signal, folder and summary
changed): calls expiring the next session, 16:01 ask; exits 09:36, 10:30, 12:00, 15:55 next day. Paper only.
train2:  cd ~/fwdQ && ~/mm/venv/bin/python -I fwd_ecr_recorder_v1.py [--dry-run]"""
import argparse, fcntl, json, math, os, sys, time
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.expanduser("~"), "fwdV"))
import fwd_realquotes_v1 as base  # noqa: E402
import fwd_v20_tracker_v1 as trk  # noqa: E402

OUT = base.OUT; F1 = os.path.join(OUT, "ecr"); NY = "America/New_York"; DATASET, SCHEMA = base.DATASET, base.SCHEMA
FIRST_DAY, FORWARD_FROM = "2026-12-07", "2026-12-07"; FAIL_LIMIT = 5; MAX_PAID_PER_DAY = 16; REVIEW_AT = 10
# widths widened 2 Dec 2026 (after cycle 33) so the strikes 1% and 2% in the money are requested too
BOOKS = dict(SPY=dict(root="SPY", mult=1.0, step=1.0, width=18, comm=0.014), SPX=dict(root="SPXW", mult=10.04, step=5.0, width=34, comm=0.026))
STOP = object()
log = lambda *a: base.log("[ecr]", *a)  # noqa: E731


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


# Amendment 1 (7 Dec 2026): the first file holds no CPI / jobs date after Nov 2026, so the veto would have stopped firing for them. The BLS dates of Dec 2026 - Dec 2027
# are added from macro_fwd_add_v1.json, and a signal whose next session lies past the calendar's end (CAL_END) is not recorded (fail closed) until the file is extended.
CAL = json.load(open(os.path.expanduser("~/mm/gex/cal/macro_2021_2026.json"))) + json.load(open(os.path.join(HERE, "macro_fwd_add_v1.json")))
MACRO = {e["date"] for e in CAL if e["kind"] in ("CPI", "NFP", "FOMC")}
CAL_END = min(max(e["date"] for e in CAL if e["kind"] == k) for k in ("CPI", "NFP", "FOMC"))


def signal_days():
    """The rule on Yahoo data: 1-minute regular-session bars (bar START labels; the 15:55 bar's close = 15:56) for the last days, daily closes for the rest."""
    r = json.loads(trk.get("https://query1.finance.yahoo.com/v8/finance/chart/SPY?range=7d&interval=1m&includePrePost=false"))["chart"]["result"][0]
    q = r["indicators"]["quote"][0]; t = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(NY)
    M = pd.DataFrame(dict(day=t.strftime("%Y-%m-%d"), hm=t.strftime("%H:%M"), h=q["high"], l=q["low"], c=q["close"])).dropna()
    D = trk.yahoo_close("SPY", start="2025-01-01"); V = trk.yahoo_close("%5EVIX", start="2025-06-01"); vmap = dict(zip(V.date, V.close))
    rr = json.loads(trk.get("https://query1.finance.yahoo.com/v8/finance/chart/SPY?range=2y&interval=1d"))["chart"]["result"][0]; qq = rr["indicators"]["quote"][0]
    td = pd.to_datetime(rr["timestamp"], unit="s", utc=True).tz_convert(NY).strftime("%Y-%m-%d")
    DL = pd.DataFrame(dict(date=td, low=qq["low"], close=qq["close"])).dropna().drop_duplicates("date", keep="last").reset_index(drop=True); out = []
    sessions = list(DL.date)
    for day, g in M.groupby("day"):
        g = g[(g.hm >= "09:30") & (g.hm <= "15:55")]
        if day < FIRST_DAY or day not in sessions or not len(g) or g.hm.iloc[-1] != "15:55": continue
        i = sessions.index(day)
        if i < 200: continue
        last, hi, lo = float(g.c.iloc[-1]), float(g.h.max()), float(g.l.min())
        if hi <= lo: continue
        prev = DL.iloc[i - 1]; sma = float(DL.close.iloc[i - 200:i].mean()); pv = vmap.get(prev.date)
        ibs = (last - lo) / (hi - lo); reg = last > sma or (pv is not None and pv > 28)
        sa = last < prev.low and last / prev.close - 1 <= -0.0075; sb = last < float(DL.close.iloc[i - 6:i].min())
        x = sessions[i + 1] if i + 1 < len(sessions) else None
        nx_macro = x in MACRO if x else False
        if x and x > CAL_END:
            log(day, "not evaluated: the event calendar ends", CAL_END, "(extend macro_fwd_add_v1.json)"); continue
        if reg and ibs <= 0.15 and (sa or sb) and not nx_macro:
            out.append(dict(day=day, tg="ECR", close=last, x=x, first=True))
    return out


def write_summary(REC, B, errors, capped):
    S = dict(as_of=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), review_at=REVIEW_AT, spent_usd_all_records=round(B.d["total_usd"], 8), cap_usd=base.CAP_TOTAL,
             stopped_by_cap=bool(capped), errors=errors, note="exhaustion close reversal (V1 candidate); forward = signal days from 2026-12-07; headline = SPX book, 16:01 entry, 10:30 exit (ret_1601_x1030_pct)")
    if len(REC):
        f = REC[(REC.forward.astype(str) == "True") & (REC.book == "SPX")]; r = pd.to_numeric(f.ret_1601_x1030_pct, errors="coerce").dropna(); fi = f.first_of_episode.astype(str).reindex(r.index) == "True"
        S.update(rows=int(len(REC)), forward_spx_1030_trades=int(len(r)), forward_spx_1030_mean_ret_pct=(round(float(r.mean()), 1) if len(r) else None),
                 first_of_episode=[int(fi.sum()), round(float(r[fi].mean()), 1) if fi.any() else None], follow_on=[int((~fi).sum()), round(float(r[~fi].mean()), 1) if (~fi).any() else None])
    base.save_json(os.path.join(F1, "ecr_summary.json"), S)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dry-run", action="store_true"); dry = ap.parse_args().dry_run
    os.makedirs(F1, exist_ok=True); lk = open(os.path.join(OUT, ".lock"), "w")
    try:
        fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("another recorder is running"); sys.exit(2)
    spath = os.path.join(OUT, "spend.json")
    if not os.path.exists(spath):
        base.refuse("[ecr] spend ledger missing: this script never creates it")
    B = base.Budget(spath); rpath, stpath = os.path.join(F1, "ecr_record.csv"), os.path.join(F1, "state.json")
    try:
        REC = pd.read_csv(rpath, dtype=str) if os.path.exists(rpath) else pd.DataFrame()
    except Exception as e:
        base.refuse(f"[ecr] ecr_record.csv is unreadable ({repr(e)[:80]}): nothing sent")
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
        ST["paid_n"][day] = n_ + 1; save_state(); B.add(cost, "ecr " + what)      # counted and reserved BEFORE the paid call; never refunded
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
