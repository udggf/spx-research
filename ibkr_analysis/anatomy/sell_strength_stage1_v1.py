"""Selling strength, Stage 1: 10 signals x 3 exits on SPY's dividend-adjusted daily prices (PREREG_2026-11-26_sell-strength_v1.md). Laptop.
py -3.14 -I -X utf8 sell_strength_stage1_v1.py <anatomy dir>"""
import json, os, sys
import numpy as np, pandas as pd

A = sys.argv[1]; OUT = os.path.join(A, "optB_out_v1", "sell_strength"); os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "stage1.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


src = open(os.path.join(A, "optB_gemini_dip_filter_v1.py"), encoding="utf-8").read().split("LINES = (")[0]
argv0 = sys.argv; sys.argv = ["x", A]; G = {}; exec(compile(src, "gemini_prep", "exec"), G); sys.argv = argv0
d, c, ac, ao, B0, cum, sma5, sma200, rtr, REJ, shift = (G[k] for k in ("d", "c", "ac", "ao", "B0", "cum", "sma5", "sma200", "rtr", "REJ", "shift"))
n = len(d); COMM = 0.009
V = pd.read_csv(r"D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv"); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
vix = pd.Series(V.CLOSE.values, index=V.date).reindex(d).values
s = pd.Series(ac); sd20 = shift(pd.Series(rtr).rolling(20).std().values, 1); bbu = (s.rolling(20).mean() + 2 * s.rolling(20).std(ddof=0)).values
r5 = ac / shift(ac, 5) - 1; hi20 = ac >= s.rolling(20).max().values
below, above = B0(np.isfinite(sma200) & (ac < sma200)), B0(np.isfinite(sma200) & (ac > sma200))
SIG = {"S1 rally fade below 200d": B0(below & (cum > 165)), "S2 overbought above 200d": B0(above & (cum > 165)), "S3 VIX30+ and up 2%": B0((vix >= 30) & (rtr >= 0.02)),
       "S4 RS>165 and VIX30+": B0((cum > 165) & (vix >= 30)), "S5 deep-rally below 200d": B0(below & ((ac > bbu) | (rtr >= 1.5 * sd20))), "S6 five-day +5%": B0(r5 >= 0.05),
       "S7 RS>165 and VIX<13": B0((cum > 165) & (vix < 13)), "S8 20-day high below 200d": B0(below & hi20), "S9 up 2% above 200d": B0(above & (rtr >= 0.02)),
       "S10 EMA20/60 rejection below 200d": B0(below & (REJ[20] | REJ[60]))}
exb5 = B0(ac < sma5)


def runs(mask, exit_kind):
    """one position at a time; returns list of (entry index, exit index)"""
    T = []; t = 0
    while t < n - 1:
        if mask[t] and d[t] >= "1994-01-03":
            if exit_kind == "E2":
                k = next((j for j in range(t + 1, n) if exb5[j]), None)
            else:
                k = t + 5 if t + 5 < n else None
            if k is None:
                break
            T.append((t, k)); t = k + 1 if exit_kind == "E3" else k                 # E2: BG's convention, a new entry may start on the exit day
            if exit_kind == "E2" and t < n and mask[t]:
                pass
            continue
        t += 1
    return T


def bg_trades(mask):
    """BG's own loop (exit checked before entry each day) to reproduce F1 / P1 exactly"""
    pos, T = None, []
    for t in range(n):
        done = False
        if pos is not None and t > pos and exb5[t]:
            T.append((pos, t)); pos = None; done = True
        if pos is None and not done and mask[t] and d[t] >= "1994-01-03":
            pos = t
    return T


rng = np.random.default_rng(26); PER = {"1994-2015": ("1994-01-01", "2015-12-31"), "2016-2023": ("2016-01-01", "2023-12-31"), "2024-2026": ("2024-01-01", "2026-12-31")}
RES = {}; CAND = []
chk = [(i, k) for i, k in bg_trades(SIG["S1 rally fade below 200d"]) if "2016-01-04" <= d[i] <= "2023-12-29"]
P(f"CHECK: S1 / E2 on 2016-23 = {len(chk)} trades (Playbook F / BG: 25)")
for nm, m in SIG.items():
    for ex in ("E1", "E2", "E3"):
        if ex == "E1":
            idx = [t for t in range(n - 1) if m[t] and d[t] >= "1994-01-03"]
            R = pd.DataFrame(dict(day=[d[t] for t in idx], r=[-(ac[t + 1] / ao[t + 1] - 1) - COMM / c[t + 1] for t in idx], days=1))
        else:
            TT = bg_trades(m) if ex == "E2" else runs(m, "E3")
            R = pd.DataFrame(dict(day=[d[i] for i, k in TT], r=[-(ac[k] / ac[i] - 1) - COMM / c[i] for i, k in TT], days=[k - i for i, k in TT]))
        row = {}; line = f"{nm:36s} {ex}:"
        for lab, (a, b) in PER.items():
            x = R[(R.day >= a) & (R.day <= b)].r.values
            row[lab] = dict(n=int(len(x)), mean=round(1e2 * float(x.mean()), 3) if len(x) else None, win=round(1e2 * float((x > 0).mean()), 0) if len(x) else None)
            line += f" | {lab} n {len(x):4d} " + (f"{1e2 * x.mean():+6.2f}% win {1e2 * (x > 0).mean():3.0f}%" if len(x) else "-")
        x = R[(R.day >= "1994-01-01") & (R.day <= "2023-12-31")].r.values
        lb = float(np.percentile(x[rng.integers(0, len(x), (20000, len(x)))].mean(1), 0.17)) if len(x) >= 5 else np.nan
        a_, b_ = row["1994-2015"], row["2016-2023"]
        cand = bool(a_["mean"] is not None and b_["mean"] is not None and a_["mean"] > 0 and b_["mean"] > 0 and lb > 0 and b_["n"] >= 15)
        row.update(bound9983=round(1e2 * lb, 3), hold_days=round(float(R.days.mean()), 1) if len(R) else None, candidate=cand); RES[f"{nm}|{ex}"] = row
        P(line + f" | pooled bound99.83 {1e2 * lb:+.3f}% | hold {row['hold_days']} d" + ("  <== CANDIDATE" if cand else ""))
        if cand:
            CAND.append(f"{nm}|{ex}")
        R.to_csv(os.path.join(OUT, f"stage1_{nm.split()[0]}_{ex}.csv"), index=False)
P(f"\nSTAGE-1 CANDIDATES: {CAND if CAND else 'none'}  (S1|E2 goes to Stage 2 regardless)")
json.dump(dict(cells=RES, candidates=CAND), open(os.path.join(OUT, "stage1_result.json"), "w"), indent=1); P("done")
