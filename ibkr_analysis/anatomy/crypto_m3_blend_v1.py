"""PREREG_2026-12-08_crypto-m3-blend_v1.md: A / B / D1 / D2 on (i) 16 Nov - 4 Dec (new-rule and actual results) and (ii) 4 - 6 Dec new-rule BTC / ETH."""
import numpy as np
lg = lambda p: np.log(np.clip(p, 1e-4, 1 - 1e-4) / (1 - np.clip(p, 1e-4, 1 - 1e-4)))  # noqa: E731
sig = lambda z: 1 / (1 + np.exp(-z))  # noqa: E731
RULES = (("A now", ["p1", "p2"]), ("B third vote", ["p1", "p2", "p3"]), ("D1 one blended chance", ["pb"]), ("D2 each model blended with M3", ["p1b", "p2b"]))


def add_blends(df):
    df["pb"] = sig((lg(df.p1) + lg(df.p2) + lg(df.p3)) / 3); df["p1b"] = sig((lg(df.p1) + lg(df.p3)) / 2); df["p2b"] = sig((lg(df.p2) + lg(df.p3)) / 2)
    return df


# (i)
src = open("crypto_newrule_labels_old_dates_v1.py").read().split("print(f\"windows {len(JJ)}")[0]
exec(src)   # noqa: S102  JJ (new-rule up_actual), old_up, rule(), stats()
JJ = add_blends(JJ)  # noqa: F821
res = {}
for lab, up in (("(i) NEW-rule results", JJ.up_actual.values.copy()), ("(i) ACTUAL settlement", old_up.values)):  # noqa: F821
    JJ["up_actual"] = up; print(f"== {lab}")
    for nm, use in RULES:
        s_ = stats(rule(use)); res[(lab, nm)] = s_  # noqa: F821
        print(f"  {nm}: trades {s_['n']}, won {s_['won']:.1%}, {s_['mean']:+.1%} a trade, total {s_['total']:+.1f}, Sharpe {s_['sharpe']:.1f}, worst day {s_['worst']:+.1f}, drop {s_['drop']:.1f}")

# (ii)
src2 = open("crypto_m3_newrule_dec4_6_v1.py").read().split("res = {}")[0]
ns = {}; exec(src2, ns)   # noqa: S102
R = add_blends(ns["R"]); ns["R"] = R
print("== (ii) NEW-rule 4 - 6 Dec BTC / ETH, last pre-open BUY print")
res2 = {}
for nm, use in RULES:
    x = ns["rule"](use); pw = x.groupby("t0").ret.sum(); t = pw.mean() / pw.std() * np.sqrt(len(pw)) if len(pw) > 1 else np.nan
    res2[nm] = x.ret.mean(); print(f"  {nm}: trades {len(x)}, won {x.won.mean():.1%}, {x.ret.mean():+.1%} a trade, total {x.ret.sum():+.2f}, t {t:.2f}")
A = res[("(i) NEW-rule results", "A now")]
for nm in ("D1 one blended chance", "D2 each model blended with M3"):
    D = res[("(i) NEW-rule results", nm)]
    ok = D["sharpe"] >= A["sharpe"] and D["total"] >= 0.9 * A["total"] and res2[nm] >= res2["A now"] - 0.05
    print(f"{nm}: {'PUT TO THE 14 DEC READ as the M3 candidate' if ok else 'not the candidate'}")
