#!/usr/bin/env python3
"""Forward TAGS beside the exhaustion close record (Amendment 2 of PREREG_2026-12-07_exhaustion-close-forward-paper_v1.md; owner 7 Dec 2026: "Yes").
The two kinds of night the frozen rule removes, as tested in PREREG_2026-12-07_exhaustion-close-removed-nights_v1.md, SPY SHARES only:
  (a) calm downtrend: at 15:56 ET SPY at or below its 200-day average AND yesterday's VIX close <= 28, no Fed / CPI / jobs day the next session;
  (b) event eve: the frozen regime (above the average, or VIX > 28), the next session IS a Fed / CPI / jobs day.
Both need the frozen IBS <= 0.15 and stretch (A or B); entry = the 15:57 close; exit = the frozen exit. A night is blocked when, at the close of D, a frozen-rule
trade is open, the frozen rule signalled on D-1, or D-1 or D is a Model V1 day (F1 trigger or setup 1).
A Model V1 day on D is fixed at the 16:00 close, three minutes after this entry (as in the test; stated there and here).
FREE data only (Yahoo). This script never imports the option client, never reads the key or the spend ledger, never takes the paid recorders' lock and writes
nothing a paid recorder reads (it calls the frozen recorder's signal_days(), whose log line goes to the shared out/real.log). It changes no rule: nothing here
is traded, added to Model V1 or judged before the part 3 review.
Files (out/ecr/): ecr_tag_days.csv = one row of facts per session, written once and not changed again, except a dividend amount Yahoo posts late (logged);
ecr_tags.csv and ecr_tags_summary.json = derived from those facts again on every run (derive() is a pure function); .tags.lock.
train2:  cd ~/fwdQ && ~/mm/venv/bin/python -I fwd_ecr_tags_v1.py [--dry-run]"""
import argparse, fcntl, json, os, sys, time
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.expanduser("~"), "fwdV"))
NY = "America/New_York"; COUNT_FROM = "2026-12-07"; Y = "https://query1.finance.yahoo.com/v8/finance/chart/"
CELLS = ("a_calm_downtrend", "b_event_eve")
NUM = ["div", "sma200", "prev_low", "prev_high", "prev_close", "min6", "vix_prev", "o0930", "hi", "lo", "c1556", "c1557"]
FACTS = ["day", "prev_session", "x", "ev", "half", "v1_day"] + NUM


def log(*a):
    print(time.strftime("%Y-%m-%d %H:%M:%S"), "[ecr-tags]", *a, flush=True)


def exit_sim(R, t, e):
    """The frozen exit for an entry at row t and price e: the next 09:30 open if it is >= +0.35% (dividends added), else the 15:57 close of the first session
    whose 15:56 price is above the previous day's high or whose IBS to 15:56 is > 0.75, at most 5 sessions."""
    dv = 0.0; ex = how = None
    for j in range(1, 6):
        k = t + j
        if k >= len(R): return dict(status="open")
        r = R[k]
        if r["gap"] or r["half"]: return dict(status="dropped_no_full_session")       # as in the backtest: a missing or early-close session inside the hold = no trade
        dv += r["div"]
        if j == 1 and r["o0930"] + dv >= e * 1.0035: ex, how = r["o0930"], "gap_open"; break
        p = r["c1556"]; ib = (p - r["lo"]) / (r["hi"] - r["lo"]) if r["hi"] > r["lo"] else 0.5
        if p > r["prev_high"] or ib > 0.75: ex, how = r["c1557"], f"close_d{j}"; break
        if j == 5: ex, how = r["c1557"], "time_5d"
    return dict(status="closed", k=k, exit_day=R[k]["day"], exit_px=float(ex), how=how, hold=j, ret_bp=float(((ex + dv) / e - 1) * 1e4))


