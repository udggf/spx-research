"""Pre-registered early check at 50 Playback charts (PLAN_2026-11-29 amendment 30 Nov): do his entries beat random minutes on the same
charts? Fixed exit E2_15 (SPY move), day-block circular-shift null within each chart's watched window, sides kept. Totals only, local."""
import json, glob, math, numpy as np, pandas as pd
G = {"np": np, "math": math, "pd": pd}
s2 = open("ag_midline_test_v1.py", encoding="utf8").read()
exec(s2.split("def norm_cdf")[1].split("def build_tf_midline_table")[0].replace("(z):", "def norm_cdf(z):", 1), G)
K = json.load(open("../paper_bots/playback_key_LOCAL_ONLY.json"))
spy = pd.read_parquet("ag_colab_chart_encoder_v1/upload_to_colab/spy_1m_clean_2016_2026.parquet")
charts = []
for f in glob.glob("playback_db_LOCAL_ONLY/data/users/me/p*.json"):
    r = json.load(open(f, encoding="utf8")); r = r.get("data", r)
    if r.get("excluded") or r["mid"] == "p008" or r.get("watched", 0) < 15: continue
    tr = [x for x in r.get("trades", []) if not x.get("excluded") and not x.get("practice") and x["exit_m"] != x["m"]]
    charts.append(dict(mid=r["mid"], date=K[r["mid"]]["date"], t0=int(r["t0"]), end=int(r["t0"]) + int(r["watched"]), tr=tr))
days = sorted({c["date"] for c in charts}); sim = G["FastMarketSimulator"](spy[spy.date.isin(set(days) | set(spy.date.unique()[:0]))] if False else spy)
def ret(d, t, s, cap=15): return sim.signed_ret(d, t, s, sim.e2_exit_min(d, t, s, cap=cap))
rows = [(c["date"], int(x["m"]), int(x["side"]), float(x["move"])) for c in charts for x in c["tr"] if x["m"] < 945]
obs = np.array([ret(d, t, s) for d, t, s, _ in rows]); own = np.array([mv for *_, mv in rows])
print(f"charts used {len(charts)} | entries {len(rows)} (calls {sum(1 for r in rows if r[2]>0)}) | E2_15 mean {np.nanmean(obs):+.4f}% win {(obs>0).mean():.0%} | your own exits {own.mean():+.4f}%")
rng = np.random.default_rng(20261130); null = []
for _ in range(2000):
    v = []
    for c in charts:
        ent = [(int(x["m"]), int(x["side"])) for x in c["tr"] if x["m"] < 945]
        if not ent: continue
        lo, hi = c["t0"] + 1, min(c["end"], 944); W = hi - lo + 1
        if W < 5: continue
        k = int(rng.integers(0, W))
        v += [ret(c["date"], lo + ((m - lo + k) % W), s) for m, s in ent]
    null.append(np.nanmean(v))
null = np.array(null); p = (null >= np.nanmean(obs)).mean()
print(f"shifted-timing null mean {null.mean():+.4f}% sd {null.std():.4f} -> one-sided p = {p:.3f}  ({'PASS: playback captures timing' if p <= 0.2 else 'STOP AND RETHINK (p > 0.2)'})")
# 2-failed-calls rule count
n3 = 0; m3 = []
for c in charts:
    fails = 0
    for x in sorted(c["tr"], key=lambda x: x["m"]):
        if x["side"] > 0:
            if fails >= 2: n3 += 1; m3.append(x["move"])
            fails = fails + 1 if x["move"] < 0 else 0
print(f"3rd+ call after 2 failed calls: {n3} times" + (f", avg SPY {np.mean(m3):+.3f}%" if m3 else ""))
# Extra (descriptive, not pre-registered): his own holds - shift entry, keep each trade's hold length and side
def mv(d, t, s, h): return sim.signed_ret(d, t, s, min(t + h, 959))
obs2 = np.nanmean([mv(c["date"], int(x["m"]), int(x["side"]), int(x["exit_m"]) - int(x["m"])) for c in charts for x in c["tr"]])
null2 = []
for _ in range(2000):
    v = []
    for c in charts:
        lo, hi = c["t0"] + 1, min(c["end"], 958); W = hi - lo + 1
        if W < 5 or not c["tr"]: continue
        k = int(rng.integers(0, W))
        v += [mv(c["date"], lo + ((int(x["m"]) - lo + k) % W), int(x["side"]), int(x["exit_m"]) - int(x["m"])) for x in c["tr"]]
    null2.append(np.nanmean(v))
null2 = np.array(null2); print(f"[extra] your entries + your hold lengths {obs2:+.4f}% vs shifted timing {null2.mean():+.4f}% -> p = {(null2>=obs2).mean():.3f}")
