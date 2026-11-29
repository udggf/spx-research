"""Fast E2 exit (same rule as audit_ag_task3_v1.e2_exit): exit at the first of (a) a 1h rejection - inside the current hour the close is back
below the hour's open after the hour's high reached the highest of the last 19 completed hourly highs (mirror for a put) - or (b) a 5m
candle closing on the wrong side of its 20-bar middle line twice after being on the right side; cap 60 min. Per-day arrays are built once,
so each call is a short numpy scan instead of a pandas filter per minute."""
import numpy as np, pandas as pd


def make_e2(BY, days, di, day, hours_before):
    CACHE = {}

    def prep(d):
        if d in CACHE: return CACHE[d]
        T = BY[d]; m = T.m.values.astype(int); o, h, l, c = (T[k].values.astype(float) for k in "ohlc")
        hh0, ll0 = hours_before(d); b = (m - 570) // 60
        # per minute j (by row): bucket open, running high / low inside the bucket, close; per bucket: max / min of the last 19 hourly values
        bo = np.empty(len(m)); rh = np.empty(len(m)); rl = np.empty(len(m))
        for k in range(len(m)):
            if k == 0 or b[k] != b[k - 1]: bo[k], rh[k], rl[k] = o[k], h[k], l[k]
            else: bo[k], rh[k], rl[k] = bo[k - 1], max(rh[k - 1], h[k]), min(rl[k - 1], l[k])
        nbk = int(b.max()) + 1; HH, LL = {}, {}
        for q in range(nbk):
            prev = T[m < 570 + 60 * q].assign(b=lambda z: (z.m - 570) // 60).groupby("b")
            HH[q], LL[q] = max((hh0 + list(prev.h.max()))[-19:]), min((ll0 + list(prev.l.min()))[-19:])
        X5 = pd.concat([day(x, 5) for x in days[di[d] - 3:di[d]]] + [day(d, 5)], ignore_index=True)
        c5 = X5.c.values; mid5 = pd.Series(c5).rolling(20).mean().values; n_prev = sum(len(day(x, 5)) for x in days[di[d] - 3:di[d]])
        t5 = day(d, 5).m.values; fin = {int(v) + 5 - 1: n_prev + i for i, v in enumerate(t5)}      # minute j at which 5m bar i finishes (j + 1 = start + 5)
        CACHE[d] = (m, c, b, bo, rh, rl, HH, LL, c5, mid5, fin); return CACHE[d]

    def e2(d, t, sgn, cap=60):
        end = min(t + 1 + cap, 959); m, c, b, bo, rh, rl, HH, LL, c5, mid5, fin = prep(d)
        pos = {int(v): k for k, v in enumerate(m)}
        for j in range(t + 1, end - 1):
            k = pos.get(j)
            if k is None:                                   # minute missing: original uses the last bar at or before j in this hour
                ks = np.nonzero((m <= j) & (b == (j - 570) // 60))[0]; k = ks[-1] if len(ks) else None
            if k is not None and b[k] == (j - 570) // 60:
                q = b[k]
                if (sgn > 0 and c[k] < bo[k] and rh[k] >= HH[q]) or (sgn < 0 and c[k] > bo[k] and rl[k] <= LL[q]):
                    return min(max(t + 2, j + 2), end)
            i5 = fin.get(j)
            if i5 is not None and i5 >= 22 and sgn * (c5[i5 - 2] - mid5[i5 - 2]) > 0 and sgn * (c5[i5 - 1] - mid5[i5 - 1]) < 0 and sgn * (c5[i5] - mid5[i5]) < 0:
                return min(max(t + 2, j + 2), end)
        return end
    return e2