def derive(R, count_from, strict7=False):
    """R = the fact rows in day order. Returns (tag rows, the frozen rule's own share trades). strict7 = the backtest's convention (the 7 sessions before a night
    must all be rows, with no missing or early-close session among them); it is used only by the parity test against the 2016-2025 results."""
    n = len(R); F = []
    for t, r in enumerate(R): r["gap"] = bool(t == 0 or r["prev_session"] != R[t - 1]["day"])
    for t, r in enumerate(R):
        ok = (not r["half"]) and all(np.isfinite(r[k]) for k in ("c1556", "c1557", "hi", "lo", "sma200", "prev_low", "prev_close", "min6")) and r["hi"] > r["lo"]
        if ok and strict7: ok = t >= 7 and not any(R[u]["gap"] or R[u]["half"] for u in range(t - 6, t + 1))
        f = dict(base=False, reg_f=False, reg_c=False)
        if ok:
            last = r["c1556"]; ibs = (last - r["lo"]) / (r["hi"] - r["lo"]); pv = r["vix_prev"]; vok = bool(np.isfinite(pv))
            sa = last < r["prev_low"] and last / r["prev_close"] - 1 <= -0.0075; sb = last < r["min6"]
            f.update(base=bool(ibs <= 0.15 and (sa or sb)), reg_f=bool(last > r["sma200"] or (vok and pv > 28)), reg_c=bool(last <= r["sma200"] and vok and pv <= 28),
                     ibs=float(ibs), stretch="+".join(s for s, v in (("A", sa), ("B", sb)) if v))
        F.append(f)
    raw = [f["base"] and f["reg_f"] for f in F]                                        # the frozen rule's signal before its event veto and its one-trade rule
    frozen, open_f, busy = [], set(), -1
    for t in range(n):
        if not raw[t] or R[t]["ev"] or t <= busy: continue
        s = exit_sim(R, t, R[t]["c1557"]); frozen.append(dict(day=R[t]["day"], entry=R[t]["c1557"], **s))
        if s["status"] == "closed": busy = s["k"]; open_f.update(range(t, s["k"]))     # the nights entry <= D < exit
        elif s["status"] == "open": busy = n; open_f.update(range(t, n))
    tags, busy = [], {c: -1 for c in CELLS}
    for t in range(n):
        f, r = F[t], R[t]
        if not f["base"]: continue
        for cell in CELLS:
            if cell == CELLS[0] and not (f["reg_c"] and not r["ev"]): continue
            if cell == CELLS[1] and not (f["reg_f"] and r["ev"]): continue
            why = []
            if any(R[u]["gap"] for u in range(max(0, t - 3), t + 1)):                  # review 3: a frozen trade entered on a missing session could still be open
                why.append("rows_missing_within_4_sessions")                           # (hold <= 5 sessions), and the D-1 blocks may be unknown: not counted
            if not r["gap"]:
                if raw[t - 1]: why.append("frozen_signal_previous_day")
                if R[t - 1]["v1_day"]: why.append("model_v1_day_previous_day")
            if t in open_f: why.append("frozen_trade_open")
            if r["v1_day"]: why.append("model_v1_day")
            row = dict(day=r["day"], cell=cell, next_session=r["x"], event=r["ev"], ibs=round(f["ibs"], 4), stretch=f["stretch"], vix_prev=r["vix_prev"],
                       vs_sma200_pct=round((r["c1556"] / r["sma200"] - 1) * 100, 2), entry=r["c1557"], blocked_by="+".join(why))
            if r["day"] < count_from: row["status"] = "before_start"
            elif why: row["status"] = "blocked"
            elif t <= busy[cell]: row["status"] = "skipped_own_trade_open"
            else:
                s = exit_sim(R, t, r["c1557"]); row.update(s)
                if s["status"] == "closed": busy[cell] = s["k"]
                elif s["status"] == "open": busy[cell] = n
            tags.append(row)
    return tags, frozen, raw


def fetch(trk):
    """Yahoo, free: SPY 1-minute regular-session bars (bar START labels), SPY daily bars with dividends, VIX daily closes."""
    r = json.loads(trk.get(Y + "SPY?range=7d&interval=1m&includePrePost=false"))["chart"]["result"][0]
    q = r["indicators"]["quote"][0]; t = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(NY)
    M = pd.DataFrame(dict(day=t.strftime("%Y-%m-%d"), hm=t.strftime("%H:%M"), o=q["open"], h=q["high"], l=q["low"], c=q["close"])).dropna()
    rr = json.loads(trk.get(Y + "SPY?range=2y&interval=1d&events=div"))["chart"]["result"][0]; qq = rr["indicators"]["quote"][0]
    td = pd.to_datetime(rr["timestamp"], unit="s", utc=True).tz_convert(NY).strftime("%Y-%m-%d")
    DL = pd.DataFrame(dict(date=td, high=qq["high"], low=qq["low"], close=qq["close"])).dropna().drop_duplicates("date", keep="last").reset_index(drop=True)
    div = {pd.Timestamp(int(v["date"]), unit="s", tz="UTC").tz_convert(NY).strftime("%Y-%m-%d"): float(v["amount"]) for v in ((rr.get("events") or {}).get("dividends") or {}).values()}
    V = trk.yahoo_close("%5EVIX", start="2025-06-01")
    return M, DL, div, dict(zip(V.date, V.close))


def v1_days(trk):
    """Model V1 days from the two recorders' own free signal code (F1 triggers A / B / C, setup 1), and the last day their daily file covers."""
    import fwd_f1_recorder_v1 as f1, fwd_s1_recorder_v1 as s1
    f1.FIRST_DAY = s1.FIRST_DAY = "2026-11-20"                                         # their own start dates would hide a signal on the day before ours
    last = str(pd.read_csv(os.path.join(trk.SRC, "SPY_daily_current.csv")).date.astype(str).str[:10].max())
    return {str(o["day"])[:10] for o in f1.signal_days()} | {str(o["day"])[:10] for o in s1.signal_days()}, last


