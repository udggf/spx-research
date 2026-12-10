#!/usr/bin/env python3
"""PREREG_2026-12-10_n6-forward-shadow-columns_v1.md: the three shadow marks of N6's forward ledger (`n6_fwd_shadow_v1.py selftest | marks`).
Marks only. It reads the ledger's trade list WITHOUT its result columns (date, tm, action), never computes or writes a result, and never
blocks, adds or alters a trade. The nightly N6 job is not edited; this runs by hand (or later from its own line).
  SH-a  non-calm: the trade's u >= 0.8, u at full precision from n6_fwd/scores/<date>.npz (the ledger rounds u to 3 places).
  SH-d  midday: decision / entry minute tm from 11:00 to 12:59 New York (660 <= tm <= 779), as the S2 slice (tm // 60 in 11, 12).
  SH-e  big-day flag: R = 100 x same-day ATM implied volatility at 10:30 / VIX(d-1); marked when R is at or above the 80th percentile
        (top fifth) of R over the previous 60 recorded sessions. ATM IV: the opt_snap_recorder_v2 10:30 snapshot
        (~/mm/gex_live/rec/optsnap2/<date>_SPY_snap.csv), same-day expiry, the strike nearest the snapshot's SPY price among strikes with
        a two-sided call and put quote; mean of the call and put IV from the mids; Black-Scholes, rate and dividend 0,
        T = minutes from the snapshot's recv_ny to 16:00 / (365 x 1,440). VIX(d-1) = the Cboe VIX_History close of the latest date
        before d, which must be the previous session in the recorder's SPY_daily.csv. Days with fewer than 60 earlier recorded sessions,
        no 10:30 snapshot, no valid IV or no VIX(d-1) are unmarked (counted as "no"); the reason is written.
        sh_e_primary marks whether the trade enters at or after 10:35 (tm >= 635): the PREREG's primary SH-e reading uses only those.
[fill] choices: ties between two equally near strikes take the lower one; "recorded session" = a day whose R could be computed;
the percentile is numpy's default (linear); the half days keep T to 16:00 as the PREREG says.
Outputs (marks mode): ~/mm/ag_work/n6_fwd/shadow_marks.csv (one row a forward trade) and ~/mm/ag_work/n6_fwd_shadow/shadow_R.csv (one row
a recorded day), both written atomically; the Cboe file is fetched as fgr_score_v3.py does and kept with its date in n6_fwd_shadow/."""
import datetime as dt, glob, math, os, shutil, sys, tempfile, urllib.request
import numpy as np
import pandas as pd

AG = os.path.expanduser("~/mm/ag_work"); FWD = os.path.join(AG, "n6_fwd"); SNAP = os.path.expanduser("~/mm/gex_live/rec/optsnap2"); STORE = os.path.join(AG, "n6_fwd_shadow")
VIX_URL = "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv"
U_CUT = 0.8; MID_LO, MID_HI = 660, 779; E_FROM = 635; LOOK = 60; Q = 0.8; SLOT = "10:30"
MARK_COLS = ["date", "tm", "action", "u", "sh_a", "sh_d", "sh_e", "sh_e_primary", "R", "R_bar", "R_prior_sessions", "sh_e_status"]


def ncdf(x): return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def bs(S, K, T, sig, call):
    if sig <= 0 or T <= 0: return max(S - K, 0.0) if call else max(K - S, 0.0)
    v = sig * math.sqrt(T); d1 = (math.log(S / K) + 0.5 * v * v) / v; d2 = d1 - v
    return S * ncdf(d1) - K * ncdf(d2) if call else K * ncdf(-d2) - S * ncdf(-d1)


def implied_vol(price, S, K, T, call, lo=1e-4, hi=5.0):
    """Bisection on Black-Scholes (rate and dividend 0). NaN when the price is outside what a volatility in [lo, hi] can give."""
    if not (np.isfinite(price) and T > 0) or price <= bs(S, K, T, lo, call) or price >= bs(S, K, T, hi, call): return float("nan")
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if bs(S, K, T, mid, call) < price: lo = mid
        else: hi = mid
        if hi - lo < 1e-10: break
    return 0.5 * (lo + hi)


