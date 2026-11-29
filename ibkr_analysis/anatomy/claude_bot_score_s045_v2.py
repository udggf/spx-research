"""FROZEN scorer for Claude's bot v2 on SPX desk s045-s079 (FREEZE_2026-11-28_claude-bot-v2-s045.md). Run ONLY after the owner has answered
s045-s079 and the answers are saved under spx_desk_answers\\data\\users\\me\\. Nothing here may be changed after the freeze.
Bot: FROZEN_2026-11-28_bot-v2.json (34 inputs, balanced logistic on all his Buy / Sell calls, wait when |P(buy) - 0.5| < 0.05)."""
import os, sys, json, glob
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); IB = os.path.dirname(AN); sys.path.insert(0, AN)
bv = open(os.path.join(AN, "bot_v2_wait_balance_v1.py"), encoding="utf8").read()
exec(bv.split("# ---- training pool")[0])                                     # feats(d, t) exactly as frozen
FZ = json.load(open(os.path.join(AN, "FROZEN_2026-11-28_bot-v2.json")))
KS = json.load(open(os.path.join(IB, "paper_bots", "spx_desk_key_LOCAL_ONLY.json")))
CL = ["buy", "hold", "sell"]
ans = {}
for i in range(45, 80):
    f = os.path.join(AN, "spx_desk_answers", "data", "users", "me", f"s{i:03d}.json")
    if os.path.exists(f):
        j = json.load(open(f, encoding="utf8")); ans[f"s{i:03d}"] = j.get("data", j)
if len(ans) < 35: print(f"only {len(ans)} of 35 answered; scoring what exists (final score needs all 35)")
ids = sorted(ans); X = np.array([feats(KS[m]["date"], KS[m]["t"]) for m in ids], float); X = np.nan_to_num(X, posinf=10, neginf=-10)
pb = 1 / (1 + np.exp(-(((X - np.array(FZ["mean"])) / np.array(FZ["sd"])) @ np.array(FZ["weights"]) + FZ["intercept"])))
bot = np.where(np.abs(pb - 0.5) < FZ["wait_margin"], 1, np.where(pb >= 0.5, 0, 2)); his = np.array([CL.index(ans[m]["dir"]) for m in ids])
po = np.mean(bot == his); pe = sum(np.mean(bot == k) * np.mean(his == k) for k in range(3)); kappa = (po - pe) / (1 - pe)
both = (bot != 1) & (his != 1)
print(f"CLAUDE BOT v2 on {len(ids)} fresh moments: exact {po:.1%} | kappa {kappa:+.3f} (bar +0.338) | bot calls {np.bincount(bot, minlength=3).tolist()} | "
      f"his {np.bincount(his, minlength=3).tolist()} | same side where both trade {np.mean(bot[both] == his[both]):.0%} ({int(both.sum())})")
# money: real SPXW quotes, NaN bid = $0, fixed 60 and the E2 other-timeframe exit (same pricer as audit_ag_task3_v1.py)
au = open(os.path.join(AN, "audit_ag_task3_v1.py"), encoding="utf8").read()
exec("QR = pd.read_parquet" + open(os.path.join(AN, "bot_rerun_clarif5_7_v1.py"), encoding="utf8").read().split("QR = pd.read_parquet")[1].split("# ---- Tests 1 and 2: his calls")[0])
exec("def e2_exit(" + au.split("def e2_exit(")[1].split("\n\n\nrows = []")[0])
res = []
for m, b in zip(ids, bot):
    if b == 1: continue
    sgn = 1 if b == 0 else -1; d, t = KS[m]["date"], KS[m]["t"]; s = opt_series(m, t, "C" if sgn > 0 else "P")
    sC, sP = opt_series(m, t, "C"), opt_series(m, t, "P")
    if s is None or sC is None or sP is None: continue
    res.append(dict(id=m, f60=ret(s, t, t + 61), e2=ret(s, t, e2_exit(d, t, sgn)), c60=ret(sC, t, t + 61), p60=ret(sP, t, t + 61)))
R = pd.DataFrame(res)
if len(R):
    g = np.random.default_rng(20261128); rnd = np.array([np.where(g.random(len(R)) < 0.5, R.c60, R.p60).mean() for _ in range(10000)])
    tr = lambda a: np.sort(np.asarray(a))[2:-2].mean() if len(a) > 4 else np.nan
    print(f"   money ({len(R)} trades, % of premium): fixed 60 {R.f60.mean():+.2f} (trim {tr(R.f60):+.2f}) | E2 {R.e2.mean():+.2f} (trim {tr(R.e2):+.2f}) | "
          f"random-direction 95th {np.percentile(rnd, 95):+.2f} | fixed 60 beats {np.mean(rnd < R.f60.mean()):.0%} of random")
