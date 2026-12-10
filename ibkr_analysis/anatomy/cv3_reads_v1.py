#!/usr/bin/env python3
"""The three card-v2 votes from 1-minute bars (PREREG_2026-12-08_card-v2-three-reads-forward-paper_v1.md). ONE coding, used by the parity check
and by the forward recorder. Bars: columns di, m (END minute 571..960), open, high, low, close. Uses nothing after the decision minute."""
import numpy as np, pandas as pd
SLOTS = (635, 695, 755, 815, 875)


def reads(b):
    days = np.sort(b.di.unique()); nd = len(days)
    piv = lambda c: b.pivot(index="di", columns="m", values=c).reindex(index=days, columns=range(571, 961)).to_numpy(float)   # noqa: E731
    C = pd.DataFrame(piv("close")).ffill(axis=1, limit=5).to_numpy(); O, Hh, Ll = piv("open"), piv("high"), piv("low"); O = np.where(np.isfinite(O), O, C); Hh = np.where(np.isfinite(Hh), Hh, C); Ll = np.where(np.isfinite(Ll), Ll, C)
    last = np.array([np.flatnonzero(np.isfinite(C[i]))[-1] if np.isfinite(C[i]).any() else 0 for i in range(nd)]); dC = C[np.arange(nd), last]; fr = {}
    for nm, L in (("5m", 5), ("1h", 60)):
        nb = -(-390 // L); cl = np.column_stack([C[:, min(L * (j + 1) - 1, 389)] for j in range(nb)]); ok = np.isfinite(cl); fr[nm] = dict(L=L, ok=ok, start=np.r_[0, np.cumsum(ok.sum(1))[:-1]], cl=cl[ok])

    def trend(nm, i, k, price):
        F = fr[nm]; cnt = min((k + 1) // F["L"], F["ok"].shape[1])
        if cnt and not F["ok"][i, :cnt].all(): return 0
        e = F["start"][i] + cnt
        if e - 22 < 0: return 0
        w = F["cl"][e - 22:e]; now = (w[-19:].sum() + price) / 20.0; was = w[:20].mean()
        return 1 if (price > now and now > was) else (-1 if (price < now and now < was) else 0)

    rows = []
    for i in range(1, nd):
        for t in SLOTS:
            k = t - 571; p_ = C[i, k]
            if not np.isfinite(p_): continue
            O0 = O[i, 0]; pc = dC[i - 1]; Hs = np.nanmax(Hh[i, :k + 1]); Ls = np.nanmin(Ll[i, :k + 1]); rng = Hs - Ls; r2b = 0
            if rng >= 0.003 * p_ and abs(p_ - O0) <= 0.3 * rng:
                if (min(O0, p_) - Ls) >= 0.5 * rng: r2b = 1
                elif (Hs - max(O0, p_)) >= 0.5 * rng: r2b = -1
            gap = O0 / pc - 1.0
            rows.append(dict(d=int(days[i]), t=int(t), gap_up_holds=int(gap >= 0.005 and p_ >= O0), long_upper_tail=int(r2b == -1), dip_in_rising_hour=int(trend("5m", i, k, p_) == -1 and trend("1h", i, k, p_) == 1)))
    return pd.DataFrame(rows, columns=["d", "t", "gap_up_holds", "long_upper_tail", "dip_in_rising_hour"])
