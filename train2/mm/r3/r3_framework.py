"""Round-3 specialist framework (PREREG_2026-11-26_specialist-book-r3_v1.md). Shared data and helpers; the source modules r3_<group>.py use it.

Data (paths from env, laptop defaults):
  R3_BD   lockbox build dir (base/<year>.parquet with date, minute, B_open/high/low/close/volume; minute 570 = the 09:30-09:31 bar)
  R3_VIX  VIX_History.csv (DATE, CLOSE)   R3_ES  ES 1-minute parquet (ts UTC, open/high/low/close/volume)   R3_ON  overnight features (roll guard)

Conventions (READ THESE):
  * days: full regular sessions only (early closes removed), 2016-01-04 .. 2025-10-31. i = day index.
  * O, H, L, C, V: arrays (ND, 390); column j = the minute bar 09:30+j .. 09:31+j New York. C[i, j] is known at 09:31+j.
    j = 0 first bar, j = 29 ends 10:00, j = 59 ends 10:30, j = 385 is the 15:55-15:56 bar (our standard intraday exit), j = 389 ends 16:00.
  * Daily bars: dO = O[:, 0], dH = H.max(1), dL = L.min(1), dC = C[:, 389], rng = dH - dL. Indicators on daily bars at day i use days <= i only.
  * F.vix_close[i] = VIX close of day i; F.vix_prev[i] = VIX close of day i - 1. F.wd[i] weekday (0 = Monday). F.tdm[i] trading day of month
    (1 = first), F.tdm_left[i] trading days left in the month (0 = last day).
  * Fills: F.first_hit(i, level, side, j0, j1) for a stop order (buy stop: side +1 fills when H >= level, at max(level, O[j]));
    F.limit_hit(i, level, side, j0, j1) for a limit order (buy limit: side +1 fills when L <= level, at min(level, O[j])).
    F.run(i, side, j_in, entry, stop=None, target=None, j_end=385) holds from the minute after j_in; exits at the stop / target or at C[i, j_end].
  * F.bp(side, entry, exit) = side * (exit / entry - 1) * 1e4 - F.COST  (F.COST = 1 bp a round trip). A stop-and-reverse pays COST twice.
  * ES 24-hour: F.es_close_at(i, off) = last ES close at or before (midnight New York of day i + off minutes), NaN if stale > 30 min; off may be
    negative (e.g. -360 = 18:00 the previous evening). F.es_bars(i, off0, off1) -> dict of arrays (off, o, h, l, c, v) for ES minutes in
    [off0, off1). F.es_night_ok[i] is False on roll nights (use it for any rule spanning the night).
  * Results: each module's build(F) returns {setup_name: [(i, pnl_bp), ...]} with i the entry day and pnl net of cost. Multi-day trades are
    booked on the entry day.
"""
import os
import numpy as np, pandas as pd

BD = os.environ.get("R3_BD", r"D:\0dte\ibkr_analysis\minute_matrix\holdout_work_lockbox\build\full")
VXF = os.environ.get("R3_VIX", r"D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv")
ESF = os.environ.get("R3_ES", r"D:\0dte\market_data\hf_gemini\es_futures_1m_pre20251103.parquet")
ONF = os.environ.get("R3_ON", r"D:\0dte\ibkr_analysis\anatomy\optB_out_v1\overnight_es_features_v1.parquet")
EARLY = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03"}


