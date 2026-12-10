"""PREREG_2026-12-07_crypto-never-ahead_v1.md: twelve rules against the "never ahead" losses, on the 574 either-model trades (train2 ~/mm/crypto1s).
A = early cut at one checkpoint, B = skip predicted never-ahead, C = confirm then enter. Rules and bar fixed in the prereg before this ran."""
import json
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.metrics import roc_auc_score
from crypto_newrule_wf_v1 import D, fee

# ---- trades, paths and the 23 entry factors (as crypto_realask_loss_factors_v1.py)
T = pd.DataFrame(json.load(open(f"{D}/exit_paths_v1.json")))
X = pd.read_parquet(f"{D}/realask_solxrp_rows_v2.parquet").rename(columns={"p": "p1", "p_m2": "p2"}); P = pd.read_parquet(f"{D}/panel_dev_v1.parquet")
W = pd.read_parquet(f"{D}/wf_s1base_preds.parquet", columns=["coin", "t0", "p"]).rename(columns={"p": "p1"}).merge(
    pd.read_parquet(f"{D}/wf_mech_base_preds.parquet", columns=["coin", "t0", "p_m2"]).rename(columns={"p_m2": "p2"}), on=["coin", "t0"])
RAW = ["H60", "H30", "last5", "late_share", "range60", "r1m", "r5m", "r15m", "r60m", "r240m", "rsi14", "rv60", "vratio", "taker5", "taker15", "x_H60", "x_r5m", "hour", "wday", "move_end"]
F = pd.concat([X[["coin", "t0", "p1", "p2"] + RAW], P[["coin", "t0"] + RAW].merge(W, on=["coin", "t0"])], ignore_index=True)
T = T.merge(F, on=["coin", "t0"], how="left"); assert T.p1.notna().all() and len(T) == 574
s = np.where(T.side == "Up", 1, -1); T["loss"] = 1 - T.win; c1 = np.where(s > 0, T.p1, 1 - T.p1); c2 = np.where(s > 0, T.p2, 1 - T.p2)
vol15 = np.maximum(T.rv60, 0.5) * np.sqrt(14 + 1 / 3)
A = pd.DataFrame({"hs": T.H60 * s, "hs_vol": T.H60 * s / vol15, "hs30": T.H30 * s, "last5": T.last5 * s, "late_share": T.late_share, "range60": T.range60,
                  "r1m": T.r1m * s, "r5m": T.r5m * s, "r15m": T.r15m * s, "r60m": T.r60m * s, "r240m": T.r240m * s, "rsi": (T.rsi14 - 50) * s, "rv60": T.rv60,
                  "vratio": T.vratio, "taker5": (T.taker5 - .5) * s, "taker15": (T.taker15 - .5) * s, "x_hs": T.x_H60 * s, "x_r5m": T.x_r5m * s, "ask": T.ask,
                  "c1": c1, "c2": c2, "edge": np.maximum(c1, c2) - T.ask - fee(T.ask), "gap": c1 - c2})
