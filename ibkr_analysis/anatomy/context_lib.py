"""Shared building blocks for Layer 4 (frozen Layers 1-3 rebuilt on the one-source SPY 1m 2016-2023 panel).
Everything is causal: a value at a candle uses only data up to that candle's close."""
import numpy as np
import pandas as pd

NM = 390
TF_ENDS = {"5m": list(range(4, NM, 5)), "15m": list(range(14, NM, 15)), "30m": list(range(29, NM, 30)),
           "1h": list(range(59, 360, 60)) + [389], "4h": [239, 389], "daily": [389]}
N_OF = {"5m": 5, "15m": 5, "30m": 5, "1h": 4, "4h": 3, "daily": 3}
RANK = {"15m": 1, "1h": 2, "4h": 3, "daily": 4}


class Panel:
    def __init__(self, parq):
        A = pd.read_parquet(parq); A["d"] = A["d"].astype(str)
        cnt = A.groupby("d").m.agg(["max", "size"])
        self.DAYS = np.array(sorted(cnt[(cnt["max"] == 959) & (cnt["size"] >= 300)].index)); D = self.D = len(self.DAYS)
        A = A[A.d.isin(self.DAYS)]; self.di = {d: i for i, d in enumerate(self.DAYS)}
        self.G = {}
        for c in ("open", "high", "low", "close", "volume"):
            g = np.full((D, NM), np.nan); g[A.d.map(self.di).values, A.m.values - 570] = A[c].values
            self.G[c] = pd.DataFrame(g.T).ffill().bfill().values.T if c != "volume" else np.nan_to_num(g)
        self.YEAR = np.array([d[:4] for d in self.DAYS])
        self.WEEK = pd.PeriodIndex(pd.to_datetime(self.DAYS), freq="W-FRI"); self.MONTH = pd.PeriodIndex(pd.to_datetime(self.DAYS), freq="M")
        self._bars = {}

    def bars(self, tf):
        if tf in self._bars:
            return self._bars[tf]
        G, D = self.G, self.D
        ends = TF_ENDS[tf]; starts = [0] + [e + 1 for e in ends[:-1]]; nb = len(ends)
        o = G["open"][:, starts].ravel(); c = G["close"][:, ends].ravel()
        h = np.stack([G["high"][:, s:e + 1].max(1) for s, e in zip(starts, ends)], 1).ravel()
        l = np.stack([G["low"][:, s:e + 1].min(1) for s, e in zip(starts, ends)], 1).ravel()
        v = np.stack([G["volume"][:, s:e + 1].sum(1) for s, e in zip(starts, ends)], 1)
        med = np.full(v.shape, np.nan)
        for i in range(20, D):
            med[i] = np.median(v[i - 20:i], 0)
        day = np.repeat(np.arange(D), nb); bar = np.tile(np.arange(nb), D); endm = np.tile(np.array(ends), D)
        pc = np.r_[np.nan, c[:-1]]
        tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc))); tr[0] = h[0] - l[0]
        atr = pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().values
        st, piv = layer1(h, l, c, N_OF[tf])
        B = dict(o=o, h=h, l=l, c=c, v=v.ravel(), rv=(v / med).ravel(), day=day, bar=bar, endm=endm, key=day * 1000 + endm,
                 nb=nb, atr=atr, st=st, piv=piv, yr=self.YEAR[day], n=len(c))
        self._bars[tf] = B
        return B

    # ---------- frozen Layer 2 levels ----------
    def profile(self, days):
        G = self.G
        tp = np.concatenate([(G["high"][i] + G["low"][i] + G["close"][i]) / 3 for i in days]); v = np.concatenate([G["volume"][i] for i in days])
        s = pd.Series(v).groupby(np.round(tp, 1)).sum().sort_index()
        if s.sum() <= 0:
            return None
        px, vol = s.index.values, s.values; p = int(np.argmax(vol)); lo = hi = p; tot = vol[p]
        while tot < 0.70 * vol.sum():
            up = vol[hi + 1] if hi + 1 < len(vol) else -1; dn = vol[lo - 1] if lo - 1 >= 0 else -1
            if up >= dn:
                hi += 1; tot += up
            else:
                lo -= 1; tot += dn
        return px[p], px[hi], px[lo]

    def day_levels(self):
        """per day: array of (price, from_minute_index) for PDH PDL PDC ORH ORL PWH PWL PMH PML POC VAH VAL wPOC wVAH wVAL."""
        if hasattr(self, "_dl"):
            return self._dl
        G, out = self.G, {}
        wk_prof, mo_cache = {}, {}
        for i in range(1, self.D):
            L = [(G["high"][i - 1].max(), 0), (G["low"][i - 1].min(), 0), (G["close"][i - 1, -1], 0),
                 (G["high"][i, :30].max(), 30), (G["low"][i, :30].min(), 30)]
            pw = np.where(self.WEEK < self.WEEK[i])[0]
            if len(pw):
                wk = self.WEEK[pw[-1]]; wd = np.where(self.WEEK == wk)[0]
                L += [(G["high"][wd].max(), 0), (G["low"][wd].min(), 0)]
                if wk not in wk_prof:
                    wk_prof[wk] = self.profile(list(wd))
                if wk_prof[wk]:
                    L += [(x, 0) for x in wk_prof[wk]]
            pm = np.where(self.MONTH < self.MONTH[i])[0]
            if len(pm):
                md = np.where(self.MONTH == self.MONTH[pm[-1]])[0]
                L += [(G["high"][md].max(), 0), (G["low"][md].min(), 0)]
            vp = self.profile([i - 1])
            if vp:
                L += [(x, 0) for x in vp]
            out[i] = np.array(L)
        self._dl = out
        return out

    def swing_levels(self):
        """array rows: price, known_key, broken_key, timeframe rank (frozen Layer 2: active from confirmation to a close beyond)."""
        if hasattr(self, "_sl"):
            return self._sl
        rows = []
        for tf, rk in RANK.items():
            B = self.bars(tf); N = N_OF[tf]
            for known, i, kind, p in B["piv"]:
                after = B["c"][known + 1:]
                hit = np.where(after > p)[0] if kind == "H" else np.where(after < p)[0]
                kb = B["key"][known + 1 + hit[0]] if len(hit) else 10 ** 9
                rows.append((p, B["key"][known], kb, rk))
        self._sl = np.array(rows)
        return self._sl

    def near_level(self, tf, j, price, band):
        """is `price` within `band` of any frozen level active at candle j of timeframe tf?"""
        B = self.bars(tf); i = B["day"][j]; e = B["endm"][j] - 570 if False else B["endm"][j]
        dl = self.day_levels().get(i)
        if dl is not None:
            act = dl[(dl[:, 1] <= e) | (tf == "daily")] if tf != "daily" else dl[dl[:, 1] == 0]
            if len(act) and np.min(np.abs(act[:, 0] - price)) <= band:
                return True
        S = self.swing_levels(); k = B["key"][j]
        m = (S[:, 1] <= k) & (S[:, 2] > k) & (S[:, 3] >= RANK.get(tf, 1))
        return bool(m.any() and np.min(np.abs(S[m, 0] - price)) <= band)


