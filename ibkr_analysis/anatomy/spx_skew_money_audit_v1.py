"""AUDIT of the F3 money test (stale-quote / execution check), filed in PREREG_2026-11-27_spx-option-quote-signals_v1.md after the result.
Signal from quotes at t (as before). Execution variants: E0 as filed (carried-forward quotes, buy at t); E1 only quote rows stamped exactly
at the entry / exit minute (no carry-forward); E2 = E1 with entry at t+1; E3 = E1 with entry at t+2. Controls: other days (as filed) and the
SAME day, random decision minute within +/- 60 min. Also 2024 (in-sample thresholds). py -3.14 -I -X utf8 spx_skew_money_audit_v1.py"""
import os, glob
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); QD = os.path.join(os.path.dirname(AN), "paper_bots", "spx_quotes"); rng = np.random.default_rng(31)
R = pd.read_csv(os.path.join(AN, "optB_out_v1", "spx_option_quote_signals_v1_rows.csv")); b = R[R.date < "2025"].F3.dropna(); HI, LO = np.percentile(b, 80), np.percentile(b, 20)
MIN = np.arange(570, 961); DEC = list(range(585, 931, 5))


def day_data(f):
    q = pd.read_parquet(f)
    if not len(q):
        return None
    t = pd.to_datetime(q.ts_recv, utc=True).dt.tz_convert("America/New_York"); q = q.assign(m=t.dt.hour * 60 + t.dt.minute)
    q = q[(q.bid_px_00 > 0) & (q.ask_px_00 >= q.bid_px_00)].sort_values("ts_recv").groupby(["symbol", "m"]).tail(1)
    q["mid"] = (q.bid_px_00 + q.ask_px_00) / 2; q["cp"] = q.symbol.str[12]; q["K"] = q.symbol.str[13:].astype(int) / 1000
    raw = {v: q.pivot_table(index="m", columns=["cp", "K"], values=v).reindex(MIN) for v in ("mid", "bid_px_00", "ask_px_00")}
    ff = {v: x.ffill(limit=3) for v, x in raw.items()}; M = ff["mid"]
    if "C" not in M.columns.get_level_values(0) or "P" not in M.columns.get_level_values(0):
        return None
    C, P = M["C"], M["P"]; Ks = sorted(set(C.columns) & set(P.columns))
    if not Ks:
        return None
    D_ = (C[Ks] - P[Ks]).abs().values; ok = np.isfinite(D_).any(axis=1); j = np.nan_to_num(D_, nan=1e9).argmin(axis=1); Kat = np.array(Ks)[j]
    Ssyn = np.where(ok, Kat + C[Ks].values[np.arange(len(MIN)), j] - P[Ks].values[np.arange(len(MIN)), j], np.nan)

    def near(df, tg):
        cols = np.array(df.columns, float); out = np.full(len(MIN), np.nan)
        for i, x in enumerate(tg):
            if np.isfinite(x) and len(cols):
                out[i] = df.iat[i, int(np.argmin(np.abs(cols - x)))]
        return out
    return dict(sk=np.log(near(P, 0.995 * Ssyn) / near(C, 1.005 * Ssyn)), K=Kat, ok=ok, raw=raw, ff=ff)


def trade(D, tt, cp, mode):
    i = tt - 570
    if not D["ok"][i]:
        return np.nan
    k = D["K"][i]; src = D["ff"] if mode == "E0" else D["raw"]; lag = {"E0": 0, "E1": 0, "E2": 1, "E3": 2}[mode]; ie = i + lag; ix = min(tt + lag + 30, 955) - 570
    try:
        a = src["ask_px_00"][cp][k].iat[ie]; bx = src["bid_px_00"][cp][k].iat[ix]
    except KeyError:
        return np.nan
    return (bx / a - 1) * 100 if np.isfinite(a) and np.isfinite(bx) and a > 0 else np.nan


for year in ("2024", "2025"):
    DD = {}
    for f in sorted(glob.glob(os.path.join(QD, f"{year}-*.parquet"))):
        x = day_data(f)
        if x is not None:
            DD[os.path.basename(f)[:10]] = x
    days = sorted(DD); print(f"\n=== {year} ({'in-sample thresholds' if year == '2024' else 'check period'}), {len(days)} days")
    for mode in ("E0", "E1", "E2", "E3"):
        rs, cs, cso = [], [], []
        for d in days:
            busy = -1; n = 0; D = DD[d]
            for tt in DEC:
                s = D["sk"][tt - 570]
                if tt < busy or n >= 2 or not np.isfinite(s):
                    continue
                cp = "C" if s > HI else ("P" if s < LO else None)
                if cp is None:
                    continue
                r = trade(D, tt, cp, mode)
                if not np.isfinite(r):
                    continue
                rs.append(r); busy = tt + 30; n += 1
                cs.append(np.nanmean([trade(D, int(m), cp, mode) for m in np.clip(tt + 5 * rng.integers(-12, 13, 40), 585, 930)]))
                cso.append(np.nanmean([trade(DD[d2], tt, cp, mode) for d2 in rng.choice([z for z in days if z != d], 40)]))
        rs = np.array(rs)
        print(f"  {mode} {'carried-forward, buy at t' if mode == 'E0' else 'fresh quotes only, entry t+' + str({'E1': 0, 'E2': 1, 'E3': 2}[mode])}: n {len(rs)} "
              f"mean {np.nanmean(rs):+.1f}% win {(rs > 0).mean() * 100:.0f}% | same-day random {np.nanmean(cs):+.1f}% | other-day random {np.nanmean(cso):+.1f}%")
