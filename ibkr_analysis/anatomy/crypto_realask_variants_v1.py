"""PREREG_2026-12-07_crypto-realask-variants_v1.md (train2 ~/mm/crypto1s): model variants under the real-ask rule, BTC / ETH recorded books, actual settlements."""
import json
import numpy as np
import pandas as pd
from crypto_newrule_wf_v1 import D, fee

B = pd.DataFrame(json.load(open(f"{D}/books_oldrule_rich_v1.json"))).drop(columns=["market_id", "rules", "fee_type"])
M = pd.read_parquet(f"{D}/wf_mech_base_preds.parquet", columns=["coin", "t0", "p_m1", "p_sc", "p_m2"])
C = {"S1-base (reference)": pd.read_parquet(f"{D}/wf_s1base_preds.parquet", columns=["coin", "t0", "p"]),
     "M2 scorecard blend": M.rename(columns={"p_m2": "p"})[["coin", "t0", "p"]], "S1-candle": pd.read_parquet(f"{D}/wf_s1candle_preds.parquet", columns=["coin", "t0", "p"]),
     "S1-flow (shown)": pd.read_parquet(f"{D}/wf_s1flow_preds.parquet", columns=["coin", "t0", "p"]), "M1 mechanics + lean (shown)": M.rename(columns={"p_m1": "p"})[["coin", "t0", "p"]],
     "scorecard alone (shown)": M.rename(columns={"p_sc": "p"})[["coin", "t0", "p"]]}
RATE = {"BTC": 0.05, "ETH": 0.01}; f = lambda r: f"{r.mean():+.3f} (t {r.mean() / r.std() * np.sqrt(len(r)):.2f})" if len(r) > 5 else "-"  # noqa: E731
WK = lambda t: pd.cut(t.t0, [0, 1795305600, 1795910400, 2e9], labels=["w1", "w2", "w3"])  # noqa: E731
for name, P in C.items():
    J = P.merge(B, on=["coin", "t0"]); s = np.where(J.p >= .5, 1, -1); pk = lambda a, b: np.where(s > 0, J[a], J[b]).astype(float)  # noqa: E731
    J = J.assign(ps=np.maximum(J.p, 1 - J.p), ask=pk("ask_up", "ask_dn"), win=((J.up_actual == 1) == (s > 0)).astype(int)); J = J[np.isfinite(J.ask)]
    pc = J.p.clip(1e-4, 1 - 1e-4); ll = -np.mean(J.up_actual * np.log(pc) + (1 - J.up_actual) * np.log(1 - pc)); pf = J.coin.map(RATE) * J.ask * (1 - J.ask)
    J = J.assign(edge=J.ps - J.ask - fee(J.ask), ret=J.win / (J.ask + fee(J.ask)) - 1, retpub=J.win / (J.ask + pf) - 1)
    print(f"== {name}: windows {len(J)}, logloss {ll:.5f}, side right {J.win.mean():.3f}")
    for mg in (0.02, 0.03, 0.04, 0.05):
        t = J[J.edge >= mg]; wk = {str(k): round(float(g.ret.mean()), 3) for k, g in t.groupby(WK(t), observed=True)} if mg == 0.03 else ""
        print(f"   margin {mg}: n {len(t)} win {t.win.mean():.3f} ask {t.ask.mean():.3f} ret {f(t.ret)} | published fee {f(t.retpub)} {wk}")
# do the candidates pick the same trades as the reference at 0.03?
ref = C["S1-base (reference)"].merge(B, on=["coin", "t0"])
