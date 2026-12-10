#!/usr/bin/env python3
"""PREREG_2026-12-10_full-scorecard-5min-30-60_v1.md (sc6, committed 3cf847c, with its section "sc6 factor table"). Every free factor of
CHECKLIST_2026-12-09_all-factors_v1.md and CHECKLIST_2026-12-10_factors-addendum-carbon-etc_v1.md that can be coded as written votes on
one row per 5-minute decision (09:35 .. 14:55 New York), outcome R_H = close(T + H) / close(T) - 1 in bp, H = 30 and 60, not signed.
One vote per checklist ID (its numbers at all its bar lengths averaged), IDs summed, long at the train 80th percentile and > 0, short at
the train 20th percentile and < 0 (sc5 v2). Eight cells: {30, 60} x {form A, form B} x {all days, gamma-LOW days}.
Factors already in fs2 are taken from fs2_train2_v1.build() unchanged (its factor arrays are captured, not recoded); the others are coded
in sc6_factors_v1.py (fixtures there).
Modes:
  fixtures   the factor fixtures (hand-worked values on synthetic bars); writes sc6_fixtures_v1.json.
  table      prints the factor table (IDs, columns, bar lengths, forms, source) for the PREREG; reads no data.
  rehearse   amendment v2 (rehearse_v2): power of the four primary cells at 0.05 / 4, (a) binomial path check, (b) redone; sc6_rehearsal_v2.json.
  rehearse_v1  the v1 rehearsal (alpha 0.05 / 8):
             dry run on the train years 2016 / 2018 / 2020 / 2023 only, outcomes shuffled by whole days before any use: power line
             (strength calibrated on 300 fixed draws, power on 500 fresh draws, per cell), rehearsal (a) 20 planted draws per 80%+ cell
             through the run path, (b) noise 20 seeds x 8 cells, (c) guard and wild judged outcomes. Writes sc6_rehearsal_v1.json.
  run        ONE run. A start marker makes a second start refuse; the result records the script md5s and the rule version; read-only.
train2: cd ~/mm/ag_work && nohup nice -n 10 ~/mm/venv/bin/python -I -B -W ignore sc6_train2_v1.py rehearse > sc6_rehearse_v1.log 2>&1 &"""
import glob, hashlib, json, os, sys, time
from multiprocessing import Pool
import numpy as np, pandas as pd
from scipy import sparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import fs2_train2_v1 as F2
import sc6_factors_v1 as X6
KD = X6.KD

RULES = "PREREG_2026-12-10_full-scorecard-5min-30-60_v1.md (3cf847c) + section 'sc6 factor table' + AMENDMENT v2 (84dc0a9)"
RES = os.path.join(HERE, "sc6_result_v1.json"); REH = os.path.join(HERE, "sc6_rehearsal_v1.json"); REH2 = os.path.join(HERE, "sc6_rehearsal_v2.json"); FIXO = os.path.join(HERE, "sc6_fixtures_v1.json")
HS = (30, 60); EDGE = {30: 2.5, 60: 3.4}; ALPHA = 0.05 / 4; SUBS = ("all", "LOW")   # amendment v2: 0.05 / 4 (v1: 0.05 / 8, kept in rehearse_v1); [fill] the same alpha for the secondary LOW cells
NSH, SEED, NPOW, NNOISE, NCAL, NA_DRAWS = 200, 1211, 500, 20, 300, 20
CAL_TOL, CAL_MAX = 0.01, 14
MIN_YEAR, LOG = F2.MIN_YEAR, F2.LOG
IN = F2.IN; NY = F2.NY
FORMS = {"A": dict(train=["2016", "2018", "2020", "2023"], judged=["2017", "2019", "2022"], need=3, moo=False),
         "B": dict(train=["2020", "2023"], judged=["2019", "2022"], need=2, moo=True)}
DRY = ["2016", "2018", "2020", "2023"]
WARM = "2015"                                     # [fill] daily inputs (SPY daily bars, VIX family, DIX) also read 2015 as warm-up; no row is from 2015
PLAY = {"A": {"2016": "2016", "2018": "2018", "2020": "2020", "2023": "2023", "2017": "2016", "2019": "2018", "2022": "2020"},
        "B": {"2020": "2020", "2023": "2023", "2019": "2023", "2022": "2020"}}
BIG7 = ["AAPL", "AMZN", "GOOGL", "META", "MSFT", "NVDA", "TSLA"]


# ----------------------------------------------------------------------------------------------------------- the factor list (static)
def spec():
    """(ID, sub-number, bar lengths, needs moomoo, source) for every included column family."""
    S = []
    def add(i, subs, bars, moo=False): S.extend((i, s, tuple(bars), moo, "new") for s in subs)
    D = ["D"]
    add("T01", [""], [5, 60]); add("T02", ["a", "b"], D); add("T04", [""], [60]); add("T05", [""], D); add("T06", ["a", "b"], [5]); add("T07", [""], D)
    add("T08", [""], [5], True); add("T09", [""], D); add("T10", ["a", "b"], [15]); add("T11", ["a", "b"], [5]); add("T12", ["a", "b"], [30]); add("T13", [""], [5])
    add("T14", ["a", "b"], [30]); add("T15", ["a"], D); add("T15", ["b"], [30]); add("T16", [""], [1]); add("T17", ["a", "b"], [5]); add("T18", [""], D)
    add("T19", ["a"], D); add("T19", ["b"], [5]); add("T20", ["a", "b"], [30]); add("T21", ["a", "b", "c", "d"], [5]); add("T22", [""], [30])
    add("T23", ["a", "b"], [5]); add("T24", ["a", "b", "c"], [5]); add("T25", ["a", "b"], [5]); add("T27", ["a", "b"], [15]); add("T28", [""], [5])
    add("T29", [""], [5]); add("T30", ["a", "b"], [5]); add("T31", ["a", "b"], D); add("T32", ["a", "b"], D); add("T33", [""], D); add("T34", ["a", "b", "c"], [5])
    add("T35", [""], [5]); add("T36", ["a", "b"], [5]); add("T37", ["a", "b"], [5]); add("T38", [""], [5]); add("T39", [""], D); add("T40", [""], [5])
    add("T41", ["a", "b", "c", "d"], [30], True); add("T42", ["a", "b"], [60], True)
    add("C01", [""], D); add("C02", ["a", "b"], D); add("C03", [""], D); add("C04", ["a", "b", "c"], D); add("C05", ["a", "b", "c"], D); add("C08", [""], D)
    add("C09", ["a", "b"], D); add("C11", [""], D); add("C13", ["a", "b"], D); add("C14", [""], D); add("C15", [""], D); add("C16", [""], D)
    add("C17", ["a", "b"], D); add("C18", [""], D); add("C19", [""], D); add("C20", [""], D); add("C21", [""], D); add("C22", ["a", "b"], D); add("C23", [""], D)
    add("C25", [""], [5]); add("C26", [f"w{w}" for w in X6.DY] + ["d2", "d3"], [1]); add("C27", [""], [1]); add("C28", [""], [5]); add("C30", [""], [60])
    add("C31", [f"t{w}" for w in X6.DY] + [f"r{w}" for w in X6.DY], [1]); add("C32", [f"w{w}" for w in (8, 16, 32, 64, 128, 256, 512)], [1])
    add("C33", [f"a{w}" for w in X6.DY] + [f"b{w}" for w in X6.DY], [1]); add("C34", [f"w{w}" for w in X6.DY], [1]); add("C35", [""], [1, 5, 15])
    add("C36", ["a", "b", "c"], [1]); add("C37", [""], [1])
    for Dm, n in ((1, 32), (5, 24), (15, 16)): add("C38", [f"{e}{Dm}_{m:02d}" for m in range(n) for e in "blug"], [Dm])
    add("C40", [""], [1, 5]); add("C41", [""], [1, 5, 15, 30, 60]); add("C41", ["agree"], [5]); add("C42", [f"e{k}" for k in (8, 20, 60, 120, 250)], [1, 5])
    add("C45", [""], [5]); add("C46", [""], [1]); add("C47", [""], [1]); add("C51", ["a", "b"], [1]); add("C55", [""], [1], True); add("C61", [""], D)
    for k, (bl, m) in F2.FACTORS.items(): S.append((k[:3], k[3:], tuple(bl), bool(m), "fs2"))
    for k in F2.DAILY["D0935"] + F2.DAILY["D1555"]: S.append((k[:3], k[3:], ("D",), False, "fs2"))
    return S


def colname(i, s, b): return f"{i}{s}@{b}" if b == "D" else f"{i}{s}@{b}m"
def cid(col): return col[:3]


