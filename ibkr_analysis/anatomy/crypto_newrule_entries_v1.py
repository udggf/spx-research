"""PREREG_2026-12-07_crypto-newrule-forward-entries_v1.md: the frozen new-rule candidate (frozen_newrule_v1) under three ways of buying, on real prints.
train2 ~/mm/crypto1s:
  python crypto_newrule_entries_v1.py dev                 -> 4 Dec 16:45 - 6 Dec (development: walk-forward p, model trained to 30 Nov; shown, not deciding)
  python crypto_newrule_entries_v1.py fwd PANEL PRINTS    -> forward windows (frozen model), the test
Entries (side = the model's side, trades = the frozen rule: p_side >= fitted decision-time price + fee + margin):
  A taker, decision time: highest BUY print on the side's token in [t0-30, t0-3); none -> no trade.        fee 0.07 p (1 - p)
  B taker, at the open:   highest BUY print in [t0-10, t0+10); none -> no trade.                            fee 0.07 p (1 - p)
  C resting bid at X = the fitted decision-time price rounded DOWN to 0.01, posted at t0-5, kept to t0+120: filled if a print on the side's token
    trades BELOW X or a print on the other token trades ABOVE 1 - X in [t0-5, t0+120) (strict: traded through); fill at X, no fee. C+ = same with
    "at or below / at or above" (queue luck), shown."""
import json, math, sys
import numpy as np
import pandas as pd
import xgboost as xgb
from crypto_newrule_wf_v1 import D, price_of, fee

F = json.load(open(f"{D}/frozen_newrule_v1.json")); A_, B_, C_ = (F["price_fit_decision_time"][k] for k in "abc")


def entries(r, w, strict=True):
    s = 1 if r.p >= 0.5 else -1; tok, oth = (w["tok_up"], w["tok_dn"]) if s > 0 else (w["tok_dn"], w["tok_up"]); t0 = r.t0
    a = [p for (ti, tk, sd, p, sz) in w["prints"] if tk == tok and sd == "BUY" and t0 - 30 <= ti < t0 - 3]
    b = [p for (ti, tk, sd, p, sz) in w["prints"] if tk == tok and sd == "BUY" and t0 - 10 <= ti < t0 + 10]
    X = math.floor(r.fitp * 100 + 1e-9) / 100
    def filled(st):
        return any((tk == tok and (p < X if st else p <= X)) or (tk == oth and (p > 1 - X if st else p >= 1 - X))
                   for (ti, tk, sd, p, sz) in w["prints"] if t0 - 5 <= ti < t0 + 120)
    return dict(A=max(a) if a else None, B=max(b) if b else None, X=X, C=filled(True), Cplus=filled(False))


def score(R, Wd, margins=(0.05, 0.03)):
    R = R.merge(pd.DataFrame([dict(coin=w["coin"], t0=w["t0"], settled_up=w["up"]) for w in Wd]), on=["coin", "t0"])
    side = np.where(R.p >= 0.5, 1, -1); ps = np.maximum(R.p, 1 - R.p).values; tab, _ = price_of(R.H60.values * side)
    R["fitp"] = A_ + B_ * tab + C_ * (ps - 0.5); R["ps"] = ps; R["win"] = ((R.settled_up == 1) == (side > 0)).astype(int)
    idx = {(w["coin"], w["t0"]): w for w in Wd}; out = {"windows": len(R), "rebuilt_outcome_eq_settled": round(float((R.up == R.settled_up).mean()), 4)}
    for mg in margins:
        T = R[R.ps >= R.fitp + fee(R.fitp) + mg].copy()
        E = pd.DataFrame([entries(r, idx[(r.coin, r.t0)]) for r in T.itertuples()], index=T.index); T = T.join(E)
        res = dict(candidate_trades=len(T), win_all=round(T.win.mean(), 4) if len(T) else None, fitted_price=round(T.fitp.mean(), 4) if len(T) else None)
        for k, pc, fe in (("A taker decision-time", "A", True), ("B taker at open", "B", True)):
            x = T[T[pc].notna()]; p = x[pc].astype(float); rr = x.win / (p + (fee(p) if fe else 0)) - 1
            res[k] = dict(n=len(x), win=round(x.win.mean(), 4), price=round(p.mean(), 4), price_minus_fitted=round((p - x.fitp).mean(), 4),
                          mean=round(rr.mean(), 4), t=round(rr.mean() / rr.std(ddof=1) * math.sqrt(len(rr)), 2) if len(x) > 2 else None)
        for k, col in (("C resting bid (traded through)", "C"), ("C+ resting bid (at or through)", "Cplus")):
            x = T[T[col]]; rr = x.win / x.X - 1
            res[k] = dict(fill_rate=round(len(x) / max(len(T), 1), 3), n=len(x), win=round(x.win.mean(), 4) if len(x) else None,
                          bid=round(x.X.mean(), 4) if len(x) else None, mean=round(rr.mean(), 4) if len(x) else None,
                          t=round(rr.mean() / rr.std(ddof=1) * math.sqrt(len(rr)), 2) if len(x) > 2 else None,
                          unfilled_would_have_won=round(T[~T[col]].win.mean(), 4) if (~T[col]).any() else None)
        out[f"margin {mg}"] = res
    return out


if __name__ == "__main__":
    if sys.argv[1] == "dev":
        R = pd.read_parquet(f"{D}/wf_v1_preds.parquet"); Wd = [w for w in json.load(open(f"{D}/prints_dev_dec4_6_v1.json")) if "err" not in w]
        R = R[R.t0 >= min(w["t0"] for w in Wd)]
        res = score(R, Wd, margins=(0.05, 0.03, 0.0))
    else:
        P = pd.read_parquet(sys.argv[2]); Wd = [w for w in json.load(open(sys.argv[3])) if "err" not in w and w.get("new_wording")]
        bst = xgb.Booster(); bst.load_model(f"{D}/frozen_newrule_v1.xgb"); P["p"] = bst.predict(xgb.DMatrix(P[F["feats"]]))
        res = score(P, Wd)
    print(json.dumps(res, indent=1))
