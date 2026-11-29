"""Pre-registered test: two_tier/PREREG_2026-11-20_industry-sop-monthly.md. One shot.
python -I industry_sop_monthly.py --dir ~/opt_lab/sectors/monthly"""
from __future__ import annotations

import argparse
import math

import numpy as np
import pandas as pd

LAG = 3


def read_french_block(path: str, header_marker: str) -> pd.DataFrame:
    lines = open(path, encoding="latin-1").read().splitlines()
    i = next(k for k, l in enumerate(lines) if header_marker in l)
    hdr = [h.strip() for h in lines[i + 1].split(",")]
    rows = []
    for l in lines[i + 2:]:
        p = [x.strip() for x in l.split(",")]
        if not p[0].isdigit() or len(p[0]) != 6:
            break
        rows.append(p)
    df = pd.DataFrame(rows, columns=["ym"] + hdr[1:])
    df["ym"] = pd.PeriodIndex(df["ym"].str[:4] + "-" + df["ym"].str[4:], freq="M")
    df = df.set_index("ym").astype(float)
    return df.replace(-99.99, np.nan).replace(-999, np.nan)


def cw_p(e_b, e_m, f_b, f_m) -> float:
    """Clark-West one-sided p (benchmark b nested in model m)."""
    f = e_b ** 2 - (e_m ** 2 - (f_b - f_m) ** 2)
    f = f[~np.isnan(f)]
    if len(f) < 24:
        return float("nan")
    t = f.mean() / (f.std(ddof=1) / math.sqrt(len(f)))
    return float(0.5 * math.erfc(t / math.sqrt(2)))


def r2(e_m, e_b):
    ok = ~np.isnan(e_m) & ~np.isnan(e_b)
    return 1 - np.sum(e_m[ok] ** 2) / np.sum(e_b[ok] ** 2)


