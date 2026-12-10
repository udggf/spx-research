"""Owner 7 Dec: "should we tighten using the confidence part?" The 574 either-model trades of the 18 days by the model's own chance (confidence),
and filters / stake weights on it, judged by daily Sharpe. Descriptive, same sample the rule was built on. train2 ~/mm/crypto1s."""
import json
import numpy as np
import pandas as pd
from crypto_newrule_wf_v1 import D, fee

X = pd.read_parquet(f"{D}/realask_solxrp_rows_v2.parquet").rename(columns={"p": "p1", "p_m2": "p2"})
B = pd.DataFrame(json.load(open(f"{D}/books_oldrule_rich_v1.json"))).drop(columns=["market_id", "rules", "fee_type"])
W = pd.read_parquet(f"{D}/wf_s1base_preds.parquet", columns=["coin", "t0", "p"]).rename(columns={"p": "p1"}).merge(
    pd.read_parquet(f"{D}/wf_mech_base_preds.parquet", columns=["coin", "t0", "p_m2"]).rename(columns={"p_m2": "p2"}), on=["coin", "t0"]).merge(B, on=["coin", "t0"])
c = ["coin", "t0", "p1", "p2", "up_actual", "ask_up", "ask_dn"]; J = pd.concat([X[c], W[c]], ignore_index=True)
for k in ("1", "2"):
    s = np.where(J["p" + k] >= .5, 1, -1); a = np.where(s > 0, J.ask_up, J.ask_dn).astype(float)
    J["s" + k] = s; J["a" + k] = a; J["c" + k] = np.maximum(J["p" + k], 1 - J["p" + k]); J["e" + k] = (J["c" + k] - a - fee(a)).fillna(-9)
c1, c2 = J.e1 >= .03, J.e2 >= .03; T = J[(c1 | c2) & ~(c1 & c2 & (J.s1 != J.s2))].copy(); u = T.e1 >= .03
T["side"] = np.where(u, T.s1, T.s2); T["ask"] = np.where(u, T.a1, T.a2); T["win"] = ((T.up_actual == 1) == (T.side > 0)).astype(int); T["ret"] = T.win / (T.ask + fee(T.ask)) - 1
both = (T.e1 >= .03) & (T.e2 >= .03); T["conf"] = np.where(both, np.maximum(T.c1, T.c2), np.where(u, T.c1, T.c2)); T["edge"] = np.where(both, np.maximum(T.e1, T.e2), np.where(u, T.e1, T.e2))
T["agree"] = np.where(T.s1 == T.s2, np.minimum(T.c1, T.c2), 1 - np.maximum(T.c1, T.c2))   # the less confident model's chance for the side bought
days = np.arange(T.t0.min() // 86400, T.t0.max() // 86400 + 1)


def line(name, G, w=None):
    r = G.ret if w is None else G.ret * w; d = r.groupby(G.t0 // 86400).sum().reindex(days, fill_value=0.0); pw = r.groupby(G.t0).sum().sort_index(); cum = np.r_[0, pw.cumsum().values]
    print(f"{name}: n {len(G)} win {G.win.mean():.3f} ask {G.ask.mean():.3f} mean {G.ret.mean():+.3f} total {r.sum():+.1f} | Sharpe {d.mean() / d.std() * np.sqrt(365):.1f} | worst drop {(np.maximum.accumulate(cum) - cum).max():.1f}")


print("== by the trading model's chance for its side =="); line("all", T)
for lo, hi in ((.50, .54), (.54, .56), (.56, .58), (.58, .60), (.60, .70)): line(f"chance {lo:.2f}-{hi:.2f}", T[(T.conf >= lo) & (T.conf < hi)])
print("== filters: only trade when the chance is at least =="); [line(f"chance >= {x:.2f}", T[T.conf >= x]) for x in (.54, .55, .56, .57, .58, .60)]
print("== by the OTHER model's chance for the same side (agreement) ==")
for lo, hi in ((0, .50), (.50, .53), (.53, .56), (.56, .70)): line(f"other model {lo:.2f}-{hi:.2f}", T[(T.agree >= lo) & (T.agree < hi)])
print("== stake weights (same total staked) =="); w = (T.conf - .5); line("stake in proportion to chance above 50%", T, w / w.mean()); line("stake in proportion to edge", T, T.edge / T.edge.mean())
w = np.where(T.agree >= .53, 1.5, 0.75); line("1.5 when the other model gives 53%+, else 0.75", T, w / w.mean())
