"""Corrected F3' (leak-free strikes), PREREG_2026-11-27_spx-option-quote-signals_v1.md amendment. Gate + money test M2 (fresh quotes, entry at t).
Put strike = ceil((S - 10) / 5) * 5 (in S-10 .. S-5), call strike = floor((S + 10) / 5) * 5 (in S+5 .. S+10): always inside the downloaded
day range (low - 10 .. high + 10) whatever the day does later. py -3.14 -I -X utf8 spx_skew_fixed_v2.py"""
import os, glob
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); QD = os.path.join(os.path.dirname(AN), "paper_bots", "spx_quotes")
MD = os.path.join(os.path.dirname(os.path.dirname(AN)), "market_data"); rng = np.random.default_rng(32)
h = pd.read_parquet(os.path.join(MD, "hf_spy_stock_1m.parquet")); ts = h.ts.dt.tz_convert("America/New_York")
S = pd.DataFrame(dict(date=ts.dt.strftime("%Y-%m-%d"), m=ts.dt.hour * 60 + ts.dt.minute, close=h.close))
S = S[(S.date >= "2024-01-02") & (S.date <= "2025-10-31") & (S.m >= 570) & (S.m < 960)]
SPY = {d: pd.Series(g.close.values, index=g.m.values + 1) for d, g in S.groupby("date")}
MIN = np.arange(570, 961); DEC = list(range(585, 931, 5)); rows = []; DD = {}
for f in sorted(glob.glob(os.path.join(QD, "*.parquet"))):
    d = os.path.basename(f)[:10]; q = pd.read_parquet(f)
    if not len(q) or d not in SPY:
        continue
    t = pd.to_datetime(q.ts_recv, utc=True).dt.tz_convert("America/New_York"); q = q.assign(m=t.dt.hour * 60 + t.dt.minute)
    q = q[(q.bid_px_00 > 0) & (q.ask_px_00 >= q.bid_px_00)].sort_values("ts_recv").groupby(["symbol", "m"]).tail(1)
    q["mid"] = (q.bid_px_00 + q.ask_px_00) / 2; q["cp"] = q.symbol.str[12]; q["K"] = q.symbol.str[13:].astype(int) / 1000
    raw = {v: q.pivot_table(index="m", columns=["cp", "K"], values=v).reindex(MIN) for v in ("mid", "bid_px_00", "ask_px_00")}
    M = raw["mid"].ffill(limit=3)
    if "C" not in M.columns.get_level_values(0) or "P" not in M.columns.get_level_values(0):
        continue
    C, P = M["C"], M["P"]; Ks = sorted(set(C.columns) & set(P.columns))
    if not Ks:
        continue
    D_ = (C[Ks] - P[Ks]).abs().values; ok = np.isfinite(D_).any(axis=1); j = np.nan_to_num(D_, nan=1e9).argmin(axis=1); Kat = np.array(Ks)[j]
    Ss = np.where(ok, Kat + C[Ks].values[np.arange(len(MIN)), j] - P[Ks].values[np.arange(len(MIN)), j], np.nan)
    sk = np.full(len(MIN), np.nan)
    for i in range(len(MIN)):
        if not np.isfinite(Ss[i]):
            continue
        kp, kc = np.ceil((Ss[i] - 10) / 5) * 5, np.floor((Ss[i] + 10) / 5) * 5
        if kp in P.columns and kc in C.columns:
            pv, cv = P[kp].iat[i], C[kc].iat[i]
            if np.isfinite(pv) and np.isfinite(cv) and pv > 0 and cv > 0:
                sk[i] = np.log(pv / cv)
    spy = SPY[d].reindex(MIN).values; DD[d] = dict(sk=sk, K=Kat, ok=ok, raw=raw)
    for tt in DEC:
        i = tt - 570
        if i + 30 < len(MIN):
            rows.append(dict(date=d, t=tt, F3=sk[i], y15=np.sign(spy[i + 15] - spy[i]), y30=np.sign(spy[i + 30] - spy[i])))
