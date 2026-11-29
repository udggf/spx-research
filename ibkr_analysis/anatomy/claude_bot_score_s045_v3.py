"""FROZEN scorer for Claude's bot v3 on SPX desk s045-s079 (PREREG_2026-11-28_bot-v3-owner-reads_v1.md). Run ONLY after all 35 are answered.
Bot: FROZEN_2026-11-28_bot-v3.json (22 inputs from v3(), 0.5 kNN k=5 + 0.5 balanced logistic L2 1.5, trained on 90 unedited + TB 30)."""
import os, sys, json
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); IB = os.path.dirname(AN); sys.path.insert(0, AN)
exec(open(os.path.join(AN, "bot_v3_owner_reads_v1.py"), encoding="utf8").read().split('if __name__ == "__main__":')[0])     # v3()
au = open(os.path.join(AN, "audit_ag_task3_v1.py"), encoding="utf8").read()
exec("def knnP(" + au.split("def knnP(")[1].split("\n\n\ndef hybrid_nested(")[0])
FZ = json.load(open(os.path.join(AN, "FROZEN_2026-11-28_bot-v3.json"))); Xf, yf = np.array(FZ["train_X"]), np.array(FZ["train_y"])
KS = json.load(open(os.path.join(IB, "paper_bots", "spx_desk_key_LOCAL_ONLY.json"))); CL = ["buy", "hold", "sell"]
ans = {}
for i in range(45, 80):
    f = os.path.join(AN, "spx_desk_answers", "data", "users", "me", f"s{i:03d}.json")
    if os.path.exists(f): j = json.load(open(f, encoding="utf8")); ans[f"s{i:03d}"] = j.get("data", j)
if len(ans) < 35: print(f"HOLD: only {len(ans)}/35 answered; not scoring."); sys.exit()
ids = sorted(ans); X = np.nan_to_num(np.array([v3(KS[m]["date"], KS[m]["t"]) for m in ids], float))
bot = (0.5 * knnP(Xf, yf, X, 5) + 0.5 * logP(Xf, yf, X, 1.5, it=500)).argmax(1); his = np.array([CL.index(ans[m]["dir"]) for m in ids])
both = (bot != 1) & (his != 1)
print(f"CLAUDE BOT v3 on 35 fresh moments: exact {np.mean(bot == his):.1%} | kappa {kap(his, bot):+.3f} (bar +0.338) | bot {np.bincount(bot, minlength=3).tolist()} | "
      f"his {np.bincount(his, minlength=3).tolist()} | same side where both trade {np.mean(bot[both] == his[both]):.0%} ({int(both.sum())})")
exec("QR = pd.read_parquet" + open(os.path.join(AN, "bot_rerun_clarif5_7_v1.py"), encoding="utf8").read().split("QR = pd.read_parquet")[1].split("# ---- Tests 1 and 2: his calls")[0])
exec("def e2_exit(" + au.split("def e2_exit(")[1].split("\n\n\nrows = []")[0])
res = []
for m, b in zip(ids, bot):
    if b == 1: continue
    sgn = 1 if b == 0 else -1; d, t = KS[m]["date"], KS[m]["t"]; sC, sP = opt_series(m, t, "C"), opt_series(m, t, "P")
    if sC is None or sP is None: continue
    s = sC if sgn > 0 else sP
    res.append(dict(f60=ret(s, t, t + 61), e2=ret(s, t, e2_exit(d, t, sgn)), c=ret(sC, t, e2_exit(d, t, 1)), p=ret(sP, t, e2_exit(d, t, -1))))
R = pd.DataFrame(res)
if len(R):
    g = np.random.default_rng(20261128); rnd = np.array([np.where(g.random(len(R)) < 0.5, R.c, R.p).mean() for _ in range(10000)])
    tr = lambda a: np.sort(np.asarray(a))[2:-2].mean() if len(a) > 4 else np.nan
    print(f"   money ({len(R)} trades): fixed 60 {R.f60.mean():+.2f} (trim {tr(R.f60):+.2f}) | E2 {R.e2.mean():+.2f} (trim {tr(R.e2):+.2f}) | "
          f"random-direction (E2) 95th {np.percentile(rnd, 95):+.2f} | E2 beats {np.mean(rnd < R.e2.mean()):.0%} of random")