A = A.fillna(A.median())
T["m"] = [{int(dt // 60): p for dt, p in (path or []) if 60 <= dt < 900} for path in T.path]


def cat(m, loss):
    if not loss: return "won"
    if len(m) < 10: return "no path"
    p12 = next((m[k] for k in (12, 11, 13) if k in m), None)
    if p12 is not None and p12 >= .60: return "late flip"
    if max([v for k, v in m.items() if k <= 11] or [0]) >= .70: return "led, then reversed"
    if max(m.values()) < .60: return "never ahead"
    return "back and forth"


T["cat"] = [cat(m, l) for m, l in zip(T.m, T.loss)]; NA = (T.cat == "never ahead").values
print(f"trades {len(T)}, lost {int(T.loss.sum())}, never-ahead losses {int(NA.sum())} (check: 127)")
cost0 = T.ask + fee(T.ask); HOLD = (T.win / cost0 - 1).values

# ---- B: out-of-sample risk of a never-ahead loss
Z = (A - A.mean()) / A.std(); g = (T.t0 // 86400).values
risk = cross_val_predict(LogisticRegression(C=0.3, max_iter=2000), Z, NA.astype(int), cv=GroupKFold(6), groups=g, method="predict_proba")[:, 1]
print(f"B: predicting a never-ahead loss on days the fit never saw: AUC {roc_auc_score(NA, risk):.3f} (0.50 = a coin)")


def rule_returns(name, adj=0.02):
    """Per-trade return (NaN = no trade) and what the rule did (cut / skipped) per trade."""
    r = HOLD.copy(); acted = np.zeros(len(T), bool); missing = 0
    if name.startswith("A"):
        k, x = {"A1": (2, .40), "A2": (2, .30), "A3": (3, .40), "A4": (3, .30), "A5": (5, .40), "A6": (5, .30)}[name]
        for i, m in enumerate(T.m):
            if k not in m: missing += 1; continue
            if m[k] <= x:
                q = max(m[k] - adj, 0.0); r[i] = (q - fee(q)) / cost0[i] - 1; acted[i] = True
    elif name.startswith("B"):
        cut = np.quantile(risk, .75 if name == "B1" else .50); acted = risk > cut; r[acted] = np.nan
    else:
        k, cap = {"C1": (1, None), "C2": (2, None), "C3": (1, .60), "C4": (2, .60)}[name]
        for i, m in enumerate(T.m):
            if k not in m: missing += 1; r[i] = np.nan; acted[i] = True; continue
            buy = m[k] + adj
            if m[k] < T.ask[i] or buy >= 1 or (cap is not None and buy > cap + 1e-9): r[i] = np.nan; acted[i] = True; continue
            r[i] = T.win[i] / (buy + fee(buy)) - 1
    return r, acted, missing


days = np.arange(T.t0.min() // 86400, T.t0.max() // 86400 + 1); WEEKS = [0, 1795305600, 1795910400, 2e9]


def stats(r):
    d = pd.Series(np.nan_to_num(r), index=T.t0 // 86400).groupby(level=0).sum().reindex(days, fill_value=0.0)
    pw = pd.Series(np.nan_to_num(r), index=T.t0).groupby(level=0).sum().sort_index(); cum = np.r_[0, pw.cumsum().values]
    wk = pd.Series(np.nan_to_num(r)).groupby(pd.cut(T.t0, WEEKS, labels=False)).sum().round(1).tolist()
    return dict(n=int(np.isfinite(r).sum()), total=float(np.nansum(r)), sharpe=float(d.mean() / d.std() * np.sqrt(365)),
                drop=float((np.maximum.accumulate(cum) - cum).max()), worst=float(d.min()), wk=wk, mean=float(np.nanmean(r)))


H = stats(HOLD)
print(f"HOLD: {H['n']} trades, total {H['total']:+.1f}, Sharpe {H['sharpe']:.1f}, worst drop {H['drop']:.1f}, worst day {H['worst']:+.1f}, weeks {H['wk']}, {H['mean']:+.3f} a trade")
best = None
for nm in ["A1", "A2", "A3", "A4", "A5", "A6", "B1", "B2", "C1", "C2", "C3", "C4"]:
    r, acted, miss = rule_returns(nm); S = stats(r); better = sum(a > b for a, b in zip(S["wk"], H["wk"]))
    S4 = stats(rule_returns(nm, adj=0.04)[0]) if not nm.startswith("B") else S
    q = S["sharpe"] >= H["sharpe"] + 1.0 and S["total"] >= 0.9 * H["total"] and better >= 2 and S4["sharpe"] > H["sharpe"]
    na_hit = int((acted & NA).sum()); won_hit = int((acted & (T.win == 1).values).sum())
    print(f"{nm}: trades {S['n']} | total {S['total']:+.1f} ({100 * S['total'] / H['total']:.0f}% of HOLD) | Sharpe {S['sharpe']:.1f} | worst drop {S['drop']:.1f} | "
          f"worst day {S['worst']:+.1f} | weeks {S['wk']} (better in {better}/3) | {S['mean']:+.3f} a trade | acted on {int(acted.sum())}: never-ahead losses {na_hit} of {int(NA.sum())}, "
          f"winners {won_hit} | no price at the minute {miss} | at 4c: total {S4['total']:+.1f} Sharpe {S4['sharpe']:.1f} | {'QUALIFIES' if q else 'no'}")
    if q and (best is None or S["sharpe"] > best[1]): best = (nm, S["sharpe"])
print("BEST QUALIFYING:", best[0] if best else "none")

# descriptive, after the rules: how the never-ahead losses and the winners look at minutes 1 - 5 (price of the bought token against its entry ask)
for k in (1, 2, 3, 5):
    pa = np.array([m.get(k, np.nan) for m in T.m]) - T.ask.values
    print(f"minute {k}: behind the entry ask (price < ask): never-ahead losses {np.nanmean(pa[NA] < 0):.0%}, other losses {np.nanmean(pa[(T.loss == 1).values & ~NA] < 0):.0%}, winners {np.nanmean(pa[(T.win == 1).values] < 0):.0%}")
