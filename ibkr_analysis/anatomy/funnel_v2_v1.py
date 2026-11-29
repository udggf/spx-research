"""v2 9-layer human-trader funnel. Rules: PREREG_2026-11-22_v2-9layer-funnel.md (owner revision 2, N = 110). 2016-23 only.
python -I funnel_v2_v1.py <panel> <spy_daily.csv> <VIX> <VIX3M> <events> <dividends> <A_trades.csv> <out dir>"""
import math
import os
import sys
from itertools import combinations, product

import numpy as np
import pandas as pd
from scipy.stats import norm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import Panel, layer1  # noqa: E402
from a100_features_v2 import afml_bar, _adf_t  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
PANEL, DAILY, VIXF, VIX3F, EVF, DIVF, ATRADES, OUT = sys.argv[1:9]
DES, CON = [str(y) for y in range(2016, 2020)], [str(y) for y in range(2020, 2024)]
COMM, SLIP, BORROW = 0.009, 0.01, 0.003
N_TOTAL, N_STRICT = 110, 110 + 29 + 428291
rng = np.random.default_rng(110)


# ===================================================================== data (forward total-return adjustment, as v2 structural)
def load(cut="2023-12-31"):
    S = pd.read_csv(DAILY); S["date"] = S.date.astype(str).str[:10]; S = S[(S.date >= "2015-01-01") & (S.date <= cut)].reset_index(drop=True)
    n = len(S); dv = pd.read_csv(DIVF); dv = dv[dv.ex_date <= cut]; exd = list(zip(dv.ex_date, dv.amount))
    for y in range(2015, 2019):
        for m in (3, 6, 9, 12):
            f = pd.Timestamp(y, m, 1); f = f + pd.Timedelta(days=(4 - f.weekday()) % 7 + 14)
            if f.strftime("%Y-%m-%d") < "2018-03-16":
                exd.append((f.strftime("%Y-%m-%d"), None))
    Dv = np.zeros(n); cl = S.close.values
    for e, a in exd:
        k = int(np.searchsorted(S.date.values, e))
        if 0 < k < n:
            Dv[k] += a if a is not None else 0.004 * cl[k - 1]
    tr = np.empty(n); tr[0] = cl[0]
    for k in range(1, n):
        tr[k] = tr[k - 1] * (cl[k] + Dv[k]) / cl[k - 1]
    fac = tr / cl
    for c in ("open", "high", "low", "close"):
        S[c] = S[c] * fac
    V = pd.read_csv(VIXF); V["d"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); V = V.set_index("d")
    V3 = pd.read_csv(VIX3F); V3["d"] = pd.to_datetime(V3.DATE).dt.strftime("%Y-%m-%d"); V3 = V3.set_index("d")
    S["vix"] = V.CLOSE.reindex(S.date).ffill().values; S["vix3m"] = V3.CLOSE.reindex(S.date).ffill().values
    E = pd.read_csv(EVF); E = E[(E.unscheduled == 0) & (E.date <= cut)]
    P = Panel(PANEL); pidx = {d: i for i, d in enumerate(P.DAYS) if d <= cut}
    pf = np.array([fac[k] if (k := int(np.searchsorted(S.date.values, d))) < n and S.date.values[k] == d else np.nan for d in P.DAYS])
    G = {c: P.G[c] * pf[:, None] for c in ("open", "high", "low", "close")}; G["volume"] = P.G["volume"]
    return S, E, pidx, G


def rsi(x, p):
    s = pd.Series(x); d = s.diff(); u = d.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


