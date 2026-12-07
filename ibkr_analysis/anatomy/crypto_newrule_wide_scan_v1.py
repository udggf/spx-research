"""PREREG_2026-12-07_crypto-newrule-wide-scan_v1.md: single and paired feature cells of the pre-open signal against the rebuilt new rule, discovery
Feb - Jun, confirmation Jul - 14 Nov 2026, luck check by shuffled outcomes, price by size level from the real new-rule markets.
Run on the VPS (same folder as crypto_headstart_history_v1.py):  nice -n 10 ~/crypto_lab/venv/bin/python crypto_newrule_wide_scan_v1.py"""
import glob, itertools, json, os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import numpy as np, pandas as pd
from crypto_headstart_history_v1 import api_arr, fee, KDIR, H0, H1, HALF, NEW0

HOME = os.path.expanduser("~"); OUT = os.path.join(HOME, "newrule_wide_scan_v1"); os.makedirs(OUT, exist_ok=True)
COINS, MIN_BP, M0 = ("BTC", "ETH"), 3.0, 4000
SIZE = [3, 5, 8, 12, 20, np.inf]; SIZE_L = ["3-5", "5-8", "8-12", "12-20", "20+"]
FAM = ["size", "vol", "z", "prior", "late", "session", "weekend", "coin", "confirm"]
D_N, D_W, C_N, C_W = 300, 0.61, 150, 0.60


def load(coin):
    base = H0 - M0; arr = np.full(H1 + 2000 - base, np.nan)
    for f in sorted(glob.glob(os.path.join(KDIR, f"{coin}USDT-1s-*.parquet"))):
        d = pd.read_parquet(f); t = d.ts.to_numpy().astype(np.int64) - base; ok = (t >= 0) & (t < len(arr))
        arr[t[ok]] = np.log((d.high.to_numpy()[ok] + d.low.to_numpy()[ok]) / 2)
    return arr, base


def mmean(a, need):
    v = a[~np.isnan(a)]; return v.mean() if len(v) >= need else np.nan


def feats(arr, i):
    """features at t0 = index i, using bars up to i-6 only; plus the rebuilt new-rule outcome"""
    nw = arr[i - 6]
    if np.isnan(nw): return None
    H = {k: (nw - mmean(arr[i - k:i - 5], 50 if k == 60 else int(0.9 * (k - 5)))) * 1e4 for k in (30, 60, 120, 300)}   # H60 needs 50 bars, as the pilot
    if np.isnan(H[60]): return None
    s0, e = mmean(arr[i - 60:i], 50), mmean(arr[i + 840:i + 900], 50)
    if np.isnan(s0) or np.isnan(e): return None
    dif = np.diff(arr[i - 3600:i - 5]); dif = dif[~np.isnan(dif)]
    vol = dif.std() * 1e4 if len(dif) > 1800 else np.nan
    p15, l10 = arr[i - 906], arr[i - 16]
    return dict(H60=H[60], H30=H[30], H120=H[120], H300=H[300], vol=vol, prior=np.nan if np.isnan(p15) else (nw - p15) * 1e4,
                late=np.nan if np.isnan(l10) else (nw - l10) * 1e4 / H[60] if H[60] else np.nan, up=int(e >= s0))


def build():
    fn = os.path.join(OUT, "windows.parquet")
    if os.path.exists(fn): return pd.read_parquet(fn)
    rows = []
    for coin in COINS:
        arr, base = load(coin)
        for t0 in range(H0, H1 + 1, 900):
            f = feats(arr, t0 - base)
            if f: rows.append(dict(coin=coin, t0=t0, **f))
        print(coin, "done", flush=True)
    R = pd.DataFrame(rows); R.to_parquet(fn); return R


def levels(R, cuts):
    S = R[R.H60.abs() >= MIN_BP].copy(); sg = np.sign(S.H60)
    S["size"] = pd.cut(S.H60.abs(), SIZE, right=False, labels=SIZE_L).astype(str)
    zz = S.H60.abs() / S.vol                                                    # before vol becomes a label
    S["vol"] = np.where(S.vol.isna(), "na", np.where(S.vol < cuts["vol"][0], "low", np.where(S.vol < cuts["vol"][1], "mid", "high")))
    S["z"] = np.where(zz.isna(), "na", np.where(zz < cuts["z"][0], "low", np.where(zz < cuts["z"][1], "mid", "high")))
    S["prior"] = np.where(S.prior.isna(), "na", np.where(S.prior * sg > 0, "with", "against"))
    S["late"] = np.where(S.late.isna(), "na", np.where(S.late < 0, "<0", np.where(S.late < 0.5, "0-0.5", np.where(S.late <= 1, "0.5-1", ">1"))))
    hr = pd.to_datetime(S.t0, unit="s").dt.hour; S["session"] = np.select([hr < 8, hr < 13, hr < 21], ["00-08", "08-13", "13-21"], "21-24")
    S["weekend"] = np.where(pd.to_datetime(S.t0, unit="s").dt.weekday >= 5, "yes", "no")
    S["confirm"] = np.where((S.coin == "ETH") | (S.eth_h * sg >= MIN_BP), "yes", "no")
    S["win"] = ((S.H60 > 0).astype(int) == S.up).astype(int); S["disc"] = S.t0 < HALF
    return S


