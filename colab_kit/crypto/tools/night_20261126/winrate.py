"""PREREG_2026-11-26_cta-winrate_v1.md (D:\\0dte\\colab_kit\\crypto). train2: cd ~/cdip && nice -n 10 ~/venv/bin/python -I -W ignore winrate.py"""
import os
import sys

import numpy as np
import pandas as pd

HOME = os.path.expanduser("~")
sys.path.insert(0, f"{HOME}/cdip")
import night as NT  # noqa: E402
from crypto_perp_cta.config import CTAConfig  # noqa: E402
from crypto_perp_cta.signals import prepare_bars, sig_donchian, sig_ewmac, sig_atr_breakout, BARS_PER_YEAR  # noqa: E402

H4 = NT.H4


def rsi(c, n=2):
    d = c.diff(); u = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 * u / (u + dn)


def setup(B, F, syms, cfg=CTAConfig(), k=1.0):
    idx = pd.Index(sorted(set().union(*[B[s].index for s in syms])))
    T, N = len(idx), len(syms)
    W0, R, FF, C, A, RS = (np.zeros((T, N)) for _ in range(6))
    live = np.zeros((T, N), bool)
    per_v = cfg.target_vol / np.sqrt(BARS_PER_YEAR); min_v = cfg.min_ann_vol / np.sqrt(BARS_PER_YEAR)
    for j, s in enumerate(syms):
        h = prepare_bars(B[s], cfg)
        comb = ((sig_donchian(h, cfg) + sig_ewmac(h, cfg) + sig_atr_breakout(h, cfg)) / 3.0).clip(-1, 1)
        rv = h["rv14"].clip(lower=min_v)
        w = comb * (per_v / rv)
        ok = pd.Series(np.arange(len(h)) >= cfg.warmup_bars, index=h.index)
        w = w.where(ok, 0.0).fillna(0.0)
        nxt = h["close"].shift(-1) / h["close"] - 1.0
        W0[:, j] = w.reindex(idx).fillna(0.0).values
        R[:, j] = nxt.reindex(idx).fillna(0.0).values
        FF[:, j] = F[s].reindex(idx + H4).fillna(0.0).values
        live[:, j] = ok.reindex(idx).fillna(False).values
        C[:, j] = h["close"].reindex(idx).ffill().bfill().values
        A[:, j] = h["atr14"].reindex(idx).ffill().bfill().values
        RS[:, j] = rsi(h["close"]).reindex(idx).fillna(50.0).values
    n_act = np.maximum(1, live.sum(axis=1))
    div = cfg.diversification_div * np.sqrt(n_act / 4.0)
    W0 = np.clip(W0 / div[:, None], -cfg.max_coin_leverage, cfg.max_coin_leverage)
    raw = (np.vstack([np.zeros((1, N)), W0[:-1]]) * np.vstack([np.zeros((1, N)), R[:-1]])).sum(axis=1)
    port_rv = pd.Series(raw).rolling(cfg.port_rv_window, min_periods=30).std()
    gov = (cfg.target_vol / np.sqrt(BARS_PER_YEAR) / port_rv.replace(0, np.nan)).clip(cfg.gov_min, cfg.gov_max).fillna(1.0).values
    TGT = np.clip(W0 * gov[:, None], -cfg.max_coin_leverage, cfg.max_coin_leverage) * k
    return dict(idx=idx, TGT=TGT, R=R, F=FF, C=C, A=A, RS=RS, k=k, db=cfg.deadband)


def loop(S, TGT):
    R = S["R"]; T, N = TGT.shape
    pos = np.zeros_like(TGT); turn = np.zeros_like(TGT); cur = np.zeros(N)
    for t in range(T):
        d = np.abs(TGT[t] - cur)
        upd = (d >= S["db"] * S["k"]) | ((TGT[t] == 0) & (cur != 0))
        turn[t] = np.where(upd, d, 0.0)
        cur = np.where(upd, TGT[t], cur)
        pos[t] = cur
        gr = 1.0 + (cur * R[t]).sum()
        cur = cur * (1.0 + R[t]) / gr if gr > 0 else cur * 0
    return pos, turn


def overlay(S, base_sign, entry=None, bank=None):
    TGT, C, A, RS = S["TGT"], S["C"], S["A"], S["RS"]
    T, N = TGT.shape
    out = TGT.copy()
    for j in range(N):
        ep, entered, skip, banked, stopped, wait, ref, a0 = 0, False, False, False, False, 0, 0.0, 0.0
        for t in range(T):
            s = base_sign[t, j]
            if s != ep:
                ep, entered, skip, banked, stopped, wait = s, False, False, False, False, 0
            if ep == 0:
                continue
            if skip or stopped:
                out[t, j] = 0.0; continue
            if not entered:
                if entry is None:
                    entered = True
                else:
                    thr, W, fallback = entry
                    pull = RS[t, j] < thr if ep > 0 else RS[t, j] > 100 - thr
                    if pull or (wait >= W and fallback):
                        entered = True
                    elif wait >= W:
                        skip = True
                    wait += 1
                if not entered:
                    out[t, j] = 0.0; continue
                ref, a0 = C[t, j], A[t, j]
            if bank is not None and a0 > 0:
                fav = ep * (C[t, j] - ref) / a0
                if not banked and fav >= bank:
                    banked = True
                elif banked and fav <= 0:
                    stopped = True; out[t, j] = 0.0; continue
            out[t, j] = TGT[t, j] * (0.5 if banked else 1.0)
    return out