def new_rows(have, M, DL, div, vmap, V1, v1_last, KIND, cal_end, half_days):
    """(fact rows for the sessions not stored yet, in day order; problems). A session is stored once the NEXT session exists (so the event eve is a fact), the
    Model V1 file covers it and its minute bars are complete; the first session that cannot be stored yet stops the pass, so rows are never written out of order.
    Anything that stops the pass other than "the next session does not exist yet" is returned as a problem (logged; the run exits non-zero)."""
    ses = list(DL.date); out = []; prob = []
    for day in sorted(set(M.day)):
        if day in have or day not in ses or (have and day < max(have)): continue
        i = ses.index(day)
        if i < 200: continue
        if i + 1 >= len(ses): break
        if day > v1_last:                                                              # review 5: never stall silently
            prob.append(f"{day} not stored: waiting for the Model V1 daily file (its last day is {v1_last})"); break
        x = ses[i + 1]
        if x > cal_end:
            prob.append(f"{day} not stored: the event calendar ends {cal_end} (extend macro_fwd_add_v1.json)"); break
        g = M[(M.day == day) & (M.hm >= "09:30") & (M.hm <= "15:56")]; hm = list(g.hm); prev = DL.iloc[i - 1]
        row = dict(day=day, prev_session=str(prev.date), x=x, ev="+".join(sorted(KIND.get(x, ()))), half=False, v1_day=bool(day in V1), div=float(div.get(day, 0.0)),
                   sma200=float(DL.close.iloc[i - 200:i].mean()), prev_low=float(prev.low), prev_high=float(prev.high), prev_close=float(prev.close),
                   min6=float(DL.close.iloc[i - 6:i].min()), vix_prev=float(vmap.get(prev.date, np.nan)), o0930=np.nan, hi=np.nan, lo=np.nan, c1556=np.nan, c1557=np.nan)
        full = bool(hm) and hm[0] == "09:30" and hm[-1] == "15:56" and "15:55" in hm; short = bool(hm) and hm[0] == "09:30" and "12:55" <= hm[-1] <= "13:00"
        if full and day not in half_days:
            a = g[g.hm <= "15:55"]; row.update(o0930=float(g.o.iloc[0]), hi=float(a.h.max()), lo=float(a.l.min()), c1556=float(a.c.iloc[-1]), c1557=float(g.c.iloc[-1]))
        elif short and day in half_days: row["half"] = True                            # a 13:00 close (review 6: the bars AND the exchange calendar must say so): no signal, no exit
        elif not have and not out and not short and day not in half_days: continue     # the first days of Yahoo's window can be cut short: start at the first whole day
        else:
            prob.append(f"{day} not stored: minute bars first {hm[:1]} last {hm[-1:]}, early close on the calendar: {day in half_days} (bars incomplete, or HALF_DAYS needs this day)"); break
        out.append(row)
    return out, prob