def read_vix(path):                                                          # as fgr_score_v3.read_vix
    v = pd.read_csv(path); v.columns = [c.strip().upper() for c in v.columns]
    d = pd.to_datetime(v["DATE"], format="%m/%d/%Y").dt.strftime("%Y-%m-%d").to_numpy()
    s = pd.Series(v["CLOSE"].astype(float).to_numpy(), index=d); return s[~s.index.duplicated(keep="last")].sort_index()


def fetch_vix(store):                                                        # as fgr_score_v3.fetch_vix: one dated copy a day
    os.makedirs(store, exist_ok=True); p = os.path.join(store, f"VIX_History_cboe_{dt.datetime.now(dt.timezone.utc):%Y-%m-%d}.csv")
    if not os.path.exists(p):
        req = urllib.request.Request(VIX_URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r: data = r.read()
        tmp = p + ".tmp"; open(tmp, "wb").write(data); os.replace(tmp, p)
    return p


def atm_iv(snap_path, d):
    """Same-day ATM IV at the 10:30 snapshot of day d: (iv, info dict, status)."""
    if not os.path.exists(snap_path): return float("nan"), {}, "no 10:30 snapshot (no file)"
    x = pd.read_csv(snap_path); x = x[(x["slot"].astype(str) == SLOT) & (x["expiry"].astype(str) == d)].drop_duplicates("code", keep="first")
    if not len(x): return float("nan"), {}, "no 10:30 snapshot (no same-day rows)"
    S = float(x["spy"].iloc[0]); x = x[(x["bid"] > 0) & (x["ask"] >= x["bid"])]
    both = sorted(set(x.loc[x["type"] == "CALL", "strike"]) & set(x.loc[x["type"] == "PUT", "strike"]))
    if not both: return float("nan"), {"spy": S}, "no strike with a two-sided call and put quote"
    K = float(min(both, key=lambda k: (abs(k - S), k)))
    info = {"spy": S, "strike": K}; ivs = []
    for side, call in (("CALL", True), ("PUT", False)):
        r = x[(x["type"] == side) & (x["strike"] == K)].iloc[0]; mid = 0.5 * (float(r["bid"]) + float(r["ask"]))
        t = pd.Timestamp(str(r["recv_ny"])); T_min = (pd.Timestamp(d + " 16:00:00") - t).total_seconds() / 60.0
        iv = implied_vol(mid, S, K, T_min / (365.0 * 1440.0), call); ivs.append(iv)
        info[side.lower() + "_mid"] = mid; info[side.lower() + "_iv"] = iv; info["T_min"] = T_min
    iv = float(np.mean(ivs)) if all(np.isfinite(ivs)) else float("nan")
    return iv, info, ("ok" if np.isfinite(iv) else "no valid implied volatility from the mids")


def r_table(snap_dir, vix):
    """One row per snapshot day: R and its top-fifth flag against the previous 60 recorded sessions (causal: earlier days only)."""
    days = sorted(os.path.basename(f)[:10] for f in glob.glob(os.path.join(snap_dir, "*_SPY_snap.csv")))
    dl = pd.read_csv(os.path.join(snap_dir, "SPY_daily.csv")); sess = sorted(set(dl["time_key"].astype(str).str[:10]))
    rows = []
    for d in days:
        iv, info, st = atm_iv(os.path.join(snap_dir, f"{d}_SPY_snap.csv"), d)
        prev = [s for s in sess if s < d]; pv = vix[vix.index < d]
        vd = pv.index[-1] if len(pv) else None; vv = float(pv.iloc[-1]) if len(pv) else float("nan")
        if st == "ok" and (not prev or vd != prev[-1]): st = "VIX close for the previous session missing"
        R = 100.0 * iv / vv if st == "ok" and vv > 0 else float("nan")
        rows.append(dict(date=d, **{k: info.get(k, np.nan) for k in ("spy", "strike", "call_mid", "put_mid", "T_min", "call_iv", "put_iv")}, iv_atm=iv,
                         prev_session=prev[-1] if prev else None, vix_date=vd, vix_prev=vv, R=R, status=st))
    T = pd.DataFrame(rows, columns=["date", "spy", "strike", "call_mid", "put_mid", "T_min", "call_iv", "put_iv", "iv_atm", "prev_session", "vix_date", "vix_prev", "R", "status"])
    bar, npr, top = [], [], []
    for i in range(len(T)):
        prior = T["R"].iloc[:i].dropna().to_numpy()[-LOOK:]; npr.append(len(prior))
        if len(prior) < LOOK or not np.isfinite(T["R"].iloc[i]): bar.append(np.nan); top.append(False); continue
        b = float(np.quantile(prior, Q)); bar.append(b); top.append(bool(T["R"].iloc[i] >= b))
    T["R_prior_sessions"] = npr; T["R_bar"] = bar; T["top_fifth"] = top
    T.loc[(T["status"] == "ok") & (T["R_prior_sessions"] < LOOK), "status"] = "fewer than 60 recorded sessions before this day"
    return T


def marks(fwd_dir, snap_dir, vix_path, store, out_path):
    T = pd.read_csv(os.path.join(fwd_dir, "n6_forward_trades.csv"), usecols=["date", "tm", "action"])   # the result columns are never read
    R = r_table(snap_dir, read_vix(vix_path)); os.makedirs(store, exist_ok=True)
    tmp = os.path.join(store, ".shadow_R.csv.tmp"); R.to_csv(tmp, index=False); os.replace(tmp, os.path.join(store, "shadow_R.csv"))
    rd = R.set_index("date"); rows = []
    for d, tm, act in zip(T["date"].astype(int), T["tm"].astype(int), T["action"]):
        z = np.load(os.path.join(fwd_dir, "scores", "%d.npz" % d)); j = np.where(z["tm"].astype(int) == tm)[0]
        assert len(j) == 1, "trade %d %d has no score row" % (d, tm); u = float(z["u"][j[0]])
        ds = "%d-%02d-%02d" % (d // 10000, d // 100 % 100, d % 100)
        if ds in rd.index:
            r = rd.loc[ds]; e = bool(r["top_fifth"]); st = "marked" if e else ("not in the top fifth" if r["status"] == "ok" else "unmarked: " + str(r["status"]))
            Rv, Rb, Rn = r["R"], r["R_bar"], int(r["R_prior_sessions"])
        else: e, st, Rv, Rb, Rn = False, "unmarked: no 10:30 snapshot (no file)", np.nan, np.nan, 0
        rows.append(dict(date=d, tm=tm, action=act, u=u, sh_a=bool(u >= U_CUT), sh_d=bool(MID_LO <= tm <= MID_HI), sh_e=e, sh_e_primary=bool(tm >= E_FROM),
                         R=Rv, R_bar=Rb, R_prior_sessions=Rn, sh_e_status=st))
    M = pd.DataFrame(rows, columns=MARK_COLS); assert not any(c in M.columns for c in ("result_c", "after_cost_c")), "a result column in the marks"
    tmp = os.path.join(os.path.dirname(out_path), ".shadow_marks.csv.tmp"); M.to_csv(tmp, index=False); os.replace(tmp, out_path)
    return M, R


def selftest():
    """Made-up ledger, scores, snapshots, daily bars and VIX in a temporary folder; every mark checked against a value set by hand."""
    root = tempfile.mkdtemp(prefix="n6shadow_"); fwd = os.path.join(root, "fwd"); snap = os.path.join(root, "snap"); store = os.path.join(root, "store")
    os.makedirs(os.path.join(fwd, "scores")); os.makedirs(snap); rng = np.random.default_rng(7)
    days = list(pd.bdate_range("2027-01-04", periods=75).strftime("%Y-%m-%d")); sess = ["2026-12-31"] + days
    pd.DataFrame({"time_key": [s + " 00:00:00" for s in sess], "close": 700.0}).to_csv(os.path.join(snap, "SPY_daily.csv"), index=False)
    vix = {s: 15.0 + 5.0 * rng.random() for s in sess}; no_vix = days[66]; vix.pop(days[65])          # VIX(d-1) of days[66] is missing
    pd.DataFrame({"DATE": [pd.Timestamp(s).strftime("%m/%d/%Y") for s in vix], "OPEN": list(vix.values()), "HIGH": list(vix.values()), "LOW": list(vix.values()),
                  "CLOSE": list(vix.values())}).to_csv(os.path.join(root, "VIX_History.csv"), index=False)
    sig = {d: 0.10 + 0.20 * rng.random() for d in days}; sig[days[70]] = 1.50; sig[days[71]] = 0.05      # a planted big day and a planted quiet day
    no_snap = days[68]; no_1030 = days[69]; cols =["recv_ny", "slot", "spy", "code", "expiry", "type", "strike", "bid", "ask", "last", "delta", "iv", "gamma", "oi"]
    for d in days:
        if d == no_snap: continue
        S = 700.0 + 10.0 * rng.standard_normal(); rows = []
        for slot, hh, s_ in ((SLOT, "10:30:04", sig[d]), ("11:30", "11:30:04", 3.0)):                  # the 11:30 slot must be ignored
            if d == no_1030 and slot == SLOT: continue
            T =(16 * 60 - (int(hh[:2]) * 60 + int(hh[3:5]) + 4 / 60)) / (365.0 * 1440.0)
            for K in range(int(round(S)) - 3, int(round(S)) + 4):
                for typ, call in (("CALL", True), ("PUT", False)):
                    p = bs(S, K, T, s_, call); rows.append([d + " " + hh, slot, S, "c%s%d" % (typ[0], K), d, typ, float(K), p - 0.005, p + 0.005, p, "", "", "", ""])
            rows.append([d + " " + hh, slot, S, "far", "2099-01-01", "CALL", float(round(S)), 1.0, 1.1, 1.0, "", "", "", ""])
        pd.DataFrame(rows, columns=cols).to_csv(os.path.join(snap, f"{d}_SPY_snap.csv"), index=False)
    tr = []; ucases = {days[61]: 0.79996, days[62]: 0.8, days[63]: 1.4}
    for i, d in enumerate(days):
        di = int(d.replace("-", "")); u = ucases.get(d, 0.6); tms = np.arange(585, 935, 5)
        np.savez(os.path.join(fwd, "scores", f"{di}.npz"), tm=tms, u=np.full(len(tms), u), units=np.zeros((len(tms), 2)))
        for tm in ({days[60]: (630, 635, 655, 660), days[64]: (775, 780)}.get(d, (700,)) if i >= 58 else ()):
            tr.append(dict(date=di, tm=tm, action="call_target", score_units=1.0, u=round(u, 3), result_c=123.0, after_cost_c=114.0))
    pd.DataFrame(tr).to_csv(os.path.join(fwd, "n6_forward_trades.csv"), index=False)
    out = os.path.join(fwd, "shadow_marks.csv"); M, R = marks(fwd, snap, os.path.join(root, "VIX_History.csv"), store, out)
    ok = []; chk = lambda name, c: ok.append((name, bool(c)))
    Rg = R.set_index("date"); good = Rg[Rg["status"].isin(["ok", "fewer than 60 recorded sessions before this day"])]
    chk("IV recovered from the 10:30 mids (largest error < 1e-6)", float(np.abs(good["iv_atm"] - pd.Series(sig)[good.index]).max()) < 1e-6)
    chk("R = 100 x IV / VIX(d-1)", float(np.abs(good["R"] - 100 * pd.Series(sig)[good.index] / pd.Series({d: vix[good.loc[d, "vix_date"]] for d in good.index})).max()) < 1e-4)
    chk("the 11:30 slot and other expiries are ignored", float(good["iv_atm"].max()) < 1.6)
    chk("no snapshot file -> not a recorded session; a file without the 10:30 slot -> unmarked with its reason",
        no_snap not in Rg.index and Rg.loc[no_1030, "status"].startswith("no 10:30 snapshot") and not Rg.loc[no_1030, "top_fifth"])
    chk("missing VIX(d-1) -> unmarked with its reason", Rg.loc[no_vix, "status"] == "VIX close for the previous session missing" and not Rg.loc[no_vix, "top_fifth"])
    chk("the first 60 recorded sessions are unmarked", (~Rg["top_fifth"].iloc[:60]).all() and (Rg["status"].iloc[:60] == "fewer than 60 recorded sessions before this day").all())
    rec = [d for d in Rg.index if np.isfinite(Rg.loc[d, "R"])]; ref = {}
    for i, d in enumerate(rec):
        if i >= 60: ref[d] = bool(Rg.loc[d, "R"] >= np.quantile([Rg.loc[x, "R"] for x in rec[i - 60:i]], 0.8))
    chk("top fifth against the previous 60 recorded sessions (independent loop)", all(Rg.loc[d, "top_fifth"] == v for d, v in ref.items()) and len(ref) >= 10)
    chk("planted big day marked, planted quiet day not", bool(Rg.loc[days[70], "top_fifth"]) and not bool(Rg.loc[days[71], "top_fifth"]))
    m = M.set_index(["date", "tm"]); k = lambda d, t: (int(d.replace("-", "")), t)
    chk("SH-a uses full-precision u: 0.79996 no (ledger shows 0.8), 0.8 yes, 1.4 yes", (not m.loc[k(days[61], 700), "sh_a"]) and m.loc[k(days[62], 700), "sh_a"] and m.loc[k(days[63], 700), "sh_a"])
    chk("SH-d: 655 no, 660 yes, 775 yes, 780 no", [bool(m.loc[k(d, t), "sh_d"]) for d, t in ((days[60], 655), (days[60], 660), (days[64], 775), (days[64], 780))] == [False, True, True, False])
    chk("SH-e primary only from 10:35: 630 no, 635 yes", (not m.loc[k(days[60], 630), "sh_e_primary"]) and m.loc[k(days[60], 635), "sh_e_primary"])
    chk("SH-e on a trade equals its day's flag", all(m.loc[k(d, 700), "sh_e"] == Rg.loc[d, "top_fifth"] for d in days[61:75] if k(d, 700) in m.index and d in Rg.index))
    chk("a trade on a day with no snapshot is unmarked", (not m.loc[k(no_snap, 700), "sh_e"]) and m.loc[k(no_snap, 700), "sh_e_status"].startswith("unmarked"))
    chk("no result column in the marks file", list(pd.read_csv(out).columns) == MARK_COLS)
    chk("one marks row per trade", len(M) == len(tr))
    for name, good_ in ok: print(("PASS " if good_ else "FAIL ") + name)
    allok = all(g for _, g in ok); shutil.rmtree(root); print("N6 SHADOW SELF-TEST %s (%d checks; temporary folder removed)" % ("PASS" if allok else "FAIL", len(ok))); return allok


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "selftest": sys.exit(0 if selftest() else 1)
    elif mode == "marks":
        vp = sys.argv[sys.argv.index("--vix") + 1] if "--vix" in sys.argv else fetch_vix(STORE)
        M, R = marks(FWD, SNAP, vp, STORE, os.path.join(FWD, "shadow_marks.csv"))
        print("[N6 shadow] recorded days %d (R computed %d; first day that can be marked: the 61st); forward trades marked %d: SH-a %d, SH-d %d, SH-e %d (primary %d); VIX file %s"
              % (len(R), int(R["R"].notna().sum()), len(M), int(M["sh_a"].sum()), int(M["sh_d"].sum()), int(M["sh_e"].sum()), int((M["sh_e"] & M["sh_e_primary"]).sum()), vp))
    else:
        raise SystemExit("usage: n6_fwd_shadow_v1.py selftest | marks [--vix VIX_History.csv]")