LEFT_OUT = {   # ID -> (reason class, reason); free lines of both checklists not coded (PAID / FREE-FORWARD lines are listed in the PREREG)
    "T03": ("cannot be coded as written", "read at 15:30 (rest-of-day sign), after the last decision at 14:55"),
    "T26": ("VAGUE", "'a level' and 'a touch' are not defined"),
    "C06": ("cannot be coded as written", "three different fitted models (VP OLS, V4 Ridge, V32 Ridge); fit window and refit not fixed by the line"),
    "C07": ("cannot be coded as written", "the v3 Step V model's inputs are not in the line (they are in another prereg)"),
    "C10": ("VAGUE", "no fit given"), "C24": ("VAGUE", "dip-buy v2.0 triggers not defined in the sources"),
    "C29": ("VAGUE", "slope window not given (checklist: partly VAGUE, 'code only after the definition is fixed')"),
    "C39": ("VAGUE", "pattern names only"), "C43": ("VAGUE", "owner interactions not defined"), "C44": ("VAGUE", "formula not in the sources"),
    "C48": ("cannot be coded as written", "the ten channels and how the field is read at the price are not given (only w+ and S+)")}


def table_md():
    S = spec(); by = {}
    for i, s, bl, m, src in S: by.setdefault(i, []).append((s, bl, m, src))
    lines = ["| ID | columns (sub-numbers) | bar lengths | form | source |", "|---|---|---|---|---|"]
    for i in sorted(by):
        subs = sorted({s for s, *_ in by[i]}); bars = sorted({b for _, bl, *_ in by[i] for b in bl}, key=lambda b: (b == "D", b if b == "D" else int(b)))
        moo = any(m for _, _, m, _ in by[i]); src = by[i][0][3]; ncol = sum(len(bl) for _, bl, _, _ in by[i])
        sub_txt = (", ".join(x if x else "-" for x in subs)) if len(subs) <= 8 else f"{len(subs)} sub-numbers ({subs[0]} .. {subs[-1]})"
        lines.append(f"| {i} | {sub_txt}; {ncol} columns | {', '.join(b if b == 'D' else str(b) + 'm' for b in bars)} | {'B' if moo else 'A, B'} | {src} |")
    nA = len({i for i, s, bl, m, src in S if not m}); nB = len(by)
    return "\n".join(lines), dict(ids_formA=nA, ids_formB=nB, columns_formA=sum(len(bl) for i, s, bl, m, src in S if not m), columns_formB=sum(len(bl) for i, s, bl, m, src in S))


# ----------------------------------------------------------------------------------------------------------- guard (rule c)
GUARD = {"cut": 0, "vote": 0, "threshold": 0}


def only_train(years, fm, step):
    """every row used in a fitting step must be a train year of the form, none a judged or held-out year (explicit raise, not assert)."""
    y = np.asarray(years); f = FORMS[fm]
    bad = (~np.isin(y, f["train"])) | np.isin(y, f["judged"]) | np.isin(y, ["2021", "2024", "2025", "2026"])
    if bad.any(): raise RuntimeError(f"sc6: a non-train row reached the {step} step (form {fm})")
    GUARD[step] += len(y)


# ----------------------------------------------------------------------------------------------------------- loaders (holdout guard on every load)
def load_daily(years):
    """SPY daily bars (spy_daily_to2023.csv), VIX / VIX3M / VIX9D closes (cboe_vol_daily_to2023_v1.parquet), DIX: one row per session."""
    yrs = sorted(set(years) | {WARM})
    x = pd.read_csv(os.path.join(IN, "spy_daily_to2023.csv")); x["date"] = x.date.astype(str).str[:10]; di = F2.di_of(x.date); m = F2.allowed(di, yrs)
    x = x[m].sort_values("date").reset_index(drop=True); HO.refuse(F2.di_of(x.date), "sc6 spy daily")
    v = pd.read_parquet(os.path.join(IN, "cboe_vol_daily_to2023_v1.parquet"), columns=["date", "vix", "vix3m", "vix9d"]); v["date"] = v.date.astype(str).str[:10]
    v = v[F2.allowed(F2.di_of(v.date), yrs)]; HO.refuse(F2.di_of(v.date), "sc6 vix daily"); v = v.drop_duplicates("date").set_index("date").reindex(x.date)
    g = pd.read_csv(os.path.join(IN, "squeezemetrics_dix_gex.csv"), usecols=["date", "dix"]); g["date"] = g.date.astype(str).str[:10]
    g = g[F2.allowed(F2.di_of(g.date), yrs)]; HO.refuse(F2.di_of(g.date), "sc6 dix"); g = g.drop_duplicates("date").set_index("date").reindex(x.date)
    dt = pd.to_datetime(x.date); gap = np.r_[99, np.diff(dt.values).astype("timedelta64[D]").astype(int)]
    return dict(days=x.date.to_numpy(), O=x.open.to_numpy(float), H=x.high.to_numpy(float), L=x.low.to_numpy(float), C=x.close.to_numpy(float),
                seg=np.cumsum(gap > 4), vix=v.vix.to_numpy(float), vix3m=v.vix3m.to_numpy(float), vix9d=v.vix9d.to_numpy(float), dix=g.dix.to_numpy(float))


def load_gex():
    """GEX exactly as fs2 gamma_low reads it (keep, up to the last build year)."""
    G = pd.read_csv(os.path.join(IN, "squeezemetrics_dix_gex.csv"), usecols=["date", "gex"]); di = F2.di_of(G.date)
    return G, di


def load_flow_all(S, years):
    cols = ["call_volume", "put_volume", "call_premium", "put_premium", "call_ask_volume", "call_bid_volume", "put_ask_volume", "put_bid_volume",
            "call_ask_premium", "call_bid_premium", "put_ask_premium", "put_bid_premium"]
    F = pd.read_parquet(os.path.join(F2.BD, "flow_spy_qqq_iwm_2016_2025.parquet"), columns=["symbol", "date", "mod"] + cols, filters=[("symbol", "==", "SPY")])
    F["date"] = F.date.astype(str).str[:10]; F = F[F2.allowed(F2.di_of(F.date), years)]; HO.refuse(F2.di_of(F.date), "sc6 flow")
    j = S["pos"].reindex(F.date.to_numpy()).to_numpy(); k = (F["mod"].to_numpy(int) - 570) // 5; ok = np.isfinite(j) & (k >= 0) & (k < 78)
    A = {c: np.full((S["N"], 78), np.nan) for c in cols}
    for c in cols: A[c][j[ok].astype(int), k[ok]] = F[c].to_numpy(float)[ok]
    return A


def load_l4(S, years):
    out = np.full(S["N"], np.nan)
    for y in years:
        x = pd.read_parquet(os.path.join(F2.BD, "L4", f"{y}.parquet"), columns=["date", "L4_B_cumrsi2_prev"]); x["date"] = x.date.astype(str).str[:10]
        x = x[F2.allowed(F2.di_of(x.date), years)]; HO.refuse(F2.di_of(x.date), "sc6 L4"); g = x.groupby("date").L4_B_cumrsi2_prev.first()
        j = S["pos"].reindex(g.index).to_numpy(); ok = np.isfinite(j); out[j[ok].astype(int)] = g.to_numpy(float)[ok]
    return out


def load_earnings(years):
    fil = {}
    for tk in BIG7:
        x = pd.read_csv(os.path.join(os.path.expanduser("~"), "mm", "conf_v1", "c43", "dates", f"{tk}.csv")); t = pd.to_datetime(x.accepted_utc, utc=True)
        ny = t.dt.tz_convert(NY); di = (ny.dt.year * 10000 + ny.dt.month * 100 + ny.dt.day).to_numpy(); m = F2.allowed(di, years)
        HO.refuse(di[m], "sc6 earnings"); fil[tk] = list(t[m])
    return fil


def load_auctions(years):
    j = json.load(open(os.path.join(HERE, "cid", "auctions.json")))["data"]; out = set()
    for e in j:
        if e["original_security_term"] in ("10-Year", "20-Year", "30-Year") and e["inflation_index_security"] == "No" and e["floating_rate"] == "No" and e["closing_time_comp"] == "01:00 PM":
            out.add(e["auction_date"][:10])
    d = np.array(sorted(out)); m = F2.allowed(F2.di_of(d), years) if len(d) else np.zeros(0, bool); HO.refuse(F2.di_of(d[m]), "sc6 auctions"); return set(d[m])


def _skew_job(a):
    f, spot = a
    o = pd.read_parquet(f, columns=["symbol", "bid_px_00", "ask_px_00"]); t = o.index.tz_convert(NY); e = np.asarray(t.hour * 60 + t.minute)
    sym = o.symbol.astype(str).str.strip(); cp = sym.str[-9].to_numpy(); K = sym.str[-8:].astype(int).to_numpy() / 1000.0
    b, a_ = o.bid_px_00.to_numpy(float), o.ask_px_00.to_numpy(float); mid = np.where((b > 0) & (a_ >= b), (a_ + b) / 2, np.nan)
    q = pd.DataFrame(dict(e=e, cp=cp, K=K, mid=mid))
    pv = {s: q[q.cp == s].pivot_table(index="e", columns="K", values="mid", aggfunc="last").reindex(range(571, 960)).ffill() for s in ("C", "P")}
    Ks = np.union1d(pv["C"].columns, pv["P"].columns)
    if len(Ks) == 0: return np.full(389, np.nan)
    return X6.t34_skew_day(spot, Ks, pv["C"].reindex(columns=Ks).to_numpy(), pv["P"].reindex(columns=Ks).to_numpy())