def summary(tags, frozen, R, note):
    S = dict(as_of=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), reading="running figures; the cells are read once, at the part 3 review, not before", counts_from=COUNT_FROM, fact_rows=len(R), first_row=R[0]["day"] if R else None, last_row=R[-1]["day"] if R else None,
             gaps_in_rows=[r["day"] for r in R[1:] if r["gap"]], note=note)
    for c in CELLS:
        T = [t for t in tags if t["cell"] == c and t["status"] != "before_start"]; r = np.array([t["ret_bp"] for t in T if t["status"] == "closed"], float)
        S[c] = dict(nights=len(T), by_status={s: sum(1 for t in T if t["status"] == s) for s in sorted({t["status"] for t in T})}, closed_trades=int(len(r)),
                    mean_bp=(round(float(r.mean()), 1) if len(r) else None), winners=int((r > 0).sum()))
    fz = [t for t in frozen if t["day"] >= COUNT_FROM]; r = np.array([t["ret_bp"] for t in fz if t["status"] == "closed"], float)
    S["frozen_rule_shares_info"] = dict(trades=len(fz), closed=int(len(r)), mean_bp=(round(float(r.mean()), 1) if len(r) else None), winners=int((r > 0).sum()),
                                        list=[{k: v for k, v in t.items() if k != "k"} for t in fz])
    return S


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dry-run", action="store_true"); dry = ap.parse_args().dry_run
    import fwd_ecr_recorder_v1 as rec                                                  # the calendar, the folder and the frozen recorder's own signal code (parity check)
    trk = rec.trk; D = rec.F1; os.makedirs(D, exist_ok=True); lk = open(os.path.join(D, ".tags.lock"), "w")
    try:
        fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("another tag run is going"); sys.exit(2)
    dpath, tpath, spath = (os.path.join(D, f) for f in ("ecr_tag_days.csv", "ecr_tags.csv", "ecr_tags_summary.json"))
    KIND = {}
    for e in rec.CAL:
        if e["kind"] in ("CPI", "NFP", "FOMC"): KIND.setdefault(e["date"], set()).add(e["kind"])
    try:
        DAYS = pd.read_csv(dpath, dtype=str, keep_default_na=False) if os.path.exists(dpath) else pd.DataFrame(columns=FACTS)
        assert list(DAYS.columns) == FACTS and DAYS.day.is_unique and DAYS.day.is_monotonic_increasing, "fact file has an unexpected shape"
        assert COUNT_FROM == rec.FIRST_DAY, "the tags and the frozen record must count from the same day"
        M, DL, div, vmap = fetch(trk); V1, v1_last = v1_days(trk)
        add, prob = new_rows(set(DAYS.day), M, DL, div, vmap, V1, v1_last, KIND, rec.CAL_END, rec.base.HALF_DAYS)
    except Exception as e:  # noqa: BLE001
        log("run skipped:", repr(e)[:200]); sys.exit(1)
    assert "databento" not in sys.modules, "the option client was imported: this script must stay free"       # before anything is written
    for m in prob: log(m)
    # review 2: a dividend is the one fact that can arrive late (Yahoo may post it after the row is stored): the stored amount follows Yahoo's, and the log says so
    fix = [(i, d_) for i, d_ in enumerate(DAYS.day) if d_ in div and abs(float(DAYS.at[i, "div"] or "nan") - div[d_]) > 1e-9]
    for i, d_ in fix:
        log(f"dividend fact corrected for {d_}: {DAYS.at[i, 'div']} -> {div[d_]}"); DAYS.at[i, "div"] = str(float(div[d_]))
    if add or fix:
        if add: DAYS = pd.concat([DAYS, pd.DataFrame([{k: str(r[k]) for k in FACTS} for r in add], columns=FACTS)], ignore_index=True)      # review 1: every cell a plain string ("nan" too)
        if not dry:
            DAYS.to_csv(dpath + ".tmp", index=False); os.replace(dpath + ".tmp", dpath)
    R = [dict(r, half=(r["half"] == "True"), v1_day=(r["v1_day"] == "True"), **{k: float(r[k] or "nan") for k in NUM}) for r in DAYS.to_dict("records")]
    tags, frozen, raw = derive(R, COUNT_FROM)
    # parity: on the stored days still in Yahoo's window, the frozen rule as derived here must give the same signal days as the paid recorder's own code
    note = ""
    try:
        win = set(M.day) & {r["day"] for r in R}; theirs = {s["day"] for s in rec.signal_days() if s["day"] in win}
        mine = {R[t]["day"] for t in range(len(R)) if raw[t] and not R[t]["ev"] and R[t]["day"] in win and R[t]["day"] >= rec.FIRST_DAY}      # review 7: derive()'s own signal
        if mine != theirs: note = f"PARITY MISMATCH with the frozen recorder's signals: here only {sorted(mine - theirs)}, there only {sorted(theirs - mine)}"; log(note)
    except Exception as e:  # noqa: BLE001
        note = "parity check not run: " + repr(e)[:120]; log(note)
    note = "; ".join([x for x in [note] + prob if x])
    S = summary(tags, frozen, R, note)
    assert "databento" not in sys.modules, "the option client was imported: this script must stay free"
    if not dry:
        cols = ["day", "cell", "status", "blocked_by", "next_session", "event", "ibs", "stretch", "vix_prev", "vs_sma200_pct", "entry", "exit_day", "exit_px", "how", "hold", "ret_bp"]
        pd.DataFrame(tags, columns=cols).to_csv(tpath + ".tmp", index=False); os.replace(tpath + ".tmp", tpath)
        with open(spath + ".tmp", "w") as f: json.dump(S, f, indent=1, default=str)
        os.replace(spath + ".tmp", spath)
    log(("dry run: " if dry else "") + f"rows +{len(add)} (total {len(R)}, last {S['last_row']});",
        "; ".join(f"{c}: {S[c]['nights']} nights, {S[c]['closed_trades']} closed" for c in CELLS) + f"; frozen rule in shares: {S['frozen_rule_shares_info']['trades']}")
    if dry: print(json.dumps(S, indent=1, default=str)); print(pd.DataFrame(add, columns=FACTS).to_string(index=False) if add else "no new rows")
    sys.exit(1 if note else 0)


if __name__ == "__main__":
    main()
