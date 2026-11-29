"""PREREG_2026-11-26_perp-combine_v1.md (D:\\0dte\\colab_kit\\crypto). train2: cd ~/cdip && nice -n 10 ~/venv/bin/python -I -W ignore combine.py"""
import os
import sys

import numpy as np
import pandas as pd

HOME = os.path.expanduser("~")
sys.path.insert(0, f"{HOME}/cdip")
import night as N  # noqa: E402
sys.argv = ["x", "dev", f"{HOME}/cdip"]
import crypto_dip_v1 as cdm  # noqa: E402

FEE, F_, K_ = 0.0005, 0.15, 5
H4 = 4 * 3600 * 1000


def rsi(c, n=2):
    d = c.diff(); u = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 * u / (u + dn)


def prep(b):
    c = b.close; r = rsi(c); cum = r + r.shift(1)
    E = {L: c.ewm(span=L, adjust=False).mean().where(np.arange(len(c)) >= L) for L in (20, 60, 120, 250)}
    pc = c.shift(1)
    twod = sum(((pc > E[L].shift(1)) & (c < E[L])).astype(int) for L in E) >= 2
    twou = sum(((pc < E[L].shift(1)) & (c > E[L])).astype(int) for L in E) >= 2
    return pd.DataFrame(dict(c=c, hi=b.high, lo=b.low, fund=b.fund, cum=cum, twod=twod, twou=twou, sma200=c.rolling(200).mean(),
                             sma5=c.rolling(5).mean(), ok=np.arange(len(c)) >= 250))


def cta_sign(B, F, syms):
    N.bars, N.fund, N.GATE = B, F, 0.0
    N.backtest(syms, fee_bps=5.0)
    pos = N.LAST["pos"]; idx = np.array(sorted(set().union(*[B[s].index for s in syms])), dtype=np.int64)
    out = {}
    for j, s in enumerate(syms):
        ser = pd.Series(np.sign(pos[:, j]), index=idx)
        out[s.replace("USDT", "")] = ser
    return out


