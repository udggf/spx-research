"""PREREG_2026-11-19_direction-rebuild-2024-25.md - feature builder (frozen at Stage 1, reused unchanged at Stage 2).

build(first_day, last_day, warm_from) returns one row per (session, decision time, horizon) for sessions in
[first_day, last_day]; sessions from warm_from feed indicator warm-up only. Every 1-minute file is read with a
pyarrow filter ts < (last_day + 1 day, New York), so nothing after last_day is loaded; daily files are cut to dates
<= last_day straight after reading.

Conventions: 1m bars are bar-START stamped; "price at T" = close of the 1m bar starting T-1. Decision at T uses only
bars that finished by T; entry open(T), exit open(T+h) (close of the last bar at 16:00). Daily inputs published after
the close are taken from the previous session. Intraday horizons only (15m: 10:00..15:00 every 15 min; 60m: 10:00..15:00
hourly, non-overlapping).
"""
from pathlib import Path

import numpy as np
import pandas as pd

MD = Path(r"D:\0dte\market_data\hf_gemini")
SPY_FILE = Path(r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet")
M0, NM = 570, 390
ETFS = ("qqq", "iwm", "tlt", "hyg", "gld", "vixy")
# Scheduled FOMC decisions (14:00 ET) missing from us_events_2018_2024.csv: Fed calendar, published in advance.
FOMC_EXTRA = ["2017-12-13", "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18", "2025-07-30", "2025-09-17",
              "2025-10-29", "2025-12-10"]
T15 = list(range(600, 901, 15))
T60 = list(range(600, 901, 60))
META = ["d", "T", "target", "y", "rv_local", "yr", "spy_px"]


def _load_1m(path, warm_from, last_day):
    hi = (pd.Timestamp(last_day) + pd.Timedelta(days=1)).tz_localize("America/New_York").tz_convert("UTC")
    lo = pd.Timestamp(warm_from).tz_localize("America/New_York").tz_convert("UTC")
    df = pd.read_parquet(path, columns=["ts", "open", "high", "low", "close", "volume"],
                         filters=[("ts", ">=", lo), ("ts", "<", hi)])
    assert df.ts.max() < hi
    et = df.ts.dt.tz_convert("America/New_York")
    df["d"] = et.dt.strftime("%Y-%m-%d")
    df["m"] = et.dt.hour * 60 + et.dt.minute
    return df[(df.m >= M0) & (df.m < M0 + NM)]


def _daily_csv(name, last_day):
    v = pd.read_csv(MD / name)
    v["d"] = pd.to_datetime(v.DATE).dt.strftime("%Y-%m-%d")
    v = v[v.d <= last_day]
    return v.set_index("d")[("CLOSE" if "CLOSE" in v else v.columns[1])].astype(float)


def _bars(O, H, L, C, V, b):
    """Continuous regular-session bars of b minutes (09:30-aligned; the last bar of a day may be shorter)."""
    nb = -(-NM // b)
    o, h, l, c = [], [], [], []
    for j in range(nb):
        a, e = j * b, min((j + 1) * b, NM)
        o.append(O[:, a]); h.append(np.nanmax(H[:, a:e], 1)); l.append(np.nanmin(L[:, a:e], 1)); c.append(C[:, e - 1])
    f = lambda xs: np.stack(xs, 1).reshape(-1)   # day-major flat sequence
    return nb, pd.DataFrame({"o": f(o), "h": f(h), "l": f(l), "c": f(c)})


def _rsi(c, n):
    d = c.diff()
    g = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    q = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + g / q.replace(0, np.nan))


def _ta(bars):
    c, h, l = bars.c, bars.h, bars.l
    out = {"rsi6": _rsi(c, 6), "rsi14": _rsi(c, 14)}
    ll, hh = l.rolling(14).min(), h.rolling(14).max()
    k = (100 * (c - ll) / (hh - ll).replace(0, np.nan)).rolling(3).mean()
    out["stoch_k"], out["stoch_d"] = k, k.rolling(3).mean()
    for n in (20, 50):
        out[f"ema{n}_dist"] = c / c.ewm(span=n, adjust=False).mean() - 1
    ma, sd = c.rolling(20).mean(), c.rolling(20).std()
    out["bb_pctb"] = (c - (ma - 2 * sd)) / (4 * sd).replace(0, np.nan)
    out["bb_width"] = 4 * sd / ma
    pc = c.shift(1)
    tr = pd.concat([h - l, (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
    out["atr14"] = tr.ewm(alpha=1 / 14, adjust=False).mean() / c
    macd = c.ewm(span=12, adjust=False).mean() - c.ewm(span=26, adjust=False).mean()
    out["macd_hist"] = (macd - macd.ewm(span=9, adjust=False).mean()) / c
    return pd.DataFrame(out)


def build(first_day, last_day, warm_from):
    s = _load_1m(SPY_FILE, warm_from, last_day)
    cnt = s.groupby("d").size()
    full = sorted(cnt[cnt >= 380].index)
    idx, ND, cols = pd.Index(full), len(full), np.arange(M0, M0 + NM)
    s = s[s.d.isin(full)]
    piv = lambda df, v: df.pivot_table(index="d", columns="m", values=v, aggfunc="last").reindex(index=idx, columns=cols)
    C = piv(s, "close").ffill(axis=1).bfill(axis=1).to_numpy()
    H = piv(s, "high").ffill(axis=1).bfill(axis=1).to_numpy()
    L = piv(s, "low").ffill(axis=1).bfill(axis=1).to_numpy()
    V = piv(s, "volume").fillna(0).to_numpy()
    Op = piv(s, "open").to_numpy()
    prevmin = np.c_[C[:, :1], C[:, :-1]]
    O = np.where(np.isnan(Op), prevmin, Op)
    OPEN, CLOSE = O[:, 0], C[:, -1]
    HI, LO = np.nanmax(H, 1), np.nanmin(L, 1)
    cumV = np.cumsum(V, 1)
    VW = np.cumsum((H + L + C) / 3 * V, 1) / np.where(cumV > 0, cumV, np.nan)
    runH, runL = np.fmax.accumulate(H, 1), np.fmin.accumulate(L, 1)
    dv = pd.read_csv(MD / "batch3" / "spy_dividends.csv")
    dv = dv[dv.ex_date <= last_day]
    DIV = dict(zip(dv.ex_date, dv.amount))
    div = np.array([DIV.get(d, 0.0) for d in full])
    prevC = np.r_[np.nan, CLOSE[:-1]]
    prevH, prevL = np.r_[np.nan, HI[:-1]], np.r_[np.nan, LO[:-1]]
    GAP = (OPEN + div) / prevC - 1
    RD = (CLOSE + div) / prevC - 1
    lrd = pd.Series(np.log1p(RD))
    sh = lambda a: np.r_[np.nan, np.asarray(a)[:-1]]
    R5, R20 = sh(lrd.rolling(5).sum()), sh(lrd.rolling(20).sum())
    RV5, RV22 = sh(lrd.rolling(5).std()), sh(lrd.rolling(22).std())
    HI20 = sh(pd.Series(HI).rolling(20).max()); LO20 = sh(pd.Series(LO).rolling(20).min())
    RV20 = lrd.rolling(20).std().to_numpy() * np.sqrt(252) * 100

    X = {}
    for t_ in ETFS:
        a = _load_1m(MD / f"{t_}_stock_1m_pre20251103.parquet", warm_from, last_day)
        X[t_] = (piv(a, "close").ffill(axis=1).to_numpy(), piv(a, "open").bfill(axis=1).to_numpy()[:, 0])

    def prev(sr):   # value dated strictly before each session
        sr = sr.dropna().sort_index()
        j = sr.index.searchsorted(full) - 1
        return np.where(j >= 0, sr.to_numpy()[np.clip(j, 0, None)], np.nan)

    vix, v9, v3, vv, sk = (_daily_csv(f"cboe_{n}_daily_pre20251103.csv", last_day)
                           for n in ("vix", "vix9d", "vix3m", "vvix", "skew"))
    sq = pd.read_csv(MD / "batch4" / "squeezemetrics_dix_gex.csv"); sq = sq[sq.date <= last_day].set_index("date")
    pcr = pd.read_csv(MD / "batch3" / "cboe_putcall_daily.csv"); pcr = pcr[pcr.date <= last_day].set_index("date").total_pc_ratio

    def rates(n):
        r = pd.read_parquet(MD / f"{n}_daily_pre20251103.parquet")
        r["d"] = pd.to_datetime(r.ts).dt.strftime("%Y-%m-%d")
        r = r[r.d <= last_day]
        return r.groupby("d").close.last()

    y10, y2 = rates("us10y"), rates("us2y")
    ev = pd.read_csv(MD / "us_events_2018_2024.csv")
    fomc = sorted(set(ev[(ev.event == "FOMC_RATE") & (ev.unscheduled == 0) & (ev.time_et == "14:00")].date) | set(FOMC_EXTRA))
    fd = np.array(fomc, dtype="datetime64[D]"); dd = np.array(full, dtype="datetime64[D]")
    jl = np.searchsorted(fd, dd, side="right") - 1          # last decision on or before the session
    jn = np.searchsorted(fd, dd, side="left")               # next decision on or after
    since = np.where(jl >= 0, np.busday_count(fd[np.clip(jl, 0, None)], dd), np.nan).astype(float)
    to = np.where(jn < len(fd), np.busday_count(dd, fd[np.clip(jn, None, len(fd) - 1)]), np.nan).astype(float)
    jc = np.searchsorted(fd, dd + np.timedelta64(1, "D"), side="right") - 1   # cycle anchor: session -1 of a decision
    wk = (np.busday_count(fd[np.clip(jc, 0, None)], dd) + 1) // 5
    even = np.where(jc >= 0, np.where(wk % 2 == 0, 1.0, -1.0), np.nan)
    vx = prev(vix)
    DB = {"vix": vx, "ts9": np.log(prev(v9) / vx), "ts3": np.log(vx / prev(v3)), "vvix": prev(vv), "skew": prev(sk),
          "gex": prev(sq.gex), "dix": prev(sq.dix), "pc": prev(pcr), "vrp": vx ** 2 - sh(RV20) ** 2,
          "y10chg": prev(y10.diff()), "curve": prev(y10) - prev(y2), "fomc_since": since, "fomc_to": to,
          "fomc_even": even, "wday": pd.to_datetime(pd.Series(full)).dt.dayofweek.to_numpy().astype(float),
          "r1d": sh(RD), "r5d": R5, "r20d": R20, "rv5": RV5, "rv22": RV22,
          "pd_range": sh((HI - LO) / CLOSE)}

    # continuous TA on 5 / 15 / 60 minute bars and on 1m closes
    TA = {}
    for b in (5, 15, 60):
        nb, bars = _bars(O, H, L, C, V, b)
        TA[b] = (nb, _ta(bars).to_numpy(), list(_ta(bars.iloc[:40]).columns))
    c1 = pd.Series(C.reshape(-1))
    R1 = {"m1_rsi6": _rsi(c1, 6).to_numpy(), "m1_rsi14": _rsi(c1, 14).to_numpy()}
    lr1 = np.diff(np.log(C), axis=1)
    rows = []
    di = np.arange(ND)
    for h, times in ((15, T15), (60, T60)):
        for T in times:
            i0 = T - 1 - M0
            P = C[:, i0]
            entry = O[:, T - M0]
            exitp = O[:, T + h - M0] if T + h < M0 + NM else C[:, -1]
            f = {"tod": np.full(ND, float(T)), "since_open": P / OPEN - 1, "gap": GAP, "vwap": P / VW[:, i0] - 1,
                 "range_pos": (P - runL[:, i0]) / (runH[:, i0] - runL[:, i0]),
                 "rv30": np.nanstd(lr1[:, max(0, i0 - 30):i0], axis=1),
                 "rvday": np.nanstd(lr1[:, :i0], axis=1),
                 "vs_yclose": P / prevC - 1, "vs_yhigh": P / prevH - 1, "vs_ylow": P / prevL - 1,
                 "from_hi20": P / HI20 - 1, "from_lo20": P / LO20 - 1}
            for k in (1, 5, 15, 30, 60):
                f[f"r{k}m"] = P / C[:, i0 - k] - 1 if i0 - k >= 0 else np.full(ND, np.nan)
            v15 = V[:, max(0, i0 - 14):i0 + 1].sum(1)
            f["vol15"] = np.log(v15 / pd.Series(v15).shift(1).rolling(20).mean().to_numpy())
            for t_, (XC, XO) in X.items():
                xp = XC[:, i0]
                f[f"{t_}_open"] = xp / XO - 1
                f[f"{t_}_15"] = xp / XC[:, i0 - 15] - 1 if i0 >= 15 else np.full(ND, np.nan)
                f[f"{t_}_60"] = xp / XC[:, i0 - 60] - 1 if i0 >= 60 else np.full(ND, np.nan)
            f["qqq_rel"] = f["qqq_open"] - f["since_open"]
            f["iwm_rel"] = f["iwm_open"] - f["since_open"]
            f.update(DB)
            for b, (nb, arr, names) in TA.items():
                j = (T - M0) // b - 1                      # last bar finished by T (-1 = previous day's last bar)
                flat = di * nb + j
                ok = flat >= 0
                for q, nm in enumerate(names):
                    col = np.full(ND, np.nan); col[ok] = arr[flat[ok], q]; f[f"b{b}_{nm}"] = col
            for nm, arr in R1.items():
                f[nm] = arr[di * NM + i0]
            df = pd.DataFrame(f)
            df["d"] = full; df["T"] = T; df["target"] = f"{h}m"
            df["y"] = (exitp / entry - 1) * 1e4
            df["rv_local"] = np.maximum(f["rv30"] * np.sqrt(h) * 1e4, 1.0)
            df["spy_px"] = entry
            rows.append(df)
    A = pd.concat(rows, ignore_index=True).replace([np.inf, -np.inf], np.nan)
    A = A[(A.d >= first_day) & (A.d <= last_day) & A.y.notna()].reset_index(drop=True)
    A["yr"] = A.d.str[:4].astype(int)
    feats = [c for c in A.columns if c not in META]
    A[feats] = A[feats].astype("float32")
    return A[META + feats]


if __name__ == "__main__":
    import sys
    here = Path(__file__).parent
    if len(sys.argv) > 1 and sys.argv[1] == "--identity":
        # same 2023-H2 sessions built from a later warm-up start must equal the main build
        A = pd.read_parquet(here / "rebuild_2018_2023.parquet")
        B = build("2023-07-01", "2023-12-31", "2023-02-01")
        a = A[A.d >= "2023-07-01"].sort_values(["target", "d", "T"]).reset_index(drop=True)
        b = B.sort_values(["target", "d", "T"]).reset_index(drop=True)
        assert len(a) == len(b), (len(a), len(b))
        fc = [c for c in a.columns if c not in META]
        diff = (a[fc].astype(float) - b[fc].astype(float)).abs()
        rel = diff / a[fc].astype(float).abs().clip(lower=1e-6)
        worst = rel.max().sort_values(ascending=False).head(5)
        print(f"identity check: {len(a)} rows, max abs y diff {np.nanmax(np.abs(a.y - b.y)):.2e}; worst relative feature diffs:")
        print(worst.to_string())
    else:
        A = build("2018-01-01", "2023-12-31", "2017-09-01")
        assert A.d.max() <= "2023-12-31"
        A.to_parquet(here / "rebuild_2018_2023.parquet", index=False)
        feats = [c for c in A.columns if c not in META]
        (here / "rebuild_features.txt").write_text("\n".join(feats) + "\n")
        print(A.groupby("target").size().to_string(), f"\nfeatures {len(feats)}, sessions {A.d.nunique()}, "
              f"{A.d.min()}..{A.d.max()}")
        print("NaN share > 5%:", (A[feats].isna().mean()[lambda s: s > 0.05]).round(3).to_dict())
