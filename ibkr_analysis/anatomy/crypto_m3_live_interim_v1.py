"""Owner 8 Dec 2026 ("check how well it would be"): INTERIM look - M3 (frozen) on the live pilot's new-rule decisions since 7 Dec, at the recorded asks
and actual results: A (live rule) / B (+ M3 third vote) / C (M3 alone) / D1 (blended). The 14 Dec read with the full week stays the judge."""
import datetime as dt, json
import numpy as np
import pandas as pd
import xgboost as xgb

ns = {}; exec(open("crypto_m3_structure_v1.py").read().split("cache = ")[0], ns)   # noqa: S102
ns["B1S"] = __import__("os").path.expanduser("~/mm/crypto1s/live1s")              # recent 1-second bars (API), 5 - 8 Dec
m3 = xgb.XGBClassifier(); m3.load_model("m3_structure_v1.json")
R = [r for r in json.load(open("fwd_rows_v1.json")) if r.get("up") is not None and r.get("books")]
W = pd.DataFrame([dict(coin=r["coin"], t0=r["t0"], up=int(r["up"]), side2=r["side2"], p2=r["p2_side"], side3=r["side3"], p3=r["p3_side"],
                       ask_up=(r["books"].get("Up", {}).get("asks") or [[np.nan]])[0][0], ask_dn=(r["books"].get("Down", {}).get("asks") or [[np.nan]])[0][0],
                       live=bool((r.get("order") or {}).get("models"))) for r in R])
W = W[W.live].reset_index(drop=True)
d0, d1 = pd.to_datetime(W.t0.min(), unit="s").date(), pd.to_datetime(W.t0.max(), unit="s").date()
V = ns["span"](["BTC", "ETH", "SOL", "XRP"], d0, d1)
V["pm3"] = np.where(V[ns["FEATS"]].notna().all(axis=1), m3.predict_proba(V[ns["FEATS"]].fillna(0))[:, 1], np.nan)
W = W.merge(V[["coin", "t0", "pm3"]], on=["coin", "t0"], how="left")
print(f"live-rule decisions with a result: {len(W)} coin-windows ({pd.to_datetime(W.t0.min(), unit='s')} - {pd.to_datetime(W.t0.max(), unit='s')} UTC); M3 present {W.pm3.notna().sum()}")
lg = lambda p: np.log(np.clip(p, 1e-4, 1 - 1e-4) / (1 - np.clip(p, 1e-4, 1 - 1e-4)))  # noqa: E731
u2 = np.where(W.side2 == "Up", W.p2, 1 - W.p2); u3 = np.where(W.side3 == "Up", W.p3, 1 - W.p3)
W["pb"] = 1 / (1 + np.exp(-(lg(u2) + lg(u3) + lg(W.pm3.values)) / 3))
CH = {"2": (W.side2 == "Up", W.p2), "3": (W.side3 == "Up", W.p3), "m3": (W.pm3 >= .5, np.maximum(W.pm3, 1 - W.pm3)), "pb": (W.pb >= .5, np.maximum(W.pb, 1 - W.pb))}


def sel(use):
    cl, s, a = {}, {}, {}
    for k in use:
        up_, ps = CH[k]; s[k] = up_.values; a[k] = np.where(s[k], W.ask_up, W.ask_dn).astype(float)
        cap = np.minimum(np.floor((ps.values - 0.0175 - 0.03) * 100 + 1e-9) / 100, 0.60); cl[k] = (np.nan_to_num(a[k], nan=9) <= cap + 1e-9) & np.isfinite(ps.values)
    anyc = np.zeros(len(W), bool); side = np.zeros(len(W), bool); ask = np.full(len(W), np.nan); opp = np.zeros(len(W), bool)
    for k in use:
        new = cl[k] & ~anyc; side = np.where(new, s[k], side); ask = np.where(new, a[k], ask); opp |= cl[k] & anyc & (s[k] != side); anyc |= cl[k]
    ok = anyc & ~opp & (ask > 0)
    won = ((W.up.values == 1) == side).astype(float); ret = won / (ask + np.where(W.coin == "BTC", 0.05, 0.01) * ask * (1 - ask)) - 1
    return pd.DataFrame({"t0": W.t0, "won": won, "ret": ret})[ok]


for nm, use in (("A live rule", ["2", "3"]), ("B + M3 third vote", ["2", "3", "m3"]), ("C M3 alone", ["m3"]), ("D1 blended", ["pb"])):
    x = sel(use); pw = x.groupby("t0").ret.sum(); t = pw.mean() / pw.std() * np.sqrt(len(pw)) if len(pw) > 1 else np.nan
    print(f"  {nm}: trades {len(x)}, won {x.won.mean():.1%}, {x.ret.mean():+.1%} a trade, total {x.ret.sum():+.2f} (per $1), t {t:.2f}")
