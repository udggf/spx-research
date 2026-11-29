"""Specialist book round 3: one run (PREREG_2026-11-26_specialist-book-r3_v1.md). Reading as round 2 (specialist_book_r2_v1.py).
usage: python -I -W ignore r3_run.py <out dir>   (R3_BD / R3_VIX / R3_ES / R3_ON env paths; modules r3_fisher, r3_williams, r3_carter, r3_papers beside this file)"""
import os, sys, json, importlib
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r3_framework import Frame

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "r3_run.log"), "w")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


F = Frame(); yr = F.yr; ND = F.ND
import r3_framework
# Amendment 1.4: skip trades entered on a day whose real previous session was an early close (removed by the framework, so "yesterday" is wrong)
AFTER_EARLY = {k for k, d in enumerate(F.days) if k > 0 and any(F.days[k - 1] < e < d for e in r3_framework.EARLY)}
P(f"days after an early close skipped: {len(AFTER_EARLY)}")
T, SRC = {}, {}
for mod in ("r3_fisher", "r3_williams", "r3_carter", "r3_papers"):
    out = importlib.import_module(mod).build(F)
    for nm, tr in out.items():
        tr = [(int(i), float(p)) for i, p in tr if np.isfinite(p) and int(i) not in AFTER_EARLY]
        if tr:
            T[nm] = tr; SRC[nm] = mod
    P(f"{mod}: {len(out)} setups")

PER = {"2016-19": yr <= "2019", "2020-23": (yr >= "2020") & (yr <= "2023"), "2024-25": yr >= "2024"}
P1623 = yr <= "2023"


def st(v):
    v = np.asarray(v, float)
    if len(v) < 5:
        return None
    sd = v.std(ddof=1); return dict(n=int(len(v)), mean=round(float(v.mean()), 2), hit=round(float((v > 0).mean()), 3), t=round(float(v.mean() / sd * np.sqrt(len(v))), 2) if sd > 0 else 0.0)


ARR = {nm: (np.array([i for i, _ in tr]), np.array([p for _, p in tr])) for nm, tr in T.items()}


def passes_arr(ii, pp):
    a = st(pp[PER["2016-19"][ii]]); c = st(pp[PER["2020-23"][ii]]); ab = st(pp[P1623[ii]])
    return bool(a and c and ab and a["mean"] > 0 and c["mean"] > 0 and ab["t"] >= 2), a, c, ab


RES, passed = {}, []
f = lambda s: f"{s['n']:4d} tr {s['mean']:+6.1f} bp hit {100 * s['hit']:.0f}% t {s['t']:+.1f}" if s else "   -"  # noqa: E731
for nm in sorted(T):
    ii, pp = ARR[nm]; ok, a, c, ab = passes_arr(ii, pp); r = st(pp[PER["2024-25"][ii]])
    RES[nm] = dict(source=SRC[nm], passes=ok, p1619=a, p2023=c, p1623=ab, p2425=r, total=len(pp))
    if ok:
        passed.append(nm)
    P(f"{nm[:46]:46s} | 16-19 {f(a)} | 20-23 {f(c)} | 24-25 {f(r)}" + ("   <== PASSES 2016-23" if ok else ""))
rng_ = np.random.default_rng(7); null = []
for _ in range(500):
    k = 0
    for nm, (ii, pp) in ARR.items():
        k += passes_arr(ii, pp * np.where(rng_.random(len(pp)) < 0.5, 1, -1))[0]
    null.append(k)
P(f"setups passing 2016-23: real {len(passed)} of {len(T)} | random sign-flip null mean {np.mean(null):.2f}, 95th {np.percentile(null, 95):.0f}"
  f" | beats luck: {len(passed) > np.percentile(null, 95)}")
for src in ("r3_fisher", "r3_williams", "r3_carter", "r3_papers"):
    nms = [n for n in T if SRC[n] == src]; P(f"  {src}: {sum(RES[n]['passes'] for n in nms)} of {len(nms)} pass")
OUTJ = dict(results=RES, passed=passed, null=null, null95=float(np.percentile(null, 95)))
if passed:
    daily = np.zeros((len(passed), ND))
    for q, nm in enumerate(passed):
        for i, p in T[nm]:
            daily[q, i] += p
    BK = daily.mean(0); OUTJ["book"] = {}
    for nm, m in (("2016-19", PER["2016-19"]), ("2020-23", PER["2020-23"]), ("2024-25", PER["2024-25"]), ("2024", yr == "2024"), ("2025", yr == "2025")):
        v = BK[m]; bs = [rng_.choice(v, len(v)).mean() for _ in range(2000)]; cum = np.cumsum(v)
        OUTJ["book"][nm] = dict(mean_bp_day=round(float(v.mean()), 3), lo90=round(float(np.percentile(bs, 5)), 3), sharpe=round(float(v.mean() / v.std() * np.sqrt(252)), 2) if v.std() > 0 else 0,
                                active=int((v != 0).sum()), max_dd_bp=round(float((cum - np.maximum.accumulate(cum)).min()), 1))
        P("BOOK", nm, OUTJ["book"][nm])
    bk = OUTJ["book"]; OUTJ["PASS"] = bool(bk["2024-25"]["mean_bp_day"] > 0 and bk["2024-25"]["lo90"] > 0 and bk["2024"]["mean_bp_day"] > 0 and bk["2025"]["mean_bp_day"] > 0)
    P("BOOK PASS:", OUTJ["PASS"])
else:
    P("no setup passes 2016-23: no book")
json.dump(OUTJ, open(os.path.join(OUT, "r3_results.json"), "w"), indent=1)
pd.DataFrame([dict(setup=nm, source=SRC[nm], date=F.days[i], pnl_bp=p) for nm, tr in T.items() for i, p in tr]).to_csv(os.path.join(OUT, "r3_trades.csv"), index=False); P("done")
