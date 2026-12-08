#!/usr/bin/env python3
"""PREREG_2026-12-08_roan-maverick-step2_v1.md. ONE run. Reuses rm_train2_v1 (step 1) for data and indicators.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore rm2_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rm_train2_v1 as M
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import wv11_train2_v2 as WV
RES = os.path.join(HERE, "rm2_result_v1.json"); PER = M.PER; COST = M.COST


def sig_lens(X, bias, thr):
    """M.sig_B with the score threshold as a parameter (identical otherwise)"""
    o, h, l, c, v = (X[k].to_numpy(float) for k in "ohlcv"); ema, rsi, dmi, rma, sma, lag = M.ema, M.rsi, M.dmi, M.rma, M.sma, M.lag
    eF, eM, eS = ema(c, 20), ema(c, 50), ema(c, 200); r = rsi(c, 14); mc = ema(c, 12) - ema(c, 26); hist = mc - ema(mc, 9)
    dp, dm, adx = dmi(h, l, c, 14); tr = M.tr_(h, l, c); tr[0] = np.nan; at = rma(tr, 14); ap = M.pct_rank(at, 100); va = sma(v, 20)
    with np.errstate(divide="ignore", invalid="ignore"): rv = np.where(va > 0, v / va, np.nan)
    bull, bear = c > o, c < o; hp = lag(hist)
    lT = 7 * (eF > eM) + 7 * (eM > eS) + 6 * (c > eF); sT = 7 * (eF < eM) + 7 * (eM < eS) + 6 * (c < eF)
    lM = np.where(r > 50, np.where(r >= 75, 4, 10), 0) + 5 * (hist > 0) + 5 * (hist > hp); sM = np.where(r < 50, np.where(r <= 25, 4, 10), 0) + 5 * (hist < 0) + 5 * (hist < hp)
    lS = 10 * (dp > dm) + 10 * ((dp > dm) & (adx >= 20)); sS = 10 * (dm > dp) + 10 * ((dm > dp) & (adx >= 20))
    lV = np.where(bull & (rv >= 1.5), 20, np.where(bull & (rv >= 1.0), 12, np.where(bull, 6, 0))); sV = np.where(bear & (rv >= 1.5), 20, np.where(bear & (rv >= 1.0), 12, np.where(bear, 6, 0)))
    b = np.nan_to_num(bias, nan=0.0); lH = np.where(b == 1, 20, np.where(b == 0, 10, 0)); sH = np.where(b == -1, 20, np.where(b == 0, 10, 0))
    L = (lT + lM + lS + lV + lH).astype(float); S_ = (sT + sM + sS + sV + sH).astype(float)
    ok = np.isfinite(eS) & np.isfinite(lag(eS, 5)) & np.isfinite(r) & np.isfinite(hist) & np.isfinite(hp) & np.isfinite(adx) & np.isfinite(ap) & np.isfinite(rv) & np.isfinite(at)
    hv = ap >= 90; tu = (c > eS) & (eS > lag(eS, 5)) & (adx >= 20); td = (c < eS) & (eS < lag(eS, 5)) & (adx >= 20)
    lc = (L >= thr) & (lag(L) < thr) & ~(td & ~hv) & ~hv & ok & np.isfinite(lag(L)); sc = (S_ >= thr) & (lag(S_) < thr) & ~(tu & ~hv) & ~hv & ok & np.isfinite(lag(S_))
    return lc & ~sc, sc & ~lc, at


def lens_trades(X, ls, ss, at, same_day, stop_m, tgt_r):
    """M.engine_B with stop / target as parameters; returns (entry index, entry day, side, cents, bars held)"""
    o, h, l, c = (X[k].to_numpy(float) for k in "ohlc"); di = X.di.to_numpy(); t_ = X.t.to_numpy(); last = X["last"].to_numpy(); n = len(X)
    side = 0; ent = stop = t2 = 0.0; tb = -1; rows = []
    def close(px, i): rows.append((tb, int(di[tb]), side, side * (px / ent - 1) * 68000.0, i - tb))
    for i in range(n):
        if side != 0 and i > tb:
            if side == 1:
                if l[i] <= stop: close(min(o[i], stop), i); side = 0
                elif h[i] >= t2: close(max(o[i], t2), i); side = 0
            else:
                if h[i] >= stop: close(max(o[i], stop), i); side = 0
                elif l[i] <= t2: close(min(o[i], t2), i); side = 0
        can = not (same_day and (t_[i] > M.LAST_ENTRY or last[i]))
        for want, sg in ((1, ls[i]), (-1, ss[i])):
            if sg and side != want and can and np.isfinite(at[i]):
                if side != 0: close(c[i], i)
                side = want; ent = c[i]; risk = stop_m * at[i]; stop = ent - want * risk; t2 = ent + want * tgt_r * risk; tb = i
                break
        if same_day and last[i] and side != 0: close(c[i], i); side = 0
    if side != 0: close(c[-1], n - 1)
    return rows


def don_trades(X, nin, nout, adx_bar):
    """M.engine_A on M.sig_A('A3') with the look-backs / ADX bar as parameters; returns (entry index, entry day, side, cents, bars held)"""
    h, l, c = (X[k].to_numpy(float) for k in "hlc"); _, _, adx = M.dmi(h, l, c, 14)
    hh = M.lag(pd.Series(h).rolling(nin).max().to_numpy()); ll = M.lag(pd.Series(l).rolling(nout).min().to_numpy()); F = np.zeros(len(X), bool)
    S = dict(el=(c > hh) & (adx > adx_bar), xl=c < ll, es=F, xs=F, stop=0.0, hold=0)
    rows = M.engine_A(X, S, False); idx = {}; out = []
    di = X.di.to_numpy(); o = X.o.to_numpy(float)
    # engine_A reports the entry DAY; recover the entry bar index as the fill bar (signal bar + 1) by replaying the positions
    el, xl = np.nan_to_num(S["el"].astype(float)).astype(bool), np.nan_to_num(S["xl"].astype(float)).astype(bool)
    pos = desired = 0; held = 0; starts = []
    for i in range(1, len(X)):
        if desired != pos:
            if desired != 0: starts.append(i); held = 0
            pos = desired
        if pos != 0: held += 1
        if pos == 1: desired = 0 if xl[i] else 1
        else: desired = 1 if el[i] else 0
    assert len(starts) == len(rows), "replay mismatch"
    return [(s, d, sd, y, hd) for s, (d, sd, y, hd) in zip(starts, rows)]


def year_table(T):
    y = T.y - COST; g = pd.DataFrame(dict(yr=T.d // 10000, y=y)).groupby("yr").y.agg(["size", "mean"])
    return {int(k): (int(r["size"]), round(float(r["mean"]), 1)) for k, r in g.iterrows()}


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    rng = np.random.default_rng(13)
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    rsi_down_days = set()
    for p in PER:
        R = WV.period(p); rsi_down_days |= set(int(d) for d in R.loc[R.N2 == -1, "d"])
    cells = {"P1 Lens long 60m as designed": ("lens", 60, False, 1), "L1 Donchian 55/20 15m as designed": ("don", 15, False, 1), "L2 Lens short 60m same-day": ("lens", 60, True, -1)}
    nb_lens = {"base": (70, 1.5, 3.0), "thr 65": (65, 1.5, 3.0), "thr 75": (75, 1.5, 3.0), "stop 1.25": (70, 1.25, 3.0), "stop 1.75": (70, 1.75, 3.0), "target 2.5R": (70, 1.5, 2.5), "target 3.5R": (70, 1.5, 3.5)}
    nb_don = {"base": (55, 20, 20), "in 45": (45, 20, 20), "in 65": (65, 20, 20), "out 15": (55, 15, 20), "out 25": (55, 25, 20), "adx 15": (55, 20, 15), "adx 25": (55, 20, 25)}
    out = {}
    for name, (kind, tf, sd, side) in cells.items():
        per_nb = {}; chance_parts = []; base_rows = []
        for series in (("early", "check"), ("build",)):
            B = M.minute_series(series); X = M.resample(B, tf); bias = M.htf_bias(B, X)
            for nb, prm in (nb_lens if kind == "lens" else nb_don).items():
                if kind == "lens":
                    ls, ss, at = sig_lens(X, bias, prm[0]); rows = lens_trades(X, ls, ss, at, sd, prm[1], prm[2])
                else:
                    rows = don_trades(X, *prm)
                T = pd.DataFrame(rows, columns=["i", "d", "side", "y", "held"]); T = T[(T.side == side) & T.d.map(M.period_of).notna()]
                per_nb.setdefault(nb, []).append(T)
                if nb == "base": chance_parts.append((X, T)); base_rows.append(T)
        Tb = pd.concat(base_rows, ignore_index=True)
        # chance: draws per series, combined by trade count
        tot = 0.0; n_all = 0; ps = []
        real = Tb.y.mean(); draws = np.zeros(2000)
        for X, T in chance_parts:
            if len(T) == 0: continue
            c = X.c.to_numpy(float) if kind == "lens" else X.o.to_numpy(float); di = X.di.to_numpy(); yr = di // 10000; t_ = X.t.to_numpy()
            dayend = pd.Series(np.arange(len(X))).groupby(di).transform("max").to_numpy(); pools = {}
            for y_, hd in set(zip(T.d // 10000, T.held)):
                j = np.flatnonzero((yr == y_) & (np.arange(len(X)) + hd < len(X)))
                if sd: j = j[(t_[j] <= M.LAST_ENTRY) & (j + hd <= dayend[j])]
                pools[(y_, hd)] = j
            keys = list(zip(T.d // 10000, T.held)); sides = T.side.to_numpy()
            for k in range(2000):
                s = 0.0
                for (y_, hd), s_ in zip(keys, sides):
                    j = pools[(y_, hd)]
                    if len(j): jj = j[rng.integers(len(j))]; s += s_ * (c[jj + hd] / c[jj] - 1) * 68000.0
                draws[k] += s
            n_all += len(T)
        draws /= max(n_all, 1); p = float((draws >= real).mean())
        nbs = {}
        for nb, parts in per_nb.items():
            T = pd.concat(parts, ignore_index=True); y = T.y - COST
            nbs[nb] = dict(n=int(len(T)), after=round(float(y.mean()), 1), score=round(float(H.score(y.to_numpy(), T.d.to_numpy())), 2))
        nb_pos = sum(v["after"] > 0 for k, v in nbs.items() if k != "base")
        yt = year_table(Tb); cnt = [m for n_, m in yt.values() if n_ >= 10]; bad_years = sum(m <= 0 for m in cnt)
        on = Tb.d.isin(rsi_down_days); ov = dict(rsi_down_days=dict(n=int(on.sum()), after=round(float((Tb.y[on] - COST).mean()), 1) if on.any() else None),
                                                other_days=dict(n=int((~on).sum()), after=round(float((Tb.y[~on] - COST).mean()), 1) if (~on).any() else None))
        surv = p < 0.01 and nb_pos >= 5 and bad_years <= 2
        out[name] = dict(SURVIVES=surv, n=int(len(Tb)), real_before=round(float(real), 1), random_same_hold_mean=round(float(draws.mean()), 1), p=round(p, 4),
                         neighbours_above_zero=f"{nb_pos}/6", neighbours=nbs, years=yt, counted_years_not_above_zero=f"{bad_years}/{len(cnt)}", overlap=ov)
        print(name, json.dumps({k: v for k, v in out[name].items() if k not in ("neighbours", "years")}))
        print("   neighbours", nbs); print("   years", yt)
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
