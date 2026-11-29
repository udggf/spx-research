"""Z13: would a limit order at the middle price have filled? Same-day SPY options 2022-2023: quotes (opra_0dte) against the free
trade bars (Hugging Face). PREREG_2026-11-26_zdte-search_v1.md, section Z13. Laptop.
py -3.14 -I -X utf8 zdte_z13_midfill_v1.py <rev0_mm dir> <market_data dir> <out dir>"""
import json, os, sys
import numpy as np, pandas as pd, pyarrow.parquet as pq

MM, MD, OUT = sys.argv[1:4]; sys.path.insert(0, MM)
from context_lib import Panel  # noqa: E402

np.seterr(all="ignore"); OPTD = f"{MM}/in/opra_0dte"; NS = 392
LOG = open(os.path.join(OUT, "z13.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


CACHE = os.path.join(OUT, "z13_tradebars_0dte.parquet")
if not os.path.exists(CACHE):
    parts = []
    for y in (2022, 2023):
        f = pq.ParquetFile(os.path.join(MD, f"hf_spy_options_{y}.parquet"))
        for g in range(f.num_row_groups):
            t = f.read_row_group(g, columns=["ts", "expiry", "right", "strike", "low", "high", "close"]).to_pandas()
            ny = t.ts.dt.tz_convert("America/New_York"); d = ny.dt.date
            m = (ny.dt.hour * 60 + ny.dt.minute - 570).astype(np.int16)
            k = (t.expiry == d) & (m >= 0) & (m < 390) & (t.strike % 1 == 0) & (ny.dt.year == y)
            if k.any():
                parts.append(pd.DataFrame(dict(date=d[k].astype(str).values, r=(t.right[k] == "P").astype(np.int8).values, K=t.strike[k].astype(np.int16).values, m=m[k].values,
                                               low=t.low[k].astype(np.float32).values, high=t.high[k].astype(np.float32).values, close=t.close[k].astype(np.float32).values)))
        P(f"trade bars {y}: read")
    TB = pd.concat(parts, ignore_index=True); TB.to_parquet(CACHE, index=False)
TB = pd.read_parquet(CACHE); P(f"same-day trade bars 2022-23: {len(TB)} rows, {TB.date.nunique()} days")
TBG = {d: g for d, g in TB.groupby("date")}
PAN = Panel(f"{MM}/in/spy_1m_2016_2023_panel.parquet"); GC = PAN.G["close"]; DAYS = [str(x) for x in PAN.DAYS]


def load_day(date):
    f = os.path.join(OPTD, f"{date}.parquet")
    if not os.path.exists(f):
        return None
    q = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"])
    if not len(q):
        return None
    ts = q.index.tz_convert("America/New_York"); si = (ts.hour * 60 + ts.minute).values.astype(int) - 570
    sym = q["symbol"].astype(str); typ = np.where(sym.str[12].values == "C", 0, 1); k1000 = sym.str[13:21].astype(int).values
    ok = (si >= 0) & (si < NS) & (k1000 % 1000 == 0); K = np.unique(k1000[ok] // 1000); ki = np.searchsorted(K, k1000[ok] // 1000); o = dict(K=K)
    for nm, col in (("B", "bid_px_00"), ("A", "ask_px_00")):
        arr = np.full((2, len(K), NS), np.nan); arr[typ[ok], ki, si[ok]] = q[col].values[ok].astype(float); o[nm] = arr
    b, a = o["B"], o["A"]; o["V"] = np.isfinite(b) & np.isfinite(a) & (a > 0) & (b >= 0) & (b <= a)
    return o


st = lambda hm: int(hm[:2]) * 60 + int(hm[3:]) - 570
POST = ["09:36", "10:01", "12:00", "14:00", "15:30", "15:55"]; NN = (1, 3, 5); ROWS = []; ALIGN = {0: [0, 0], 1: [0, 0]}
for i, date in enumerate(DAYS):
    if not ("2022-01-01" <= date <= "2023-12-31") or date not in TBG:
        continue
    Q = load_day(date)
    if Q is None:
        continue
    K = Q["K"]; g = TBG[date]; g = g[g.K.isin(K)]
    LO = np.full((2, len(K), 390), np.nan); HI = np.full((2, len(K), 390), np.nan); CL = np.full((2, len(K), 390), np.nan)
    kk = np.searchsorted(K, g.K.values); LO[g.r.values, kk, g.m.values] = g.low.values; HI[g.r.values, kk, g.m.values] = g.high.values; CL[g.r.values, kk, g.m.values] = g.close.values
    for off in (0, 1):                                                       # alignment diagnostic over the whole day, every strike on file
        s = np.arange(390) + off; okq = Q["V"][:, :, s]; c = CL; inside = okq & np.isfinite(c) & (c >= Q["B"][:, :, s] - 1e-9) & (c <= Q["A"][:, :, s] + 1e-9)
        ALIGN[off][0] += int(inside.sum()); ALIGN[off][1] += int((okq & np.isfinite(c)).sum())
    for hm in POST:
        t = st(hm); S = float(GC[i, t - 1]); ka = int(np.argmin(np.abs(K - S)))
        for leg, kx in (("atm", ka), ("wing", ka - 2), ("wing", ka + 2)):
            if kx < 0 or kx >= len(K):
                continue
            for r in (0, 1):
                if not Q["V"][r, kx, t]:
                    continue
                b, a = float(Q["B"][r, kx, t]), float(Q["A"][r, kx, t]); hs = (a - b) / 2
                if a - b < 0.015:                                               # a one-cent market: no room between bid and ask
                    continue
                Mb = np.ceil(round((b + a) / 2 * 100, 6)) / 100; Ms = np.floor(round((b + a) / 2 * 100, 6)) / 100
                for N in NN:
                    t2 = t + N
                    if t2 >= NS or not Q["V"][r, kx, t2]:
                        continue
                    lo = np.nanmin(LO[r, kx, t:min(t + N, 390)]) if np.isfinite(LO[r, kx, t:min(t + N, 390)]).any() else np.nan
                    hi = np.nanmax(HI[r, kx, t:min(t + N, 390)]) if np.isfinite(HI[r, kx, t:min(t + N, 390)]).any() else np.nan
                    b2, a2 = float(Q["B"][r, kx, t2]), float(Q["A"][r, kx, t2])
                    fb_s = bool(np.isfinite(lo) and lo <= Mb - 0.01 + 1e-9); fb_l = bool(np.isfinite(lo) and lo <= Mb + 1e-9)
                    fs_s = bool(np.isfinite(hi) and hi >= Ms + 0.01 - 1e-9); fs_l = bool(np.isfinite(hi) and hi >= Ms - 1e-9)
                    ROWS.append(dict(date=date, year=date[:4], post=hm, leg=leg, right="CP"[r], N=N, spread=a - b, hs=hs, mid=(a + b) / 2,
                                     buy_fill_strict=fb_s, buy_fill_loose=fb_l, sell_fill_strict=fs_s, sell_fill_loose=fs_l,
                                     buy_save=(a - Mb) if fb_s else (a - a2), sell_save=(Ms - b) if fs_s else (b2 - b), dmid=(a2 + b2) / 2 - (a + b) / 2))
T = pd.DataFrame(ROWS); T.to_csv(os.path.join(OUT, "z13_rows.csv.gz"), index=False, compression="gzip")
P(f"alignment: trade-bar close inside the quote at the SAME minute's start {100 * ALIGN[0][0] / max(ALIGN[0][1], 1):.1f}% ; at the NEXT minute's start {100 * ALIGN[1][0] / max(ALIGN[1][1], 1):.1f}%")
P(f"rows {len(T)}; days {T.date.nunique()}")
RES = {}
for (hm, leg, N), g in T.groupby(["post", "leg", "N"]):
    line = f"{hm} {leg:4s} N={N}: spread {100 * g.spread.median():4.1f}c (half {100 * g.hs.mean():4.2f}c avg) | "
    for side in ("buy", "sell"):
        fs, fl = g[f"{side}_fill_strict"].mean(), g[f"{side}_fill_loose"].mean(); sv = 100 * g[f"{side}_save"].mean(); sh = g[f"{side}_save"].mean() / g.hs.mean()
        yr = {y: round(float(x[f"{side}_save"].mean() / x.hs.mean()), 2) for y, x in g.groupby("year")}
        RES[f"{hm}|{leg}|{N}|{side}"] = dict(n=int(len(g)), fill_strict=round(float(fs), 3), fill_loose=round(float(fl), 3), save_c=round(float(sv), 2), save_share_hs=round(float(sh), 3), by_year=yr)
        line += f"{side}: fill strict {100 * fs:4.1f}% loose {100 * fl:4.1f}% save {sv:+5.2f}c = {sh:+.2f} of half-spread {yr} | "
    P(line)
ok = {}
for hm in ("09:36", "10:01", "15:55"):
    for side in ("buy", "sell"):
        r = RES.get(f"{hm}|atm|3|{side}")
        ok[f"{hm}|{side}"] = bool(r and r["save_share_hs"] >= 0.5 and all(v >= 0.5 for v in r["by_year"].values()))
RES["worth_live_test"] = all(ok.values()); RES["checks"] = ok
P(f"\nchecks (ATM, N=3, at least half the half-spread saved, both years): {ok}\nWORTH A REAL ONE-CONTRACT TEST BY THE FREE-DATA RULE: {RES['worth_live_test']}")
json.dump(RES, open(os.path.join(OUT, "z13_result.json"), "w"), indent=1); P("done")