def load_skew(S, years, Pc):
    """T34: per expiry day (fs2 load_straddle's files and alignment), put-minus-call IV near the money at each minute."""
    files = sorted(glob.glob(os.path.join(IN, "opra_0dte", "*.parquet"))); ds = [os.path.basename(f)[:10] for f in files]
    m = F2.allowed(F2.di_of(ds), years); HO.refuse(F2.di_of(ds)[m], "sc6 opra")
    jobs, rows = [], []
    for f, d in zip(np.array(files)[m], np.array(ds)[m]):
        if d not in S["pos"].index: continue
        j = int(S["pos"][d])
        if S["half"][j]: continue
        jobs.append((f, Pc[j, 1:390].copy())); rows.append(j)
    SK = np.full((S["N"], 391), np.nan)
    with Pool(4) as p:
        for j, r in zip(rows, p.map(_skew_job, jobs, chunksize=4)): SK[j, 1:390] = r
    return SK


# ----------------------------------------------------------------------------------------------------------- build
def capture_build(years):
    """fs2's build() unchanged; its factor arrays and loaded inputs are captured by wrapping its own functions."""
    CAP = {"F": {}, "MO": {}}; orig = {n: getattr(F2, n) for n in ("finish", "load_es", "load_straddle", "calendars", "load_moo")}
    def finish(S, name, F, dec, ctx, R, TY, dayok, GAM, cuts):
        CAP["F"][name] = F; CAP["GAM"] = GAM; return dict(name=name, day=np.zeros(0))   # fs2's own table rows are not needed (sc6 has its own rows)
    def load_es(S, yrs): r = orig["load_es"](S, yrs); CAP["ES"] = r; return r
    def load_straddle(S, yrs, Pc): r = orig["load_straddle"](S, yrs, Pc); CAP["IV"], CAP["EXP"] = r; return r
    def calendars(yrs): r = orig["calendars"](yrs); CAP["CAL"] = r; return r
    def load_moo(S, yrs, tick): r = orig["load_moo"](S, yrs, tick); CAP["MO"][tick] = r; return r
    for n, f in (("finish", finish), ("load_es", load_es), ("load_straddle", load_straddle), ("calendars", calendars), ("load_moo", load_moo)): setattr(F2, n, f)
    try:
        _, S = F2.build(years, F2.TRAIN)
    finally:
        for n, f in orig.items(): setattr(F2, n, f)
    return S, CAP


