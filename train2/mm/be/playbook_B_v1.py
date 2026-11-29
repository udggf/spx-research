"""v2.1 Playbook B (Connors cumulative RSI(2) dip-buy) re-tested ALONE. Rules: PREREG_2026-11-22_v2-1-playbook-B_v1.md.
python -I playbook_B_v1.py <spy_daily.csv> <VIX_History.csv> <spy_dividends_2015_2023_v1.csv> <out dir>
Everything is cut at 2023-12-31 at load. The 2024-25 lockbox and the Massive holdout are not touched."""
import math
import os
import sys
from itertools import combinations, product

import numpy as np
import pandas as pd
from scipy.stats import norm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import layer1  # noqa: E402
from a100_features_v2 import afml_bar  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
DAILY, VIXF, DIVF, OUT = sys.argv[1:5]
DES, CON = [str(y) for y in range(2016, 2020)], [str(y) for y in range(2020, 2024)]
COMM, SLIP, CAP0 = 0.009, 0.01, 100_000.0
N_B, N_STRICT = 104, 428291 + 29 + 110 + 104
rng = np.random.default_rng(21)


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


def rsi(x, p):
    s = pd.Series(x); d = s.diff(); u = d.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


class World:
    def __init__(self, cut="2023-12-31"):
        S = pd.read_csv(DAILY); S["date"] = S.date.astype(str).str[:10]
        S = S[(S.date >= "2015-01-01") & (S.date <= cut)].reset_index(drop=True)
        self.dates = S.date.values; n = self.n = len(S); self.yr = S.date.str[:4].values
        self.o, self.h, self.l, self.c = (S[k].values.astype(float) for k in ("open", "high", "low", "close")); self.v = S.volume.values.astype(float)
        dv = pd.read_csv(DIVF); dv = dv[dv.ex_date <= cut]; self.Dv = np.zeros(n); self.div_miss = []
        for e, a in zip(dv.ex_date, dv.amount):
            k = int(np.searchsorted(self.dates, e))
            if k < n and self.dates[k] == e:
                self.Dv[k] += a
            elif k < n:
                self.Dv[k] += a; self.div_miss.append(e)
        tr = np.empty(n); tr[0] = self.c[0]
        for k in range(1, n):
            tr[k] = tr[k - 1] * (self.c[k] + self.Dv[k]) / self.c[k - 1]        # forward total return: uses dividends paid by day k only
        self.fac = tr / self.c
        self.ao, self.ah, self.al, self.ac = (x * self.fac for x in (self.o, self.h, self.l, self.c))
        V = pd.read_csv(VIXF); V["d"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
        vix = V.set_index("d").CLOSE.reindex(self.dates).ffill().values; self.vix = vix; self.vprev = shift(vix, 1)
        ac, ah, al = self.ac, self.ah, self.al
        self.r2 = rsi(ac, 2); self.cum = self.r2 + shift(self.r2, 1)
        self.sma5 = pd.Series(ac).rolling(5).mean().values; self.sma200 = pd.Series(ac).rolling(200).mean().values
        pc = shift(ac, 1); trr = np.maximum(ah - al, np.maximum(np.abs(ah - pc), np.abs(al - pc)))
        self.atr14 = pd.Series(trr).rolling(14).mean().values
        _, piv = layer1(ah, al, ac, 3)                                      # frozen Layer 1, daily N = 3
        ra = np.zeros(n, int); swl = np.full(n, np.nan); Hs, Ls, jj = [], [], 0; pv = sorted(piv)
        for t in range(n):
            while jj < len(pv) and pv[jj][0] <= t:
                (Hs if pv[jj][2] == "H" else Ls).append(pv[jj][3]); jj += 1
            if Ls:
                swl[t] = Ls[-1]
            if len(Hs) >= 2 and len(Ls) >= 2:
                ra[t] = 1 if (Hs[-1] > Hs[-2] and Ls[-1] > Ls[-2]) else (-1 if (Hs[-1] < Hs[-2] and Ls[-1] < Ls[-2]) else 0)
        self.ruleA, self.swing_low = ra, swl
        wk = pd.to_datetime(pd.Series(self.dates)).dt.to_period("W-FRI").astype(str).values
        wlow = pd.Series(al).groupby(wk).transform("min").values; first = {}
        for k in range(n):
            first.setdefault(wk[k], k)
        self.pwl = np.array([wlow[first[wk[k]] - 1] if first[wk[k]] > 0 else np.nan for k in range(n)])
        self.relvol = self.v / pd.Series(self.v).rolling(20).median().shift(1).values
        FA, _ = afml_bar(dict(h=ah, l=al, c=ac, v=self.v, n=n, yr=self.yr)); self.cs = FA["a_cs_bp"]
        self.cs_med = float(np.nanmedian(self.cs[np.isin(self.yr, DES)]))
        self.rtr = ac / shift(ac, 1) - 1
        self.mu252 = pd.Series(self.rtr).rolling(252).mean().values           # trailing, ends at the entry day: causal benchmark
        self.vol_a = pd.Series(self.rtr).ewm(span=36, adjust=False).std().values * math.sqrt(252)
        self.st = int(np.argmax(self.dates >= "2016-01-01"))
        lv = np.column_stack([self.swing_low, shift(al, 1), self.pwl, self.sma200])
        d = (ac[:, None] - lv) / self.atr14[:, None]; d = np.where(lv <= ac[:, None], d, np.inf)
        self.sup_dist = np.min(np.where(np.isfinite(d), d, np.inf), 1)


LAB = {1: "UP", -1: "DOWN", 0: "SHAKING"}


def mask(W, l1="OFF", band="OFF", rv="OFF", cs="OFF"):
    m = (W.cum < 35) & (W.ac > W.sma200)
    if l1 == "VIX<35":
        m = m & (W.vprev < 35)
    elif l1 == "UP":
        m = m & (W.ruleA == 1)
    if band != "OFF":
        m = m & (W.sup_dist <= band)
    if rv != "OFF":
        m = m & (W.relvol >= rv)
    if cs != "OFF":
        m = m & (W.cs < W.cs_med)
    return m


def simulate(W, m, stop="none", exit_="sma5", account=False, ou=None):
    """one position at a time; entry at the signal close; no re-entry on an exit day. account=True applies the fixed rails."""
    T, n = [], W.n; pos = None; eq_unit = CAP0
    cash, peak, cutting, prev_eq = CAP0, CAP0, False, CAP0; EQ = np.full(n, np.nan); skips = {"risk": 0, "daily_loss": 0, "zero_shares": 0}
    for t in range(W.st, n):
        exited_today = False
        if pos is not None and t > pos["i"]:
            if W.Dv[t] > 0:
                pos["div"] += W.Dv[t]
                if account:
                    cash += pos["shares"] * W.Dv[t]
            fill, reason, legs = None, None, 0
            if stop != "none" and W.al[t] <= pos["stop_adj"]:
                fill, reason, legs = min(W.ao[t], pos["stop_adj"]), "stop", 1
            elif exit_ == "sma5" and W.ac[t] > W.sma5[t]:
                fill, reason = W.ac[t], "close>SMA5"
            elif exit_ == "ou":
                rr = math.log(W.ac[t] / W.ac[pos["i"]])
                if rr >= ou[0]:
                    fill, reason = W.ac[t], "OU take-profit"
                elif rr <= -ou[1]:
                    fill, reason = W.ac[t], "OU stop"
                elif t - pos["i"] >= 20:
                    fill, reason = W.ac[t], "OU 20 days"
            if fill is None and t == n - 1:
                fill, reason = W.ac[t], "end of data"
            if fill is not None:
                i = pos["i"]; ex_act = fill / W.fac[t]; cps = COMM + SLIP * legs
                raw = (ex_act + pos["div"] - W.c[i] - cps) / W.c[i]; exc = raw - (t - i) * W.mu252[i]
                rec = dict(entry_date=W.dates[i], exit_date=W.dates[t], side=1, entry_px=round(W.c[i], 2), exit_px=round(ex_act, 2),
                           dividend=round(pos["div"], 4), hold_days=t - i, vix_prev=round(W.vprev[i], 2), ruleA_state=LAB[int(W.ruleA[i])],
                           raw_ret=raw, exc_ret=exc, exit_reason=reason, cum_rsi2=round(W.cum[i], 1),
                           above_sma200=bool(W.ac[i] > W.sma200[i]), sma5_at_exit_actual=round(W.sma5[t] / W.fac[t], 2),
                           stop_px=round(pos["stop_adj"] / W.fac[i], 2) if stop != "none" else None, support_dist_atr=round(W.sup_dist[i], 2),
                           relvol=round(W.relvol[i], 2), cs_bp=round(W.cs[i], 2), yr=W.yr[i], i_in=i, i_out=t)
                if account:
                    sh = pos["shares"]; cash += sh * ex_act - 0.0045 * sh - SLIP * legs * sh
                    rec.update(size_shares=sh, size_frac=round(pos["frac"], 3), pnl_usd=round(sh * (ex_act + pos["div"] - W.c[i]) - sh * cps, 2),
                               equity_after=round(cash, 2))
                else:
                    eq_unit *= (1 + raw); rec.update(size_shares=None, size_frac=1.0, equity_after=round(eq_unit, 2))
                T.append(rec); pos = None; exited_today = True
        eq = cash + (pos["shares"] * W.c[t] if (account and pos is not None) else 0.0)
        if account:
            EQ[t] = eq; peak = max(peak, eq); dd = 1 - eq / peak
            cutting = True if dd >= 0.15 else (False if dd <= 0.10 else cutting)
        if pos is None and not exited_today and m[t] and t < n - 1:
            stop_adj = W.al[t] - stop * W.atr14[t] if stop != "none" else -np.inf
            if not account:
                pos = dict(i=t, stop_adj=stop_adj, div=0.0, shares=0, frac=1.0)
            else:
                if (eq - prev_eq) / prev_eq <= -0.02:
                    skips["daily_loss"] += 1
                else:
                    w = min(1.0, 0.10 / W.vol_a[t]) * (0.5 if cutting else 1.0); sh = math.floor(w * eq / W.c[t])
                    per_share_risk = (W.c[t] - stop_adj / W.fac[t]) if stop != "none" else 2 * W.atr14[t] / W.fac[t]
                    if sh <= 0:
                        skips["zero_shares"] += 1
                    elif sh * per_share_risk / eq > 0.06:
                        skips["risk"] += 1
                    else:
                        cash -= sh * W.c[t] + 0.0045 * sh; pos = dict(i=t, stop_adj=stop_adj, div=0.0, shares=sh, frac=sh * W.c[t] / eq)
                        EQ[t] = cash + sh * W.c[t]
        if account:
            prev_eq = EQ[t]
    return T, (EQ if account else None), skips


def tst(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return (float(x.mean()), float(x.mean() / x.std(ddof=1) * math.sqrt(len(x))) if len(x) > 2 and x.std(ddof=1) > 0 else float("nan"), len(x))


def score(T):
    out = {}
    for p_, yrs in (("d", DES), ("c", CON)):
        X = [t for t in T if t["yr"] in yrs]
        r, e = tst([t["raw_ret"] for t in X]), tst([t["exc_ret"] for t in X])
        out.update({f"{p_}n": r[2], f"{p_}win": np.mean([t["raw_ret"] > 0 for t in X]) if X else float("nan"), f"{p_}raw": r[0], f"{p_}raw_t": r[1],
                    f"{p_}exc": e[0], f"{p_}exc_t": e[1]})
    out["cyrs"] = sum(sum(t["exc_ret"] for t in T if t["yr"] == y) > 0 for y in CON)
    return out


def plateau(grid, dims):
    best, bs = None, -np.inf
    for k, (t_, n_) in grid.items():
        if n_ < 20 or not np.isfinite(t_):
            continue
        nb = [t_]
        for di, vals in enumerate(dims):
            p = vals.index(k[di])
            for q in (p - 1, p + 1):
                if 0 <= q < len(vals):
                    kk = list(k); kk[di] = vals[q]; kk = tuple(kk)
                    if kk in grid and grid[kk][1] >= 20 and np.isfinite(grid[kk][0]):
                        nb.append(grid[kk][0])
        s = float(np.median(nb))
        if s > bs and t_ > 0 and s > 0:
            best, bs = k, s
    return best, bs


def fit_ou(W):
    x = np.log(W.ac / W.sma5); des = np.isin(W.yr, DES) & np.isfinite(x) & np.isfinite(shift(x, 1))
    X = np.column_stack([np.ones(des.sum()), shift(x, 1)[des]]); b, *_ = np.linalg.lstsq(X, x[des], rcond=None)
    phi, sig = float(b[1]), float(np.std(x[des] - X @ b)); mu = b[0] / (1 - phi)
    base_T, _, _ = simulate(W, mask(W)); x0 = float(np.median([x[t["i_in"]] for t in base_T if t["yr"] in DES]))
    r_ = np.random.default_rng(5); z = r_.standard_normal((10000, 20)); P = np.zeros((10000, 21)); P[:, 0] = x0
    for t in range(1, 21):
        P[:, t] = mu * (1 - phi) + phi * P[:, t - 1] + sig * z[:, t - 1]
    path = P - x0; grid = np.linspace(0.5, 10, 20); best, bs = None, -np.inf
    for a in grid:
        for b_ in grid:
            hp, hs = path[:, 1:] >= a * sig, path[:, 1:] <= -b_ * sig
            fp = np.where(hp.any(1), hp.argmax(1), 99); fs = np.where(hs.any(1), hs.argmax(1), 99)
            end = np.minimum(np.minimum(fp, fs), 19); fin = path[np.arange(10000), end + 1]
            s = fin.mean() / fin.std() if fin.std() > 0 else -np.inf
            if s > bs:
                bs, best = s, (a, b_)
    return (best[0] * sig, best[1] * sig), dict(phi=phi, sigma=sig, x0=x0, pt=best[0], sl=best[1], synth_sr=bs)


DIM1 = [["OFF", "VIX<35", "UP"], ["OFF", 0.5, 1.0, 2.0], ["OFF", 0.8, 1.0, 1.25], ["OFF", "ON"]]
DIM2 = [["none", 3.0, 2.0, 1.0], ["sma5", "ou"]]


def run_all(W):
    OU, ou_info = fit_ou(W); rows = {}; g1 = {}
    for cfg in product(*DIM1):
        T, _, _ = simulate(W, mask(W, *cfg)); rows[("s1",) + cfg] = T; s = score(T); g1[cfg] = (s["dexc_t"], s["dn"])
    pick1, sc1 = plateau(g1, DIM1); g2 = {}
    base_cfg = pick1 if pick1 is not None else ("OFF", "OFF", "OFF", "OFF")
    for cfg2 in product(*DIM2):
        T, _, _ = simulate(W, mask(W, *base_cfg), stop=cfg2[0], exit_=cfg2[1], ou=OU); rows[("s2",) + cfg2] = T
        s = score(T); g2[cfg2] = (s["dexc_t"], s["dn"])
    pick2, sc2 = plateau(g2, DIM2)
    return rows, pick1, sc1, pick2, sc2, OU, ou_info


W = World()
ROWS, P1, S1, P2, S2, OU, OUI = run_all(W)
assert len(ROWS) == N_B, len(ROWS)
FULL_CFG = (P1 or ("OFF",) * 4, P2 or ("none", "sma5"))

# ---- look-ahead check
W2 = World("2020-12-31"); ROWS2, P1b, _, P2b, _, OU2, _ = run_all(W2); diffs = 0
for k in ROWS:
    a = {t["entry_date"] for t in ROWS[k] if t["entry_date"] <= "2020-12-23"}; b = {t["entry_date"] for t in ROWS2[k] if t["entry_date"] <= "2020-12-23"}
    diffs += len(a ^ b)
choice_same = (P1 == P1b) and (P2 == P2b) and np.allclose(OU, OU2)

# ---- comparison rows (unit)
COMP = [("BASE (L1 off, L2 off, L3 off, no stop, exit close>SMA5)", ("s1", "OFF", "OFF", "OFF", "OFF")),
        ("Base + L1: VIX(prior close) < 35", ("s1", "VIX<35", "OFF", "OFF", "OFF")),
        ("Base + L1: Rule-A UP  [post-hoc]", ("s1", "UP", "OFF", "OFF", "OFF")),
        ("Base + L2: within 0.5 ATR of support", ("s1", "OFF", 0.5, "OFF", "OFF")),
        ("Base + L2: within 1.0 ATR of support", ("s1", "OFF", 1.0, "OFF", "OFF")),
        ("Base + L2: within 2.0 ATR of support", ("s1", "OFF", 2.0, "OFF", "OFF")),
        ("Base + L3: relative volume >= 0.8", ("s1", "OFF", "OFF", 0.8, "OFF")),
        ("Base + L3: relative volume >= 1.0", ("s1", "OFF", "OFF", 1.0, "OFF")),
        ("Base + L3: relative volume >= 1.25", ("s1", "OFF", "OFF", 1.25, "OFF")),
        ("Base + L3: spread < 2016-19 median", ("s1", "OFF", "OFF", "OFF", "ON"))]
if P1:
    COMP.append((f"BEST L1-L3 (2016-19 plateau): {P1}", ("s1",) + tuple(P1)))
if P2:
    COMP.append((f"FULL: best L1-L3 + stop {P2[0]} / exit {P2[1]}", ("s2",) + tuple(P2)))

# ---- account runs (fixed rails) for the base and the full stack, all 104 rows' daily returns for DSR / PBO
ACC = {}
for nm, cfg, st_, ex_ in (("BASE", ("OFF",) * 4, "none", "sma5"), ("FULL", FULL_CFG[0], FULL_CFG[1][0], FULL_CFG[1][1])):
    ACC[nm] = simulate(W, mask(W, *cfg), stop=st_, exit_=ex_, account=True, ou=OU)
DAILY_ACC = {}
for k in ROWS:
    if k[0] == "s1":
        T, EQ, _ = simulate(W, mask(W, *k[1:]), account=True, ou=OU)
    else:
        T, EQ, _ = simulate(W, mask(W, *(P1 or ("OFF",) * 4)), stop=k[1], exit_=k[2], account=True, ou=OU)
    DAILY_ACC[k] = pd.Series(EQ).ffill().pct_change().fillna(0.0).values
tr_idx = W.ac / W.ac[W.st]                                             # SPY buy-and-hold, dividends reinvested


def acct_stats(EQ, yrs):
    m = np.isin(W.yr, yrs) & (np.arange(W.n) >= W.st); e = pd.Series(EQ).ffill().values[m]
    if len(e) < 2 or not np.isfinite(e).all():
        return dict(cagr=np.nan, sharpe=np.nan, mdd=np.nan, pnl=np.nan)
    r = np.diff(e) / e[:-1]; yrs_n = len(e) / 252
    return dict(cagr=(e[-1] / e[0]) ** (1 / yrs_n) - 1, sharpe=r.mean() / r.std() * math.sqrt(252) if r.std() > 0 else np.nan,
                mdd=float((1 - e / np.maximum.accumulate(e)).max()), pnl=e[-1] - e[0])


# ---- reported checks on the FULL stack
FT = ROWS[("s2",) + tuple(P2)] if P2 else ROWS[("s1",) + tuple(FULL_CFG[0])]
sF = score(FT); pC = 1 - norm.cdf(sF["cexc_t"]) if np.isfinite(sF["cexc_t"]) else 1.0
g1 = sF["cn"] >= 20 and sF["cexc"] > 0 and sF["cyrs"] >= 3 and pC <= 0.05
real = sum(t["raw_ret"] for t in FT); sims = np.zeros(8000)
for t in FT:
    js = np.where(W.yr == t["yr"])[0]; js = js[js + t["hold_days"] < W.n]
    rr = W.ac[js + t["hold_days"]] / W.ac[js] - 1 - COMM / W.c[js]
    sims += rr[rng.integers(0, len(rr), 8000)]
monkey = float((sims < real).mean())
dF = DAILY_ACC[("s2",) + tuple(P2)] if P2 else DAILY_ACC[("s1",) + tuple(FULL_CFG[0])]
dd_all = dF[np.isin(W.yr, DES + CON) & (np.arange(W.n) >= W.st)]
boot = rng.choice(dd_all, size=(2500, len(dd_all))); lg = np.log1p(boot).cumsum(1)
mc_neg = float((lg[:, -1] < 0).mean()); mc_dd95 = float(np.percentile((1 - np.exp(lg - np.maximum.accumulate(lg, 1))).max(1), 95))
conm = np.isin(W.yr, CON)
srs = [v[conm].mean() / v[conm].std() for v in DAILY_ACC.values() if v[conm].std() > 0]
V_ = float(np.var(srs)); em = 0.5772156649
sr0 = lambda N: math.sqrt(V_) * ((1 - em) * norm.ppf(1 - 1 / N) + em * norm.ppf(1 - 1 / (N * math.e)))


def psr(d, s0):
    sr = d.mean() / d.std(); g3 = float(pd.Series(d).skew()); g4 = float(pd.Series(d).kurt() + 3); den = 1 - g3 * sr + (g4 - 1) / 4 * sr * sr
    return float(norm.cdf((sr - s0) * math.sqrt(len(d) - 1) / math.sqrt(den))) if den > 0 else float("nan")


dC = dF[conm]; PSR, DSR, DSRs = psr(dC, 0.0), psr(dC, sr0(N_B)), psr(dC, sr0(N_STRICT))
Mx = np.column_stack([DAILY_ACC[k][np.isin(W.yr, DES) & (np.arange(W.n) >= W.st)] for k in ROWS if k[0] == "s1"])
blocks = np.array_split(np.arange(Mx.shape[0]), 16); s1_ = np.array([Mx[b].sum(0) for b in blocks]); s2_ = np.array([(Mx[b] ** 2).sum(0) for b in blocks])
nb_ = np.array([len(b) for b in blocks]); lam = []
for comb in combinations(range(16), 8):
    mm = np.zeros(16, bool); mm[list(comb)] = True
    sh = lambda q: (lambda mu, var: np.where(var > 0, mu / np.sqrt(np.maximum(var, 1e-300)), 0))(s1_[q].sum(0) / nb_[q].sum(), s2_[q].sum(0) / nb_[q].sum() - (s1_[q].sum(0) / nb_[q].sum()) ** 2)
    b_ = int(np.argmax(sh(mm))); oo = sh(~mm); w_ = (np.sum(oo < oo[b_]) + 0.5 * np.sum(oo == oo[b_]) + 0.5) / (Mx.shape[1] + 1)
    lam.append(math.log(w_ / (1 - w_)))
PBO = float((np.array(lam) <= 0).mean())

# ---- blotters
cols = ["config", "entry_date", "exit_date", "side", "entry_px", "exit_px", "dividend", "hold_days", "vix_prev", "ruleA_state", "raw_ret", "exc_ret",
        "exit_reason", "size_shares", "size_frac", "equity_after", "cum_rsi2", "above_sma200", "sma5_at_exit_actual", "stop_px", "support_dist_atr", "relvol", "cs_bp"]
U = pd.concat([pd.DataFrame(ROWS[k]).assign(config=nm) for nm, k in COMP if ROWS[k]], ignore_index=True)
U[[c for c in cols if c in U.columns]].to_csv(os.path.join(OUT, "playbook_B_blotter_unit_v1.csv"), index=False)
A = pd.concat([pd.DataFrame(ACC[nm][0]).assign(config=nm) for nm in ("BASE", "FULL") if ACC[nm][0]], ignore_index=True)
A[[c for c in cols + ["pnl_usd"] if c in A.columns]].to_csv(os.path.join(OUT, "playbook_B_blotter_account_v1.csv"), index=False)

# ---- report
L = []; P = L.append
P("PLAYBOOK B (Connors cumulative RSI(2) dip-buy) - v2.1, tested ALONE  (PREREG_2026-11-22_v2-1-playbook-B_v1.md)")
P("2016-2023 only (cut at load). Lockbox 2024-25 and Massive holdout 2025-26: SEALED. 2020-23 = COMPARISON ONLY (Rule-A UP is post-hoc).")
P(f"look-ahead check (cut 2020-12-31; all {len(ROWS)} rows; entries <= 2020-12-23): differing entries {diffs}; choices identical: {choice_same} "
  f"-> {'PASS' if diffs == 0 and choice_same else 'FAIL'}")
P(f"trials: {len(ROWS)} (96 step 1 + 8 step 2); strict ledger N {N_STRICT:,}. Dividends: {int((W.Dv > 0).sum())} ex-dates 2015-23 (real SSGA); "
  f"ex-dates not on a trading day: {W.div_miss or 'none'}")
P(f"OU exit rule (fitted 2016-19): phi {OUI['phi']:.3f}, sigma {OUI['sigma']:.4f}; take +{OUI['pt']:.1f} sigma = {100 * OU[0]:.2f}%, "
  f"stop -{OUI['sl']:.1f} sigma = {100 * OU[1]:.2f}%, max 20 days")
P("")
P("UNITS: 'unit' = each trade uses 100% of a $100k account (no rails): raw = (exit + dividends - entry - costs) / entry;")
P("       excess = raw - holding days x SPY's trailing 252-day average daily total return at entry (causal). bp per trade.")
P("")
P("FIRST 10 TRADES - BASE (unit, ACTUAL prices; dividends separate)")
hdr = f"{'entry':10s} {'exit':10s} {'entry$':>8s} {'exit$':>8s} {'div$':>6s} {'days':>4s} {'raw%':>7s} {'exc%':>7s} {'reason':12s} {'VIXprev':>7s} {'ruleA':7s} {'cumRSI2':>7s} {'SMA5@exit$':>10s}"
P(hdr)
for t in ROWS[("s1", "OFF", "OFF", "OFF", "OFF")][:10]:
    P(f"{t['entry_date']:10s} {t['exit_date']:10s} {t['entry_px']:8.2f} {t['exit_px']:8.2f} {t['dividend']:6.3f} {t['hold_days']:4d} {100 * t['raw_ret']:+7.2f} "
      f"{100 * t['exc_ret']:+7.2f} {t['exit_reason']:12s} {t['vix_prev']:7.2f} {t['ruleA_state']:7s} {t['cum_rsi2']:7.1f} {t['sma5_at_exit_actual']:10.2f}")
P("")
P("LAYER COMPARISON (unit, bp per trade) - each layer alone against the base, then the 2016-19 choices")
P(f"{'row':58s} | {'2016-19: n  win%   raw (t)        excess (t)':46s} | {'2020-23: n  win%   raw (t)        excess (t)':46s} | yrs+")
for nm, k in COMP:
    s = score(ROWS[k]); f = lambda m_, t_: f"{1e4 * m_:+7.1f} ({t_:+5.2f})" if np.isfinite(m_) else "     nan       "
    P(f"{nm:58s} | {s['dn']:4d} {100 * s['dwin']:5.0f}  {f(s['draw'], s['draw_t'])} {f(s['dexc'], s['dexc_t'])} | "
      f"{s['cn']:4d} {100 * s['cwin']:5.0f}  {f(s['craw'], s['craw_t'])} {f(s['cexc'], s['cexc_t'])} | {s['cyrs']}/4")
P(f"step 1 pick (96 configurations, plateau score {S1:+.2f}): {P1}  |  step 2 pick (8, score {S2:+.2f}): {P2}")
P("")
P("STEP 2 GRID (best L1-L3 fixed): stop x exit, unit, excess bp per trade")
for cfg2 in product(*DIM2):
    s = score(ROWS[("s2",) + cfg2])
    P(f"  stop {str(cfg2[0]):5s} exit {cfg2[1]:5s} | 2016-19 n {s['dn']:3d} excess {1e4 * s['dexc']:+7.1f} (t {s['dexc_t']:+5.2f}) | "
      f"2020-23 n {s['cn']:3d} excess {1e4 * s['cexc']:+7.1f} (t {s['cexc_t']:+5.2f})")
P("")
P("ACCOUNT ($100k, FIXED rails: 10% vol target, 6% open risk, 2% daily loss, 15%/10% drawdown size cut) vs SPY buy-and-hold")
P(f"{'':24s} {'period':8s} {'CAGR':>7s} {'Sharpe':>7s} {'maxDD':>7s} {'P&L $':>10s} {'trades':>6s} {'in market':>9s}")
for nm in ("BASE", "FULL"):
    T, EQ, sk = ACC[nm]
    for lab, yrs in (("2016-19", DES), ("2020-23", CON), ("2016-23", DES + CON)):
        s = acct_stats(EQ, yrs); nt = sum(1 for t in T if t["yr"] in yrs)
        held = np.zeros(W.n, bool)
        for t in T:
            held[t["i_in"] + 1:t["i_out"] + 1] = True
        mk = np.isin(W.yr, yrs) & (np.arange(W.n) >= W.st)
        P(f"{nm + ' account':24s} {lab:8s} {100 * s['cagr']:+6.2f}% {s['sharpe']:7.2f} {100 * s['mdd']:6.1f}% {s['pnl']:+10,.0f} {nt:6d} {100 * held[mk].mean():8.0f}%")
    P(f"{'':24s} skipped by rails: {sk}")
for lab, yrs in (("2016-19", DES), ("2020-23", CON), ("2016-23", DES + CON)):
    s = acct_stats(CAP0 * tr_idx, yrs); P(f"{'SPY buy-and-hold':24s} {lab:8s} {100 * s['cagr']:+6.2f}% {s['sharpe']:7.2f} {100 * s['mdd']:6.1f}% {s['pnl']:+10,.0f}")
P("")
P("FIRST 10 TRADES - FULL STACK (ACCOUNT, actual prices)")
P(f"{'entry':10s} {'exit':10s} {'entry$':>8s} {'exit$':>8s} {'div$':>6s} {'shares':>6s} {'size':>5s} {'P&L $':>9s} {'equity after':>12s} {'reason':14s} {'ruleA':7s}")
for t in ACC["FULL"][0][:10]:
    P(f"{t['entry_date']:10s} {t['exit_date']:10s} {t['entry_px']:8.2f} {t['exit_px']:8.2f} {t['dividend']:6.3f} {t['size_shares']:6d} {t['size_frac']:5.2f} "
      f"{t['pnl_usd']:+9.2f} {t['equity_after']:12,.2f} {t['exit_reason']:14s} {t['ruleA_state']:7s}")
P("")
P("REPORTED CHECKS on the full stack (2020-23 is comparison only here; the lockbox decides)")
P(f"  2020-23: n {sF['cn']}, mean excess {1e4 * sF['cexc']:+.1f} bp (t {sF['cexc_t']:+.2f}, one-sided p {pC:.3f}), years up {sF['cyrs']}/4 -> "
  f"{'meets' if g1 else 'does not meet'} the gate-1 bar")
P(f"  random-entry benchmark (8,000 runs, same year + hold length, 2016-23): beats {100 * monkey:.0f}% -> {'meets' if monkey >= 0.9 else 'below'} 90%")
P(f"  bootstrap of daily account returns 2016-23: P(total < 0) {mc_neg:.3f} ({'meets' if mc_neg < 0.05 else 'fails'} < 5%), 95th-pct max drawdown {100 * mc_dd95:.1f}%")
P(f"  2020-23 account: PSR {PSR:.2f} | DSR {DSR:.2f} (N {N_B}) | DSR {DSRs:.2f} (strict N {N_STRICT:,}) | PBO over the 96 step-1 rows {PBO:.2f}")
P("")
P(f"BLOTTERS: {os.path.join(OUT, 'playbook_B_blotter_unit_v1.csv')} (all comparison rows, unit)")
P(f"          {os.path.join(OUT, 'playbook_B_blotter_account_v1.csv')} (BASE and FULL, account)")
P("STOP - waiting for the owner's inspection before Playbook E.")
txt = "\n".join(L); print(txt)
open(os.path.join(OUT, "playbook_B_v1_report.txt"), "w", encoding="utf-8").write(txt)
