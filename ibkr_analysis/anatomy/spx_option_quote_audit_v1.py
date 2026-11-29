"""Audit of the F3 (skew level) pass, PREREG_2026-11-27_spx-option-quote-signals_v1.md (filed as an audit before any money test).
A1 quotes one minute staler; A2 is it the SPY past return (reversal) in disguise; A3 does it predict the options' own S&P level (S_syn) too;
A4 strike-grid artefact: skew from strikes at exactly +/-0.5% (interpolated) instead of the nearest 5-point strike."""
import os, glob
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); QD = os.path.join(os.path.dirname(AN), "paper_bots", "spx_quotes")
MD = os.path.join(os.path.dirname(os.path.dirname(AN)), "market_data")
h = pd.read_parquet(os.path.join(MD, "hf_spy_stock_1m.parquet")); ts = h.ts.dt.tz_convert("America/New_York")
S = pd.DataFrame(dict(date=ts.dt.strftime("%Y-%m-%d"), m=ts.dt.hour * 60 + ts.dt.minute, close=h.close))
S = S[(S.date >= "2025-01-01") & (S.date <= "2025-10-31") & (S.m >= 570) & (S.m < 960)]
SPY = {d: pd.Series(g.close.values, index=g.m.values + 1) for d, g in S.groupby("date")}; MIN = np.arange(570, 961)


def interp(df, target):
    cols = np.array(df.columns, float); out = np.full(len(MIN), np.nan); near = np.full(len(MIN), np.nan)
    for i, tg in enumerate(target):
        row = df.iloc[i].values.astype(float); ok = np.isfinite(row)
        if np.isfinite(tg) and ok.sum() >= 2:
            out[i] = np.exp(np.interp(tg, cols[ok], np.log(np.maximum(row[ok], 0.01)))); near[i] = row[ok][np.argmin(np.abs(cols[ok] - tg))]
    return out, near


rows = []
for f in sorted(glob.glob(os.path.join(QD, "2025-*.parquet"))):
    d = os.path.basename(f)[:10]; q = pd.read_parquet(f)
    if not len(q) or d not in SPY:
        continue
    t = pd.to_datetime(q.ts_recv, utc=True).dt.tz_convert("America/New_York"); q = q.assign(m=t.dt.hour * 60 + t.dt.minute)
    q = q[(q.bid_px_00 > 0) & (q.ask_px_00 >= q.bid_px_00)].sort_values("ts_recv").groupby(["symbol", "m"]).tail(1)
    q["mid"] = (q.bid_px_00 + q.ask_px_00) / 2; q["cp"] = q.symbol.str[12]; q["K"] = q.symbol.str[13:].astype(int) / 1000
    MID = q.pivot_table(index="m", columns=["cp", "K"], values="mid").reindex(MIN).ffill(limit=3)
    if "C" not in MID.columns.get_level_values(0) or "P" not in MID.columns.get_level_values(0):
        continue
    C, P = MID["C"], MID["P"]; Ks = sorted(set(C.columns) & set(P.columns))
    if not Ks:
        continue
    D_ = (C[Ks] - P[Ks]).abs().values; ok = np.isfinite(D_).any(axis=1); j = np.nan_to_num(D_, nan=1e9).argmin(axis=1)
    Kat = np.array(Ks)[j]; Ssyn = np.where(ok, Kat + C[Ks].values[np.arange(len(MIN)), j] - P[Ks].values[np.arange(len(MIN)), j], np.nan)
    pi, pn = interp(P, 0.995 * Ssyn); ci, cn = interp(C, 1.005 * Ssyn)
    sk_near = np.log(pn / cn); sk_int = np.log(pi / ci); spy = SPY[d].reindex(MIN).values
    for t_ in range(585, 931, 5):
        i = t_ - 570
        if i < 31 or i + 31 >= len(MIN):
            continue
        rows.append(dict(date=d, F3=sk_near[i], F3_stale=sk_near[i - 1], F3_interp=sk_int[i], past15=(spy[i] / spy[i - 15] - 1), past30=(spy[i] / spy[i - 30] - 1),
                         y30=np.sign(spy[i + 30] - spy[i]), s30=np.sign(Ssyn[i + 30] - Ssyn[i]), y30_after1=np.sign(spy[i + 31] - spy[i + 1])))
X = pd.DataFrame(rows).replace([np.inf, -np.inf], np.nan)


def auc(s, y):
    m = np.isfinite(s) & np.isfinite(y) & (y != 0); s, y = s[m], y[m] > 0
    r = pd.Series(s).rank().values; n1 = y.sum(); n0 = len(y) - n1
    return (r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


print(f"check period 2025: {len(X):,} decisions")
print(f"F3 as filed, SPY next 30 min ................ AUC {auc(X.F3.values, X.y30.values):.3f}")
print(f"A1 F3 from quotes 1 minute staler ............ AUC {auc(X.F3_stale.values, X.y30.values):.3f}")
print(f"A1b F3, target starting 1 minute later ....... AUC {auc(X.F3.values, X.y30_after1.values):.3f}")
print(f"A2 minus SPY past 15 min (reversal) .......... AUC {auc(-X.past15.values, X.y30.values):.3f}; past 30 min {auc(-X.past30.values, X.y30.values):.3f}")
print(f"   corr(F3, past 15 / 30 min) ................ {np.corrcoef(X.F3.fillna(0), X.past15.fillna(0))[0, 1]:+.2f} / {np.corrcoef(X.F3.fillna(0), X.past30.fillna(0))[0, 1]:+.2f}")
r = X.dropna(subset=["F3", "past15", "past30"]).copy(); b = np.polyfit(np.c_[r.past15, r.past30] @ np.array([1, 0.0]), r.F3, 1)
res = r.F3 - (b[0] * r.past15 + b[1]); print(f"   F3 after removing its link to past 15 min .. AUC {auc(res.values, r.y30.values):.3f}")
print(f"A3 F3 vs the options' own S&P level (S_syn) .. AUC {auc(X.F3.values, X.s30.values):.3f}")
print(f"A4 F3 from interpolated exact +/-0.5% strikes  AUC {auc(X.F3_interp.values, X.y30.values):.3f}")