class World:
    """everything a playbook needs, computed causally from one load()."""

    def __init__(self, cut="2023-12-31"):
        S, E, pidx, G = load(cut); self.S, self.E, self.G = S, E, G
        self.o, self.h, self.l, self.c, self.v = (S[k].values for k in ("open", "high", "low", "close", "volume"))
        self.v = self.v.astype(float); n = self.n = len(S); self.dates = S.date.values; self.yr = S.date.str[:4].values
        self.idx = {d: k for k, d in enumerate(self.dates)}; self.st = int(np.argmax(self.dates >= "2016-01-01"))
        c, h, l = self.c, self.h, self.l
        self.vix = S.vix.values; self.vprev = shift(self.vix, 1); ew = pd.Series(self.vix).ewm(alpha=0.05, adjust=False).mean().values
        self.ewprev = shift(ew, 1); self.ivts_prev = shift(self.vix / S.vix3m.values, 1)
        self.calm = (self.vprev < 35) & (self.vprev < self.ewprev); self.crisis = self.vprev >= 35
        pc = shift(c, 1); trr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
        self.atr14 = pd.Series(trr).rolling(14).mean().values; self.atr10 = pd.Series(trr).rolling(10).mean().values
        self.sma = {k: pd.Series(c).rolling(k).mean().values for k in (5, 20, 200)}
        self.r2 = rsi(c, 2); self.ret = np.r_[np.nan, c[1:] / c[:-1] - 1]
        self.st1, piv = layer1(h, l, c, 3)                                  # frozen Layer 1 daily N = 3
        swl = np.full(n, np.nan)
        for known, i, kind, p in sorted(piv):
            if kind == "L":
                swl[known:] = p
        self.swing_low = swl
        wk = pd.to_datetime(S.date).dt.to_period("W-FRI").values; self.wk = wk
        wlow = pd.Series(l).groupby(wk).transform("min").values; whigh = pd.Series(h).groupby(wk).transform("max").values
        firstk = {}
        for k in range(n):
            firstk.setdefault(wk[k], k)
        prevwk_low, prevwk_high = np.full(n, np.nan), np.full(n, np.nan)
        for k in range(n):
            f0 = firstk[wk[k]]
            if f0 > 0:
                prevwk_low[k], prevwk_high[k] = wlow[f0 - 1], whigh[f0 - 1]
        self.pwl, self.pwh, self.week_first = prevwk_low, prevwk_high, np.array([firstk[w] for w in wk])
        self.relvol = self.v / pd.Series(self.v).rolling(20).median().shift(1).values
        # frozen Layer 1 rule A on daily bars (N = 3): +1 HH + HL, -1 LH + LL, 0 mixed ("shaking zone") - REPORTED breakdown only
        ra = np.zeros(n, int); Hs, Ls, jj = [], [], 0; pv = sorted(piv)
        for t in range(n):
            while jj < len(pv) and pv[jj][0] <= t:
                (Hs if pv[jj][2] == "H" else Ls).append(pv[jj][3]); jj += 1
            if len(Hs) >= 2 and len(Ls) >= 2:
                ra[t] = 1 if (Hs[-1] > Hs[-2] and Ls[-1] > Ls[-2]) else (-1 if (Hs[-1] < Hs[-2] and Ls[-1] < Ls[-2]) else 0)
        self.ruleA = ra
        B = dict(h=h, l=l, c=c, v=self.v, n=n, yr=self.yr); FA, self.dstar = afml_bar(B)
        self.cs, self.vpin, self.ent = FA["a_cs_bp"], FA["a_vpin"], FA["a_entropy"]; self.FA = FA
        des = np.isin(self.yr, DES)
        self.cs_med, self.vpin_med, self.ent_med = (float(np.nanmedian(x[des])) for x in (self.cs, self.vpin, self.ent))
        lc = pd.Series(c); sig = c * lc.pct_change().ewm(span=36, adjust=False).std().values; fc = np.zeros(n)
        for f_, sl_, sc in ((16, 64, 3.75), (32, 128, 2.65), (64, 256, 1.87)):
            fc += np.clip(sc * (lc.ewm(span=f_, adjust=False).mean() - lc.ewm(span=sl_, adjust=False).mean()).values / sig, -20, 20)
        self.fc = np.clip(fc / 3 * 1.10, -20, 20)
        self.vol_a = lc.pct_change().ewm(span=36, adjust=False).std().values * math.sqrt(252)
        pi = np.array([pidx.get(d, -1) for d in self.dates]); self.pi = pi; ok = pi >= 0; pp = np.clip(pi, 0, None)
        Cm, Hm, Lm, Vm = G["close"], G["high"], G["low"], G["volume"]
        self.p1400 = np.where(ok, Cm[pp, 269], np.nan)
        r10 = Cm[:, 388] / Cm[:, 379] - 1; sdw = pd.Series(r10).rolling(60).std().shift(1).values
        hi_ = Hm[:, :389].max(1); lo_ = Lm[:, :389].min(1); pos_ = np.where(hi_ > lo_, (Cm[:, 388] - lo_) / (hi_ - lo_), 0.5)
        vw = Vm[:, 380:389].sum(1); vwm = pd.Series(vw).rolling(20).median().shift(1).values
        self.e_r, self.e_sd, self.e_pos, self.e_vr = (np.where(ok, a[pp], np.nan) for a in (r10, sdw, pos_, vw / vwm))
        self.ydrift = pd.Series(self.ret).groupby(self.yr).mean().to_dict()
        self.yco = pd.Series(np.r_[self.o[1:] / c[:-1] - 1, np.nan]).groupby(self.yr).mean().to_dict()
        self.yc14 = pd.Series(self.p1400 / shift(c, 2) - 1).groupby(self.yr).mean().to_dict()


# ===================================================================== trades
def trade(W, pb, i_in, i_out, side, px_in, px_out, kind, mkt_legs, risk, days_short=0):
    if not (np.isfinite(px_in) and np.isfinite(px_out)) or px_in <= 0:
        return None
    cost = (COMM + SLIP * mkt_legs) / px_in + (BORROW * days_short / 252 if side < 0 else 0)
    r = side * (px_out / px_in - 1) - cost; y = W.yr[i_in]; hd = max(i_out - i_in, 0)
    base = {"cc": hd * W.ydrift[y], "co": W.yco[y], "c14": W.yc14[y]}[kind]
    return dict(pb=pb, i_in=i_in, i_out=i_out, side=side, ret=r, exc=r - side * base, cost=cost, kind=kind, h=hd, yr=y,
                date_in=W.dates[i_in], date_out=W.dates[i_out], risk=risk)


def run_B(W, band="OFF", rv="OFF", cs="OFF", stop="none", exit_="sma5", l1=True):
    c, l, o, n = W.c, W.l, W.o, W.n
    sig = (W.r2 + shift(W.r2, 1) < 35) & (c > W.sma[200])
    if l1:
        sig &= (W.calm | W.crisis)
    if band != "OFF":
        lv = np.column_stack([W.swing_low, shift(l, 1), W.pwl, W.sma[200]])
        d = (c[:, None] - lv) / W.atr14[:, None]; d = np.where(lv <= c[:, None], d, np.inf)
        sig &= np.nanmin(np.where(np.isfinite(d), d, np.inf), 1) <= band
    if rv != "OFF":
        sig &= W.relvol >= rv
    if cs != "OFF":
        sig &= W.cs < W.cs_med
    out = []; i = W.st
    while i < n - 1:
        if not sig[i]:
            i += 1; continue
        stp = l[i] - stop * W.atr14[i] if stop != "none" else -np.inf
        j = i + 1; px = None; legs = 0
        while j < n:
            if l[j] <= stp:
                px = min(o[j], stp); legs = 1; break
            if exit_ == "sma5" and c[j] > W.sma[5][j]:
                px = c[j]; break
            if exit_ == "ou":
                rr = math.log(c[j] / c[i])
                if rr >= OU_RULE[0] or rr <= -OU_RULE[1] or j - i >= 20:
                    px = c[j]; break
            j += 1
        if px is None:                                                # still open at the end of the data: closed at the last close
            j = n - 1; px = c[j]
        t_ = trade(W, "B", i, j, 1, c[i], px, "cc", legs, (c[i] - stp) / c[i] if stop != "none" else 2 * W.atr14[i] / c[i])
        if t_:
            out.append(t_)
        i = j + 1
    return out


