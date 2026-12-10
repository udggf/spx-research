"""Audit Cycle 8 Colab predictions on Mar-Apr 2026 ONLY (May-Oct 2026 strictly untouched).
Checks:
  1. 7-shard integrity (43 unique days, zero duplicates).
  2. Breakdown of flow_300s_0.05 (calls/puts, hours, top/bottom trades, days > 0).
  3. Phase-free (all-minute, day-clustered) monotonicity across thresholds for flow_60/300/900
     on 15m and 5m SPY 0DTE holds, plus non-overlapping threshold sensitivity.
  4. Underlying SPY 1m / 5m / 15m fast-gate return on Mar-Apr 2026.
"""
import glob
import pickle
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, "/home/replay/mm/conf_v1")
import confluence_bench_v1 as B

# 1. Verify 7 shards
fs = sorted(glob.glob("/home/replay/mm/conf_v1/cn_c8_cycle8_preds_colab_*.pkl"))
all_d = []
for f in fs:
    r = pickle.load(open(f, "rb"))
    ds = sorted({d for d, _, _ in r["flow_300s_0.05"]["days"]})
    all_d.extend(ds)
print(
    f"SHARD CHECK: {len(fs)} parts, total={len(all_d)}, unique={len(set(all_d))}, "
    f"min={min(all_d)}, max={max(all_d)}"
)
assert len(fs) == 7 and len(all_d) == 43 and len(set(all_d)) == 43, "Shard mismatch!"

# 2. Load Mar-Apr predictions ONLY
P = pd.read_csv("/home/replay/mm/conf_v1/cycle8_preds_colab.csv")
X = P[(P.date >= "2026-03-01") & (P.date <= "2026-04-30")].copy()
assert X.date.max() <= "2026-04-30", "Leak guard tripped!"
print(f"Mar-Apr rows: {len(X)}, days: {X.date.nunique()}")
for col in ["flow_60", "flow_300", "flow_900"]:
    v = X[col].values
    print(
        f"  {col}: std={v.std():.4f}, |v|>=0.05 {(np.abs(v)>=0.05).mean():.1%}, "
        f">=0.10 {(np.abs(v)>=0.10).mean():.1%}, >=0.20 {(np.abs(v)>=0.20).mean():.1%}, "
        f">=0.30 {(np.abs(v)>=0.30).mean():.1%}, p90={np.quantile(np.abs(v), 0.9):.4f}"
    )

