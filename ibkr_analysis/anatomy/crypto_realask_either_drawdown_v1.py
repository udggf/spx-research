"""Owner 7 Dec: the either-model rule on SOL / XRP alone; does a higher win rate cost profit; can the drawdown come down without losing much profit.
Descriptive, same 18 days (16 Nov - 4 Dec) the rule was built on: nothing here is a test. train2 ~/mm/crypto1s."""
import json
import numpy as np
import pandas as pd
from crypto_newrule_wf_v1 import D, fee

X = pd.read_parquet(f"{D}/realask_solxrp_rows_v2.parquet").rename(columns={"p": "p1", "p_m2": "p2"})
B = pd.DataFrame(json.load(open(f"{D}/books_oldrule_rich_v1.json"))).drop(columns=["market_id", "rules", "fee_type"])
W = pd.read_parquet(f"{D}/wf_s1base_preds.parquet", columns=["coin", "t0", "p"]).rename(columns={"p": "p1"}).merge(
    pd.read_parquet(f"{D}/wf_mech_base_preds.parquet", columns=["coin", "t0", "p_m2"]).rename(columns={"p_m2": "p2"}), on=["coin", "t0"]).merge(B, on=["coin", "t0"])
c = ["coin", "t0", "p1", "p2", "up_actual", "ask_up", "ask_dn"]; J = pd.concat([X[c], W[c]], ignore_index=True); NW = J.t0.nunique(); DAYS = NW / 96
for k in ("1", "2"):
    s = np.where(J["p" + k] >= .5, 1, -1); a = np.where(s > 0, J.ask_up, J.ask_dn).astype(float)
    J["s" + k] = s; J["a" + k] = a; J["e" + k] = np.maximum(J["p" + k], 1 - J["p" + k]) - a - fee(a)
J["e1"] = J.e1.fillna(-9); J["e2"] = J.e2.fillna(-9)


def trades(mg, mode="either"):
    c1, c2 = J.e1 >= mg, J.e2 >= mg; opp = c1 & c2 & (J.s1 != J.s2)
    take = ((c1 | c2) & ~opp) if mode == "either" else (c1 & c2 & ~opp) if mode == "both" else c1 if mode == "s1" else c2
    T = J[take].copy(); useS1 = (T.e1 >= mg) if mode != "m2" else pd.Series(False, index=T.index)
    T["side"] = np.where(useS1, T.s1, T.s2); T["ask"] = np.where(useS1, T.a1, T.a2); T["edge"] = np.where((T.e1 >= mg) & (T.e2 >= mg), np.maximum(T.e1, T.e2), np.where(useS1, T.e1, T.e2))
    T["win"] = ((T.up_actual == 1) == (T.side > 0)).astype(int); T["ret"] = T.win / (T.ask + fee(T.ask)) - 1; return T


def line(name, T, w=None):
    r = T.ret if w is None else T.ret * w; pw = r.groupby(T.t0).sum().sort_index(); cum = pw.cumsum(); dd = float((np.maximum.accumulate(np.r_[0, cum.values]) - np.r_[0, cum.values]).max())
    day = r.groupby(T.t0 // 86400).sum(); st = (T.sort_values("t0").win == 0).astype(int); run = int(st.groupby((st == 0).cumsum()).sum().max())
    print(f"{name}: n {len(T)} ({len(T) / DAYS:.1f}/day) win {T.win.mean():.3f} ask {T.ask.mean():.3f} mean {T.ret.mean():+.3f} | total {r.sum():+.1f} | worst drop {dd:.1f} | total/drop {r.sum() / dd:.1f} | worst day {day.min():+.1f}, days up {int((day > 0).sum())}/{len(day)} | longest losing run {run}")


E = trades(0.03)
print("== either model, margin 0.03 =="); line("four coins", E); line("SOL + XRP", E[E.coin.isin(["SOL", "XRP"])]); line("BTC + ETH", E[E.coin.isin(["BTC", "ETH"])])
for k, g in E.groupby("coin"): line("  " + k, g)
print("== win rate against profit: either model at other margins =="); [line(f"margin {m:.2f}", trades(m)) for m in (0.00, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.08)]
print("== by ask paid (either, 0.03) ==")
for lo, hi in ((0, .45), (.45, .50), (.50, .55), (.55, .61)): line(f"ask {lo:.2f}-{hi:.2f}", E[(E.ask >= lo) & (E.ask < hi)])
print("== ways to cut the drop =="); line("both models clear", trades(0.03, "both")); line("S1-base alone", trades(0.03, "s1")); line("M2 alone", trades(0.03, "m2"))
for k in (1, 2, 3):
    line(f"at most {k} order(s) a window (largest edge first)", E.sort_values("edge", ascending=False).groupby("t0").head(k))
    line(f"   stake split: 1 stake a window shared between its orders" if k == 1 else f"at most {k}, skip", E.iloc[:0]) if False else None
n = E.groupby("t0").ret.transform("size"); line("one stake a window, split equally between that window's orders", E, 1 / n)
line("stake in proportion to edge (same total staked)", E, E.edge / E.edge.mean())
line("no XRP", E[E.coin != "XRP"]); line("no BTC", E[E.coin != "BTC"])