def run_C(W, rv="OFF", cs="OFF", exit_="flip", trail=False, l1=True):
    c, h, l, o, n = W.c, W.h, W.l, W.o, W.n
    first_up = np.zeros(n, bool); first_dn = np.zeros(n, bool)
    for k in range(W.st, n):
        f0 = W.week_first[k]
        if np.isfinite(W.pwh[k]) and c[k] > W.pwh[k] and not (c[f0:k] > W.pwh[k]).any():
            first_up[k] = True
        if np.isfinite(W.pwl[k]) and c[k] < W.pwl[k] and not (c[f0:k] < W.pwl[k]).any():
            first_dn[k] = True
    sl = first_up & (W.fc > 0); ss = first_dn & (W.fc < 0)
    if l1:
        sl &= W.st1 == 2; ss &= W.st1 == -2
    for m in (sl, ss):
        if rv != "OFF":
            m &= W.relvol >= rv
        if cs != "OFF":
            m &= W.cs < W.cs_med
    out = []; i = W.st
    while i < n - 1:
        side = 1 if sl[i] else (-1 if ss[i] else 0)
        if not side:
            i += 1; continue
        best = c[i]; j = i + 1; px = None; legs = 0
        while j < n:
            stp = best - side * 3 * W.atr10[j - 1]
            if trail and ((side > 0 and l[j] <= stp) or (side < 0 and h[j] >= stp)):
                px = min(o[j], stp) if side > 0 else max(o[j], stp); legs = 1; break
            if exit_ == "flip" and np.sign(W.fc[j]) != side:
                px = c[j]; break
            best = max(best, c[j]) if side > 0 else min(best, c[j]); j += 1
        if px is None:                                                # still open at the end of the data: closed at the last close
            j = n - 1; px = c[j]
        t_ = trade(W, "C", i, j, side, c[i], px, "cc", legs, 3 * W.atr10[i] / c[i], days_short=j - i)
        if t_:
            out.append(t_)
        i = j + 1
    return out


def run_D(W):
    out = []
    for d in sorted(set(W.E[W.E.event.isin(["CPI", "NFP"])].date)):
        k = W.idx.get(d)
        if k is not None and k - 1 >= W.st:
            t_ = trade(W, "D", k - 1, k, 1, W.c[k - 1], W.c[k], "cc", 0, 2 * W.atr14[k - 1] / W.c[k - 1])
            if t_:
                out.append(t_)
    for d in sorted(set(W.E[W.E.event == "FOMC_RATE"].date)):
        k = W.idx.get(d)
        if k is not None and k - 2 >= W.st and W.pi[k] >= 0:
            t_ = trade(W, "D", k - 2, k, 1, W.c[k - 2], W.p1400[k], "c14", 1, 2 * W.atr14[k - 2] / W.c[k - 2])
            if t_:
                out.append(t_)
    out.sort(key=lambda t: t["i_in"]); keep = []; busy = -1
    for t_ in out:                                                    # one D position at a time
        if t_["i_in"] >= busy:
            keep.append(t_); busy = t_["i_out"]
    return keep


def run_E(W, l1=False, l2=False, l3=False):
    out = []
    for i in range(W.st, W.n - 1):
        r, sd = W.e_r[i], W.e_sd[i]
        if not (np.isfinite(r) and np.isfinite(sd)) or abs(r) <= 1.5 * sd:
            continue
        if l1 and not W.calm[i]:
            continue
        if l2 and not ((r > 0 and W.e_pos[i] >= 0.9) or (r < 0 and W.e_pos[i] <= 0.1)):
            continue
        if l3 and not (W.e_vr[i] >= 1.0):
            continue
        side = -int(np.sign(r)); t_ = trade(W, "E", i, i + 1, side, W.c[i], W.o[i + 1], "co", 0, 2 * W.atr14[i] / W.c[i], days_short=1)
        if t_:
            out.append(t_)
    return out


AT = pd.read_csv(ATRADES)


def run_A(W, row, ksd=1.0, pt=0.5, l3=False, l1=True, variant="H", haircut=2.0):
    X = AT[(AT.row == row) & (AT.ksd == ksd) & (AT.pt == pt) & (AT.variant == variant)].sort_values("date_in")
    out = []; busy = ""
    for r in X.itertuples(index=False):
        k = W.idx.get(r.date_in); k2 = W.idx.get(r.date_out)
        if k is None or k < W.st or r.date_in <= busy:
            continue
        open_at_end = k2 is None                                      # exit after the data end (cut runs only): entry kept, result unknown
        if open_at_end:
            k2 = W.n - 1
        if not (W.vprev[k] < 35):                                    # fixed rail: no new A entries at VIX >= 35
            continue
        if l1 and not W.calm[k]:
            continue
        if l3 and not (W.vpin[k - 1] < W.vpin_med and W.ent[k - 1] > W.ent_med):
            continue
        maxloss = (r.width - r.credit) * 100
        if maxloss <= 0:
            continue
        net = (r.credit - r.exit_value) * 100 - 2.60 - 2 * haircut      # $2.60 commission + haircut per contract x 2 legs
        rr = net / maxloss if not open_at_end else float("nan")
        out.append(dict(pb=row, i_in=k, i_out=k2, side=1, ret=rr, exc=rr, cost=(2.60 + 2 * haircut) / maxloss, kind="A", h=k2 - k,
                        yr=W.yr[k], date_in=r.date_in, date_out=r.date_out, risk=1.0, why=r.why, open_end=open_at_end))
        busy = r.date_out
    return out