def scan(S, R):
    out = []
    def add(name, g):
        d, c = g[g.disc], g[~g.disc]
        out.append(dict(cell=name, d_n=len(d), d_win=round(d.win.mean(), 4) if len(d) else None, c_n=len(c), c_win=round(c.win.mean(), 4) if len(c) else None,
                        size=g["size"].mode().iat[0] if len(g) else None))
    for f in FAM:
        for lv, g in S.groupby(f): add(f"{f}={lv}", g)
    for f1, f2 in itertools.combinations(FAM, 2):
        for (a, b), g in S.groupby([f1, f2]): add(f"{f1}={a} & {f2}={b}", g)
    for k in (30, 120, 300):                                                   # lookback singles: own side, |Hk| >= 3
        L = R[R[f"H{k}"].abs() >= MIN_BP].copy(); L["win"] = ((L[f"H{k}"] > 0).astype(int) == L.up).astype(int); L["disc"] = L.t0 < HALF; L["size"] = "na"
        add(f"lookback=H{k}", L)
    T = pd.DataFrame(out); T["survives"] = (T.d_n >= D_N) & (T.d_win >= D_W) & (T.c_n >= C_N) & (T.c_win >= C_W)
    return T


def prices():
    W = [w for w in json.load(open(os.path.join(HOME, "inwindow_newrule_v1", "windows.json"))) if "err" not in w and w["coin"] in COINS and w["t0"] >= NEW0]
    with ThreadPoolExecutor(6) as ex: arrs = list(ex.map(lambda w: api_arr(w["coin"], w["t0"]), W))
    rows = []
    for w, a in zip(W, arrs):
        if a is None or np.isnan(a[54]): continue
        h = (a[54] - mmean(a[0:55], 50)) * 1e4
        if np.isnan(h) or abs(h) < MIN_BP: continue
        tok = w["tok_up"] if h > 0 else w["tok_dn"]
        p = [pr for (ti, tk, pr) in w["buys"] if tk == tok and w["t0"] - 10 <= ti < w["t0"] + 10]
        if p: rows.append(dict(size=str(pd.cut([abs(h)], SIZE, right=False, labels=SIZE_L)[0]), p=max(p)))
    P = pd.DataFrame(rows); tab = {s: dict(n=int(len(g)), price=round(g.p.mean(), 4), breakeven=round(g.p.mean() + fee(g.p.mean()), 4)) for s, g in P.groupby("size")}
    allp = P.p.mean(); tab["all"] = dict(n=int(len(P)), price=round(allp, 4), breakeven=round(allp + fee(allp), 4)); return tab


def main():
    R = build(); print("windows", len(R), flush=True)
    Hm = R.pivot_table(index="t0", columns="coin", values="H60"); R["eth_h"] = R.t0.map(Hm["ETH"])
    D = R[(R.t0 < HALF) & (R.H60.abs() >= MIN_BP)]
    cuts = dict(vol=list(np.nanpercentile(D.vol, [100 / 3, 200 / 3])), z=list(np.nanpercentile((D.H60.abs() / D.vol).dropna(), [100 / 3, 200 / 3])))
    S = levels(R, cuts); T = scan(S, R); real = int(T.survives.sum())
    luck = []; rng = np.random.default_rng(20261207); mo = pd.to_datetime(R.t0, unit="s").dt.strftime("%Y-%m")
    for k in range(20):
        Rs = R.copy(); Rs["up"] = Rs.groupby([Rs.coin, mo])["up"].transform(lambda s: rng.permutation(s.to_numpy()))
        luck.append(int(scan(levels(Rs, cuts), Rs).survives.sum()))
    PT = prices(); be_all = PT["all"]["breakeven"]
    surv = T[T.survives].sort_values("c_win", ascending=False).copy()
    def be(sz): return PT[sz]["breakeven"] if sz in PT and PT[sz]["n"] >= 20 else be_all
    lvl = lambda cell: next((p.split("=", 1)[1] for p in cell.split(" & ") if p.startswith("size=")), None)   # noqa: E731  (no size level: the overall price)
    surv["breakeven"] = [be(lvl(c)) for c in surv["cell"]]; surv["c_margin_pts"] = ((surv.c_win - surv.breakeven) * 100).round(2)
    luck_avg = float(np.mean(luck)); good = surv[surv.c_margin_pts >= 2.0]
    found = bool(len(good) and real >= 3 * max(luck_avg, 1e-9))
    res = dict(prereg="PREREG_2026-12-07_crypto-newrule-wide-scan_v1.md", windows=int(len(R)), signal_windows=int(len(S)), cells=int(len(T)), cuts={k: [round(x, 4) for x in v] for k, v in cuts.items()},
               survivors=real, luck_survivors=luck, luck_avg=round(luck_avg, 2), price_by_size=PT, survivors_with_price=surv.to_dict("records"),
               READING="FOUND" if found else "NOT FOUND")
    T.to_csv(os.path.join(OUT, "cells_v1.csv"), index=False); json.dump(res, open(os.path.join(OUT, "result_v1.json"), "w"), indent=1, default=str)
    print(json.dumps({k: v for k, v in res.items() if k != "survivors_with_price"}, indent=1, default=str))
    print(surv.head(40).to_string())
    print("top cells by confirmation win (n >= 150 both halves):"); print(T[(T.d_n >= 150) & (T.c_n >= 150)].sort_values("c_win", ascending=False).head(15).to_string())


if __name__ == "__main__":
    main()