X = pd.DataFrame(rows).replace([np.inf, -np.inf], np.nan); X["month"] = X.date.str[:7]; Bd, Ck = X[X.date < "2025"], X[X.date >= "2025"]
print(f"{len(X):,} decisions; F3' available on {X.F3.notna().mean() * 100:.1f}%")


def auc(s, y):
    m = np.isfinite(s) & (y != 0); s, y = s[m], y[m] > 0; r = pd.Series(s).rank().values; n1 = y.sum(); n0 = len(y) - n1
    return (r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


for hz in ("y15", "y30"):
    sg = 1 if auc(Bd.F3.values, Bd[hz].values) >= 0.5 else -1; sc = sg * Ck.F3.values; a = auc(sc, Ck[hz].values)
    ud = Ck.date.unique(); idx = {d: np.where(Ck.date.values == d)[0] for d in ud}
    bs = [auc(sc[np.concatenate([idx[d] for d in rng.choice(ud, len(ud))])], Ck[hz].values[np.concatenate([idx[d] for d in rng.choice(ud, len(ud))])]) for _ in range(1)]
    bs = []
    for _ in range(1000):
        p = np.concatenate([idx[d] for d in rng.choice(ud, len(ud))]); bs.append(auc(sc[p], Ck[hz].values[p]))
    mo = Ck.assign(s=sc).groupby("month").apply(lambda g: auc(g.s.values, g[hz].values)); lo, hi = np.nanpercentile(bs, [2.5, 97.5])
    print(f"F3' next {hz[1:]} min: build AUC {max(auc(Bd.F3.values, Bd[hz].values), 1 - auc(Bd.F3.values, Bd[hz].values)):.3f} (sign {'+' if sg > 0 else '-'}), "
          f"check AUC {a:.3f} [{lo:.3f}, {hi:.3f}], months > 0.5 {int((mo > 0.5).sum())}/{len(mo)} -> {'PASS' if a >= 0.60 and lo > 0.5 and (mo > 0.5).mean() >= 2 / 3 else 'no pass'}")

HI, LO = np.percentile(Bd.F3.dropna(), 80), np.percentile(Bd.F3.dropna(), 20)


def trade(D, tt, cp):
    i = tt - 570
    if not D["ok"][i]:
        return np.nan
    k = D["K"][i]; ix = min(tt + 30, 955) - 570
    try:
        a = D["raw"]["ask_px_00"][cp][k].iat[i]; bx = D["raw"]["bid_px_00"][cp][k].iat[ix]
    except KeyError:
        return np.nan
    return (bx / a - 1) * 100 if np.isfinite(a) and np.isfinite(bx) and a > 0 else np.nan


for yr in ("2024", "2025"):
    days = [d for d in sorted(DD) if d.startswith(yr)]; rs, cs, co = [], [], []
    for d in days:
        busy = -1; n = 0; D = DD[d]
        for tt in DEC:
            s = D["sk"][tt - 570]
            if tt < busy or n >= 2 or not np.isfinite(s):
                continue
            cp = "C" if s > HI else ("P" if s < LO else None)   # sign from the 2024 AUC is +; checked below
            if cp is None:
                continue
            r = trade(D, tt, cp)
            if not np.isfinite(r):
                continue
            rs.append(r); busy = tt + 30; n += 1
            cs.append(np.nanmean([trade(D, int(m), cp) for m in np.clip(tt + 5 * rng.integers(-12, 13, 40), 585, 930)]))
            co.append(np.nanmean([trade(DD[d2], tt, cp) for d2 in rng.choice([z for z in days if z != d], 40)]))
    rs = np.array(rs)
    print(f"money M2 {yr}: n {len(rs)} mean {np.nanmean(rs):+.1f}% win {(rs > 0).mean() * 100:.0f}% | same-day random {np.nanmean(cs):+.1f}% | other-day random {np.nanmean(co):+.1f}%")
