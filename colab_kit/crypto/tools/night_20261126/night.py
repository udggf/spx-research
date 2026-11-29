"""PREREG_2026-11-26_perp-night_v1.md (D:\\0dte\\colab_kit\\crypto). train2: nice -n 10 ~/venv/bin/python -I night.py"""
import dataclasses
import os
import sys

import numpy as np
import pandas as pd

HOME = os.path.expanduser("~")
sys.path.insert(0, f"{HOME}/crypto_perp_cta_live")
from crypto_perp_cta.config import CTAConfig  # noqa: E402
from crypto_perp_cta.signals import prepare_bars, sig_donchian, sig_ewmac, sig_atr_breakout, BARS_PER_YEAR  # noqa: E402,F401

H4 = 4 * 3600 * 1000
GATE = 0.0
src = open(f"{HOME}/cdip/audit_run1.py").read()
fn = "def backtest(" + src.split("def backtest(")[1].split("def stats(")[0]
fn = fn.replace("        comb = ((sig_donchian(h, cfg) + sig_ewmac(h, cfg) + sig_atr_breakout(h, cfg)) / 3.0).clip(-1, 1)\n",
                "        comb = ((sig_donchian(h, cfg) + sig_ewmac(h, cfg) + sig_atr_breakout(h, cfg)) / 3.0).clip(-1, 1)\n"
                "        comb = comb.where(comb.abs() >= GATE, 0.0)\n")
fn = fn.replace('    return pd.DataFrame({"net": net,', '    global LAST; LAST = dict(pos=pos, R=R, F=F)\n    return pd.DataFrame({"net": net,')
assert "GATE" in fn and "LAST" in fn
exec(fn)


