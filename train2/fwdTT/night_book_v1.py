"""Night-session specialist book (PREREG_2026-11-26_night-session-book_v1.md).
train2: nice -n 10 ~/mm/venv/bin/python -I -W ignore night_book_v1.py ~/mm/in/es/es_futures_1m_pre20251103.parquet ~/mm/in/lockbox_build \
        ~/fwdB/data/VIX_History.csv ~/mm/route4/out/overnight_es_features_v1.parquet <out dir>"""
import json, os, sys
import numpy as np, pandas as pd

ESF, BD, VXF, ONF, OUT = sys.argv[1:6]; os.makedirs(OUT, exist_ok=True)
P = lambda *a: print(*a, flush=True)  # noqa: E731
COST = 1.0; NM = 930                                         # minutes 18:00 (k = 0) .. 09:29 (k = 929)
es = pd.read_parquet(ESF, columns=["ts", "high", "low", "close"]).sort_values("ts").reset_index(drop=True)
t64 = pd.to_datetime(es.ts, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None).values.astype("datetime64[m]").astype(np.int64)
ecl, ehi, elo = es.close.values, es.high.values, es.low.values
YEARS = [str(y) for y in range(2016, 2026)]
b = pd.concat([pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_close"]) for y in YEARS], ignore_index=True)
b["date"] = b.date.astype(str).str[:10]; b["minute"] = b.minute.astype(int)
sdays = sorted(b.date.unique()); sord = {d: i for i, d in enumerate(sdays)}; NS = len(sdays)
SC = np.full((NS, 390), np.nan); inn = (b.minute >= 570) & (b.minute <= 959)
SC[b.date.map(sord).values[inn], b.minute.values[inn] - 570] = b.B_close.values[inn]; SC = pd.DataFrame(SC.T).ffill().bfill().values.T
sdc = SC[:, 389]; e200 = pd.Series(sdc).ewm(span=200, adjust=False).mean().values
V = pd.read_csv(VXF); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); vx = V.set_index("date").CLOSE
ok_dates = set(pd.read_parquet(ONF).date)                    # roll-guarded dates
nights = [d for d in sdays if d >= "2016-07-01" and d in ok_dates and sord[d] >= 2]
N = len(nights)
PX = np.full((N, NM), np.nan); HI = np.full((N, NM), np.nan); LO = np.full((N, NM), np.nan)
ctx = {k: np.full(N, np.nan) for k in ("es1600", "rth_hi", "rth_lo", "prev_ret", "last30", "vix", "above200", "wd")}
for n, d in enumerate(nights):
    D0 = np.datetime64(d, "m").astype(np.int64); grid = D0 - 360 + np.arange(NM)
    ix = np.searchsorted(t64, grid, side="right") - 1; good = (ix >= 0) & (grid - t64[np.clip(ix, 0, None)] <= 30)
    PX[n] = np.where(good, ecl[np.clip(ix, 0, None)], np.nan)
    a, z = np.searchsorted(t64, grid[0], side="left"), np.searchsorted(t64, grid[-1], side="right")
    if z > a:
        off = (t64[a:z] - grid[0]).astype(int); h_ = np.full(NM, -np.inf); l_ = np.full(NM, np.inf)
        np.maximum.at(h_, off, ehi[a:z]); np.minimum.at(l_, off, elo[a:z])
        HI[n], LO[n] = np.maximum.accumulate(h_), np.minimum.accumulate(l_)
    pdv = sdays[sord[d] - 1]; P0 = np.datetime64(pdv, "m").astype(np.int64)
    k16 = np.searchsorted(t64, P0 + 960, side="right") - 1
    if k16 >= 0 and t64[k16] >= P0 + 930:
        ctx["es1600"][n] = ecl[k16]
    r0, r1 = np.searchsorted(t64, P0 + 570, side="left"), np.searchsorted(t64, P0 + 960, side="left")
    if r1 > r0:
        ctx["rth_hi"][n], ctx["rth_lo"][n] = ehi[r0:r1].max(), elo[r0:r1].min()
    i1 = sord[pdv]; ctx["prev_ret"][n] = sdc[i1] / sdc[i1 - 1] - 1; ctx["last30"][n] = SC[i1, 389] / SC[i1, 359] - 1
    ctx["vix"][n] = vx.get(pdv, np.nan); ctx["above200"][n] = float(sdc[i1] > e200[i1]); ctx["wd"][n] = pd.Timestamp(d).weekday()
HI[~np.isfinite(HI)] = np.nan; LO[~np.isfinite(LO)] = np.nan
NR = HI - LO; NRavg = pd.DataFrame(NR).rolling(20, min_periods=10).mean().shift(1).values
yr = np.array([d[:4] for d in nights])
PER = {"find": yr <= "2019", "confirm": (yr >= "2020") & (yr <= "2023"), "read": yr >= "2024"}
ENTRIES = {"18:00": 0, "20:15": 135, "22:00": 240, "00:00": 360, "02:00": 480, "03:00": 540, "04:00": 600, "06:00": 720, "08:00": 840, "08:30": 870, "09:00": 900}
HOLDS = {"60m": 60, "120m": 120, "240m": 240, "to09:15": None}
vix = ctx["vix"]; sgn = lambda x: np.where(np.isfinite(x), np.sign(x), 0.0)  # noqa: E731
COND0 = {"all": np.ones(N, bool), "VIX<15": vix < 15, "VIX15-20": (vix >= 15) & (vix < 20), "VIX20-25": (vix >= 20) & (vix < 25), "VIX>=25": vix >= 25,
         "above200": ctx["above200"] == 1, "below200": ctx["above200"] == 0, "prev day < -1%": ctx["prev_ret"] < -0.01, "prev day > +1%": ctx["prev_ret"] > 0.01,
         "Monday (Sun night)": ctx["wd"] == 0}
specs, drift = [], {}
for en, k in ENTRIES.items():
    pk = PX[:, k]
    since = (pk / ctx["es1600"] - 1) if k == 0 else (pk / PX[:, 0] - 1)
    last60 = pk / PX[:, k - 60] - 1 if k >= 60 else np.full(N, np.nan)
    lev = np.where(pk > ctx["rth_hi"], 1.0, np.where(pk < ctx["rth_lo"], -1.0, 0.0))
    trig = {"N1": sgn(since), "N3": sgn(last60), "N5": sgn(ctx["prev_ret"]), "N7": sgn(ctx["last30"]), "N9": lev}
    for t_ in list(trig):
        trig["N" + str(int(t_[1:]) + 1)] = -trig[t_]
    trig["N11"] = np.ones(N)
    conds = dict(COND0)
    if k > 0:
        rel = NR[:, k] / NRavg[:, k]; conds["active night"] = rel > 1.0; conds["quiet night"] = rel < 0.5
    for hn, h in HOLDS.items():
        e = 915 if h is None else k + h
        if e > 929 or e <= k:
            continue
        r = (PX[:, e] / pk - 1) * 1e4
        drift[f"{en} {hn}"] = {p: round(float(np.nanmean(r[m])), 2) for p, m in PER.items()}
        for tg, s in trig.items():
            for cn, cm in conds.items():
                act = (s != 0) & cm & np.isfinite(r)
                if act.sum() < 40:
                    continue
                specs.append((f"{en} {hn} {tg} [{cn}]", np.where(act, s * r - COST, np.nan), s, cm, r))
P("nights", N, "specialists", len(specs))


def stats(x, m):
    v = x[m & np.isfinite(x)]
    if len(v) < 40:
        return None
    sd = v.std(ddof=1); return dict(n=int(len(v)), mean=float(v.mean()), t=float(v.mean() / sd * np.sqrt(len(v))) if sd > 0 else 0.0, hit=float((v > 0).mean()))


def select(get_x):
    f_, c_ = [], []
    for q, sp in enumerate(specs):
        x = get_x(q, sp); a = stats(x, PER["find"])
        if a and a["mean"] > 0 and a["t"] >= 2.0:
            f_.append(q); c = stats(x, PER["confirm"])
            if c and c["mean"] > 0 and c["t"] >= 1.0:
                c_.append(q)
    return f_, c_


found, conf = select(lambda q, sp: sp[1])
P(f"real: found {len(found)}, confirmed {len(conf)}")
rng = np.random.default_rng(41); PL = []; pidx = {p: np.where(m)[0] for p, m in PER.items()}
for it in range(20):
    perm = np.arange(N)
    for p, ix in pidx.items():
        perm[ix] = ix[(np.arange(len(ix)) + int(rng.integers(1, len(ix)))) % len(ix)]
    def gx(q, sp, perm=perm):
        s_ = sp[2][perm]; act = (s_ != 0) & sp[3] & np.isfinite(sp[4]); return np.where(act, s_ * sp[4] - COST, np.nan)
    PL.append(len(select(gx)[1])); P("placebo", it, PL[-1])
P(f"confirmed real {len(conf)} vs placebo mean {np.mean(PL):.1f}, 95th {np.percentile(PL, 95):.1f}")
daily = lambda q: np.nan_to_num(specs[q][1], nan=0.0)  # noqa: E731
ranked = sorted(conf, key=lambda q: -(stats(specs[q][1], PER["find"])["t"] + stats(specs[q][1], PER["confirm"])["t"]))
m23 = PER["find"] | PER["confirm"]; book = []
for q in ranked:
    if len(book) >= 15:
        break
    if all(abs(np.corrcoef(daily(q)[m23], daily(z)[m23])[0, 1]) <= 0.5 for z in book):
        book.append(q)
OUTJ = dict(nights=N, n_specialists=len(specs), found=len(found), confirmed=len(conf), placebo=PL, drift_gross_bp=drift, book=[], read={})
for q in book:
    f_, c_, r_ = stats(specs[q][1], PER["find"]), stats(specs[q][1], PER["confirm"]), stats(specs[q][1], PER["read"])
    OUTJ["book"].append(dict(name=specs[q][0], find=f_, confirm=c_, read=r_))
    P(f"  BOOK {specs[q][0]:45s} find {f_['n']} {f_['mean']:+.1f} bp t {f_['t']:.1f} | confirm {c_['n']} {c_['mean']:+.1f} t {c_['t']:.1f} | 2024-25 " +
      (f"{r_['n']} {r_['mean']:+.1f} bp hit {100 * r_['hit']:.0f}%" if r_ else "too few"))
if book:
    BK = np.mean([daily(q) for q in book], axis=0)
    for nm, m in (("find", PER["find"]), ("confirm", PER["confirm"]), ("read 2024-25", PER["read"]), ("2024", yr == "2024"), ("2025", yr == "2025")):
        v = BK[m]; bs = [rng.choice(v, len(v)).mean() for _ in range(2000)]; cum = np.cumsum(v)
        OUTJ["read"][nm] = dict(nights=int(m.sum()), mean_bp=round(float(v.mean()), 3), lo90=round(float(np.percentile(bs, 5)), 3),
                               sharpe=round(float(v.mean() / v.std() * np.sqrt(252)), 2) if v.std() > 0 else 0, max_dd_bp=round(float((cum - np.maximum.accumulate(cum)).min()), 1))
        P("BOOK", nm, OUTJ["read"][nm])
    r = OUTJ["read"]; OUTJ["PASS"] = bool(r["read 2024-25"]["mean_bp"] > 0 and r["read 2024-25"]["lo90"] > 0 and r["2024"]["mean_bp"] > 0 and r["2025"]["mean_bp"] > 0)
    P("BOOK PASS:", OUTJ["PASS"])
P("overnight drift, always long, gross bp (2016-19 / 2020-23 / 2024-25):")
for kk in ("18:00 to09:15", "20:15 to09:15", "00:00 to09:15", "02:00 60m", "02:00 120m", "03:00 60m", "04:00 to09:15", "08:30 to09:15"):
    if kk in drift:
        P(f"  {kk:16s} {drift[kk]}")
json.dump(OUTJ, open(os.path.join(OUT, "night_book_v1.json"), "w"), indent=1); P("done")