def rd_clock(A, b, prevok):
    """value at the last b-minute bar close at or before each decision clock; before the first bar of the day, the previous session's
    last bar (16:00) if that session is the adjacent one ([fill])."""
    kb = (KD // b) * b; G = A[:, kb].astype(np.float64); z = kb == 0
    if z.any():
        pv = np.full(A.shape[0], np.nan); pv[1:] = A[:-1, 390]; pv[~prevok] = np.nan; G[:, z] = pv[:, None]
    return G


def rd_bar(Fa, b, prevok):
    nb = Fa.shape[1]; m = KD // b - 1; G = Fa[:, np.maximum(m, 0)].astype(np.float64); z = m < 0
    if z.any():
        pv = np.full(Fa.shape[0], np.nan); pv[1:] = Fa[:-1, nb - 1]; pv[~prevok] = np.nan; G[:, z] = pv[:, None]
    return G


def build6(years, log=LOG):
    t0 = time.time(); S, CAP = capture_build(years); N = S["N"]; log("fs2 build done", N, "days", round(time.time() - t0))
    O, H, L, C, V = S["O"], S["H"], S["L"], S["C"], S["V"]; days = S["days"]; seg = S["seg"]; pv = S["prevok"]; pc = S["pc"]
    Pc = F2.clock(C, O[:, 0]); lm = X6.logret_min(O, C); vw = X6.vwap_clock(H, L, C, V); sH, sL = X6.sess_hl_clock(H, L, C)
    dH, dL = np.nanmax(H, 1), np.nanmin(L, 1); dC = np.array([r[np.isfinite(r)][-1] for r in C])
    def prev(x, k=1): return X6.dsh(x, k, seg)
    yH, yL = prev(dH), prev(dL); H2, L2 = np.fmax(prev(dH), prev(dH, 2)), np.fmin(prev(dL), prev(dL, 2))
    H3, L3 = np.fmax(H2, prev(dH, 3)), np.fmin(L2, prev(dL, 3)); H5 = np.fmax(np.fmax(H3, prev(dH, 4)), prev(dH, 5)); L5 = np.fmin(np.fmin(L3, prev(dL, 4)), prev(dL, 5))
    for a_, b_ in ((H2, 2), (H3, 3), (H5, 5)): a_[~np.isfinite(prev(dH, b_))] = np.nan
    for a_, b_ in ((L2, 2), (L3, 3), (L5, 5)): a_[~np.isfinite(prev(dL, b_))] = np.nan
    wk = np.array([f"{x.isocalendar()[0]}-{x.isocalendar()[1]:02d}" for x in S["dt"]]); wkp = np.array([f"{x.isocalendar()[0]}-{x.isocalendar()[1]:02d}" for x in S["dt"] - pd.Timedelta(days=7)])
    lwH = pd.Series(dH).groupby(wk).max().reindex(wkp).to_numpy(); lwL = pd.Series(dL).groupby(wk).min().reindex(wkp).to_numpy()   # fs2's last-week high / low
    # ---- daily inputs on their own session list (with warm-up), then aligned to the build days
    DD = load_daily(years); dseg = DD["seg"]; dpos = pd.Series(np.arange(len(DD["days"])), index=DD["days"])
    def al(x): return np.array(pd.Series(np.asarray(x, float), index=DD["days"]).reindex(days).to_numpy(), float)
    def alp(x): return al(X6.dsh(x, 1, dseg))                                     # value at the previous session's close
    cal = X6.nyse_days(int(min(years + [WARM])), int(max(years)) + 1)
    chk = np.array(DD["days"]); calin = cal[F2.allowed(F2.di_of(cal), sorted(set(years) | {WARM}))]
    if not (set(chk) <= set(calin) and len(set(calin) - set(chk)) <= 3): raise SystemExit(f"sc6: NYSE calendar differs from the daily file: {sorted(set(calin) ^ set(chk))[:10]}")
    if not set(days) <= set(cal): raise SystemExit("sc6: a build day is not an NYSE session")
    atr_prev = alp(X6.atr14d(DD["H"], DD["L"], DD["C"], dseg)); sh = alp(X6.t01_band(DD["vix"], DD["C"], dseg))
    GAM = CAP["GAM"]; G, gdi = load_gex(); G = G[HO.keep(gdi) & (gdi // 10000 <= int(max(years)))].sort_values("date").reset_index(drop=True); HO.refuse(F2.di_of(G.date), "sc6 gex")
    dv = np.nansum(C * V, 1); t02, low = X6.t02_gamma(G.date.astype(str).to_numpy(), G.gex.to_numpy(float), days, dv)
    if not np.array_equal(low, GAM): raise SystemExit("sc6: T02's gamma state differs from fs2 gamma_low")
    gsign = t02["b"]
    VAL = {}                                                                      # (ID, sub) -> ("clock" | "grid" | "day", array)
    def put(i, d, kind):
        for s, a in d.items(): VAL[(i, s)] = (kind, a)
    # ---- daily
    put("T02", t02, "day"); put("T05", X6.t05_fomc(days, [d for d, l in CAP["CAL"].items() if any(k == "FOMC" for _, k in l)]), "day")
    t07 = X6.t07_month(cal)[""]; put("T07", {"": pd.Series(t07, index=cal).reindex(days).to_numpy()}, "day"); put("T09", X6.t09_dow(days), "day")
    put("T15", {"a": prev(X6.t15a_autocorr(C)["a"])}, "day"); put("T18", {"": al(X6.t18_overnight(DD["O"], DD["C"], dseg)[""])}, "day")
    put("T19", {"a": al(X6.t19a_gap(DD["O"], DD["H"], DD["L"], DD["C"], dseg)["a"])}, "day")
    for i, d in (("T31", X6.t31_vol(DD["vix"], DD["C"], dseg)), ("T32", X6.t32_term(DD["vix"], DD["vix9d"], DD["vix3m"])), ("T33", X6.t33_200d(DD["C"], dseg)),
                 ("T39", X6.t39_dix(DD["dix"], dseg)), ("C01", X6.c01_z(DD["vix"], dseg)), ("C02", X6.c02_spike(DD["vix"], dseg)), ("C03", X6.c03_turn(DD["vix"], DD["vix9d"], dseg)),
                 ("C04", X6.c04_har(DD["vix"], dseg)), ("C05", X6.c05_mom(DD["vix"], dseg)), ("C08", X6.c08_fear(DD["vix"], DD["vix3m"])), ("C09", X6.c09_vixhigh(DD["vix"], DD["C"], dseg)),
                 ("C13", X6.c13_asym(DD["C"], dseg)), ("C14", X6.c14_dd(DD["C"], dseg)), ("C15", X6.c15_regime(DD["C"], DD["vix"], dseg)),
                 ("C17", X6.c17_sma20(DD["C"], DD["H"], DD["L"], dseg)), ("C18", X6.c18_sma5(DD["C"], dseg)), ("C19", X6.c19_low10(DD["C"], dseg)),
                 ("C20", X6.c20_three(DD["C"], dseg)), ("C22", X6.c22_stretch(DD["C"], DD["H"], DD["L"], dseg))):
        put(i, {k: alp(v) for k, v in d.items()}, "day")
    rel = np.array([any(k in ("FOMC", "CPI", "NFP") for _, k in CAP["CAL"].get(d, [])) for d in days])
    c23 = alp(X6.c23_echo(DD["C"], dseg)[""]); c23[rel & np.isfinite(c23)] = 0.0; put("C23", {"": c23}, "day")
    put("C11", {"": pd.Series(X6.c11_vix_wed(cal)[""], index=cal).reindex(days).to_numpy()}, "day")
    r2 = load_l4(S, years); put("C16", X6.c16_rsi2(r2), "day"); put("C21", X6.c21_stall(al(DD["C"]), r2, seg), "day")
    put("C61", X6.c61_earn(days, load_earnings(years)), "day")
    log("daily factors", round(time.time() - t0))
    # ---- intraday clock factors
    put("T01", X6.t01_gtbr(Pc, pc, sh, GAM), "clock"); put("T04", X6.t04_letf(Pc, pc, sh), "clock")
    ES = CAP["ES"]; ev = {int(S["pos"][d]): l for d, l in CAP["CAL"].items() if d in S["pos"].index}
    e510 = np.array([ES["close_at"](j, 510) if j in ev else np.nan for j in range(N)]); e525 = np.array([ES["close_at"](j, 525) if j in ev else np.nan for j in range(N)])
    put("T06", X6.t06_release(Pc, ES["Pe"], e510, e525, ev), "clock")
    MO = CAP["MO"]; Ptl = MO["TLT"]["P"]; tl_close = np.array([r[np.isfinite(r)][-1] if np.isfinite(r).any() else np.nan for r in MO["TLT"]["C"]])
    _, kend = X6.month_pos(cal); kend_d = pd.Series(kend, index=cal).reindex(days).to_numpy()
    pm_spy = np.full(N, np.nan); pm_tlt = np.full(N, np.nan)
    for j in range(N):
        pm = (pd.Timestamp(days[j][:7] + "-01") - pd.Timedelta(days=1)).strftime("%Y-%m"); ld = cal[np.array([c[:7] == pm for c in cal])]
        if len(ld) and ld[-1] in S["pos"].index: k = int(S["pos"][ld[-1]]); pm_spy[j] = dC[k]; pm_tlt[j] = tl_close[k]
    put("T08", X6.t08_6040(Pc, Ptl, pm_spy, pm_tlt, kend_d <= 4), "clock")
    put("T10", X6.t10_noise(Pc, O[:, 0], pc, vw), "clock"); put("T11", X6.t11_smooth(Pc), "clock"); put("T12", X6.t12_ext(Pc, lm, V), "clock")
    put("T13", X6.t13_jump(Pc), "clock"); put("T14", X6.t14_cgw(Pc, V), "clock")
    put("T15", X6.t15b_regime(Pc, VAL[("T15", "a")][1]), "clock"); put("T16", X6.t16_openrun(O, H, L, C, V, pc), "clock")
    put("T17", X6.t17_slot(Pc, pv), "clock"); put("T19", X6.t19b_gaphold(Pc, pc), "clock"); put("T20", X6.t20_ib(H, L, Pc, atr_prev), "clock")
    put("T21", X6.t21_orb(H, L, Pc, V), "clock")
    val, vah = X6.value_area(C, V); put("T22", X6.t22_80rule(Pc, prev(val), prev(vah)), "clock")
    B5 = X6.mk_bars(O, H, L, C, V, 5); B15 = X6.mk_bars(O, H, L, C, V, 15); B60 = X6.mk_bars(O, H, L, C, V, 60)
    A5 = X6.bar_atr(B5, seg); A15 = X6.bar_atr(B15, seg)
    r_ = Pc[:, 0] / ES["eo570"]; onH, onL = ES["onh"] * r_, ES["onl"] * r_
    put("T23", X6.t23_pdlevels(B5, yH, yL), "clock"); put("T24", X6.t24_sweep(B5, yH, yL, onH, onL, seg), "clock"); put("T25", X6.t25_round(B5, A5), "clock")
    put("T27", X6.t27_vwap(B15, vw, A15), "clock"); put("T28", X6.t28_wick(B5), "clock"); put("T29", X6.t29_bovol(B5), "clock")
    put("T30", X6.t30_ibs(B5, Pc, sH, sL), "clock")
    log("intraday T01-T30", round(time.time() - t0))
    SK = load_skew(S, years, Pc); put("T34", X6.t34_skew(SK), "clock"); log("skew days", int(np.isfinite(SK).any(1).sum()), round(time.time() - t0))
    IV = CAP["IV"]; kk = np.arange(391); st = IV * Pc * np.sqrt(np.clip(390 - kk, 0, None))[None, :]; st[:, 0] = np.nan; st[:, 390] = np.nan
    put("T35", X6.t35_ivsurprise(st, Pc), "clock")
    FLA = load_flow_all(S, years); put("T36", X6.t36_flow(FLA), "clock"); put("T37", X6.t37_putbuy(FLA), "clock"); put("T38", X6.t38_pcr(FLA), "clock"); del FLA
    put("T40", X6.t40_vpin(O, C, V, seg), "clock"); log("T34-T40", round(time.time() - t0))
    q, iw = MO["QQQ"], MO["IWM"]
    za, da = X6.t41_div(Pc, q["P"], H, L, q["H"], q["L"]); zb, db = X6.t41_div(Pc, iw["P"], H, L, iw["H"], iw["L"]); put("T41", {"a": za, "b": zb, "c": da, "d": db}, "clock")
    big = [F2.load_moo(S, years, t)["P"] for t in BIG7]; put("T42", X6.t42_mega(Pc, big, MO["SMH"]["P"]), "clock"); del big
    put("C25", X6.c25_2d(B5, H2, L2, atr_prev), "clock"); put("C28", X6.c28_uncharted(Pc, H2), "clock")
    put("C30", X6.c30_ema_cross(B60, seg, H2, L2, (lwH, lwL), atr_prev), "clock")
    sig = X6.sigma_t(lm, seg); put("C36", X6.c36_scales(H, L, C, O, lm, Pc, seg, pv), "clock")
    put("C37", X6.c37_edm(Pc, H, L, C, np.where(CAP["EXP"], IV[:, 1] * np.sqrt(389), np.nan), seg), "clock")
    imp = X6.c45_impulse(B5, O, H, L, C, V, H2, L2, H5, L5, A5)
    for i in ("C45", "C46", "C47", "C27"): put(i, {"": imp[i]}, "clock")
    put("C51", X6.c51_beyond(Pc, pc, sh, gsign), "clock")
    auc = load_auctions(years); aucd = np.array([d in auc for d in days])
    spy_r = dC / prev(dC) - 1; tlt_r = tl_close / prev(tl_close) - 1
    dT = Ptl[:, 212] / Ptl[:, 209] - 1; rho = np.full(N, np.nan); sdT = np.full(N, np.nan)     # cid's: 60-session corr to yesterday, 20-session sd of earlier sessions
    for g_ in np.unique(seg):
        ii = np.flatnonzero(seg == g_)
        rho[ii] = pd.Series(spy_r[ii]).rolling(60).corr(pd.Series(tlt_r[ii])).shift(1).to_numpy(); sdT[ii] = pd.Series(dT[ii]).shift(1).rolling(20).std().to_numpy()
    put("C55", X6.c55_auction(Pc, Ptl, aucd, rho, sdT), "clock")
    log("T41-C55", round(time.time() - t0))
    # ---- bar-series factors (EMA, RSI, MACD, zigzag): compressed per bar length, back to clock
    U = np.array([np.nan] * N)
    rg5 = B5["H"] - B5["L"]
    for j in range(20, N):
        if seg[j - 20] == seg[j]: U[j] = np.nanmean(rg5[j - 20:j])                  # [fill] U = mean 5m bar range of the 20 prior sessions
    BB = {1: dict(O=O, H=H, L=L, C=C, V=V, nb=390), 5: B5, 15: B15, 30: X6.mk_bars(O, H, L, C, V, 30), 60: B60}
    zz = {b: X6.bar_to_clock(X6.c35_zigzag(BB[b], seg, U, mlt), b) for b, mlt in ((1, 0.4), (5, 1.0), (15, 1.8))}
    rs = {b: X6.bar_to_clock(X6.c40_rsi6(BB[b], seg), b) for b in (1, 5)}
    mc = {b: X6.bar_to_clock(X6.c41_macd(BB[b], seg), b) for b in (1, 5, 15, 30, 60)}
    em = {(b, k): X6.bar_to_clock(X6.c42_ema(BB[b], seg, k), b) for b in (1, 5) for k in (8, 20, 60, 120, 250)}
    log("bar-series factors", round(time.time() - t0))
    # ---- decision rows
    full = ~S["half"]; dd = np.flatnonzero(full); nd = len(dd)
    cols, moo, Xc = [], [], []
    def add_col(name, G, m):
        cols.append(name); moo.append(m); Xc.append(np.asarray(G, np.float64)[dd].astype(np.float32).ravel())
    for i, s, bl, m, src in spec():
        for b in bl:
            nm = colname(i, s, b)
            if src == "fs2":
                k = i + s
                if b == "D":
                    if k in CAP["F"].get("D0935", {}): g = np.repeat(CAP["F"]["D0935"][k], 65, 1)
                    else: g = np.repeat(prev(CAP["F"]["D1555"][k][:, 0])[:, None], 65, 1)    # P23 read at 15:55 -> the next session
                else:
                    g = rd_bar(CAP["F"][f"{b}m"][k], b, pv)
            elif (i, s) in VAL:
                kind, a = VAL[(i, s)]
                g = np.repeat(np.asarray(a, float)[:, None], 65, 1) if kind == "day" else rd_clock(a, b, pv)
            elif i == "C35": g = rd_clock(zz[b], b, pv)
            elif i == "C40": g = rd_clock(rs[b], b, pv)
            elif i == "C41" and s == "": g = rd_clock(mc[b], b, pv)
            elif i == "C41" and s == "agree":
                gs = [np.sign(rd_clock(mc[bb], bb, pv)) for bb in (1, 5, 15, 30, 60)]; g = np.sum(gs, 0)
            elif i == "C42": g = rd_clock(em[(b, int(s[1:]))], b, pv)
            elif i in ("C26", "C31", "C32", "C33", "C34", "C38"): continue        # direct at the decision clock (below)
            else: raise SystemExit(f"sc6: no values for {i}{s}")
            add_col(nm, g, m)
    del zz, rs, mc, em, VAL
    # direct window factors at the decision minute, in chunks of rows
    fl = X6.Flat(O, H, L, C, V, seg); p = fl.pos[np.ix_(dd, KD - 1)].ravel(); P = C[np.ix_(dd, KD - 1)].ravel(); sg = sig[np.ix_(dd, KD - 1)].ravel()
    rows = lambda x: np.repeat(x[dd], 65)
    h2, l2, h3, l3 = rows(H2), rows(L2), rows(H3), rows(L3); out = {}
    for a in range(0, len(p), 6000):
        b_ = slice(a, a + 6000); parts = [X6.c26_channel(fl, p[b_], h2[b_], l2[b_], h3[b_], l3[b_], P[b_]), X6.c31_ols(fl, p[b_]), X6.c32_slope(fl, p[b_], sg[b_]),
                                          X6.c33_dd(fl, p[b_], sg[b_]), X6.c34_tsince(fl, p[b_]), X6.c38_candles(fl, p[b_], sg[b_], P[b_])]
        for nm_i, d in zip(("C26", "C31", "C32", "C33", "C34", "C38"), parts):
            for s, v in d.items(): out.setdefault((nm_i, s), []).append(v)
    for i, s, bl, m, src in spec():
        if i in ("C26", "C31", "C32", "C33", "C34", "C38"):
            cols.append(colname(i, s, bl[0])); moo.append(m); Xc.append(np.concatenate(out[(i, s)]).astype(np.float32))
    del out, fl
    X = np.stack(Xc, 1); del Xc
    gd = days[dd]; yr = np.array([d[:4] for d in gd]); grid = {h: ((Pc[np.ix_(dd, KD + h)] / Pc[np.ix_(dd, KD)] - 1) * 1e4) for h in HS}
    T = dict(fn=cols, moo=np.array(moo, bool), X=X, year=np.repeat(yr, 65), day=np.repeat(np.arange(nd), 65), slot=np.tile(np.arange(65), nd),
             gam=np.repeat(GAM[dd], 65).astype(np.int8), gyear=yr, gdate=gd, grid30=grid[30], grid60=grid[60])
    HO.refuse(F2.di_of(gd), "sc6 rows")
    if not set(np.unique(yr)) <= set(years): raise SystemExit("sc6: a row outside the build years")
    log("table", X.shape, "columns", len(cols), "finite share", round(float(np.isfinite(X).mean()), 3), round(time.time() - t0))
    return T


# ----------------------------------------------------------------------------------------------------------- votes, scores (sc5 v2, unsigned outcome)
def prep(T, fm):
    f = FORMS[fm]; sub = np.flatnonzero(np.isin(T["year"], f["train"] + f["judged"])); yr = T["year"][sub]
    fi = [i for i, c in enumerate(T["fn"]) if f["moo"] or not T["moo"][i]]
    trm = np.isin(yr, f["train"]); trn = np.flatnonzero(trm); jdn = np.flatnonzero(np.isin(yr, f["judged"]))
    only_train(yr[trm], fm, "cut")
    allcols = [T["fn"][i] for i in fi]; cuts = {}; keep = []; Vl = []; Nl = []
    for i in fi:
        v = T["X"][sub, i].astype(float); fin = np.isfinite(v); cu = F2.cutmask(v, trm); cuts[T["fn"][i]] = cu   # [fill] inf / NaN = missing
        if cu is None: continue
        top, bot = F2.apply_cut(v, cu); Vl.append(((top & fin).astype(np.int8) - (bot & fin).astype(np.int8))); Nl.append(fin); keep.append(T["fn"][i])
    V = np.stack(Vl, 1).astype(np.float32); NM = np.stack(Nl, 1).astype(np.float32); del Vl, Nl
    ids = sorted({cid(c) for c in allcols}); gid = np.array([ids.index(cid(c)) for c in keep]); F, K = len(keep), len(ids)
    W = sparse.csr_matrix((np.ones(F), (np.arange(F), gid)), shape=(F, K))
    nY = len(f["train"]); ty = np.array([f["train"].index(v) for v in yr[trn]]); Vt = V[trn]; M = {}
    for side, m in (("t", Vt > 0), ("b", Vt < 0)):
        r_, c_ = np.nonzero(m); M[side] = sparse.csr_matrix((np.ones(len(r_)), (c_ * nY + ty[r_], r_)), shape=(F * nY, len(trn)))
    nt = np.asarray(M["t"].sum(1)).reshape(F, nY); nb = np.asarray(M["b"].sum(1)).reshape(F, nY)
    gam = T["gam"][sub]
    return dict(fm=fm, cols=keep, allcols=allcols, ids=ids, gid=gid, W=W, V=V, NM=NM, VT=np.ascontiguousarray(V.T), NMT=np.ascontiguousarray(NM.T), cuts=cuts,
                tr=trn, jd=jdn, jdL=jdn[gam[jdn] == 1], year=yr, day=T["day"][sub], slot=T["slot"][sub], gam=gam, Mt=M["t"], Mb=M["b"], nt=nt, nb=nb, need=f["need"])


def yof(pre, G, perm=None):
    d = pre["day"] if perm is None else perm[pre["day"]]
    return np.nan_to_num(G[d, pre["slot"]])


def fit(pre, y):
    only_train(pre["year"][pre["tr"]], pre["fm"], "vote")
    yt = y[pre["tr"]].astype(float); F, nY = pre["nt"].shape; nt, nb = pre["nt"], pre["nb"]
    St = (pre["Mt"] @ yt).reshape(F, nY); Sb = (pre["Mb"] @ yt).reshape(F, nY)
    with np.errstate(all="ignore"):
        pooled = St.sum(1) / nt.sum(1) - Sb.sum(1) / nb.sum(1); gy = St / nt - Sb / nb
    s = np.where(np.isfinite(pooled), np.sign(pooled), 0.0)
    agree = ((nt >= MIN_YEAR) & (nb >= MIN_YEAR) & (np.sign(gy) == s[:, None]) & (s[:, None] != 0)).sum(1)
    used = (s != 0) & (agree >= pre["need"])
    return s * used, used, pooled, gy, agree


def scores(pre, w, used):
    """ID vote = mean of the used, non-missing votes of the ID's numbers at the row (0 if none); score = sum over IDs. Also equal points per number."""
    Ww = (pre["W"].multiply(w[:, None])).tocsr().astype(np.float32); Wu = (pre["W"].multiply(used[:, None].astype(float))).tocsr().astype(np.float32)
    num = np.asarray(Ww.T @ pre["VT"]).T; den = np.asarray(Wu.T @ pre["NMT"]).T
    fam = np.divide(num, den, out=np.zeros_like(num), where=den > 0)
    return np.round(fam.sum(1).astype(float), 6), np.round((pre["V"] @ w.astype(np.float32)).astype(float), 6)


def classify(pre, sc):
    only_train(pre["year"][pre["tr"]], pre["fm"], "threshold")
    hi, lo = np.quantile(sc[pre["tr"]], [0.8, 0.2])
    return (sc >= hi) & (sc > 0), (sc <= lo) & (sc < 0), [float(hi), float(lo)]


def jrows(pre, sub): return pre["jd"] if sub == "all" else pre["jdL"]


def judged(pre, y, lg, sh, edge, sub):
    jd = jrows(pre, sub); r = F2.gapread(y[jd], pre["day"][jd], lg[jd], sh[jd])
    if r is None: return dict(WORD="NOT RESOLVED", note="too few judged rows")
    g, se, nl, ns = r; w, p, rng = F2.word(g, se, edge, ALPHA)
    return dict(WORD=w, gap_bp=round(g, 4), gap_raw=float(g), se=round(se, 4), p_one_sided=p, range95=rng, n_long=nl, n_short=ns, edge_bp=edge)


def evaluate(pre, y, edge, sub):
    w, used, *_ = fit(pre, y); sc, _ = scores(pre, w, used); lg, sh, _ = classify(pre, sc)
    return judged(pre, y, lg, sh, edge, sub)


def split(y, day, lg, sh):
    q = F2.gapread(y, day, lg, sh)
    return None if q is None else [round(q[0], 4), round(q[1], 4), q[2], q[3]]


def cmean(d, day):
    if len(d) < 2: return None
    _, inv = np.unique(day, return_inverse=True); m = float(d.mean()); u = np.bincount(inv, d - m) / len(d); D = len(u)
    return [round(m, 4), round(float(np.sqrt(D / max(D - 1, 1) * (u ** 2).sum())), 4), int(len(d))]


def side_vs_all(y, day, sel, sign):
    """[fill] 'long side alone vs always-up on the same rows': mean of sign x R on the side's rows minus mean of sign x R on all rows of
    the cell, with a day-clustered se (influence of both means)."""
    if sel.sum() < 2: return None
    ys = sign * y; ms, ma = ys[sel].mean(), ys.mean(); dl = np.unique(day, return_inverse=True)[1]; D = dl.max() + 1
    u = np.bincount(dl[sel], ys[sel] - ms, D) / sel.sum() - np.bincount(dl, ys - ma, D) / len(ys)
    return dict(side_mean=round(float(ms), 4), always_mean=round(float(ma), 4), difference=round(float(ms - ma), 4),
                se=round(float(np.sqrt(D / max(D - 1, 1) * (u ** 2).sum())), 4), n_side=int(sel.sum()), n_all=int(len(ys)))


def cell_report(pre, G, gyear, edge, sub, nsh, seed):
    y = yof(pre, G); w, used, pooled, gy, agree = fit(pre, y); sc, flat = scores(pre, w, used); lg, sh, thr = classify(pre, sc)
    res = judged(pre, y, lg, sh, edge, sub); res["thresholds_p80_p20"] = thr; fm = pre["fm"]; jd = jrows(pre, sub); tr, day, yr = pre["tr"], pre["day"], pre["year"]
    res["train"] = split(y[tr], day[tr], lg[tr], sh[tr])
    res["years"] = {v: split(y[jd][yr[jd] == v], day[jd][yr[jd] == v], lg[jd][yr[jd] == v], sh[jd][yr[jd] == v]) for v in FORMS[fm]["judged"]}
    yj, dj, lj, sj = y[jd], day[jd], lg[jd], sh[jd]
    if sub == "all":
        gm = pre["gam"][jd]; res["gamma"] = {nm: split(yj[gm == g], dj[gm == g], lj[gm == g], sj[gm == g]) for nm, g in (("LOW", 1), ("HIGH", 0), ("unknown", -1))}
    res["hit"] = dict(long_share_up=round(float((yj[lj] > 0).mean()), 4) if lj.any() else None, short_share_down=round(float((yj[sj] < 0).mean()), 4) if sj.any() else None)
    res["long_vs_always_up"] = side_vs_all(yj, dj, lj, 1.0); res["short_vs_always_down"] = side_vs_all(yj, dj, sj, -1.0)
    res["used_votes_per_id"] = {pre["ids"][k]: [int((used & (pre["gid"] == k)).sum()), int((pre["gid"] == k).sum()), int(sum(cid(c) == pre["ids"][k] for c in pre["allcols"]))] for k in range(len(pre["ids"]))}
    res["n_numbers"] = dict(with_cut=len(pre["cols"]), all=len(pre["allcols"]), used=int(used.sum()), ids=len(pre["ids"]), ids_with_a_used_vote=int(len(np.unique(pre["gid"][used]))))
    res["numbers"] = {c: dict(cut=pre["cuts"][c], sign=float(np.sign(pooled[j])) if np.isfinite(pooled[j]) else 0.0, used=bool(used[j]),
                              train_gap=None if not np.isfinite(pooled[j]) else round(float(pooled[j]), 4), agree=int(agree[j])) for j, c in enumerate(pre["cols"])}
    wf, af, thf = classify(pre, flat); res["equal_points_per_number"] = judged(pre, y, wf, af, edge, sub); res["equal_points_per_number"]["thresholds_p80_p20"] = thf
    if nsh:
        P = F2.perms(gyear, nsh, seed); shv = np.full(nsh, np.nan)
        for s in range(1, nsh + 1): shv[s - 1] = evaluate(pre, yof(pre, G, P[s]), edge, sub).get("gap_bp", np.nan)
        ok = np.isfinite(shv); g0 = res.get("gap_bp")
        res["luck"] = dict(shuffles=nsh, seed=seed, usable=int(ok.sum()), p95=float(np.percentile(shv[ok], 95)) if ok.any() else None,
                           median=float(np.median(shv[ok])) if ok.any() else None,
                           share_ge_observed=None if g0 is None or not ok.any() else round(float(np.mean(shv[ok] >= g0)), 4),
                           above_p95=None if g0 is None or not ok.any() else bool(g0 > np.percentile(shv[ok], 95)))
    return res


# ----------------------------------------------------------------------------------------------------------- rehearsal machinery (sc5 v3)
def pseudo(T, fm, info):
    rows, days, yrs, pgy, srcday, vr = [], [], [], [], [], []; off = 0
    for p in sorted(PLAY[fm]):
        s = PLAY[fm][p]; gd = np.flatnonzero(T["gyear"] == s); r = np.flatnonzero(T["year"] == s)
        if not (len(gd) and (np.diff(gd) == 1).all()): raise SystemExit("sc6: grid days of a year are not contiguous")
        rows.append(r); days.append(T["day"][r] - gd[0] + off); yrs.append(np.full(len(r), p)); pgy.append(np.full(len(gd), p))
        srcday.append(gd); vr.append(np.full(len(gd), info[p]["vix"] / info[s]["vix"])); off += len(gd)
    r = np.concatenate(rows)
    PT = dict(fn=T["fn"], moo=T["moo"], X=T["X"][r], year=np.concatenate(yrs), day=np.concatenate(days), slot=T["slot"][r], gam=T["gam"][r], gyear=np.concatenate(pgy))
    return PT, dict(srcday=np.concatenate(srcday), vr=np.concatenate(vr), pgy=PT["gyear"])


def noise_grid(T, h, src, rng):
    pm = src["srcday"].copy()
    for p in np.unique(src["pgy"]):
        ii = np.flatnonzero(src["pgy"] == p); pm[ii] = rng.permutation(pm[ii])
    return T[f"grid{h}"][pm] * src["vr"][:, None]


def plant_draw(pre, rng):
    """every number of a random half of the IDs (rounded down, at least 1) gets +1 in its top fifth, -1 in its bottom fifth (sign +)."""
    ids = np.unique(pre["gid"]); pick = rng.choice(ids, max(1, len(ids) // 2), replace=False); pf = np.isin(pre["gid"], pick)
    return pre["V"][:, pf].sum(1).astype(np.float32), pf


def alone_gap(pre, Z, pf, sub):
    jd = jrows(pre, sub); zj = Z[jd]; Vj = pre["V"][jd]
    a = [zj[Vj[:, j] > 0].mean() - zj[Vj[:, j] < 0].mean() for j in np.flatnonzero(pf) if (Vj[:, j] > 0).any() and (Vj[:, j] < 0).any()]
    return float(np.median(a)) if a else np.nan


def calibrate(pre, T, h, src, edge, seed, sub):
    rng = np.random.default_rng(seed); Y, Zs = [], []
    for _ in range(NCAL):
        Z, _ = plant_draw(pre, rng); Zs.append(Z); Y.append(yof(pre, noise_grid(T, h, src, rng)).astype(np.float32))
    def med(d): return float(np.nanmedian([evaluate(pre, Y[k] + d * Zs[k], edge, sub).get("gap_bp", np.nan) for k in range(NCAL)]))
    path = []; d = edge / 8.0; lo = hi = None
    for _ in range(CAL_MAX):
        m = med(d); path.append([round(d, 5), round(m, 4)])
        if abs(m - edge) <= CAL_TOL * edge: break
        if m < edge: lo = (d, m)
        else: hi = (d, m)
        if lo is not None and hi is not None: d = float(np.sqrt(lo[0] * hi[0]))
        else: d = d * min(4.0, max(0.25, edge / m)) if m > 0 else d * 4.0
    return d, path


def cells():
    return [(fm, h, sub) for fm in FORMS for h in HS for sub in SUBS]


def cname(fm, h, sub): return f"{fm}|H{h}|{sub}"


def cseed(fm, h, sub): return SEED * 100 + (0 if fm == "A" else 50) + (0 if h == 30 else 20) + (0 if sub == "all" else 7)


def rehearse():
    t0 = time.time(); rep = dict(written=time.strftime("%Y-%m-%d %H:%M:%S"), rules=RULES, ncal=NCAL, npow=NPOW, na_draws=NA_DRAWS, alpha=ALPHA, edges=EDGE)
    info = F2.year_info(); rep["year_info"] = info
    T = build6(DRY)
    if not set(np.unique(T["year"])) <= set(DRY): raise SystemExit("sc6: a non-train year in the dry run")
    HO.refuse(F2.di_of(T["gdate"]), "sc6 dry rows")
    rep["dry_rows"] = dict(rows=int(len(T["day"])), days=int(len(T["gdate"])), per_year={y: int((T["year"] == y).sum()) for y in DRY}, columns=len(T["fn"]),
                           finite_share_per_column={c: round(float(np.isfinite(T["X"][:, i]).mean()), 3) for i, c in enumerate(T["fn"])})
    rep["factor_table"], rep["factor_counts"] = table_md(); LOG("dry run", {k: v for k, v in rep["dry_rows"].items() if k != "finite_share_per_column"})
    POW, A_, B_, C_, PC = {}, {}, {}, {}, {}
    for fm in FORMS:
        PT, src = pseudo(T, fm, info); pre = prep(PT, fm)
        LOG("prep", fm, "numbers with a cut", len(pre["cols"]), "of", len(pre["allcols"]), "ids", len(pre["ids"]), "rows", len(pre["year"]), "judged LOW", len(pre["jdL"]))
        rep[f"prep_{fm}"] = dict(numbers_with_cut=len(pre["cols"]), numbers=len(pre["allcols"]), ids=len(pre["ids"]), ids_with_cut=int(len(np.unique(pre["gid"]))),
                                 rows=int(len(pre["year"])), judged_rows=int(len(pre["jd"])), judged_LOW_rows=int(len(pre["jdL"])))
        for h in HS:
            for sub in SUBS:
                cell = cname(fm, h, sub); edge = EDGE[h]; cs = cseed(fm, h, sub); t1 = time.time()
                d, path = calibrate(pre, T, h, src, edge, cs + 777, sub)
                LOG("calibrated", cell, "strength bp/vote", round(d, 4), "path", path, round(time.time() - t1))
                rng = np.random.default_rng(cs + 333); pas, gaps, ses, al, nf = 0, [], [], [], []
                for k in range(NPOW):
                    Z, pf = plant_draw(pre, rng); r = evaluate(pre, yof(pre, noise_grid(T, h, src, rng)) + d * Z, edge, sub)
                    pas += r["WORD"] == "PASS"; gaps.append(r.get("gap_raw", np.nan)); ses.append(r.get("se", np.nan)); nf.append(int(pf.sum()))
                    if k < 50: al.append(d * alone_gap(pre, Z, pf, sub))
                POW[cell] = dict(power=round(pas / NPOW, 3), draws=NPOW, edge_bp=edge, strength_bp_per_vote=round(d, 5), calibration_path=path,
                                 median_judged_gap=round(float(np.nanmedian(gaps)), 3), median_se=round(float(np.nanmedian(ses)), 3),
                                 median_planted_numbers=float(np.median(nf)), ids_with_cut=int(len(np.unique(pre["gid"]))),
                                 implied_single_number_gap_bp=round(float(np.nanmedian(al)), 3), implied_single_number_share_of_edge=round(float(np.nanmedian(al)) / edge, 3),
                                 seconds=round(time.time() - t1))
                LOG("power", cell, {k_: v for k_, v in POW[cell].items() if k_ != "calibration_path"})
                B_[cell] = [evaluate(pre, yof(pre, noise_grid(T, h, src, np.random.default_rng(SEED + k))), edge, sub)["WORD"] for k in range(NNOISE)]
                LOG("rehearsal b", cell, B_[cell].count("PASS"), "PASS of", NNOISE)
                if cell == "A|H30|all":                                             # path check (not gated): run path = power-line path on one draw
                    ra = np.random.default_rng([cs, 99]); Z, pf = plant_draw(pre, ra); Gn = noise_grid(T, h, src, ra); G = Gn.copy(); G[pre["day"], pre["slot"]] += d * Z
                    r1 = cell_report(pre, G, PT["gyear"], edge, sub, 0, SEED); r2 = evaluate(pre, yof(pre, Gn) + d * Z, edge, sub)
                    PC = dict(cell=cell, run_path=r1.get("gap_raw"), power_path=r2.get("gap_raw"), equal_to_1e_6=bool(abs(r1.get("gap_raw", np.nan) - r2.get("gap_raw", np.nan)) <= 1e-6))
                    LOG("path check", PC)
                if POW[cell]["power"] >= 0.8:
                    ws = []
                    for k in range(NA_DRAWS):
                        ra = np.random.default_rng([cs, k]); Z, pf = plant_draw(pre, ra); G = noise_grid(T, h, src, ra); G[pre["day"], pre["slot"]] += d * Z
                        r = cell_report(pre, G, PT["gyear"], edge, sub, 0, SEED); ws.append([r["WORD"], r.get("gap_bp"), r.get("range95")])
                    A_[cell] = dict(words=ws, PASS=sum(w[0] == "PASS" for w in ws), share=round(sum(w[0] == "PASS" for w in ws) / NA_DRAWS, 3), power=POW[cell]["power"])
                    LOG("rehearsal a", cell, A_[cell]["PASS"], "of", NA_DRAWS)
        for h in HS:                                                                # (c) wild judged outcomes move no fitted quantity
            y = yof(pre, noise_grid(T, h, src, np.random.default_rng(SEED + 9))); y2 = y.copy(); y2[pre["jd"]] = np.random.default_rng(1).normal(0, 1e4, len(pre["jd"]))
            f1, f2 = fit(pre, y), fit(pre, y2); s1, s2 = scores(pre, f1[0], f1[1])[0], scores(pre, f2[0], f2[1])[0]
            C_[f"{fm}|H{h}"] = bool(np.array_equal(f1[0], f2[0]) and np.array_equal(f1[1], f2[1]) and classify(pre, s1)[2] == classify(pre, s2)[2])
        del pre, PT
    negs = {}
    for step, yrs in (("cut", ["2016", "2017"]), ("vote", ["2018", "2021"]), ("threshold", ["2020", "2022"])):
        try: only_train(yrs, "A", step); negs[step] = False
        except RuntimeError: negs[step] = True
    rep["power"] = POW; rep["rehearsal_b_words"] = B_; rep["rehearsal_a"] = A_; rep["path_check"] = PC
    rep["rehearsal_c"] = dict(judged_outcomes_change_nothing=C_, guard_refuses=negs, rows_checked=dict(GUARD))
    tot = sum(v["PASS"] for v in A_.values()); n = NA_DRAWS * len(A_)
    rep["REHEARSAL"] = dict(
        a_cells=list(A_), a_pooled_PASS_share=round(tot / n, 3) if n else None, a_min_cell_share=min((v["share"] for v in A_.values()), default=None),
        a_met=bool(n and tot / n >= 0.7 and all(v["share"] >= 0.5 for v in A_.values())),
        b_noise_PASS_per_form={fm: sum(v.count("PASS") for c, v in B_.items() if c.startswith(fm + "|")) for fm in FORMS},
        b_ok_per_form={fm: sum(v.count("PASS") for c, v in B_.items() if c.startswith(fm + "|")) <= 1 for fm in FORMS},
        c_ok=bool(all(negs.values()) and all(C_.values())),
        power_ge_80=[c for c, v in POW.items() if v["power"] >= 0.8], under_50=[c for c, v in POW.items() if v["power"] < 0.5])
    rep["seconds"] = round(time.time() - t0)
    json.dump(rep, open(REH, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)); LOG("REHEARSAL", rep["REHEARSAL"])


def rehearse_v2():
    """AMENDMENT v2: power for the four primary (all-days) cells at alpha 0.05 / 4 (300 calibration draws, 500 fresh, the v1 seeds);
    rehearsal (a): 20 planted draws through the run path in each primary cell with power >= 50%; met if the pooled PASS count >= the 2.5%
    quantile of Binomial(draws, mean power of those cells), no cell has 0 PASS, and every draw's run-path gap equals its power-path gap
    (1e-6) [fill: the path check on every (a) draw]. (b) is redone, all 8 cells (its words depend on alpha); (c) is not (fit, scores,
    thresholds and the guard are unchanged)."""
    from scipy.stats import binom
    t0 = time.time(); rep = dict(written=time.strftime("%Y-%m-%d %H:%M:%S"), amendment="v2", rules=RULES, ncal=NCAL, npow=NPOW, na_draws=NA_DRAWS, alpha=ALPHA, edges=EDGE)
    info = F2.year_info(); rep["year_info"] = info
    T = build6(DRY)
    if not set(np.unique(T["year"])) <= set(DRY): raise SystemExit("sc6: a non-train year in the dry run")
    HO.refuse(F2.di_of(T["gdate"]), "sc6 dry rows")
    rep["dry_rows"] = dict(rows=int(len(T["day"])), days=int(len(T["gdate"])), columns=len(T["fn"]))
    POW, A_, B_ = {}, {}, {}
    for fm in FORMS:
        PT, src = pseudo(T, fm, info); pre = prep(PT, fm)
        for h in HS:
            for sub in SUBS:
                cell = cname(fm, h, sub); edge = EDGE[h]; cs = cseed(fm, h, sub)
                B_[cell] = [evaluate(pre, yof(pre, noise_grid(T, h, src, np.random.default_rng(SEED + k))), edge, sub)["WORD"] for k in range(NNOISE)]
                LOG("rehearsal b", cell, B_[cell].count("PASS"), "PASS of", NNOISE)
                if sub != "all": continue
                t1 = time.time(); d, path = calibrate(pre, T, h, src, edge, cs + 777, sub)
                LOG("calibrated", cell, "strength bp/vote", round(d, 4), "path", path, round(time.time() - t1))
                rng = np.random.default_rng(cs + 333); pas, gaps, ses = 0, [], []
                for k in range(NPOW):
                    Z, pf = plant_draw(pre, rng); r = evaluate(pre, yof(pre, noise_grid(T, h, src, rng)) + d * Z, edge, sub)
                    pas += r["WORD"] == "PASS"; gaps.append(r.get("gap_raw", np.nan)); ses.append(r.get("se", np.nan))
                POW[cell] = dict(power=round(pas / NPOW, 3), draws=NPOW, edge_bp=edge, alpha=ALPHA, strength_bp_per_vote=round(d, 5), calibration_path=path,
                                 median_judged_gap=round(float(np.nanmedian(gaps)), 3), median_se=round(float(np.nanmedian(ses)), 3), seconds=round(time.time() - t1))
                LOG("power", cell, {k_: v for k_, v in POW[cell].items() if k_ != "calibration_path"})
                if POW[cell]["power"] >= 0.5:
                    ws = []
                    for k in range(NA_DRAWS):
                        ra = np.random.default_rng([cs, k]); Z, pf = plant_draw(pre, ra); Gn = noise_grid(T, h, src, ra); G = Gn.copy(); G[pre["day"], pre["slot"]] += d * Z
                        r = cell_report(pre, G, PT["gyear"], edge, sub, 0, SEED); r2 = evaluate(pre, yof(pre, Gn) + d * Z, edge, sub)
                        ws.append([r["WORD"], r.get("gap_bp"), r.get("range95"), r2["WORD"], float(abs(r.get("gap_raw", np.nan) - r2.get("gap_raw", np.nan)))])
                    A_[cell] = dict(words=ws, PASS=sum(w[0] == "PASS" for w in ws), power=POW[cell]["power"],
                                    path_equal=bool(all(w[4] <= 1e-6 and w[0] == w[3] for w in ws)), max_path_difference=max(w[4] for w in ws))
                    LOG("rehearsal a", cell, A_[cell]["PASS"], "of", NA_DRAWS, "path equal", A_[cell]["path_equal"])
        del pre, PT
    n = NA_DRAWS * len(A_); pbar = float(np.mean([v["power"] for v in A_.values()])) if A_ else None
    thr = int(binom.ppf(0.025, n, pbar)) if A_ else None; tot = sum(v["PASS"] for v in A_.values())
    rep["power"] = POW; rep["rehearsal_a"] = A_; rep["rehearsal_b_words"] = B_
    rep["REHEARSAL"] = dict(
        a_cells=list(A_), a_draws=n, a_mean_power=pbar, a_binomial_2_5pct_quantile=thr, a_PASS=tot,
        a_no_cell_zero=bool(all(v["PASS"] > 0 for v in A_.values())), a_path_exact=bool(all(v["path_equal"] for v in A_.values())),
        a_met=bool(A_ and tot >= thr and all(v["PASS"] > 0 for v in A_.values()) and all(v["path_equal"] for v in A_.values())),
        b_noise_PASS_per_form={fm: sum(v.count("PASS") for c, v in B_.items() if c.startswith(fm + "|")) for fm in FORMS},
        b_ok_per_form={fm: sum(v.count("PASS") for c, v in B_.items() if c.startswith(fm + "|")) <= 1 for fm in FORMS},
        c="not redone (fit, scores, thresholds and the guard are unchanged since v1; v1 (c) met)",
        primary_under_50=[c for c, v in POW.items() if v["power"] < 0.5], primary_ge_50=[c for c, v in POW.items() if v["power"] >= 0.5])
    rep["seconds"] = round(time.time() - t0)
    json.dump(rep, open(REH2, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)); LOG("REHEARSAL", rep["REHEARSAL"])


def md5(p): return hashlib.md5(open(p, "rb").read()).hexdigest()


def run():
    if os.path.exists(RES): raise SystemExit("run already")
    try: os.close(os.open(RES + ".started", os.O_CREAT | os.O_EXCL | os.O_WRONLY))
    except FileExistsError: raise SystemExit("run already started once (" + RES + ".started exists)")
    t0 = time.time(); T = build6(F2.YEARS)
    out = dict(rules=RULES, script_md5=md5(__file__), factors_md5=md5(X6.__file__), fs2_md5=md5(F2.__file__), started_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               alpha=ALPHA, edges=EDGE, cells={}, rows=int(len(T["day"])), columns=len(T["fn"]), factor_counts=table_md()[1])
    HO.refuse(F2.di_of(T["gdate"]), "sc6 rows")
    for fm in FORMS:
        pre = prep(T, fm)
        for h in HS:
            for sub in SUBS:
                cell = cname(fm, h, sub); out["cells"][cell] = cell_report(pre, T[f"grid{h}"], T["gyear"], EDGE[h], sub, NSH, SEED)
                LOG(cell, out["cells"][cell]["WORD"], out["cells"][cell].get("gap_bp"), out["cells"][cell].get("range95"))
        del pre
    prim = [cname(fm, h, "all") for fm in FORMS for h in HS]                      # amendment v2: the four all-days cells are primary; LOW secondary
    out["summary"] = {fm: {w: sum(1 for c in prim if c.startswith(fm + "|") and out["cells"][c]["WORD"] == w) for w in ("PASS", "FAIL", "NOT RESOLVED")} for fm in FORMS}
    out["secondary_gamma_LOW"] = {c: v["WORD"] for c, v in out["cells"].items() if c not in prim}; out["primary_cells"] = prim
    out["guard_rows_checked"] = dict(GUARD); out["seconds"] = round(time.time() - t0)
    json.dump(out, open(RES, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)); os.chmod(RES, 0o444)
    LOG("summary", out["summary"])


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "fixtures":
        r = X6.run_fixtures(); ok = all(v is True for v in r.values())
        json.dump(dict(written=time.strftime("%Y-%m-%d %H:%M:%S"), factors_md5=md5(X6.__file__), results=r, all_pass=ok, n=len(r)), open(FIXO, "w"), indent=1)
        print(json.dumps(r)); print("fixtures:", len(r), "all pass:", ok)
        if not ok: raise SystemExit(1)
    elif mode == "table":
        t, c = table_md(); print(t); print(c)
    elif mode == "rehearse": rehearse_v2()
    elif mode == "rehearse_v1":
        ALPHA = 0.05 / 8; rehearse()
    elif mode == "run": run()
    else: raise SystemExit("mode: fixtures | table | rehearse (v2) | rehearse_v1 | run")