def main(d: str) -> None:
    ff = read_french_block(f"{d}/F-F_Research_Data_Factors.csv", ",Mkt-RF")  if False else None
    lines = open(f"{d}/F-F_Research_Data_Factors.csv", encoding="latin-1").read().splitlines()
    i = next(k for k, l in enumerate(lines) if l.replace(" ", "").startswith(",Mkt-RF"))
    rows = []
    for l in lines[i + 1:]:
        p = [x.strip() for x in l.split(",")]
        if not p[0].isdigit() or len(p[0]) != 6:
            break
        rows.append(p)
    ff = pd.DataFrame(rows, columns=["ym", "MktRF", "SMB", "HML", "RF"])
    ff["ym"] = pd.PeriodIndex(ff["ym"].str[:4] + "-" + ff["ym"].str[4:], freq="M"); ff = ff.set_index("ym").astype(float)
    ind = read_french_block(f"{d}/49_Industry_Portfolios.csv", "Average Value Weighted Returns -- Monthly")
    sh = pd.read_excel(f"{d}/ie_data.xls", sheet_name="Data", skiprows=7)
    sh = sh[pd.to_numeric(sh["Date"], errors="coerce").notna()].copy()
    sh["ym"] = pd.PeriodIndex(sh["Date"].map(lambda x: f"{int(float(x)):04d}-{int(round((float(x) % 1) * 100)):02d}"), freq="M")
    sh = sh.set_index("ym")[["P", "D", "E"]].apply(pd.to_numeric, errors="coerce")
    idx = pd.period_range("1946-01", "2023-12", freq="M")
    ff = ff.reindex(idx); ind = ind.reindex(idx) / 100.0; sh = sh.reindex(idx)
    r = np.log1p((ff["MktRF"] + ff["RF"]) / 100.0); rf = np.log1p(ff["RF"] / 100.0)
    ex = r - rf
    dp = np.log1p(sh["D"] / (12 * sh["P"])); ge = np.log(sh["E"] / sh["E"].shift(1))
    gm = r - ge - dp                                   # gm at month t (realised)
    last = gm.last_valid_index()
    print(f"sample 1946-01 .. {last} (last month with Shiller E); industries: {ind.shape[1]}")
    T = list(idx[idx <= last])
    pos = {p: k for k, p in enumerate(idx)}
    F_plain, HM, Y = {}, {}, {}
    for t in T:
        k = pos[t]
        if k + 1 >= len(idx) or idx[k + 1] > last or k - LAG - 240 < 0:
            continue
        nxt = idx[k + 1]
        geb = ge.iloc[k - LAG - 239:k - LAG + 1].mean()
        F_plain[nxt] = geb + dp.iloc[k - LAG] - rf.iloc[k + 1]
        HM[nxt] = ex.iloc[:k + 1].mean()
        Y[nxt] = ex.iloc[k + 1]
    oos = sorted(F_plain)
    Fp = pd.Series(F_plain); Hm = pd.Series(HM); Yy = pd.Series(Y)
    Fi = {}
    for c in ind.columns:
        x = ind[c]; f = {}
        for nxt in oos:
            k = pos[nxt] - 1                         # forecast made at end of month k
            s_max = k - LAG - 1                      # need gm_{s+1} with s+1 <= k-LAG
            xs = x.iloc[:s_max + 1].values; ys = gm.iloc[1:s_max + 2].values
            ok = ~np.isnan(xs) & ~np.isnan(ys)
            if ok.sum() < 120 or np.isnan(x.iloc[k]):
                continue
            b, a = np.polyfit(xs[ok], ys[ok], 1)
            f[nxt] = Fp[nxt] + a + b * x.iloc[k]
        Fi[c] = pd.Series(f)
    FI = pd.DataFrame(Fi).reindex(oos)
    comb = FI.mean(axis=1)

    def window(a, b, label):
        sel = [p for p in oos if pd.Period(a, "M") <= p <= pd.Period(b, "M")]
        y = Yy[sel].values; fp = Fp[sel].values; hm = Hm[sel].values
        e_p = y - fp; e_h = y - hm
        r2_vs_plain, r2_vs_hm, sig = [], [], 0
        for c in FI.columns:
            fi = FI.loc[sel, c].values; e_i = y - fi
            if np.isnan(fi).mean() > 0.2:
                continue
            r2_vs_plain.append(r2(e_i, e_p)); r2_vs_hm.append(r2(e_i, e_h))
            sig += cw_p(e_p, e_i, fp, fi) < 0.10
        n_ind = len(r2_vs_plain)
        print(f"\n--- {label}: {sel[0]} .. {sel[-1]} ({len(sel)} months) ---")
        print(f"  plain SOP vs HM: OOS R2 {r2(e_p, e_h) * 100:+.2f}%  (CW p {cw_p(e_h, e_p, hm, fp):.3f})")
        print(f"  industry SOP vs plain SOP: mean OOS R2 {np.mean(r2_vs_plain) * 100:+.3f}% over {n_ind} industries; "
              f"{sum(v > 0 for v in r2_vs_plain)} positive; {sig} with CW p < 0.10")
        print(f"  industry SOP vs HM: mean OOS R2 {np.mean(r2_vs_hm) * 100:+.2f}%; {sum(v > 0 for v in r2_vs_hm)} positive")
        e_c = y - comb[sel].values
        print(f"  combination vs plain: {r2(e_c, e_p) * 100:+.2f}% (CW p {cw_p(e_p, e_c, fp, comb[sel].values):.3f}); "
              f"vs HM: {r2(e_c, e_h) * 100:+.2f}%")
        sw = np.where(comb[sel].values > 0, y, 0.0)
        print(f"  switch (market if combination > 0 else T-bill), excess log return: mean {sw.mean() * 1e4:+.1f} bp/mo, "
              f"Sharpe {sw.mean() / sw.std(ddof=1) * math.sqrt(12):.2f}; buy-and-hold {y.mean() * 1e4:+.1f} bp/mo, "
              f"Sharpe {y.mean() / y.std(ddof=1) * math.sqrt(12):.2f}; in market {np.mean(comb[sel].values > 0):.0%}")
        return np.mean(r2_vs_plain), sig, n_ind

    m_all, _, _ = window("1966-01", str(oos[-1]), "FULL OOS")
    m_p, sig_p, n_p = window("2001-01", str(oos[-1]), "PRIMARY")
    ok = m_p > 0 and sig_p >= 25 and m_all > 0
    print(f"\nVERDICT: {'PASS' if ok else 'FAIL'} (primary mean R2 vs plain {m_p * 100:+.3f}%, {sig_p}/{n_p} CW-significant, "
          f"full-period mean {m_all * 100:+.3f}%; bar: > 0, >= 25, > 0)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--dir", required=True)
    main(ap.parse_args().dir)
