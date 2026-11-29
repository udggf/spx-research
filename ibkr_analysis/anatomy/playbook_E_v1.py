"""v2.1 Playbook E (late-day fade, close -> next open) re-tested ALONE. Rules: PREREG_2026-11-22_v2-1-playbook-E_v1.md.
python -I playbook_E_v1.py <panel parquet> <spy_daily.csv> <VIX_History.csv> <spy_dividends_2015_2023_v1.csv> <out dir>
Everything is cut at 2023-12-31 at load. The 2024-25 lockbox and the Massive holdout are not touched."""
import math
import os
import sys
from itertools import combinations, product

import numpy as np
import pandas as pd
from scipy.stats import norm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import Panel, layer1  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
PANEL, DAILY, VIXF, DIVF, OUT = sys.argv[1:6]
DES, CON = [str(y) for y in range(2016, 2020)], [str(y) for y in range(2020, 2024)]
COMM, BORROW, CAP0 = 0.009, 0.003, 100_000.0
N_E, N_STRICT = 12, 428534 + 12
rng = np.random.default_rng(12)
LAB = {1: "UP", -1: "DOWN", 0: "SHAKING"}


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


class World:
    def __init__(self, cut="2023-12-31"):
        S = pd.read_csv(DAILY); S["date"] = S.date.astype(str).str[:10]
        S = S[(S.date >= "2015-01-01") & (S.date <= cut)].reset_index(drop=True)
        self.dates = S.date.values; n = self.n = len(S); self.yr = S.date.str[:4].values
        self.o, self.h, self.l, self.c = (S[k].values.astype(float) for k in ("open", "high", "low", "close"))
        dv = pd.read_csv(DIVF); dv = dv[dv.ex_date <= cut]; self.Dv = np.zeros(n)
        for e, a in zip(dv.ex_date, dv.amount):
            k = int(np.searchsorted(self.dates, e))
            if k < n:
                self.Dv[k] += a
        tr = np.empty(n); tr[0] = self.c[0]
        for k in range(1, n):
            tr[k] = tr[k - 1] * (self.c[k] + self.Dv[k]) / self.c[k - 1]
        self.fac = tr / self.c; ah, al, ac = self.h * self.fac, self.l * self.fac, self.c * self.fac
        V = pd.read_csv(VIXF); V["d"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
        vix = V.set_index("d").CLOSE.reindex(self.dates).ffill().values
        self.vprev = shift(vix, 1); self.ewprev = shift(pd.Series(vix).ewm(alpha=0.05, adjust=False).mean().values, 1)
        self.calm = (self.vprev < 35) & (self.vprev < self.ewprev)
        _, piv = layer1(ah, al, ac, 3); ra = np.zeros(n, int); Hs, Ls, jj = [], [], 0; pv = sorted(piv)
        for t in range(n):
            while jj < len(pv) and pv[jj][0] <= t:
                (Hs if pv[jj][2] == "H" else Ls).append(pv[jj][3]); jj += 1
            if len(Hs) >= 2 and len(Ls) >= 2:
                ra[t] = 1 if (Hs[-1] > Hs[-2] and Ls[-1] > Ls[-2]) else (-1 if (Hs[-1] < Hs[-2] and Ls[-1] < Ls[-2]) else 0)
        self.ruleA_prev = np.r_[0, ra[:-1]]                                # state at the PRIOR close (known at 15:59)
        pc = shift(ac, 1); trr = np.maximum(ah - al, np.maximum(np.abs(ah - pc), np.abs(al - pc)))
        self.atr_frac = pd.Series(trr).rolling(14).mean().values / ac     # ATR14 as a fraction of price
        self.rtr = ac / shift(ac, 1) - 1
        self.vol_a = pd.Series(self.rtr).ewm(span=36, adjust=False).std().values * math.sqrt(252)
        on = np.r_[np.nan, (self.o[1:] + self.Dv[1:]) / self.c[:-1] - 1]  # overnight total return of the night ending on day k
        self.mu_on = pd.Series(on).rolling(252).mean().values             # nights ending on or before the signal day: causal
        P = Panel(PANEL); pidx = {d: i for i, d in enumerate(P.DAYS) if d <= cut}
        C, H, L, Vm = P.G["close"], P.G["high"], P.G["low"], P.G["volume"]
        r10 = C[:, 388] / C[:, 379] - 1                                  # 15:50 close -> 15:59 close
        keep = np.array([d <= cut for d in P.DAYS])
        sd = pd.Series(np.where(keep, r10, np.nan)).rolling(60).std().shift(1).values
        hi, lo = H[:, :389].max(1), L[:, :389].min(1); posr = np.where(hi > lo, (C[:, 388] - lo) / (hi - lo), 0.5)
        vw = Vm[:, 380:389].sum(1); vmed = pd.Series(np.where(keep, vw, np.nan)).rolling(20).median().shift(1).values
        pi = np.array([pidx.get(d, -1) for d in self.dates]); ok = pi >= 0; pp = np.clip(pi, 0, None)
        self.r10, self.sd60, self.posr, self.vrel, self.p1559 = (np.where(ok, a[pp], np.nan) for a in (r10, sd, posr, vw / vmed, C[:, 388]))
        self.st = int(np.argmax(self.dates >= "2016-01-01"))
        # DATA FIX (22 Nov, before reporting): ext\spy_daily.csv has 25 days in 2016-23 whose 'open' is a copy of the previous close.
        # Exit prices therefore use the 1-minute panel's 09:30 open (identical to the file on normal days); the file only on half-days.
        o1m = np.where(ok, P.G["open"][pp, 0], np.nan)
        self.o_file = self.o.copy(); self.o_src = np.where(np.isfinite(o1m), "1m 09:30 open", "daily file (half-day)")
        self.o = np.where(np.isfinite(o1m), o1m, self.o)
        on = np.r_[np.nan, (self.o[1:] + self.Dv[1:]) / self.c[:-1] - 1]
        self.mu_on = pd.Series(on).rolling(252).mean().values


def signals(W, l1="OFF", l2=False, l3=False):
    fire = np.isfinite(W.r10) & np.isfinite(W.sd60) & (np.abs(W.r10) > 1.5 * W.sd60)
    side = np.where(W.r10 > 0, -1, 1)
    if l1 == "calm":
        fire &= W.calm
    elif l1 == "DOWN":
        fire &= W.ruleA_prev == -1
    if l2:
        fire &= ((W.r10 > 0) & (W.posr >= 0.9)) | ((W.r10 < 0) & (W.posr <= 0.1))
    if l3:
        fire &= W.vrel >= 1.0
    fire[:W.st] = False; fire[-1] = False                               # needs a next open
    return fire, side


def trades(W, fire, side, account=False):
    T = []; cash = CAP0; peak = CAP0; cutting = False; EQ = np.full(W.n, np.nan); prev = CAP0; skips = {"risk": 0, "daily_loss": 0, "zero_shares": 0}
    EQ[W.st - 1] = CAP0
    for t in range(W.st, W.n):
        eq = cash                                                        # flat at every close (positions only overnight)
        if account:
            EQ[t] = eq; peak = max(peak, eq); dd = 1 - eq / peak; cutting = True if dd >= 0.15 else (False if dd <= 0.10 else cutting)
        if not fire[t]:
            prev = eq; continue
        s = int(side[t]); e_px, x_px = W.c[t], W.o[t + 1]; div = W.Dv[t + 1]
        nights = (pd.Timestamp(W.dates[t + 1]) - pd.Timestamp(W.dates[t])).days
        borrow = BORROW * nights / 365 if s < 0 else 0.0
        raw = (s * (x_px - e_px) + s * div) / e_px - COMM / e_px - borrow     # long receives the dividend, short pays it
        exc = raw - s * W.mu_on[t]
        rec = dict(entry_date=W.dates[t], exit_date=W.dates[t + 1], side="short" if s < 0 else "long", entry_px=round(e_px, 2), exit_px=round(x_px, 2),
                   dividend=round(s * div, 4), borrow_cost_frac=borrow, nights=nights, vix_prev=round(W.vprev[t], 2),
                   ruleA_state=LAB[int(W.ruleA_prev[t])], raw_ret=raw, exc_ret=exc, exit_reason="next open (MOO)",
                   move_1550_1559_pct=round(100 * W.r10[t], 3), move_in_sd=round(abs(W.r10[t]) / W.sd60[t], 2), pos_in_day_range=round(W.posr[t], 2),
                   close_window_relvol=round(W.vrel[t], 2), price_1559=round(W.p1559[t], 2), yr=W.yr[t], i_in=t,
                   exit_px_source=W.o_src[t + 1], daily_file_open=round(W.o_file[t + 1], 2))
        if account:
            if (eq - prev) / prev <= -0.02:
                skips["daily_loss"] += 1; prev = eq; continue
            w = min(1.0, 0.10 / W.vol_a[t]) * (0.5 if cutting else 1.0); sh = math.floor(w * eq / e_px)
            if sh <= 0:
                skips["zero_shares"] += 1; prev = eq; continue
            if sh * 2 * W.atr_frac[t] * e_px / eq > 0.06:
                skips["risk"] += 1; prev = eq; continue
            pnl = sh * (s * (x_px - e_px) + s * div) - sh * COMM - (sh * e_px * borrow)
            EQ[t] = eq                                                  # at the entry close the position is worth its cost (marked at the close)
            cash = eq + pnl; rec.update(size_shares=sh, size_frac=round(sh * e_px / eq, 3), pnl_usd=round(pnl, 2), equity_after=round(cash, 2))
        else:
            rec.update(size_shares=None, size_frac=1.0)
        T.append(rec); prev = eq
    if not account:
        eqv = CAP0
        for r in T:
            eqv *= (1 + r["raw_ret"]); r["equity_after"] = round(eqv, 2)
    if account:                                                         # next-morning results land on the exit day's close
        EQ = pd.Series(EQ).ffill().values
    return T, (EQ if account else None), skips


def tst(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    if len(x) < 3 or x.std(ddof=1) == 0:
        return (float(x.mean()) if len(x) else float("nan"), float("nan"), len(x))
    return float(x.mean()), float(x.mean() / x.std(ddof=1) * math.sqrt(len(x))), len(x)


def score(T):
    out = {}
    for p_, yrs in (("d", DES), ("c", CON)):
        X = [t for t in T if t["yr"] in yrs]; r, e = tst([t["raw_ret"] for t in X]), tst([t["exc_ret"] for t in X])
        out.update({f"{p_}n": r[2], f"{p_}win": np.mean([t["raw_ret"] > 0 for t in X]) if X else float("nan"), f"{p_}raw": r[0], f"{p_}raw_t": r[1],
                    f"{p_}exc": e[0], f"{p_}exc_t": e[1], f"{p_}short": sum(t["side"] == "short" for t in X)})
    out["cyrs"] = sum(sum(t["exc_ret"] for t in T if t["yr"] == y) > 0 for y in CON)
    return out


DIMS = [["OFF", "calm", "DOWN"], [False, True], [False, True]]


def plateau(grid):
    best, bs = None, -np.inf
    for k, (t_, n_) in grid.items():
        if n_ < 20 or not np.isfinite(t_):
            continue
        nb = [t_]
        for di, vals in enumerate(DIMS):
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


def run_all(W):
    rows, grid = {}, {}
    for cfg in product(*DIMS):
        T, _, _ = trades(W, *signals(W, *cfg)); rows[cfg] = T; s = score(T); grid[cfg] = (s["dexc_t"], s["dn"])
    pick, sc = plateau(grid)
    return rows, pick, sc


W = World()
ROWS, PICK, SC = run_all(W)
assert len(ROWS) == N_E
W2 = World("2020-12-31"); ROWS2, PICK2, _ = run_all(W2); diffs = 0
for k in ROWS:
    a = {t["entry_date"] for t in ROWS[k] if t["entry_date"] <= "2020-12-23"}; b = {t["entry_date"] for t in ROWS2[k] if t["entry_date"] <= "2020-12-23"}
    diffs += len(a ^ b)
BASE = ("OFF", False, False)
COMP = [("BASE (L1 off, L2 off, L3 off)", BASE), ("Base + L1: calm (VIX < 35 and < its EWMA)", ("calm", False, False)),
        ("Base + L1: Rule-A DOWN  [post-hoc]", ("DOWN", False, False)), ("Base + L2: 15:59 at the day's extreme (top/bottom 10%)", ("OFF", True, False)),
        ("Base + L3: closing-window volume >= 1.0x", ("OFF", False, True))]
OTHERS = [k for k in ROWS if k not in [c for _, c in COMP]]
PICKK = PICK if PICK is not None else BASE
ACC = {nm: trades(W, *signals(W, *cfg), account=True) for nm, cfg in (("BASE", BASE), ("PICK", PICKK))}
DAILY_ACC = {k: np.nan_to_num(pd.Series(trades(W, *signals(W, *k), account=True)[1]).pct_change().values) for k in ROWS}
tr_idx = W.c * W.fac / (W.c[W.st - 1] * W.fac[W.st - 1])


def acct_stats(EQ, yrs):
    m = np.isin(W.yr, yrs) & (np.arange(W.n) >= W.st); idx = np.where(m)[0]; e = EQ[np.r_[idx[0] - 1, idx]]
    r = np.diff(e) / e[:-1]
    return dict(cagr=(e[-1] / e[0]) ** (252 / len(r)) - 1, sharpe=r.mean() / r.std() * math.sqrt(252) if r.std() > 0 else np.nan,
                mdd=float((1 - e / np.maximum.accumulate(e)).max()), pnl=e[-1] - e[0])


# reported checks on the pick
FT = ROWS[PICKK]; sF = score(FT); pC = 1 - norm.cdf(sF["cexc_t"]) if np.isfinite(sF["cexc_t"]) else 1.0
bar = sF["cn"] >= 20 and sF["cexc"] > 0 and sF["cyrs"] >= 3 and pC <= 0.05
real = sum(t["raw_ret"] for t in FT); sims = np.zeros(8000); full_days = np.isfinite(W.r10)
for t in FT:
    js = np.where((W.yr == t["yr"]) & full_days)[0]; js = js[js + 1 < W.n]; s = -1 if t["side"] == "short" else 1
    nts = np.array([(pd.Timestamp(W.dates[j + 1]) - pd.Timestamp(W.dates[j])).days for j in js])
    rr = (s * (W.o[js + 1] - W.c[js]) + s * W.Dv[js + 1]) / W.c[js] - COMM / W.c[js] - (BORROW * nts / 365 if s < 0 else 0)
    sims += rr[rng.integers(0, len(rr), 8000)]
monkey = float((sims < real).mean())
dF = DAILY_ACC[PICKK]; m_all = np.isin(W.yr, DES + CON) & (np.arange(W.n) >= W.st); dd_all = dF[m_all]
boot = rng.choice(dd_all, size=(2500, len(dd_all))); lg = np.log1p(boot).cumsum(1)
mc_neg = float((lg[:, -1] < 0).mean()); mc_dd95 = float(np.percentile((1 - np.exp(lg - np.maximum.accumulate(lg, 1))).max(1), 95))
conm = np.isin(W.yr, CON); srs = [v[conm].mean() / v[conm].std() for v in DAILY_ACC.values() if v[conm].std() > 0]
V_ = float(np.var(srs)); em = 0.5772156649
sr0 = lambda N: math.sqrt(V_) * ((1 - em) * norm.ppf(1 - 1 / N) + em * norm.ppf(1 - 1 / (N * math.e)))


def psr(d, s0):
    sr = d.mean() / d.std(); g3 = float(pd.Series(d).skew()); g4 = float(pd.Series(d).kurt() + 3); den = 1 - g3 * sr + (g4 - 1) / 4 * sr * sr
    return float(norm.cdf((sr - s0) * math.sqrt(len(d) - 1) / math.sqrt(den))) if den > 0 else float("nan")


dC = dF[conm]; PSR, DSR, DSRs = psr(dC, 0.0), psr(dC, sr0(N_E)), psr(dC, sr0(N_STRICT))
Mx = np.column_stack([DAILY_ACC[k][np.isin(W.yr, DES) & (np.arange(W.n) >= W.st)] for k in ROWS])
blocks = np.array_split(np.arange(Mx.shape[0]), 16); s1_ = np.array([Mx[b].sum(0) for b in blocks]); s2_ = np.array([(Mx[b] ** 2).sum(0) for b in blocks])
nb_ = np.array([len(b) for b in blocks]); lam = []


def shp(q):
    nn = nb_[q].sum(); mu = s1_[q].sum(0) / nn; var = s2_[q].sum(0) / nn - mu ** 2
    return np.where(var > 0, mu / np.sqrt(np.maximum(var, 1e-300)), 0.0)


for comb in combinations(range(16), 8):
    mm = np.zeros(16, bool); mm[list(comb)] = True; b_ = int(np.argmax(shp(mm))); oo = shp(~mm)
    w_ = (np.sum(oo < oo[b_]) + 0.5 * np.sum(oo == oo[b_]) + 0.5) / (Mx.shape[1] + 1); lam.append(math.log(w_ / (1 - w_)))
PBO = float((np.array(lam) <= 0).mean())

cols = ["config", "entry_date", "exit_date", "side", "entry_px", "exit_px", "dividend", "borrow_cost_frac", "nights", "vix_prev", "ruleA_state", "raw_ret", "exc_ret",
        "exit_reason", "size_shares", "size_frac", "pnl_usd", "equity_after", "move_1550_1559_pct", "move_in_sd", "pos_in_day_range", "close_window_relvol", "price_1559", "exit_px_source", "daily_file_open"]
cfgname = lambda k: f"L1={k[0]} L2={'ON' if k[1] else 'OFF'} L3={'ON' if k[2] else 'OFF'}"
U = pd.concat([pd.DataFrame(ROWS[k]).assign(config=cfgname(k)) for k in ROWS if ROWS[k]], ignore_index=True)
U[[c for c in cols if c in U.columns]].to_csv(os.path.join(OUT, "playbook_E_blotter_unit_v1.csv"), index=False)
A = pd.concat([pd.DataFrame(ACC[nm][0]).assign(config=f"{nm} ({cfgname(cfg)})") for nm, cfg in (("BASE", BASE), ("PICK", PICKK)) if ACC[nm][0]], ignore_index=True)
A[[c for c in cols if c in A.columns]].to_csv(os.path.join(OUT, "playbook_E_blotter_account_v1.csv"), index=False)

L = []; P = L.append
P("PLAYBOOK E (late-day fade: 15:50->15:59 move > 1.5 sd -> fade from the 16:00 close to the next 09:30 open) - v2.1, tested ALONE")
P("PREREG_2026-11-22_v2-1-playbook-E_v1.md | 2016-2023 only (cut at load) | lockbox 2024-25 + Massive 2025-26 SEALED | 2020-23 = COMPARISON ONLY")
P(f"look-ahead check (cut 2020-12-31; all {len(ROWS)} rows; entries <= 2020-12-23): differing entries {diffs}; pick identical: {PICK == PICK2} "
  f"-> {'PASS' if diffs == 0 and PICK == PICK2 else 'FAIL'}")
P(f"trials: {len(ROWS)}; strict ledger N {N_STRICT:,}")
P("")
P(f"DATA FIX: exit opens from the 1-minute panel (25 days in 2016-23 where the daily file's open = previous close); half-day exits use the file: {int(sum(1 for t in ROWS[BASE] if t['exit_px_source'] != '1m 09:30 open'))} base trades")
P("UNITS: unit = 100% of a $100k account per trade, no rails. raw = side x (next open - close)/close +/- dividend (long receives, short pays)")
P("       - $0.009/share commission - short borrow 0.30%/yr x calendar nights. excess = raw - side x SPY trailing-252-night average overnight return.")
P("")
P("FIRST 10 TRADES - BASE (unit, ACTUAL prices: entry = official 16:00 close, exit = next official open)")
P(f"{'signal day':10s} {'exit day':10s} {'side':5s} {'entry$':>8s} {'exit$':>8s} {'div$':>7s} {'nts':>3s} {'raw bp':>7s} {'exc bp':>7s} {'15:50-59 %':>10s} {'x sd':>5s} "
  f"{'range pos':>9s} {'vol x':>5s} {'VIXprev':>7s} {'ruleA(prev)':11s}")
for t in ROWS[BASE][:10]:
    P(f"{t['entry_date']:10s} {t['exit_date']:10s} {t['side']:5s} {t['entry_px']:8.2f} {t['exit_px']:8.2f} {t['dividend']:+7.3f} {t['nights']:3d} {1e4 * t['raw_ret']:+7.1f} "
      f"{1e4 * t['exc_ret']:+7.1f} {t['move_1550_1559_pct']:+10.3f} {t['move_in_sd']:5.2f} {t['pos_in_day_range']:9.2f} {t['close_window_relvol']:5.2f} {t['vix_prev']:7.2f} {t['ruleA_state']:11s}")
P("")
P("LAYER COMPARISON (unit, bp per trade): each layer alone against the base, then every combination (12 trials) and the 2016-19 pick")
P(f"{'row':56s} | {'2016-19: n (short)  win%   raw (t)         excess (t)':52s} | {'2020-23: n (short)  win%   raw (t)         excess (t)':52s} | yrs+")


def line(nm, k):
    s = score(ROWS[k]); f = lambda m_, t_: f"{1e4 * m_:+7.1f} ({t_:+5.2f})" if np.isfinite(m_) and np.isfinite(t_) else "    nan        "
    return (f"{nm:56s} | {s['dn']:4d} ({s['dshort']:3d})  {100 * s['dwin']:5.0f}  {f(s['draw'], s['draw_t'])}  {f(s['dexc'], s['dexc_t'])} | "
            f"{s['cn']:4d} ({s['cshort']:3d})  {100 * s['cwin']:5.0f}  {f(s['craw'], s['craw_t'])}  {f(s['cexc'], s['cexc_t'])} | {s['cyrs']}/4")


for nm, k in COMP:
    P(line(nm, k))
P("  -- combinations --")
for k in OTHERS:
    P(line("  " + cfgname(k) + ("  [post-hoc L1]" if k[0] == "DOWN" else ""), k))
P(line(f"2016-19 PICK (plateau score {SC:+.2f}): {cfgname(PICKK)}", PICKK) if PICK is not None else "2016-19 PICK: none qualifies (>= 20 trades, t > 0, score > 0)")
P("")
P("ACCOUNT ($100k, FIXED rails: 10% vol target, 6% risk (2 x ATR14), 2% daily loss, 15%/10% drawdown size cut) vs SPY buy-and-hold")
P(f"{'':26s} {'period':8s} {'CAGR':>7s} {'Sharpe':>7s} {'maxDD':>7s} {'P&L $':>10s} {'trades':>6s}")
for nm, cfg in (("BASE", BASE), ("PICK", PICKK)):
    T, EQ, sk = ACC[nm]
    for lab, yrs in (("2016-19", DES), ("2020-23", CON), ("2016-23", DES + CON)):
        s = acct_stats(EQ, yrs); P(f"{nm + ' account':26s} {lab:8s} {100 * s['cagr']:+6.2f}% {s['sharpe']:7.2f} {100 * s['mdd']:6.1f}% {s['pnl']:+10,.0f} "
                                   f"{sum(1 for t in T if t['yr'] in yrs):6d}")
    P(f"{'':26s} ({cfgname(cfg)}) skipped by rails: {sk}")
for lab, yrs in (("2016-19", DES), ("2020-23", CON), ("2016-23", DES + CON)):
    s = acct_stats(CAP0 * tr_idx, yrs); P(f"{'SPY buy-and-hold':26s} {lab:8s} {100 * s['cagr']:+6.2f}% {s['sharpe']:7.2f} {100 * s['mdd']:6.1f}% {s['pnl']:+10,.0f}")
P("")
P(f"FIRST 10 TRADES - PICK ({cfgname(PICKK)}), ACCOUNT, actual prices")
P(f"{'signal day':10s} {'exit day':10s} {'side':5s} {'entry$':>8s} {'exit$':>8s} {'div$':>7s} {'shares':>6s} {'size':>5s} {'P&L $':>9s} {'equity after':>12s} {'ruleA(prev)':11s}")
for t in ACC["PICK"][0][:10]:
    P(f"{t['entry_date']:10s} {t['exit_date']:10s} {t['side']:5s} {t['entry_px']:8.2f} {t['exit_px']:8.2f} {t['dividend']:+7.3f} {t['size_shares']:6d} {t['size_frac']:5.2f} "
      f"{t['pnl_usd']:+9.2f} {t['equity_after']:12,.2f} {t['ruleA_state']:11s}")
P("")
P("REPORTED CHECKS on the pick (2020-23 is comparison only; the lockbox decides)")
P(f"  2020-23: n {sF['cn']}, mean excess {1e4 * sF['cexc']:+.1f} bp (t {sF['cexc_t']:+.2f}, one-sided p {pC:.3f}), years up {sF['cyrs']}/4 -> "
  f"{'meets' if bar else 'does not meet'} the gate-1 bar")
P(f"  random-entry benchmark (8,000 runs; random full days in the same year, same side; close -> next open): beats {100 * monkey:.0f}%")
P(f"  bootstrap of daily account returns 2016-23: P(total < 0) {mc_neg:.3f}; 95th-pct max drawdown {100 * mc_dd95:.1f}%")
P(f"  2020-23 account: PSR {PSR:.2f} | DSR {DSR:.2f} (N {N_E}) | DSR {DSRs:.2f} (strict N {N_STRICT:,}) | PBO over the 12 rows {PBO:.2f}")
P("")
P(f"BLOTTERS: {os.path.join(OUT, 'playbook_E_blotter_unit_v1.csv')} (all 12 rows, unit)")
P(f"          {os.path.join(OUT, 'playbook_E_blotter_account_v1.csv')} (BASE and PICK, account)")
P("STOP - waiting for the owner's inspection.")
txt = "\n".join(L); print(txt)
open(os.path.join(OUT, "playbook_E_v1_report.txt"), "w", encoding="utf-8").write(txt)