def load_D():
    p = pd.read_parquet(f"{HOME}/cdip/crypto_18coins_1h_2021_2026.parquet").sort_values(["symbol", "ts_ms"])
    p["bar"] = (p.ts_ms // H4) * H4
    p["fbar"] = ((p.ts_ms - 1) // H4) * H4
    B, F = {}, {}
    for s, g in p.groupby("symbol"):
        b = g.groupby("bar").agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"), n=("close", "size"))
        B[s] = b[b.n == 4].drop(columns="n")
        F[s] = g.groupby("fbar").funding_rate.sum()
    return B, F


def load_C(rate_day):
    B, F = {}, {}
    for f in sorted(os.listdir(f"{HOME}/cdip/spot_4h")):
        k = pd.read_csv(f"{HOME}/cdip/spot_4h/{f}")
        k = k[k.open_time < 1609459200000].set_index("open_time")[["open", "high", "low", "close"]].astype(float)
        s = f.replace(".csv", "")
        B[s] = k
        F[s] = pd.Series(rate_day / 6.0, index=k.index)
    return B, F


def daily(d):
    return d.net.resample("1D").sum()


def st(r):
    r = r.dropna()
    r = r[r.index >= r.index[0] + pd.Timedelta(days=80)]
    sr = r.mean() / r.std() * np.sqrt(365)
    eq = (1 + r).cumprod()
    cagr = eq.iloc[-1] ** (365 / len(r)) - 1
    mdd = (eq / eq.cummax() - 1).min()
    rng = np.random.default_rng(7)
    bs = np.array([(lambda x: x.mean() / x.std())(r.values[rng.integers(0, len(r), len(r))]) for _ in range(2000)]) * np.sqrt(365)
    yrs = " ".join(f"{y}:{(1 + g).prod() - 1:+.0%}" for y, g in r.groupby(r.index.year))
    return dict(sr=sr, p=float(np.mean(bs > 0)), cagr=cagr, mdd=mdd, yrs=yrs)


def fmt(x):
    return f"SR {x['sr']:+.2f} P(SR>0) {x['p']:.3f} CAGR {x['cagr']:+6.1%} maxDD {x['mdd']:+6.1%} | {x['yrs']}"


def episodes():
    pos, R, F = LAST["pos"], LAST["R"], LAST["F"]
    pnl = pos * R - pos * F
    out = []
    for j in range(pos.shape[1]):
        sg = np.sign(pos[:, j])
        st0 = None
        for t in range(len(sg) + 1):
            cur = sg[t] if t < len(sg) else 0
            if st0 is not None and cur != sg[st0]:
                out.append(pnl[st0:t, j].sum())
                st0 = None
            if st0 is None and cur != 0:
                st0 = t
    e = np.array(out)
    return len(e), (float(np.mean(e > 0)) if len(e) else np.nan)


def run(B, F, syms, fee=5.0, cfg=CTAConfig(), k=1.0, gate=0.0):
    global bars, fund, GATE
    bars, fund, GATE = B, F, gate
    return backtest(syms, fee_bps=fee, k=k, cfg=cfg)  # noqa: F821


if __name__ == "__main__":
    BD, FD = load_D()
    CORE4 = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT"]
    BC, FC = load_C(0.0003)
    BC0, FC0 = load_C(0.0)
    CC = ["BTCUSDT", "ETHUSDT", "XRPUSDT"]
    CB = sorted(BC)
    print("=== N1: CTA settings unchanged ===", flush=True)
    print("D core4  5bps:", fmt(st(daily(run(BD, FD, CORE4)))))
    print("D core3 (no SOL) 5bps:", fmt(st(daily(run(BD, FD, CC)))))
    for nm, B, F in (("C fund 0.03%/d", BC, FC), ("C fund 0", BC0, FC0)):
        for fee in (5.0, 10.0):
            d = run(B, F, CC, fee=fee)
            n, w = episodes()
            print(f"{nm} core3 {fee:.0f}bps:", fmt(st(daily(d))), f"| episodes {n} won {w:.0%}", flush=True)
    d = run(BC, FC, CB, fee=10.0)
    print("C broad14 10bps fund:", fmt(st(daily(d))), flush=True)
    c3 = st(daily(run(BC, FC, CC, fee=10.0)))
    print(f"N1 VERDICT: SR {c3['sr']:+.2f} >= 0.5 and P {c3['p']:.3f} >= 0.95 -> {'PASS' if c3['sr'] >= 0.5 and c3['p'] >= 0.95 else 'FAIL'}")
    for k in (1, 2, 3):
        d = run(BC, FC, CC, fee=10.0, k=k)
        print(f"   C core3 leverage k={k}: {fmt(st(daily(d)))} | worst bar loss {d.worst.max():.0%} of equity", flush=True)

    print("\n=== N2: one setting at a time (D core4 5bps / C core3 10bps fund) ===", flush=True)
    base = CTAConfig()
    res = []

    def scaled(m):
        r = lambda x: max(2, int(round(x * m)))  # noqa: E731
        return dataclasses.replace(base, donchian_windows=tuple(r(x) for x in base.donchian_windows),
                                   ewmac_pairs=tuple((r(a), r(b)) for a, b in base.ewmac_pairs),
                                   atr_spans=tuple(r(x) for x in base.atr_spans), atr_window=r(base.atr_window),
                                   warmup_bars=max(base.warmup_bars, r(480)))
    grid = [("windows x%.3f" % m, scaled(m)) for m in (0.75, 0.875, 1.0, 1.125, 1.25)] + \
           [(f"divisor {v}", dataclasses.replace(base, diversification_div=v)) for v in (1.8, 2.6)] + \
           [(f"deadband {v}", dataclasses.replace(base, deadband=v)) for v in (0.05, 0.15)]
    for nm, cfg in grid:
        a = st(daily(run(BD, FD, CORE4, cfg=cfg)))
        b = st(daily(run(BC, FC, CC, fee=10.0, cfg=cfg)))
        res.append((nm, a["sr"], b["sr"]))
        print(f"   {nm:16s} D SR {a['sr']:+.2f} CAGR {a['cagr']:+.1%} | C SR {b['sr']:+.2f} CAGR {b['cagr']:+.1%}", flush=True)
    W = [x for x in res if x[0].startswith("windows")]
    bD = [x for x in W if "x1.000" in x[0]][0]
    rob = np.median([x[1] for x in W]) >= 0.8 * bD[1] and all(x[2] > 0 for x in W)
    print(f"N2 VERDICT: median D SR over window scalings {np.median([x[1] for x in W]):+.2f} vs base {bD[1]:+.2f}; "
          f"C all positive {all(x[2] > 0 for x in W)} -> {'ROBUST' if rob else 'NOT ROBUST'}")
    flag = [x[0] for x in res if x[1] > bD[1] and x[2] > bD[2] and "x1.000" not in x[0]]
    print(f"   neighbours beating base on BOTH D and C (flag only): {flag}")

    print("\n=== N4: low-conviction gate ===", flush=True)
    gd = {}
    for g in (0.0, 0.2, 0.4):
        d = run(BD, FD, CORE4, gate=g)
        n, w = episodes()
        gd[g] = st(daily(d))["sr"]
        print(f"   D gate {g}: {fmt(st(daily(d)))} | episodes {n} won {w:.0%}", flush=True)
    gbest = max(gd, key=lambda g: gd[g])
    print(f"   chosen on D: gate {gbest}")
    cd_ = {}
    for g in sorted({0.0, gbest}):
        d = run(BC, FC, CC, fee=10.0, gate=g)
        n, w = episodes()
        cd_[g] = daily(d)
        print(f"   C gate {g}: {fmt(st(daily(d)))} | episodes {n} won {w:.0%}", flush=True)
    if gbest != 0.0:
        dd = (cd_[gbest] - cd_[0.0]).dropna().values
        rng = np.random.default_rng(5)
        pb = float(np.mean(dd[rng.integers(0, len(dd), (10000, len(dd)))].mean(1) <= 0))
        print(f"N4 VERDICT: C paired mean {dd.mean()*1e4:+.2f} bp/day P {pb:.4f} -> {'PASS' if dd.mean() > 0 and pb < 0.05 else 'FAIL'}")
    else:
        print("N4 VERDICT: gate 0 (base) best on D -> nothing to confirm")

    print("\n=== N3: CTA + dip-buy v1.1 sleeves, 50/50, monthly rebalance ===", flush=True)
    sys.argv = ["x", "dev", f"{HOME}/cdip"]
    sys.path.insert(0, f"{HOME}/cdip")
    import crypto_dip_v1 as cdm  # noqa: E402
    V11 = (35, "sma200", "v11", "sma5")
    for nm, loader, cta in (("D", cdm.load_dev, daily(run(BD, FD, CORE4))), ("C", cdm.load_conf, daily(run(BC, FC, CC, fee=10.0)))):
        M = {s: cdm.prep(b) for s, b in loader().items()}
        E, _ = cdm.portfolio(M, cdm.btc_trend(M), V11, 0.15, 5)
        dip = E.pct_change().fillna(0)
        dip.index = dip.index.tz_convert("UTC") if dip.index.tz is not None else dip.index.tz_localize("UTC")
        j = pd.concat([cta.rename("cta"), dip.rename("dip")], axis=1).dropna()
        j = j[j.index >= j.index[0] + pd.Timedelta(days=260)]
        ea = eb = 0.5
        comb = []
        for t, r in j.iterrows():
            if t.day == 1:
                tot = ea + eb
                ea = eb = tot / 2
            ea *= 1 + r.cta
            eb *= 1 + r.dip
            comb.append(ea + eb)
        cr = pd.Series(comb, index=j.index).pct_change().dropna()
        a, b, c = st(j.cta), st(j.dip), st(cr)
        corr = j.cta.corr(j.dip)
        print(f"   {nm}: CTA {fmt(a)}\n      dip {fmt(b)}\n      50/50 {fmt(c)}\n      corr {corr:+.2f}", flush=True)
    print("done")