# ===================================================================== statistics
def tst(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return (float(x.mean()), float(x.mean() / (x.std(ddof=1) + 1e-18) * math.sqrt(len(x))), len(x)) if len(x) > 2 else (np.nan, np.nan, len(x))


def per(T, yrs):
    return [t for t in T if t["yr"] in yrs]


def score(T, key="exc"):
    d = tst([t[key] for t in per(T, DES)]); c = tst([t[key] for t in per(T, CON)])
    return dict(dn=d[2], dmean=d[0], dt=d[1], cn=c[2], cmean=c[0], ct=c[1],
                cyrs=sum(sum(t[key] for t in T if t["yr"] == y) > 0 for y in CON))


def plateau(grid, dims):
    """grid: dict cfg(tuple) -> design (t, n). Choice = max median t over cfg + one-step neighbours (n >= 20 only)."""
    keys = list(grid); best, bs = None, -np.inf; SC = {}
    for k in keys:
        if grid[k][1] < 20 or not np.isfinite(grid[k][0]):
            continue
        nb = [grid[k][0]]
        for di_, vals in enumerate(dims):
            p = vals.index(k[di_])
            for q in (p - 1, p + 1):
                if 0 <= q < len(vals):
                    kk = list(k); kk[di_] = vals[q]; kk = tuple(kk)
                    if kk in grid and grid[kk][1] >= 20 and np.isfinite(grid[kk][0]):
                        nb.append(grid[kk][0])
        s_ = float(np.median(nb)); SC[k] = s_
        if s_ > bs:
            best, bs = k, s_
    return best, bs, SC


def daily_lump(T, W, key="ret", w=1.0):
    """fix 22 Nov: no extra weighting - 'eq*' keys already include the position size (the first run scaled twice)."""
    d = np.zeros(W.n)
    for t in T:
        if np.isfinite(t[key]):
            d[t["i_out"]] += t[key]
    return d


def governor(T, W):
    """frozen rails: vol-target sizes (shares) / 2% risk (A); one position per playbook; open risk <= 6%; no entry on a day the book is
    down >= 2%; drawdown >= 15% -> new sizes x 0.5 until <= 10%. P&L recognised on exit days (lumped)."""
    T = sorted(T, key=lambda t: (t["i_in"], t["pb"])); eq = 1.0; peak = 1.0; cut = False; open_ = []; taken = []; day_pnl = {}
    pend = sorted(T, key=lambda t: t["i_in"]); ei = 0
    exits = []                                                          # (i_out, pnl, risk, pb)
    for i in range(W.st, W.n):
        still = []
        for e in open_:
            if e[0] <= i:
                pl_ = e[1] if np.isfinite(e[1]) else 0.0; eq *= (1 + pl_); day_pnl[i] = day_pnl.get(i, 0) + pl_
            else:
                still.append(e)
        open_ = still; peak = max(peak, eq); dd = 1 - eq / peak
        if dd >= 0.15:
            cut = True
        elif dd <= 0.10:
            cut = False
        while ei < len(pend) and pend[ei]["i_in"] < i:
            ei += 1
        while ei < len(pend) and pend[ei]["i_in"] == i:
            t = pend[ei]; ei += 1
            if any(e[3] == t["pb"] for e in open_) or day_pnl.get(i, 0) <= -0.02:
                continue
            if t["kind"] == "A":
                w = 0.02; risk = 0.02
            else:
                w = min(1.0, 0.10 / W.vol_a[i]) if np.isfinite(W.vol_a[i]) and W.vol_a[i] > 0 else 0.0; risk = w * t["risk"]
            w *= 0.5 if cut else 1.0; risk *= 0.5 if cut else 1.0
            if sum(e[2] for e in open_) + risk > 0.06:
                continue
            tt = dict(t); tt["w"] = w; tt["eqret"] = w * t["ret"]; tt["eqexc"] = w * t["exc"]; taken.append(tt)
            open_.append((t["i_out"], w * t["ret"], risk, t["pb"]))
    return taken


def psr(d, sr0=0.0):
    d = np.asarray(d, float)
    if d.std() == 0:
        return float("nan"), 0.0
    sr = d.mean() / d.std(); g3 = float(pd.Series(d).skew()); g4 = float(pd.Series(d).kurt() + 3)
    den = 1 - g3 * sr + (g4 - 1) / 4 * sr * sr
    return (float(norm.cdf((sr - sr0) * math.sqrt(len(d) - 1) / math.sqrt(den))) if den > 0 else float("nan")), sr


def sr0_of(srs, N):
    V = float(np.nanvar(srs)); e = 0.5772156649
    return math.sqrt(V) * ((1 - e) * norm.ppf(1 - 1 / N) + e * norm.ppf(1 - 1 / (N * math.e))) if V > 0 else 0.0


def cscv(Mx, S=16):
    blocks = np.array_split(np.arange(Mx.shape[0]), S); s1 = np.array([Mx[b].sum(0) for b in blocks]); s2 = np.array([(Mx[b] ** 2).sum(0) for b in blocks])
    nb = np.array([len(b) for b in blocks]); K = Mx.shape[1]; lam = []

    def sh(m):
        n_ = nb[m].sum(); mu = s1[m].sum(0) / n_; var = s2[m].sum(0) / n_ - mu ** 2
        return np.where(var > 0, mu / np.sqrt(np.maximum(var, 1e-300)), 0.0)
    for comb in combinations(range(S), S // 2):
        m = np.zeros(S, bool); m[list(comb)] = True; b = int(np.argmax(sh(m))); oo = sh(~m)
        w = (np.sum(oo < oo[b]) + 0.5 * np.sum(oo == oo[b]) + 0.5) / (K + 1); lam.append(math.log(w / (1 - w)))
    return float((np.array(lam) <= 0).mean())


def hhi(x):
    x = np.asarray(x, float)
    if len(x) < 2 or x.sum() == 0:
        return float("nan")
    w = x / x.sum(); return float(((w ** 2).sum() - 1 / len(x)) / (1 - 1 / len(x)))


def p_star(pp, pm, nyr, target=1.0):
    lo, hi = 1e-4, 1 - 1e-4; f = lambda p: (p * pp - (1 - p) * pm) / ((pp + pm) * math.sqrt(p * (1 - p))) * math.sqrt(nyr) - target
    if f(hi) < 0:
        return 1.0
    if f(lo) > 0:
        return 0.0
    for _ in range(80):
        m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) < 0 else (lo, m)
    return (lo + hi) / 2


# ===================================================================== OU rule for B exit (b): fitted on 2016-19, chosen on synthetic paths only
def fit_ou(W):
    x = np.log(W.c / W.sma[5]); des = np.isin(W.yr, DES) & np.isfinite(x) & np.isfinite(shift(x, 1))
    X = np.column_stack([np.ones(des.sum()), shift(x, 1)[des]]); b, *_ = np.linalg.lstsq(X, x[des], rcond=None)
    phi = float(b[1]); sig = float(np.std(x[des] - X @ b))
    T0 = run_B(W); x0 = float(np.median([x[t["i_in"]] for t in T0 if t["yr"] in DES]))
    mu = b[0] / (1 - phi); grid = np.linspace(0.5, 10, 20); P = np.zeros((10000, 21)); P[:, 0] = x0; z = rng.standard_normal((10000, 20))
    for t in range(1, 21):
        P[:, t] = mu * (1 - phi) + phi * P[:, t - 1] + sig * z[:, t - 1]
    pnl_path = P - x0; best, bs = None, -np.inf
    for pt in grid:
        for sl in grid:
            hit_p = pnl_path[:, 1:] >= pt * sig; hit_s = pnl_path[:, 1:] <= -sl * sig
            fp = np.where(hit_p.any(1), hit_p.argmax(1), 99); fs = np.where(hit_s.any(1), hit_s.argmax(1), 99)
            end = np.minimum(np.minimum(fp, fs), 19); fin = pnl_path[np.arange(10000), end + 1]
            s_ = fin.mean() / fin.std() if fin.std() > 0 else -np.inf
            if s_ > bs:
                bs, best = s_, (pt * sig, sl * sig)
    return best, dict(phi=phi, sigma=sig, x0=x0, mu=mu, pt_sigma=best[0] / sig, sl_sigma=best[1] / sig, synth_sr=bs)


# ===================================================================== search, ablation, gates
def build_all(W):
    """returns ledger: list of rows (pb, step, cfg, trades) + choices. Every row is a counted trial (N = 110)."""
    global OU_RULE
    OU_RULE, ou_info = fit_ou(W); L = []; CH = {}
    for row in ("A30", "A7"):
        L.append((row, "L4 alone", (1.0, 0.5, False), run_A(W, row, l1=False)))
        grid = {}; dims = [[0.75, 1.0, 1.5], [0.25, 0.5, 0.75], [False, True]]
        for cfg in product(*dims):
            T = run_A(W, row, *cfg); L.append((row, "L1+L3 grid", cfg, T)); s = score(T); grid[cfg] = (s["dt"], s["dn"])
        ch, sc_, _ = plateau(grid, dims); CH[row] = dict(cfg=ch, score=sc_)
        if ch is not None:
            for var in ("H", "F"):
                T = run_A(W, row, *ch, variant=var); L.append((row, f"full {var}", ch, governor(T, W)))
    L.append(("B", "L4 alone", None, run_B(W, l1=False)))
    dims = [["OFF", 0.5, 1.0, 2.0], ["OFF", 0.8, 1.0, 1.25], ["OFF", "ON"]]; grid = {}
    for cfg in product(*dims):
        T = run_B(W, *cfg); L.append(("B", "L1-L3 grid", cfg, T)); s = score(T); grid[cfg] = (s["dt"], s["dn"])
    chB, scB, _ = plateau(grid, dims); CH["B"] = dict(cfg=chB, score=scB)
    dims2 = [["none", 3.0, 2.0, 1.0], ["sma5", "ou"]]; grid2 = {}
    for cfg2 in product(*dims2):
        T = governor(run_B(W, *(chB or ("OFF", "OFF", "OFF")), stop=cfg2[0], exit_=cfg2[1]), W); L.append(("B", "full grid", cfg2, T))
        s = score(T, "eqexc"); grid2[cfg2] = (s["dt"], s["dn"])
    CH["B"]["full"] = plateau(grid2, dims2)[0]
    L.append(("C", "L4 alone", None, run_C(W, l1=False)))
    dims = [["OFF", 0.8, 1.0, 1.25], ["OFF", "ON"]]; grid = {}
    for cfg in product(*dims):
        T = run_C(W, *cfg); L.append(("C", "L1-L3 grid", cfg, T)); s = score(T); grid[cfg] = (s["dt"], s["dn"])
    chC, scC, _ = plateau(grid, dims); CH["C"] = dict(cfg=chC, score=scC); gC = {}
    for ex in ("flip", "trail_only"):
        T = governor(run_C(W, *(chC or ("OFF", "OFF")), exit_="flip" if ex == "flip" else "none", trail=True), W); L.append(("C", "full grid", (ex,), T))
        s = score(T, "eqexc"); gC[(ex,)] = (s["dt"], s["dn"])
    CH["C"]["full"] = plateau(gC, [["flip", "trail_only"]])[0]
    L.append(("D", "L4 alone", None, run_D(W))); L.append(("D", "full", None, governor(run_D(W), W))); CH["D"] = dict(cfg=None, full=None)
    dims = [[False, True]] * 3; grid = {}
    for cfg in product(*dims):
        T = run_E(W, *cfg); L.append(("E", "L1-L3 grid", cfg, T)); s = score(T); grid[cfg] = (s["dt"], s["dn"])
    chE, scE, _ = plateau(grid, dims); CH["E"] = dict(cfg=chE, score=scE)
    L.append(("E", "full", chE, governor(run_E(W, *(chE or (False, False, False))), W)))
    return L, CH, ou_info


W = World()
LEDGER, CHOICE, OU_INFO = build_all(W)
n_rows = len(LEDGER)


def find(pb, step, cfg=None):
    for p, s, c, T in LEDGER:
        if p == pb and s == step and (cfg is None or c == cfg):
            return T
    return []


# ablation rows per playbook
ABL = {}
for pb in ("A30", "A7"):
    ch = CHOICE[pb]["cfg"]
    ABL[pb] = [("L4 alone", find(pb, "L4 alone"), "exc"), ("+L1", find(pb, "L1+L3 grid", (1.0, 0.5, False)), "exc"),
               ("+L1+L3 (chosen)", find(pb, "L1+L3 grid", ch) if ch else [], "exc"), ("full (hold)", find(pb, "full H"), "eqexc"),
               ("full (force-close)", find(pb, "full F"), "eqexc")]
chB = CHOICE["B"]["cfg"] or ("OFF", "OFF", "OFF")
ABL["B"] = [("L4 alone", find("B", "L4 alone"), "exc"), ("+L1", find("B", "L1-L3 grid", ("OFF", "OFF", "OFF")), "exc"),
            ("+L1+L2", find("B", "L1-L3 grid", (chB[0], "OFF", "OFF")), "exc"), ("+L1+L2+L3 (chosen)", find("B", "L1-L3 grid", chB), "exc"),
            ("full (chosen stop/exit)", find("B", "full grid", CHOICE["B"]["full"]) if CHOICE["B"]["full"] else [], "eqexc")]
chC = CHOICE["C"]["cfg"] or ("OFF", "OFF")
ABL["C"] = [("L4 alone", find("C", "L4 alone"), "exc"), ("+L1 (= +L1+L2: break is the signal)", find("C", "L1-L3 grid", ("OFF", "OFF")), "exc"),
            ("+L1+L2+L3 (chosen)", find("C", "L1-L3 grid", chC), "exc"),
            ("full (chosen exit)", find("C", "full grid", CHOICE["C"]["full"]) if CHOICE["C"]["full"] else [], "eqexc")]
ABL["D"] = [("L4 alone", find("D", "L4 alone"), "exc"), ("full", find("D", "full"), "eqexc")]
chE = CHOICE["E"]["cfg"] or (False, False, False)
ABL["E"] = [("L4 alone", find("E", "L1-L3 grid", (False, False, False)), "exc"), ("+L1", find("E", "L1-L3 grid", (True, False, False)), "exc"),
            ("+L1+L2", find("E", "L1-L3 grid", (True, True, False)), "exc"), ("+L1+L2+L3", find("E", "L1-L3 grid", (True, True, True)), "exc"),
            ("chosen L1-L3", find("E", "L1-L3 grid", chE), "exc"), ("full (chosen)", find("E", "full"), "eqexc")]
FULL = {"A30": ABL["A30"][3], "A7": ABL["A7"][3], "B": ABL["B"][-1], "C": ABL["C"][-1], "D": ABL["D"][-1], "E": ABL["E"][-1]}

# gate 1 with Holm across the 6 playbooks' full stacks
G = {}
for pb, (nm, T, key) in FULL.items():
    s = score(T, key); p = 1 - norm.cdf(s["ct"]) if np.isfinite(s["ct"]) else 1.0; G[pb] = dict(s, p=p)
alive = True
for k, pb in enumerate(sorted(G, key=lambda q: G[q]["p"])):
    alive = alive and G[pb]["p"] <= 0.05 / (len(G) - k); G[pb]["holm"] = alive
    G[pb]["g1"] = bool(alive and G[pb]["cn"] >= 20 and G[pb]["cmean"] > 0 and G[pb]["cyrs"] >= 3)
# gates 2-3 + reported, on every full stack
alld = np.isin(W.yr, DES + CON); cond = np.isin(W.yr, CON)
cache = {}


def rand_pool(kind, hd, y):
    key = (kind, hd, y)
    if key not in cache:
        js = np.where(W.yr == y)[0]; js = js[js + hd + 1 < W.n]; c, o = W.c, W.o
        if kind == "cc":
            rr = c[js + hd] / c[js] - 1
        elif kind == "co":
            rr = o[js + 1] / c[js] - 1
        else:
            js = js[js >= 2]; rr = W.p1400[js] / c[js - 2] - 1
        cache[key] = rr[np.isfinite(rr)]
    return cache[key]


SRS = {}
for pb, (nm, T, key) in FULL.items():
    g = G[pb]; d = daily_lump(T, W, "eqret") if key == "eqexc" else daily_lump(T, W)
    for t in T:
        t.setdefault("w", 1.0)
    real = sum(t["w"] * t["ret"] for t in T if t["yr"] in DES + CON); sims = np.zeros(8000)
    if pb.startswith("A"):
        row = pb; ch = CHOICE[row]["cfg"]
        for y in DES + CON:
            k_ = sum(1 for t in T if t["yr"] == y)
            if not k_:
                continue
            pool = AT[(AT.row == row) & (AT.ksd == ch[0]) & (AT.pt == ch[1]) & (AT.variant == "H") & (AT.date_in.str[:4] == y)]
            if not len(pool):
                continue
            rr = (((pool.credit - pool.exit_value) * 100 - 2.60 - 4.0) / ((pool.width - pool.credit) * 100)).values
            sims += (0.02 * rr[rng.integers(0, len(rr), size=(8000, k_))]).sum(1)
    else:
        for t in T:
            pool = rand_pool(t["kind"], t["h"], t["yr"])
            if len(pool):
                sims += t["w"] * (t["side"] * pool[rng.integers(0, len(pool), 8000)] - t["cost"])
    g["monkey"] = float((sims < real).mean()) if len(T) else 0.0; g["g2"] = g["monkey"] >= 0.90
    dd = d[alld]; boot = rng.choice(dd, size=(2500, len(dd))); eq = boot.cumsum(1)
    g["mc"] = float((eq[:, -1] < 0).mean()); g["dd95"] = float(np.percentile((np.maximum.accumulate(eq, 1) - eq).max(1), 95)); g["g3"] = g["mc"] < 0.05
    dc = d[cond]; g["psr"], g["sr"] = psr(dc); SRS[pb] = g["sr"]
    g["hhi_p"], g["hhi_n"] = hhi(dc[dc > 0]), hhi(-dc[dc < 0]); g["no2"] = float(dc.sum() - np.sort(dc)[-2:].sum())
    cost_ann = sum(t["w"] * t["cost"] for t in T if t["yr"] in DES + CON) / 8
    g["cost_sr"] = cost_ann / (dd.std() * math.sqrt(252)) if dd.std() > 0 else float("nan")
    Tc = [t for t in T if t["yr"] in CON]; rets = np.array([t["w"] * t["ret"] for t in Tc])
    if len(rets) >= 10 and (rets > 0).any() and (rets < 0).any():
        ps = p_star(rets[rets > 0].mean(), -rets[rets < 0].mean(), len(rets) / 4)
        g["pfail"] = float((rng.choice(rets > 0, size=(10000, len(rets))).mean(1) < ps).mean())
    risk = np.array([t["risk"] for t in T]); g["E_R"] = float(np.mean([t["ret"] / t["risk"] for t in T])) if len(T) else float("nan")
    g["E_R_opp"] = g["E_R"] * len(T) / alld.sum() if len(T) else float("nan")
SR0, SR0s = sr0_of(list(SRS.values()), N_TOTAL), sr0_of(list(SRS.values()), N_STRICT)
for pb in G:
    d = daily_lump(FULL[pb][1], W, "eqret")[cond]; G[pb]["dsr"] = psr(d, SR0)[0]; G[pb]["dsr_s"] = psr(d, SR0s)[0]
# PBO per searched grid (design days, daily lumped unit returns)
PBO = {}
for pb, step in (("A30", "L1+L3 grid"), ("A7", "L1+L3 grid"), ("B", "L1-L3 grid"), ("C", "L1-L3 grid"), ("E", "L1-L3 grid")):
    cols = [daily_lump(T, W)[np.isin(W.yr, DES)] for p, s, c, T in LEDGER if p == pb and s == step]
    PBO[pb] = cscv(np.column_stack(cols)) if len(cols) >= 4 else float("nan")
FIN = [pb for pb in G if G[pb]["g1"] and G[pb]["g2"] and G[pb]["g3"]]
# option cost sweep (A, chosen config, full hold)
SWEEP = {}
for row in ("A30", "A7"):
    ch = CHOICE[row]["cfg"]
    if ch:
        for hc in (1.0, 2.0, 4.0):
            T = governor(run_A(W, row, *ch, haircut=hc), W); s = score(T, "eqexc"); SWEEP[(row, hc)] = s

# ===================================================================== meta-labeler (T: 2 rows) on the chosen L1-L3 trades of B-E
from sklearn.ensemble import BaggingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

CAN = [t for pb in ("B", "C", "D", "E") for t in (ABL[pb][-2][1] if pb != "D" else ABL["D"][0][1])]
c_ = W.c; vixv = W.vix
FEAT = {"vix": vixv, "vix_chg": np.r_[np.nan, np.diff(vixv)], "ivts": W.vix / W.S.vix3m.values, "atr_ratio": W.atr14 / pd.Series(W.atr14).rolling(100).mean().values,
        "ffd": W.FA["a_ffd"], "cs": W.cs, "roll": W.FA["a_roll_bp"], "amihud": W.FA["a_amihud"], "vpin": W.vpin, "entropy": W.ent,
        "r5": c_ / shift(c_, 5) - 1, "r20": c_ / shift(c_, 20) - 1, "fc": W.fc}
fi = np.array([t["i_in"] for t in CAN]); X = pd.DataFrame({k: v[fi] for k, v in FEAT.items()})
X["pb"] = [ord(t["pb"][0]) for t in CAN]; X["side"] = [t["side"] for t in CAN]
ylab = np.array([t["exc"] > 0 for t in CAN]).astype(int); yrs_ = np.array([t["yr"] for t in CAN]); dm, cm = np.isin(yrs_, DES), np.isin(yrs_, CON)
Xf = X.fillna(X[dm].median()).values; META = {}
if dm.sum() >= 60 and cm.sum() >= 20:
    conc = np.zeros(W.n)
    for t in CAN:
        conc[t["i_in"]:t["i_out"] + 1] += 1
    uniq = np.array([np.mean(1 / conc[t["i_in"]:t["i_out"] + 1]) for t in CAN]); avgU = float(uniq[dm].mean())
    wts = np.abs([t["ret"] for t in CAN]) * uniq; wts = wts / wts[dm].mean()
    rf = BaggingClassifier(estimator=DecisionTreeClassifier(criterion="entropy", max_features=1, min_weight_fraction_leaf=0.05, class_weight="balanced"),
                           n_estimators=1000, max_samples=max(avgU, 0.05), random_state=7, n_jobs=-1).fit(Xf[dm], ylab[dm], sample_weight=wts[dm])
    sc = StandardScaler().fit(Xf[dm]); lg = LogisticRegression(C=1.0, max_iter=2000).fit(sc.transform(Xf[dm]), ylab[dm], sample_weight=wts[dm])
    exc_c = np.array([t["exc"] for t in CAN])[cm]; dout = np.array([t["date_out"] for t in CAN])[cm]
    for nm, pr in (("bagged trees", rf.predict_proba(Xf[cm])[:, 1]), ("L2 logit", lg.predict_proba(sc.transform(Xf[cm]))[:, 1])):
        keep = pr > 0.5; dif = pd.Series(np.where(keep, 0, -exc_c)).groupby(dout).sum()
        t_ = tst(dif.values)[1]; p_ = 1 - norm.cdf(t_) if np.isfinite(t_) else 1.0; tot = exc_c[keep].sum()
        ml_d = pd.Series(np.where(keep, exc_c, 0)).groupby(dout).sum(); no2 = tot - np.sort(ml_d.values)[-2:].sum()
        rnd = np.array([exc_c[rng.permutation(len(exc_c))[:keep.sum()]].sum() for _ in range(2000)])
        META[nm] = dict(kept=int(keep.sum()), of=len(exc_c), tot=tot, raw=exc_c.sum(), p=p_, no2=no2, rnd=float((rnd < tot).mean()))
        META[nm]["pass"] = bool(p_ < 0.05 and no2 > 0 and META[nm]["rnd"] >= 0.90)

# ===================================================================== look-ahead check (cut 2020-12-31: every ledger row's entries <= 2020-12-23)
W2 = World("2020-12-31"); L2_, CH2, _ = build_all(W2); diffs = 0
for (p, s, c, T), (p2, s2, c2, T2) in zip(LEDGER, L2_):
    a = {t["date_in"] for t in T if t["date_in"] <= "2020-12-23"}; b = {t["date_in"] for t in T2 if t["date_in"] <= "2020-12-23"}
    diffs += len(a ^ b) + int((p, s, c) != (p2, s2, c2))

# ===================================================================== report
f = lambda x: f"{1e4 * x:+.1f}" if np.isfinite(x) else "  nan"
R = ["v2 9-LAYER FUNNEL - SCORECARD (PREREG_2026-11-22_v2-9layer-funnel.md, owner revision 2; 2016-2023 only; lockbox + Massive holdout SEALED)", "",
     f"look-ahead check (cut 2020-12-31, entries <= 2020-12-23, all {n_rows} ledger rows): differing items {diffs} -> {'PASS' if diffs == 0 else 'FAIL'}",
     f"trial ledger: {n_rows} rows counted (pre-registered N = {N_TOTAL}); DSR SR0 per day {SR0:.4f} (N {N_TOTAL}) / {SR0s:.4f} (strict N {N_STRICT})",
     f"OU rule for B exit (b), fitted 2016-19: phi {OU_INFO['phi']:.3f}, sigma {OU_INFO['sigma']:.4f}, take profit {OU_INFO['pt_sigma']:.1f} sigma, "
     f"stop {OU_INFO['sl_sigma']:.1f} sigma (synthetic SR {OU_INFO['synth_sr']:.2f})",
     "Units: shares rows = excess bp of the position per trade (unit size); 'full' rows = bp of EQUITY per trade after sizing and the governor;",
     "A rows = return on the spread's maximum loss (unit) / bp of equity at 2% risk (full). Option costs at the gate: $2.60 commission + $2 per",
     "contract round trip = $4 per 2-leg spread.", ""]
for pb, ch in CHOICE.items():
    nochoice = "" if pb == "D" or ch.get("cfg") is not None else "  -> NO configuration reaches 20 design trades: playbook cannot be chosen (FAIL)"
    R.append(f"== {pb}  chosen L1-L3 setting (2016-19 plateau): {ch.get('cfg')}  full-stack choice: {ch.get('full')}  PBO of its grid: {PBO.get(pb, float('nan')):.2f}{nochoice}")
    for nm, T, key in ABL[pb]:
        s = score(T, key)
        R.append(f"   {nm:40s} n {s['dn']:4d}/{s['cn']:4d} | {f(s['dmean'])} (t {s['dt']:+.2f}) / {f(s['cmean'])} (t {s['ct']:+.2f}) | confirm yrs+ {s['cyrs']}/4")
R.append("\nGATES on each playbook's chosen full stack (Holm across 6):")
for pb, g in G.items():
    R.append(f"  {pb:4s} confirm n {g['cn']} mean {f(g['cmean'])} t {g['ct']:+.2f} yrs+ {g['cyrs']}/4 holm {'Y' if g['holm'] else 'n'} | monkey {100 * g['monkey']:.0f}% | "
             f"MC P(<0) {g['mc']:.3f} -> {'PASS' if pb in FIN else 'FAIL'}")
    R.append(f"       [rep] PSR {g['psr']:.2f} DSR {g['dsr']:.2f} (strict {g['dsr_s']:.2f}) | HHI+ {g['hhi_p']:.3f} HHI- {g['hhi_n']:.3f} | confirm w/o 2 best days "
             f"{1e4 * g['no2']:+.0f} bp equity | cost speed {g['cost_sr']:.3f} | P[fail] {g.get('pfail', float('nan')):.2f} | E_R {g['E_R']:+.3f} (x opp {g['E_R_opp']:+.4f}) | dd95 {1e4 * g['dd95']:.0f} bp")
R.append(f"\nPLAYBOOKS PASSING ALL GATES: {len(FIN)} {FIN}")
R.append("\nOPTION COST SWEEP (A, chosen setting, full stack, hold variant): haircut per CONTRACT round trip ($ per 2-leg spread = 2x)")
for (row, hc), s in SWEEP.items():
    R.append(f"  {row} ${hc:.0f}/contract (${2 * hc:.0f}/spread): n {s['dn']}/{s['cn']} | {f(s['dmean'])} (t {s['dt']:+.2f}) / {f(s['cmean'])} (t {s['ct']:+.2f})")
R.append("\nMETA-LABELERS (trained on the chosen L1-L3 trades of B, C, E and D's trades, 2016-19; one shot on 2020-23):")
for nm, z in META.items():
    R.append(f"  {nm}: keeps {z['kept']}/{z['of']} | excess {1e4 * z['tot']:+.0f} vs raw {1e4 * z['raw']:+.0f} bp | paired p {z['p']:.3f} | w/o 2 best {1e4 * z['no2']:+.0f} | "
             f"beats {100 * z['rnd']:.0f}% of random filters -> {'PASS' if z['pass'] else 'FAIL'}")
R.append("\nLAYER 9 BREAKDOWN BY DAILY LAYER 1 RULE-A STATE AT ENTRY (REPORTED ONLY - not a gate, nothing chosen from it)")
R.append("  state known at the signal close: UP = higher highs + higher lows, DOWN = lower highs + lower lows, SHAKING = mixed;")
R.append("  each cell: trades 2016-19 / 2020-23, mean (same units as the row above) 2016-19 / 2020-23")
for pb in ABL:
    for nm, T, key in (ABL[pb][0], FULL[pb]):
        parts = []
        for lab, v_ in (("UP", 1), ("DOWN", -1), ("SHAKING", 0)):
            seg = [t for t in T if W.ruleA[t["i_in"]] == v_]
            a_ = tst([t[key] for t in per(seg, DES)]); b_ = tst([t[key] for t in per(seg, CON)])
            parts.append(f"{lab} n {a_[2]}/{b_[2]} {f(a_[0])}/{f(b_[0])}")
        R.append(f"  {pb:4s} {nm:22s} " + " | ".join(parts))
R.append(f"\nPORTFOLIO (3 rows): {'built' if len(FIN) >= 2 else 'not applicable - fewer than 2 passing playbooks'}")
R.append("\nLOCKBOX 2024-25 and MASSIVE HOLDOUT 2025-26: SEALED (owner's explicit approval needed for each, once).")
txt = "\n".join(R); print(txt)
open(os.path.join(OUT, "funnel_v2_v1_report.txt"), "w", encoding="utf-8").write(txt)