def evaluate(S, pos, turn, fee):
    pnl = pos * S["R"] - pos * S["F"] - turn * fee / 1e4
    ts = pd.to_datetime(S["idx"] + 2 * H4, unit="ms", utc=True)
    net = pd.DataFrame({"net": pnl.sum(axis=1)}, index=ts)
    gross = pos * S["R"] - pos * S["F"]
    eps = []
    for j in range(pos.shape[1]):
        sg = np.sign(pos[:, j]); st0 = None
        for t in range(len(sg) + 1):
            cur = sg[t] if t < len(sg) else 0
            if st0 is not None and cur != sg[st0]:
                # entry fee + rebalances inside the episode + exit fee (a direct flip's turnover is split between the two episodes)
                f_ = abs(pos[st0, j]) + turn[st0 + 1:t, j].sum() + abs(pos[t - 1, j])
                eps.append(gross[st0:t, j].sum() - f_ * fee / 1e4); st0 = None
            if st0 is None and cur != 0:
                st0 = t
    e = np.array(eps)
    return NT.daily(net), e


def show(nm, r, e):
    x = NT.st(r)
    w = e[e > 0]; l = e[e <= 0]
    print(f"   {nm:7s} {NT.fmt(x)}\n           trades {len(e)} won {np.mean(e > 0):.1%} | avg win {w.mean()*1e4 if len(w) else 0:+.0f} bp "
          f"avg loss {l.mean()*1e4 if len(l) else 0:+.0f} bp (of equity)", flush=True)
    return dict(sr=x["sr"], cagr=x["cagr"], mdd=x["mdd"], win=float(np.mean(e > 0)), n=len(e))


VERS = {"base": (None, None), "Ea": ((25, 12, True), None), "Eb": ((25, 12, False), None), "B3": (None, 3.0), "B6": (None, 6.0),
        "Ea+B3": ((25, 12, True), 3.0), "Ea+B6": ((25, 12, True), 6.0), "Eb+B3": ((25, 12, False), 3.0), "Eb+B6": ((25, 12, False), 6.0)}


def run_all(B, F, syms, fee, names, k=1.0):
    S = setup(B, F, syms, k=k)
    pos0, _ = loop(S, S["TGT"]); sign0 = np.sign(pos0)
    res, daily = {}, {}
    for nm in names:
        en, bk = VERS[nm]
        TG = S["TGT"] if nm == "base" else overlay(S, sign0, en, bk)
        pos, turn = loop(S, TG)
        r, e = evaluate(S, pos, turn, fee)
        res[nm] = show(nm, r, e); daily[nm] = r
    return res, daily


if __name__ == "__main__":
    BD, FD = NT.load_D()
    CORE4 = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT"]
    S = setup(BD, FD, CORE4); pos, turn = loop(S, S["TGT"]); r0, _ = evaluate(S, pos, turn, 5.0)
    ref = NT.daily(NT.run(BD, FD, CORE4))
    j = pd.concat([r0, ref], axis=1).dropna()
    print(f"CANARY base vs night.run (D): max |daily diff| {np.abs(j.iloc[:, 0] - j.iloc[:, 1]).max():.2e} over {len(j)} days", flush=True)

    print("\n=== D core4 5 bps ===", flush=True)
    RD, DD = run_all(BD, FD, CORE4, 5.0, list(VERS))
    ok = {n: v for n, v in RD.items() if n != "base" and v["sr"] >= RD["base"]["sr"] - 0.10}
    pick = max(ok, key=lambda n: ok[n]["win"]) if ok else None
    print(f"D choice (highest win rate with SR >= base - 0.10 = {RD['base']['sr'] - 0.10:+.2f}): {pick}", flush=True)
    if pick is None:
        print("   none qualifies; highest-SR version:", max((n for n in RD if n != "base"), key=lambda n: RD[n]["sr"]))
        sys.exit(0)

    BC, FC = NT.load_C(0.0003)
    CC = ["BTCUSDT", "ETHUSDT", "XRPUSDT"]
    print(f"\n=== C core3 10 bps fund 0.03%/d (look 6): base vs {pick} ===", flush=True)
    RC, DC = run_all(BC, FC, CC, 10.0, ["base", pick])
    b, c = RC["base"], RC[pick]
    dd = (DC[pick] - DC["base"]).dropna().values
    rng = np.random.default_rng(5)
    pb = float(np.mean(dd[rng.integers(0, len(dd), (10000, len(dd)))].mean(1) <= 0))
    c1 = c["win"] >= b["win"] + 0.10; c2 = c["sr"] >= b["sr"] - 0.15; c3 = c["cagr"] > 0
    print(f"VERDICT: C win {c['win']:.1%} vs base {b['win']:.1%} (+10pp: {c1}); SR {c['sr']:+.2f} vs {b['sr']:+.2f} (>= base-0.15: {c2}); "
          f"CAGR {c['cagr']:+.1%} (>0: {c3}) -> {'PASS' if c1 and c2 and c3 else 'FAIL'}")
    print(f"   paired daily diff C: {dd.mean()*1e4:+.2f} bp/day, P(diff<=0) {pb:.4f}; 65% reached on D: {RD[pick]['win'] >= 0.65}, on C: {c['win'] >= 0.65}")
    for k in (1.0, 1.5):
        for nm_, B_, F_, sy, fee in (("D", BD, FD, CORE4, 5.0), ("C", BC, FC, CC, 10.0)):
            S = setup(B_, F_, sy, k=k); p0, _ = loop(S, S["TGT"])
            pos, turn = loop(S, overlay(S, np.sign(p0), *VERS[pick]))
            r, e = evaluate(S, pos, turn, fee); x = NT.st(r)
            print(f"   {pick} k={k} {nm_}: CAGR {x['cagr']:+.1%} -> ~${5000*x['cagr']:,.0f}/yr on $5,000, maxDD {x['mdd']:+.0%}, won {np.mean(e > 0):.0%}", flush=True)
    print("done")