def layer1(h, l, c, N):
    """frozen Layer 1: combined state (+2 confirmed up, +1 new up, -1 new down, -2 confirmed down) and pivots (known, bar, kind, price)."""
    n = len(h); piv = []
    for i in range(N, n - N):
        if h[i] > h[i - N:i].max() and h[i] >= h[i + 1:i + N + 1].max():
            piv.append((i + N, i, "H", h[i]))
        if l[i] < l[i - N:i].min() and l[i] <= l[i + 1:i + N + 1].min():
            piv.append((i + N, i, "L", l[i]))
    piv.sort(); Hs, Ls, j, cur = [], [], 0, 0; st = np.zeros(n, int)
    for t in range(n):
        while j < len(piv) and piv[j][0] <= t:
            (Hs if piv[j][2] == "H" else Ls).append(piv[j][3]); j += 1
        a = 0
        if len(Hs) >= 2 and len(Ls) >= 2:
            a = 1 if (Hs[-1] > Hs[-2] and Ls[-1] > Ls[-2]) else -1 if (Hs[-1] < Hs[-2] and Ls[-1] < Ls[-2]) else 0
        if Hs and c[t] > Hs[-1]:
            cur = 1
        elif Ls and c[t] < Ls[-1]:
            cur = -1
        st[t] = (2 if a == 1 else 1) if cur == 1 else (-2 if a == -1 else -1) if cur == -1 else 0
    return st, piv


def forward(B, K, same_day):
    c = B["c"]; f = np.full(len(c), np.nan); f[:-K] = c[K:] / c[:-K] - 1
    if same_day:
        f[:-K][B["day"][K:] != B["day"][:-K]] = np.nan
    return f


def first_touch(B, entries, dirs, K, same_day):
    """+1 if price reaches +1 ATR in the expected direction before -1 ATR within K candles (closes), -1 if the reverse, 0 neither."""
    out = np.zeros(len(entries))
    for n_, (j, d) in enumerate(zip(entries, dirs)):
        a = B["atr"][j]; p0 = B["c"][j]
        for u in range(j + 1, min(j + K + 1, B["n"])):
            if same_day and B["day"][u] != B["day"][j]:
                break
            x = d * (B["c"][u] - p0)
            if x >= a:
                out[n_] = 1; break
            if x <= -a:
                out[n_] = -1; break
    return out


def day_t(df, col="edge"):
    g = df.groupby("day")[col].mean()
    return 100 * df[col].mean(), (g.mean() / (g.std(ddof=1) + 1e-12) * np.sqrt(len(g)) if len(g) > 2 else np.nan)
