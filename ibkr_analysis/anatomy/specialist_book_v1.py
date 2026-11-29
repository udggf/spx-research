"""Specialist book, round 1 (PREREG_2026-11-26_specialist-book_v1.md).
train2: nice -n 10 ~/mm/venv/bin/python -I -W ignore specialist_book_v1.py ~/mm/in/lockbox_build ~/fwdB/data/VIX_History.csv <overnight features parquet> <out dir>"""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ta_time_rules_lib import rsi14, ema_stack  # noqa: E402

BD, VXF, ONF, OUT = sys.argv[1:5]; os.makedirs(OUT, exist_ok=True)
P = lambda *a: print(*a, flush=True)  # noqa: E731
YEARS = [str(y) for y in range(2016, 2026)]
EARLY = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03"}
COST = float(os.environ.get("SPEC_COST_BP", "1.0"))          # 1 bp round trip (plan); SPEC_COST_BP=0 only for the descriptive gross view
b = pd.concat([pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_close", "B_high", "B_low"]) for y in YEARS], ignore_index=True)
b["date"] = b.date.astype(str).str[:10]; b["minute"] = b.minute.astype(int)
alld = sorted(b.date.unique()); dord = {d: i for i, d in enumerate(alld)}; NA = len(alld)
M = {}
inn = (b.minute >= 570) & (b.minute <= 959); di = b.date.map(dord).values
for c in ("B_close", "B_high", "B_low"):
    g = np.full((NA, 390), np.nan); g[di[inn], b.minute.values[inn] - 570] = b[c].values[inn]; M[c] = pd.DataFrame(g.T).ffill().bfill().values.T
CA, HA, LA = M["B_close"], M["B_high"], M["B_low"]
dcA = CA[:, 389]; e200A = pd.Series(dcA).ewm(span=200, adjust=False).mean().values
E15 = np.arange(14, 390, 15); S15A = ema_stack(CA[:, E15].ravel()); R15A = rsi14(CA[:, E15].ravel())
V = pd.read_csv(VXF); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); vx = V.set_index("date").CLOSE
vdA = pd.Series([vx.get(d, np.nan) for d in alld]).ffill().values
ONX = pd.read_parquet(ONF).set_index("date")
# keep full days from 2016-07-01 with a previous day
keep = [i for i, d in enumerate(alld) if d >= "2016-07-01" and d not in EARLY and i >= 1]
days = [alld[i] for i in keep]; ND = len(days); I = np.array(keep)
C, H, L = CA[I], HA[I], LA[I]
pc, ph, pl = dcA[I - 1], HA[I - 1].max(1), LA[I - 1].min(1); vix = vdA[I - 1]; up200 = dcA[I - 1] > e200A[I - 1]
gap = C[:, 0] / pc - 1; pre = np.array([ONX.PRE.get(d, np.nan) if d in ONX.index else np.nan for d in days])
wd = pd.to_datetime(pd.Series(days)).dt.weekday.values; yr = np.array([d[:4] for d in days])
PER = {"find": yr <= "2019", "confirm": (yr >= "2020") & (yr <= "2023"), "read": yr >= "2024"}
orh, orl = H[:, :30].max(1), L[:, :30].min(1)
TIMES = {"09:31": 1, "10:00": 30, "10:30": 60, "11:00": 90, "12:00": 150, "13:00": 210, "14:00": 270, "15:00": 330, "15:30": 360}
HOLDS = {"15m": 15, "30m": 30, "60m": 60, "close": None}
sgn = lambda x: np.where(np.isfinite(x), np.sign(x), 0.0)  # noqa: E731
CONDS0 = {"all": np.ones(ND, bool), "VIX<15": vix < 15, "VIX15-20": (vix >= 15) & (vix < 20), "VIX20-25": (vix >= 20) & (vix < 25), "VIX>=25": vix >= 25,
          "above200": up200, "below200": ~up200, "Monday": wd == 0, "Friday": wd == 4, "gap up": gap > 0.003, "gap down": gap < -0.003, "|PRE|>=10": np.abs(np.nan_to_num(pre)) >= 10}
specs = []   # (name, time, hold, trigger, cond, daily net bp array with NaN = no trade)
for tn, j in TIMES.items():
    k15 = np.arange(ND) * 0 + np.searchsorted(E15, j, side="right") - 1; f15 = I * 26 + k15
    stk, rsi = S15A[f15], R15A[f15]
    since = gap if j == 1 else C[:, j] / C[:, 1] - 1
    last30 = C[:, j] / C[:, j - 30] - 1 if j >= 30 else np.full(ND, np.nan)
    seg = C[:, 1:j + 1]; tot = np.abs(np.diff(seg, axis=1)).sum(1) if j > 1 else np.zeros(ND)
    er = np.where(tot > 0, np.abs(seg[:, -1] - seg[:, 0]) / np.where(tot > 0, tot, 1), np.nan) if j > 1 else np.full(ND, np.nan)
    cut = np.nanquantile(er[PER["find"]], 2 / 3) if j >= 30 else np.inf
    conds = dict(CONDS0); conds["trending"] = (er >= cut) if j >= 30 else np.zeros(ND, bool)
    trig = {"M1": sgn(since), "L1": sgn(last30), "E1": np.where(np.abs(stk) == 4, np.sign(stk), 0.0), "X1": np.where(rsi < 30, 1.0, np.where(rsi > 70, -1.0, 0.0)),
            "O1": np.where(C[:, j] > orh, 1.0, np.where(C[:, j] < orl, -1.0, 0.0)) if j >= 30 else np.zeros(ND),
            "P1": np.where(C[:, j] > ph, 1.0, np.where(C[:, j] < pl, -1.0, 0.0)), "G1": np.where(np.abs(gap) >= 0.003, -np.sign(gap), 0.0),
            "S1": np.where(np.abs(np.nan_to_num(pre)) >= 10, np.sign(np.nan_to_num(pre)), 0.0), "A1": np.ones(ND)}
    for k in ("M1", "L1", "E1", "X1", "O1", "P1"):
        trig[k[0] + "2"] = -trig[k]
    for hn, h in HOLDS.items():
        ex = 385 if h is None else j + h
        if ex > 385 or ex <= j:
            continue
        r = (C[:, ex] / C[:, j] - 1) * 1e4
        for tg, s in trig.items():
            for cn, cm in conds.items():
                act = (s != 0) & cm & np.isfinite(r)
                if act.sum() < 40:
                    continue
                specs.append((f"{tn} {hn} {tg} [{cn}]", tn, hn, tg, cn, np.where(act, s * r - COST, np.nan), s, cm, r))
P("days", ND, "specialists", len(specs))


def stats(x, m):
    v = x[m & np.isfinite(x)]
    if len(v) < 40:
        return None
    sd = v.std(ddof=1); return dict(n=len(v), mean=float(v.mean()), t=float(v.mean() / sd * np.sqrt(len(v))) if sd > 0 else 0.0, hit=float((v > 0).mean()))


def select(get_x):
    found, conf = [], []
    for k, sp in enumerate(specs):
        x = get_x(k, sp); a = stats(x, PER["find"])
        if a and a["mean"] > 0 and a["t"] >= 2.0:
            found.append(k); c = stats(x, PER["confirm"])
            if c and c["mean"] > 0 and c["t"] >= 1.0:
                conf.append(k)
    return found, conf


found, conf = select(lambda k, sp: sp[5])
P(f"real: found {len(found)}, confirmed {len(conf)} ({100 * len(conf) / max(len(found), 1):.1f}%)")
# placebo: each day's trigger side replaced by the side of a random other day in the same period
rng = np.random.default_rng(31); PL = []
pidx = {p: np.where(m)[0] for p, m in PER.items()}
for it in range(20):
    perm = np.arange(ND)
    for p, ix in pidx.items():
        perm[ix] = ix[(np.arange(len(ix)) + int(rng.integers(1, len(ix)))) % len(ix)]
    def gx(k, sp, perm=perm):
        s_ = sp[6][perm]; act = (s_ != 0) & sp[7] & np.isfinite(sp[8]); return np.where(act, s_ * sp[8] - COST, np.nan)
    f_, c_ = select(gx); PL.append((len(f_), len(c_))); P("placebo", it, PL[-1])
pc_ = [c for _, c in PL]
P(f"confirmed real {len(conf)} vs placebo mean {np.mean(pc_):.1f}, 95th {np.percentile(pc_, 95):.1f}")
# book
def daily(k):
    return np.nan_to_num(specs[k][5], nan=0.0)
ranked = sorted(conf, key=lambda k: -(stats(specs[k][5], PER["find"])["t"] + stats(specs[k][5], PER["confirm"])["t"]))
book = []
m23 = PER["find"] | PER["confirm"]
for k in ranked:
    if len(book) >= 15:
        break
    x = daily(k)[m23]
    if all(abs(np.corrcoef(x, daily(q)[m23])[0, 1]) <= 0.5 for q in book):
        book.append(k)
OUTJ = dict(n_specialists=len(specs), found=len(found), confirmed=len(conf), placebo=PL, book=[], read={})
for k in book:
    sp = specs[k]; f_, c_, r_ = stats(sp[5], PER["find"]), stats(sp[5], PER["confirm"]), stats(sp[5], PER["read"]) if stats(sp[5], PER["read"]) else None
    OUTJ["book"].append(dict(name=sp[0], find=f_, confirm=c_, read=r_))
    P(f"  BOOK {sp[0]:40s} find {f_['n']} tr {f_['mean']:+.1f} bp t {f_['t']:.1f} | confirm {c_['n']} {c_['mean']:+.1f} t {c_['t']:.1f} | "
      f"2024-25 " + (f"{r_['n']} {r_['mean']:+.1f} bp hit {100 * r_['hit']:.0f}%" if r_ else "too few"))
if book:
    BK = np.mean([daily(k) for k in book], axis=0)
    for nm, m in (("find", PER["find"]), ("confirm", PER["confirm"]), ("read 2024-25", PER["read"]), ("2024", yr == "2024"), ("2025", yr == "2025")):
        v = BK[m]; bs = [rng.choice(v, len(v)).mean() for _ in range(2000)]; cum = np.cumsum(v); dd = float((cum - np.maximum.accumulate(cum)).min())
        OUTJ["read"][nm] = dict(days=int(m.sum()), mean_bp_day=round(float(v.mean()), 3), lo90=round(float(np.percentile(bs, 5)), 3), sharpe=round(float(v.mean() / v.std() * np.sqrt(252)) if v.std() > 0 else 0, 2),
                               active_days=int((v != 0).sum()), win_days=round(float((v[v != 0] > 0).mean()), 3) if (v != 0).any() else None, max_dd_bp=round(dd, 1))
        P("BOOK", nm, OUTJ["read"][nm])
    r = OUTJ["read"]; OUTJ["PASS"] = bool(r["read 2024-25"]["mean_bp_day"] > 0 and r["read 2024-25"]["lo90"] > 0 and r["2024"]["mean_bp_day"] > 0 and r["2025"]["mean_bp_day"] > 0)
    P("BOOK PASS:", OUTJ["PASS"])
json.dump(OUTJ, open(os.path.join(OUT, "specialist_book_v1.json"), "w"), indent=1); P("done")
