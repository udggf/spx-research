"""MONEY TEST of F3 (skew level), PREREG_2026-11-27_spx-option-quote-signals_v1.md. Check period Jan - Oct 2025 only; thresholds from 2024.
py -3.14 -I -X utf8 spx_skew_money_test_v1.py"""
import os, glob
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); QD = os.path.join(os.path.dirname(AN), "paper_bots", "spx_quotes"); rng = np.random.default_rng(30)
R = pd.read_csv(os.path.join(AN, "optB_out_v1", "spx_option_quote_signals_v1_rows.csv")); b = R[R.date < "2025"].F3.dropna()
HI, LO = np.percentile(b, 80), np.percentile(b, 20); print(f"2024 thresholds: CALL if skew > {HI:.3f}, PUT if skew < {LO:.3f}")
MIN = np.arange(570, 961); DEC = list(range(585, 931, 5)); DAY = {}
for f in sorted(glob.glob(os.path.join(QD, "2025-*.parquet"))):
    d = os.path.basename(f)[:10]; q = pd.read_parquet(f)
    if not len(q):
        continue
    t = pd.to_datetime(q.ts_recv, utc=True).dt.tz_convert("America/New_York"); q = q.assign(m=t.dt.hour * 60 + t.dt.minute)
    q = q[(q.bid_px_00 > 0) & (q.ask_px_00 >= q.bid_px_00)].sort_values("ts_recv").groupby(["symbol", "m"]).tail(1)
    q["mid"] = (q.bid_px_00 + q.ask_px_00) / 2; q["cp"] = q.symbol.str[12]; q["K"] = q.symbol.str[13:].astype(int) / 1000
    piv = {v: q.pivot_table(index="m", columns=["cp", "K"], values=v).reindex(MIN).ffill(limit=3) for v in ("mid", "bid_px_00", "ask_px_00")}
    M = piv["mid"]
    if "C" not in M.columns.get_level_values(0) or "P" not in M.columns.get_level_values(0):
        continue
    C, P = M["C"], M["P"]; Ks = sorted(set(C.columns) & set(P.columns))
    if not Ks:
        continue
    D_ = (C[Ks] - P[Ks]).abs().values; ok = np.isfinite(D_).any(axis=1); j = np.nan_to_num(D_, nan=1e9).argmin(axis=1); Kat = np.array(Ks)[j]
    Ssyn = np.where(ok, Kat + C[Ks].values[np.arange(len(MIN)), j] - P[Ks].values[np.arange(len(MIN)), j], np.nan)

    def near(df, tg):
        cols = np.array(df.columns, float); out = np.full(len(MIN), np.nan)
        for i, x in enumerate(tg):
            if np.isfinite(x) and len(cols):
                out[i] = df.iat[i, int(np.argmin(np.abs(cols - x)))]
        return out
    sk = np.log(near(P, 0.995 * Ssyn) / near(C, 1.005 * Ssyn)); rec = {}
    for tt in DEC:
        i = tt - 570; k = Kat[i]; xe = min(tt + 30, 955) - 570
        if not ok[i]:
            continue
        e = {}
        for cp in "CP":
            try:
                e[cp] = (piv["ask_px_00"][cp][k].iat[i], piv["bid_px_00"][cp][k].iat[xe], piv["mid"][cp][k].iat[i], piv["mid"][cp][k].iat[xe])
            except KeyError:
                e[cp] = (np.nan,) * 4
        rec[tt] = dict(sk=sk[i], **e)
    DAY[d] = rec
days = sorted(DAY); print(f"check days with quotes: {len(days)}")


def ret(rec, cp):
    a, bx, m0, m1 = rec[cp]
    return ((bx / a - 1) * 100, (m1 / m0 - 1) * 100) if np.isfinite(a) and np.isfinite(bx) and a > 0 else (np.nan, np.nan)


for name, cap in (("M1 every signal", 99), ("M2 at most 2 a day", 2)):
    T = []
    for d in days:
        busy = -1; n = 0
        for tt in DEC:
            r = DAY[d].get(tt)
            if r is None or tt < busy or n >= cap or not np.isfinite(r["sk"]):
                continue
            cp = "C" if r["sk"] > HI else ("P" if r["sk"] < LO else None)
            if cp is None:
                continue
            rb, rm = ret(r, cp)
            if not np.isfinite(rb):
                continue
            ctl = []
            for d2 in rng.choice([x for x in days if x != d], 200):
                r2 = DAY[d2].get(tt)
                if r2 is not None:
                    ctl.append(ret(r2, cp)[0])
            T.append(dict(date=d, t=tt, cp=cp, ret=rb, mid=rm, pnl=(DAY[d][tt][cp][1] - DAY[d][tt][cp][0]) * 100, ctl=np.array(ctl, float)))
            busy = tt + 30; n += 1
    T = pd.DataFrame(T); T["month"] = T.date.str[:7]
    cm = np.array([np.nanmean([c[j] for c in T.ctl if len(c) > j]) for j in range(200)])
    mon = T.groupby("month").ret.mean(); top3 = T.sort_values("pnl", ascending=False)
    ok = T.ret.mean() > 0 and T.ret.mean() > np.nanpercentile(cm, 95) and (mon > 0).sum() >= 6
    print(f"\n{name}: {len(T)} trades ({(T.cp == 'C').sum()} calls / {(T.cp == 'P').sum()} puts), winners {(T.ret > 0).mean() * 100:.0f}%")
    print(f"  per trade at ask / bid {T.ret.mean():+.1f}% (mid {T.mid.mean():+.1f}%), total ${T.pnl.sum():+,.0f} for 1 contract; without best 3: ${T.pnl.sum() - top3.pnl.head(3).sum():+,.0f}")
    print(f"  random entries same minute / type / hold: {np.nanmean(cm):+.1f}% (95th {np.nanpercentile(cm, 95):+.1f}%) | months positive {(mon > 0).sum()}/{len(mon)}")
    print(f"  calls {T[T.cp == 'C'].ret.mean():+.1f}% ({(T.cp == 'C').sum()}), puts {T[T.cp == 'P'].ret.mean():+.1f}% ({(T.cp == 'P').sum()}) -> {'PASS' if ok else 'no pass'}")
    print("  by month:", {k: round(v, 1) for k, v in mon.items()})
    T.drop(columns="ctl").to_csv(os.path.join(AN, "optB_out_v1", f"spx_skew_money_{name[:2]}_v1.csv"), index=False)
