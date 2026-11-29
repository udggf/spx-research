"""OPT-B Part AV: the owner's reversal rule (15m top signal) as the dip-buy exit. Confidential rule: laptop only.
py -3.14 -I -X utf8 optB_partAV_reversal_exit_v1.py <anatomy dir> <spy option parquet>"""
import json
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

A, OPT = sys.argv[1], sys.argv[2]; OUTD = os.path.join(A, "optB_out_v1"); CO = 0.007; COMM = 0.009
P = lambda *a: print(*a, flush=True)  # noqa: E731
src = open(os.path.join(A, "optB_partAR_highvix_explore_v1.py"), encoding="utf-8").read().split("RES = {}")[0]
argv0 = sys.argv; sys.argv = ["x", A, "none"]; G = {}; exec(compile(src, "ar", "exec"), G); sys.argv = argv0
d, c, ac, vix, ex5, B0 = G["d"], G["c"], G["ac"], G["vix"], G["ex5"], G["B0"]; GG = G["G"]; cum = G["cum"]
SIGS = {"v1.2": GG["VER"]["v1.2"], "F": B0((cum < 35) & (vix >= 30))}
n = len(d); DI = {x: i for i, x in enumerate(d)}

# ---- 15m top signals (owner's rule, as reversal_0dte_quotes_v1.py) ----
sys.path.insert(0, A)
from context_lib import Panel  # noqa: E402
PAN = Panel(os.path.join(A, "rev0_mm", "in", "spy_1m_2016_2023_panel.parquet"))
B = PAN.bars("15m"); H = PAN.bars("1h"); GC = PAN.G["close"]


def rsi6(x):
    s = pd.Series(x).diff(); u = s.clip(lower=0).ewm(alpha=1 / 6, adjust=False).mean(); dn = (-s.clip(upper=0)).ewm(alpha=1 / 6, adjust=False).mean()
    return (100 * u / (u + dn)).values


cc, hh_, ll_ = B["c"], B["h"], B["l"]; s = pd.Series(cc)
ma, sd = s.rolling(20).mean().values, s.rolling(20).std(ddof=0).values; rsi = rsi6(cc)
hh, ll = pd.Series(hh_).rolling(21).max().values, pd.Series(ll_).rolling(21).min().values
mid = pd.Series(np.where(hh > ll, (cc - ll) / np.where(hh > ll, hh - ll, 1) * 100, 50.0)).ewm(alpha=1 / 5, adjust=False).mean().values
hr_ = rsi6(H["c"]); j = np.searchsorted(H["key"], B["key"], side="right") - 1; hr = np.where(j >= 0, hr_[np.clip(j, 0, None)], np.nan)
doc_bear = (cc > ma + 2 * sd) & (rsi > 80) & (mid > 80); main_bear = doc_bear & (hr > 80)
TOP = {}
for nm, m in (("main", main_bear), ("doc", doc_bear)):
    first = {}
    for k in np.where(m)[0]:
        day = PAN.DAYS[B["day"][k]]
        if day not in first:
            first[day] = (int(B["endm"][k]), float(cc[k]))
    TOP[nm] = first
P(f"days with a 15m top signal 2016-2023: R_main {len(TOP['main'])}, R_doc {len(TOP['doc'])} (of {PAN.D} panel days)")


def exit_k(i, rule):
    k0 = next((k for k in range(i + 1, min(i + 11, n)) if ex5[k]), min(i + 10, n - 1))
    if rule == "X0":
        return k0
    if rule == "X4":
        return min(i + 5, n - 1)
    top = TOP["doc" if rule == "Y3" else "main"]
    cap = k0 if rule == "Y2" else min(i + 5, n - 1)
    for k in range(i + 1, cap + 1):
        if d[k] in top:
            return k
    return cap


def trades(sig, rule):
    t0 = DI.get("2016-01-04", int(np.argmax(d >= "2016-01-04"))); t1 = int(np.where(d <= "2023-12-20")[0][-1]); out = []; busy = -1
    for i in range(t0, t1 + 1):
        if i <= busy or not sig[i] or d[i] not in PAN.di:
            continue
        k = exit_k(i, rule); out.append((i, k)); busy = k
    return out