class Frame:
    COST = 1.0

    def __init__(self, load_es=True):
        b = pd.concat([pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_open", "B_high", "B_low", "B_close", "B_volume"])
                       for y in range(2016, 2026)], ignore_index=True)
        b["date"] = b.date.astype(str).str[:10]; b["minute"] = b.minute.astype(int); b = b[~b.date.isin(EARLY)]
        self.days = sorted(b.date.unique()); self.ND = len(self.days); self.di = {d: k for k, d in enumerate(self.days)}
        inn = (b.minute >= 570) & (b.minute <= 959); ix = b.date.map(self.di).values
        M = {}
        for c in ("B_open", "B_high", "B_low", "B_close", "B_volume"):
            g = np.full((self.ND, 390), np.nan); g[ix[inn], b.minute.values[inn] - 570] = b[c].values[inn]
            M[c] = np.nan_to_num(g) if c == "B_volume" else pd.DataFrame(g.T).ffill().bfill().values.T
        self.O, self.H, self.L, self.C, self.V = M["B_open"], M["B_high"], M["B_low"], M["B_close"], M["B_volume"]
        self.dO, self.dH, self.dL, self.dC = self.O[:, 0], self.H.max(1), self.L.min(1), self.C[:, 389]; self.rng = self.dH - self.dL
        self.yr = np.array([d[:4] for d in self.days]); dts = pd.to_datetime(pd.Series(self.days)); self.wd = dts.dt.weekday.values
        ym = np.array([d[:7] for d in self.days]); self.tdm = np.zeros(self.ND, int); self.tdm_left = np.zeros(self.ND, int)
        for m_ in np.unique(ym):
            k = np.where(ym == m_)[0]; self.tdm[k] = np.arange(1, len(k) + 1); self.tdm_left[k] = np.arange(len(k) - 1, -1, -1)
        V = pd.read_csv(VXF); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); vx = V.set_index("date").CLOSE
        self.vix_close = pd.Series([vx.get(d, np.nan) for d in self.days]).ffill().values; self.vix_prev = np.r_[np.nan, self.vix_close[:-1]]
        self.es_night_ok = np.array([d in set(pd.read_parquet(ONF).date) for d in self.days]) if os.path.exists(ONF) else np.ones(self.ND, bool)
        if load_es:
            es = pd.read_parquet(ESF, columns=["ts", "open", "high", "low", "close", "volume"]).sort_values("ts").reset_index(drop=True)
            self.t64 = pd.to_datetime(es.ts, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None).values.astype("datetime64[m]").astype(np.int64)
            self.eo, self.eh, self.el, self.ec, self.ev = (es[c].values.astype(float) for c in ("open", "high", "low", "close", "volume"))
            self.ev = np.nan_to_num(self.ev); self.d0 = np.array([np.datetime64(d, "m").astype(np.int64) for d in self.days])

    # ---------- fills
    def first_hit(self, i, level, side, j0, j1=389):
        if j0 > j1 or not np.isfinite(level):
            return None
        seg = self.H[i, j0:j1 + 1] >= level if side > 0 else self.L[i, j0:j1 + 1] <= level
        if not seg.any():
            return None
        j = j0 + int(np.argmax(seg)); o = self.O[i, j]
        return j, (max(level, o) if side > 0 else min(level, o))

    def limit_hit(self, i, level, side, j0, j1=389):
        if j0 > j1 or not np.isfinite(level):
            return None
        seg = self.L[i, j0:j1 + 1] <= level if side > 0 else self.H[i, j0:j1 + 1] >= level
        if not seg.any():
            return None
        j = j0 + int(np.argmax(seg)); o = self.O[i, j]
        return j, (min(level, o) if side > 0 else max(level, o))

    def run(self, i, side, j_in, entry, stop=None, target=None, j_end=385):
        for j in range(j_in + 1, j_end + 1):
            if stop is not None and ((side > 0 and self.L[i, j] <= stop) or (side < 0 and self.H[i, j] >= stop)):
                return (min(stop, self.O[i, j]) if side > 0 else max(stop, self.O[i, j])), "stop"
            if target is not None and ((side > 0 and self.H[i, j] >= target) or (side < 0 and self.L[i, j] <= target)):
                return (max(target, self.O[i, j]) if side > 0 else min(target, self.O[i, j])), "target"
        return self.C[i, j_end], "time"

    def bp(self, side, e, x):
        return side * (x / e - 1) * 1e4 - self.COST

    # ---------- ES 24-hour
    def es_close_at(self, i, off):
        T = self.d0[i] + off; k = np.searchsorted(self.t64, T, side="right") - 1
        return self.ec[k] if (k >= 0 and T - self.t64[k] <= 30) else np.nan

    def es_bars(self, i, off0, off1):
        a, z = np.searchsorted(self.t64, self.d0[i] + off0, side="left"), np.searchsorted(self.t64, self.d0[i] + off1, side="left")
        return dict(off=self.t64[a:z] - self.d0[i], o=self.eo[a:z], h=self.eh[a:z], l=self.el[a:z], c=self.ec[a:z], v=self.ev[a:z])

    # ---------- indicators (on any 1-D array, causal)
    @staticmethod
    def sma(x, n):
        return pd.Series(x).rolling(n).mean().values

    @staticmethod
    def ema(x, n):
        return pd.Series(x).ewm(span=n, adjust=False).mean().values

    @staticmethod
    def wilder(x, n):
        return pd.Series(x).ewm(alpha=1 / n, adjust=False).mean().values

    def true_range(self):
        pc = np.r_[self.dC[0], self.dC[:-1]]; return np.maximum.reduce([self.rng, np.abs(self.dH - pc), np.abs(self.dL - pc)])

    def atr(self, n):
        return self.wilder(self.true_range(), n)

    @staticmethod
    def rsi(x, n):
        s = pd.Series(x); d = s.diff(); u = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
        return (100 - 100 / (1 + u / dn.replace(0, np.nan))).values

    def bars(self, i, k):
        """k-minute bars of day i from 09:30: (end j, open, high, low, close, volume) arrays; bar b covers j in [b*k, b*k+k-1]."""
        n = 390 // k; ends = np.arange(k - 1, n * k, k); st = ends - (k - 1)
        return dict(j=ends, o=self.O[i, st], h=np.array([self.H[i, a:e + 1].max() for a, e in zip(st, ends)]),
                    l=np.array([self.L[i, a:e + 1].min() for a, e in zip(st, ends)]), c=self.C[i, ends], v=np.array([self.V[i, a:e + 1].sum() for a, e in zip(st, ends)]))