def signals(P, cs, kind):
    day_ms = np.asarray((P.index - pd.Timestamp(0, tz="UTC")) // pd.Timedelta(milliseconds=1), dtype=np.int64)
    cta = cs.reindex(day_ms + 20 * 3600 * 1000).fillna(0).values if cs is not None else np.zeros(len(P))
    base_l = P.ok & (P.c > P.sma200) & (P.cum < 35) & ~P.twod
    base_s = P.ok & (P.c < P.sma200) & (P.cum > 165) & ~P.twou
    s = {"DIP": base_l, "DIPT": base_l & (cta > 0), "REV": base_s, "REVT": base_s & (cta < 0)}[kind]
    side = 1 if kind.startswith("DIP") else -1
    ex = (P.c > P.sma5) if side > 0 else (P.c < P.sma5)
    return s.fillna(False), ex.fillna(False), side


def coin_trades(P, sig, ex, side):
    c, fd, out, i, n = P.c.values, P.fund.values, [], 0, len(P)
    while i < n:
        if sig.values[i]:
            j = i + 1
            while j < n and not ex.values[j]:
                j += 1
            if j >= n:
                break
            r = side * (c[j] / c[i] - 1) - 2 * FEE - side * fd[i + 1:j + 1].sum()
            out.append((P.index[i], r, j - i)); i = j + 1
        else:
            i += 1
    return out


def trade_stats(M, CS, kind):
    rows = []
    for s, P in M.items():
        sig, ex, side = signals(P, CS.get(s), kind)
        T = coin_trades(P, sig, ex, side)
        if not T:
            continue
        h = int(round(np.mean([t[2] for t in T])))
        filt = P.ok & ((P.c > P.sma200) if side > 0 else (P.c < P.sma200))
        fwd = side * (P.c.shift(-h) / P.c - 1) - 2 * FEE - side * P.fund[::-1].rolling(h).sum()[::-1].shift(-1)
        base = fwd[filt].dropna().mean()
        rows += [dict(s=s, d=t[0], ret=t[1], ex=t[1] - base) for t in T]
    T = pd.DataFrame(rows, columns=["s", "d", "ret", "ex"])
    if len(T) == 0:
        return T, 1.0
    v = T.groupby(pd.to_datetime(T.d).dt.date).ex.mean().values; rng = np.random.default_rng(3)
    p = float(np.mean(v[rng.integers(0, len(v), (10000, len(v)))].mean(1) <= 0))
    return T, p


def sleeve(M, CS, kind):
    S = {s: (P, *signals(P, CS.get(s), kind)) for s, P in M.items()}
    days = sorted(set().union(*[P.index for P in M.values()]))
    eq, pos, curve, wins = 1.0, {}, [], []
    for d in days:
        pnl = worst = 0.0
        for s, q in pos.items():
            P = S[s][0]
            if d not in P.index:
                continue
            c, hi, lo, fd = P.at[d, "c"], P.at[d, "hi"], P.at[d, "lo"], P.at[d, "fund"]
            if q["side"] > 0:
                worst += q["n"] * (q["last"] - lo); pnl += q["n"] * (c - q["last"]) - q["n"] * q["last"] * fd
            else:
                worst += q["n"] * (hi - q["last"]); pnl += q["n"] * (q["last"] - c) + q["n"] * q["last"] * fd
            q["last"] = c
        if worst >= eq:
            curve.append((d, 0.0)); eq = 0.0; break
        eq += pnl
        for s in list(pos):
            P, _, ex, _ = S[s]; q = pos[s]
            if d in P.index and d > q["d0"] and ex.at[d]:
                c = P.at[d, "c"]; eq -= q["n"] * c * FEE
                wins.append(q["side"] * (c - q["e"]) > 0); del pos[s]
        cand = [(S[s][0].at[d, "cum"] * (1 if S[s][3] > 0 else -1), s) for s in S if s not in pos and d in S[s][0].index and S[s][1].at[d]]
        for _, s in sorted(cand):
            if len(pos) >= K_ or eq <= 0:
                break
            c = S[s][0].at[d, "c"]; n = F_ * eq / c; eq -= n * c * FEE
            pos[s] = dict(n=n, last=c, e=c, d0=d, side=S[s][3])
        curve.append((d, eq))
    E = pd.Series(dict(curve)); E.index = pd.to_datetime(E.index, utc=True) if not isinstance(E.index, pd.DatetimeIndex) else E.index
    if E.index.tz is None:
        E.index = E.index.tz_localize("UTC")
    return E.pct_change().fillna(0), (np.mean(wins) if wins else np.nan), len(wins)


def combo(rets):
    j = pd.concat(rets, axis=1).dropna(); j = j[j.index >= j.index[0] + pd.Timedelta(days=260)]
    w = np.ones(j.shape[1]) / j.shape[1]; eqs = w.copy(); out = []
    for t, r in j.iterrows():
        if t.day == 1:
            eqs = np.full(len(w), eqs.sum() / len(w))
        eqs = eqs * (1 + r.values); out.append(eqs.sum())
    return pd.Series(out, index=j.index).pct_change().dropna(), j


def period(nm, M, B, F, syms_all, cta_syms, fee):
    CS = cta_sign(B, F, syms_all)
    N.bars, N.fund, N.GATE = B, F, 0.0
    cta = N.daily(N.backtest(cta_syms, fee_bps=fee)); cta.name = "CTA"
    out = {"CTA": cta}
    print(f"\n===== {nm} =====", flush=True)
    res = {}
    for kind in ("DIP", "DIPT", "REV", "REVT"):
        T, p = trade_stats(M, CS, kind)
        r, wr, nt = sleeve(M, CS, kind); r.name = kind; out[kind] = r
        s = N.st(r[r.index >= r.index[0] + pd.Timedelta(days=260)])
        res[kind] = dict(sr=s["sr"], ex=T.ex.mean(), p=p, n=len(T))
        print(f"   {kind:5s} trades {len(T):4d} won {(T.ret>0).mean():5.1%} mean {T.ret.mean()*100:+.2f}% excess {T.ex.mean()*100:+.2f}% P {p:.4f} | "
              f"sleeve {N.fmt(s)} | sleeve win {wr:.0%} ({nt})", flush=True)
    s = N.st(cta[cta.index >= cta.index[0] + pd.Timedelta(days=260)]); print(f"   CTA   sleeve {N.fmt(s)}")
    j = pd.concat([out[k] for k in ("CTA", "DIP", "DIPT", "REV", "REVT")], axis=1).dropna()
    print("   correlations:\n" + j.corr().round(2).to_string())
    return out, res


if __name__ == "__main__":
    BD, FD = N.load_D(); BC, FC = N.load_C(0.0003)
    MD = {s: prep(b) for s, b in cdm.load_dev().items()}
    MC = {s: prep(b) for s, b in cdm.load_conf().items()}
    oD, rD = period("D 2021-26 perps", MD, BD, FD, sorted(BD), ["BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT"], 5.0)
    oC, rC = period("C 2017-20 spot (funding 0.03%/d)", MC, BC, FC, sorted(BC), ["BTCUSDT", "ETHUSDT", "XRPUSDT"], 10.0)
    cdm.CONF_FUND = 0.0
    MC0 = {s: prep(b) for s, b in cdm.load_conf().items()}
    CS0 = cta_sign(*N.load_C(0.0), sorted(BC))
    for kind in ("REV", "REVT"):
        T, p = trade_stats(MC0, CS0, kind)
        print(f"   C zero funding {kind}: trades {len(T)} mean {T.ret.mean()*100:+.2f}% excess {T.ex.mean()*100:+.2f}% P {p:.4f}")
    print("\n===== VERDICTS =====")
    q1 = rD["DIPT"]["sr"] > rD["DIP"]["sr"] and rC["DIPT"]["sr"] > rC["DIP"]["sr"]
    print(f"Q1 DIPT vs DIP sleeve Sharpe: D {rD['DIPT']['sr']:+.2f} vs {rD['DIP']['sr']:+.2f}, C {rC['DIPT']['sr']:+.2f} vs {rC['DIP']['sr']:+.2f} -> {'DIPT' if q1 else 'DIP stays'}")
    dipw = "DIPT" if q1 else "DIP"
    rv = None
    for kind in ("REV", "REVT"):
        ok = all(r[kind]["ex"] > 0 and r[kind]["p"] < 0.05 for r in (rD, rC))
        print(f"Q2 {kind}: D excess {rD[kind]['ex']*100:+.2f}% P {rD[kind]['p']:.4f}; C excess {rC[kind]['ex']*100:+.2f}% P {rC[kind]['p']:.4f} -> {'PASS' if ok else 'FAIL'}")
        if ok and rv is None:
            rv = kind
    print(f"   reversal sleeve: {rv}")
    for nm, o in (("D", oD), ("C", oC)):
        two, _ = combo([o["CTA"], o["DIP"]])
        three, _ = combo([o["CTA"], o[dipw]] + ([o[rv]] if rv else []))
        a, b = N.st(two), N.st(three)
        print(f"   {nm}: CTA+DIP 50/50 {N.fmt(a)}\n      CTA+{dipw}{'+' + rv if rv else ''} equal {N.fmt(b)}")
        if nm == "D":
            qd = (b["sr"] > a["sr"], b["mdd"] >= a["mdd"])
        else:
            qc = (b["sr"] > a["sr"], b["mdd"] >= a["mdd"])
        allthree, _ = combo([o["CTA"], o["DIP"], o["REV"]])
        print(f"      (reported) CTA+DIP+REV equal {N.fmt(N.st(allthree))}")
    if rv or q1:
        print(f"Q3: Sharpe higher D {qd[0]} C {qc[0]}; drawdown no worse D {qd[1]} C {qc[1]} -> {'PASS' if all(qd) and all(qc) else 'FAIL'}")
    else:
        print("Q3: no new sleeve passed Q1 / Q2 -> CTA + DIP 50/50 stays")
    print("done")