RULES = ("X0", "X4", "Y1", "Y2", "Y3")
need = set()
for s_, sig in SIGS.items():
    for r in RULES:
        for i, k in trades(sig, r):
            need |= set(d[i:k + 1])
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index(); qd = set(Q.index.get_level_values(0))


def call(i, k):
    if d[i] not in qd:
        return None
    day = Q.loc[d[i]]; exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= 7)
    ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid)]
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - c[i]))])
    if abs(K - c[i]) > 2:
        return None
    a = float(np.atleast_1d(ch.loc[K, "ask"])[0]); kk = k if d[k] <= ex else max(j_ for j_ in range(i + 1, k + 1) if d[j_] <= ex)
    try:
        b = float(np.atleast_1d(Q.loc[(d[kk], ex, K), "bid"])[0])
    except KeyError:
        return None
    return (b - a - 2 * CO) / a if np.isfinite(b) else None


RES = {}
P("\nmean a trade 2016-19 | 2020-23 | all (n): ATM >= 7 d call (win) | SPY shares at the close | [info] shares sold at the top-signal bar")
for s_, sig in SIGS.items():
    for r in RULES:
        T = trades(sig, r); rows = []
        for i, k in T:
            cr = call(i, k); sh = ac[k] / ac[i] - 1 - COMM / c[i]
            tb = TOP["doc" if r == "Y3" else "main"].get(d[k]) if r.startswith("Y") else None
            sb = (tb[1] / c[i] - 1 - COMM / c[i]) if tb else sh                     # unadjusted, few days: dividends ignored
            rows.append(dict(sig=d[i], call=cr, sh=sh, sbar=sb, days=k - i, top=bool(tb)))
        D_ = pd.DataFrame(rows); out = {}
        for nm, a, b in (("2016-19", "2016", "2019-12-31"), ("2020-23", "2020", "2023-12-31"), ("all", "2016", "2023-12-31")):
            h = D_[(D_.sig >= a) & (D_.sig <= b)]; cl = h.call.dropna()
            out[nm] = dict(n=len(h), call=round(float(cl.mean() * 100), 1), win=round(float((cl > 0).mean() * 100)), shares=round(float(h.sh.mean() * 100), 2),
                           sbar=round(float(h.sbar.mean() * 100), 2), days=round(float(h.days.mean()), 1), top_share=round(float(h.top.mean() * 100)))
        RES[f"{s_} {r}"] = out
        P(f"   {s_:4s} {r}: " + " | ".join(f"{nm} call {o['call']:+6.1f}% (w {o['win']}%) shares {o['shares']:+.2f}%" for nm, o in out.items() if nm != "all")
          + f" | all n {out['all']['n']} call {out['all']['call']:+.1f}% shares {out['all']['shares']:+.2f}% held {out['all']['days']} d"
          + (f" | exits on a top signal {out['all']['top_share']}%, shares at the bar {out['all']['sbar']:+.2f}%" if r.startswith("Y") else ""))
P("\nREADING (fixed, v1.2): BETTER = call mean above X0 AND X4 in both halves AND shares mean above both over 2016-2023")
for r in ("Y1", "Y2", "Y3"):
    y, x0, x4 = RES[f"v1.2 {r}"], RES["v1.2 X0"], RES["v1.2 X4"]
    ok = all(y[h]["call"] > x0[h]["call"] and y[h]["call"] > x4[h]["call"] for h in ("2016-19", "2020-23")) and y["all"]["shares"] > max(x0["all"]["shares"], x4["all"]["shares"])
    RES[f"v1.2 {r}"]["better"] = bool(ok); P(f"   {r}: BETTER {ok}")
json.dump(RES, open(os.path.join(OUTD, "optB_partAV_result_v1.json"), "w"), indent=1)
P("done")