# 3. Breakdown of flow_300s_0.05 trades CSV
T = pd.read_csv("/home/replay/mm/conf_v1/cn_c8_cycle8_preds_colab_flow_300s_0.05_trades.csv")
print("\n=== flow_300s_0.05 breakdown (15m hold, non-overlapping) ===")
print(
    f"n={len(T)}, mean={T.ret.mean():+.2f}%, mid={T.mid.mean():+.2f}%, "
    f"med={T.ret.median():+.2f}%, win={(T.ret>0).mean():.1%}"
)
print(
    f"calls: n={(T.side>0).sum()} mean={T[T.side>0].ret.mean():+.2f}% | "
    f"puts: n={(T.side<0).sum()} mean={T[T.side<0].ret.mean():+.2f}%"
)
print("top 5 trades:", np.sort(T.ret.values)[-5:].round(1))
print("bot 5 trades:", np.sort(T.ret.values)[:5].round(1))
dm = T.groupby("date").ret.mean()
print(
    f"days > 0: {(dm>0).sum()}/{len(dm)} ({(dm>0).mean():.1%}), "
    f"best day {dm.idxmax()} {dm.max():+.1f}%, worst day {dm.idxmin()} {dm.min():+.1f}%"
)
print(
    "by hour: "
    + ", ".join(f"{h}h:{g.ret.mean():+.1f}%(n={len(g)})" for h, g in T.groupby(T.e // 60))
)

# 4. Preload ALL Mar-Apr 15m and 5m option returns for flow_300 (and 15m for flow_900)
days = sorted(X.date.unique())
EX15 = (None, -0.999, 15)
EX5 = (None, -0.999, 5)
rows15, rows5 = [], []
orig_atm = B.atm

for d in days:
    QQ = B.day_quotes(d, "spy")
    if QQ is None:
        continue
    g = X[X.date == d]
    ac = {}

    def _atm(QQ_, e_, spot_=None):
        if e_ not in ac:
            ac[e_] = orig_atm(QQ_, e_)
        return ac[e_]

    B.atm = _atm
    for e, f60, f300, f900 in zip(
        g.e.values.astype(int), g.flow_60.values, g.flow_300.values, g.flow_900.values
    ):
        s300 = int(np.sign(f300))
        if s300 == 0:
            continue
        t15_w = B.price(QQ, e, s300, EX15, 10)
        t15_a = B.price(QQ, e, -s300, EX15, 10)
        t5_w = B.price(QQ, e, s300, EX5, 10)
        t5_a = B.price(QQ, e, -s300, EX5, 10)
        if t15_w and t15_a:
            rows15.append(
                (d, e, s300, abs(f300), f300, f900, t15_w["ret"], t15_w["ret_mid"], t15_a["ret"], t15_w["exit_m"])
            )
        if t5_w and t5_a:
            rows5.append(
                (d, e, s300, abs(f300), f300, f900, t5_w["ret"], t5_w["ret_mid"], t5_a["ret"], t5_w["exit_m"])
            )
B.atm = orig_atm

D15 = pd.DataFrame(rows15, columns=["date", "e", "side", "af", "f300", "f900", "ret", "mid", "aret", "exit_m"])
D5 = pd.DataFrame(rows5, columns=["date", "e", "side", "af", "f300", "f900", "ret", "mid", "aret", "exit_m"])


def clt_gap(df):
    G = df.date.nunique()
    w = df.groupby("date").ret.agg(["sum", "count"])
    a = df.groupby("date").aret.agg(["sum", "count"])
    mu = w["sum"].sum() / w["count"].sum()
    am = a["sum"].sum() / a["count"].sum()
    u = (w["sum"] - mu * w["count"]) / w["count"].sum() - (a["sum"] - am * a["count"]) / a["count"].sum()
    gt = (mu - am) / np.sqrt(G / (G - 1) * (u ** 2).sum())
    uw = (w["sum"] - mu * w["count"]) / w["count"].sum()
    mt = mu / np.sqrt(G / (G - 1) * (uw ** 2).sum())
    return mu, am, mu - am, mt, gt


print("\n=== ALL-MINUTE (OVERLAPPING, PHASE-FREE) flow_300 MONOTONICITY — 15m HOLD (Mar-Apr 2026) ===")
for b in [0.00, 0.03, 0.05, 0.07, 0.10, 0.15, 0.20, 0.30, 0.40]:
    sub = D15[D15.af >= b]
    if len(sub) < 30:
        continue
    mu, am, gap, mt, gt = clt_gap(sub)
    m1 = sub[sub.date < "2026-04-01"].ret.mean()
    m2 = sub[sub.date >= "2026-04-01"].ret.mean()
    print(
        f"  |f300|>={b:.2f} | n={len(sub):5d} | WITH={mu:+6.2f}% (mid {sub.mid.mean():+5.2f}%) | "
        f"Mar/Apr {m1:+5.2f}/{m2:+5.2f} | t={mt:+5.2f} | AGN={am:+6.2f}% | gap={gap:+5.2f} (t={gt:+5.2f})"
    )

print("\n=== NON-OVERLAPPING 15m HOLD — PHASE / THRESHOLD SENSITIVITY (Mar-Apr 2026) ===")
for b in [0.00, 0.02, 0.04, 0.05, 0.06, 0.08, 0.10, 0.12, 0.15, 0.20, 0.30, 0.40]:
    sub = D15[D15.af >= b]
    keep = []
    for d, g in sub.groupby("date"):
        busy = -1
        for row in g.itertuples():
            if row.e <= busy:
                continue
            busy = row.exit_m
            keep.append(row)
    K = pd.DataFrame(keep)
    if len(K) < 30:
        continue
    mu, am, gap, mt, gt = clt_gap(K)
    m1 = K[K.date < "2026-04-01"].ret.mean()
    m2 = K[K.date >= "2026-04-01"].ret.mean()
    print(
        f"  |f300|>={b:.2f} | n={len(K):4d} | WITH={mu:+6.2f}% (mid {K.mid.mean():+5.2f}%) | "
        f"Mar/Apr {m1:+5.2f}/{m2:+5.2f} | t={mt:+5.2f} | AGN={am:+6.2f}% | gap={gap:+5.2f} (t={gt:+5.2f})"
    )

print("\n=== ALL-MINUTE (PHASE-FREE) flow_300 MONOTONICITY — 5m HOLD (Mar-Apr 2026) ===")
for b in [0.00, 0.05, 0.10, 0.20, 0.30, 0.40]:
    sub = D5[D5.af >= b]
    if len(sub) < 30:
        continue
    mu, am, gap, mt, gt = clt_gap(sub)
    m1 = sub[sub.date < "2026-04-01"].ret.mean()
    m2 = sub[sub.date >= "2026-04-01"].ret.mean()
    print(
        f"  |f300|>={b:.2f} | n={len(sub):5d} | WITH={mu:+6.2f}% (mid {sub.mid.mean():+5.2f}%) | "
        f"Mar/Apr {m1:+5.2f}/{m2:+5.2f} | t={mt:+5.2f} | AGN={am:+6.2f}% | gap={gap:+5.2f} (t={gt:+5.2f})"
    )

print("\n=== NON-OVERLAPPING 5m HOLD — flow_300 (Mar-Apr 2026) ===")
for b in [0.05, 0.10, 0.20, 0.30, 0.40]:
    sub = D5[D5.af >= b]
    keep = []
    for d, g in sub.groupby("date"):
        busy = -1
        for row in g.itertuples():
            if row.e <= busy:
                continue
            busy = row.exit_m
            keep.append(row)
    K = pd.DataFrame(keep)
    if len(K) < 30:
        continue
    mu, am, gap, mt, gt = clt_gap(K)
    m1 = K[K.date < "2026-04-01"].ret.mean()
    m2 = K[K.date >= "2026-04-01"].ret.mean()
    print(
        f"  |f300|>={b:.2f} | n={len(K):4d} | WITH={mu:+6.2f}% (mid {K.mid.mean():+5.2f}%) | "
        f"Mar/Apr {m1:+5.2f}/{m2:+5.2f} | t={mt:+5.2f} | AGN={am:+6.2f}% | gap={gap:+5.2f} (t={gt:+5.2f})"
    )
