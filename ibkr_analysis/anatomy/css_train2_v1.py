#!/usr/bin/env python3
"""PREREG_2026-12-06_capitulation-scoreboard-5m-15m_v1.md: combinations (1-3) of 53 conditions on 5m / 15m bars, the day so far, volume, context and time, at the
close of each 15-minute bar; outcome = +-0.5 daily ATR20 first touch within 390 session minutes; one case a day per combination. Machinery imported from
hss_train2_v1.py (reviewed, Amendment 1). Writes css/css_result_v1.json, css/css_detail_v1.csv."""
import os, sys, glob, json, itertools, time
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import hss_train2_v1 as S
OUT = os.path.join(HERE, "css"); os.makedirs(OUT, exist_ok=True); T00 = time.time(); H = S.H
P = lambda *a: print(*a, f"[{time.time() - T00:.0f}s]", flush=True)  # noqa: E731
B5 = [(i * 5, i * 5 + 5) for i in range(78)]; B15 = [(i * 15, i * 15 + 15) for i in range(26)]
NAMES = ["M" + k for k in S.TF] + ["Q" + k for k in S.TF] + ["P1", "P2", "P3", "P4", "V1", "V2", "D1", "D2", "X1", "K1", "K2", "K3", "K4"]
CONTRA = [(p + a, p + b) for p in "MQ" for a, b in S.PAIRS] + [("D1", "D2")] + list(itertools.combinations(["K1", "K2", "K3", "K4"], 2))
S.NAMES = NAMES                                                                                    # confirm() labels combinations with the module's NAMES
KB = lambda k: 0 if k <= 5 else 1 if k <= 13 else 2 if k <= 20 else 3  # noqa: E731               # 09:45-11:00 | 11:15-13:00 | 13:15-14:45 | 15:00-16:00
vx = pd.read_csv(os.path.join(H, "mm", "oos", "VIX_History_ext.csv")); vx["d"] = pd.to_datetime(vx.DATE, format="%m/%d/%Y").dt.strftime("%Y%m%d").astype(np.int64)
vx = vx[HO.keep(vx["d"].to_numpy())]; VIX = dict(zip(vx["d"], vx["CLOSE"].astype(float)))


WICKS, VOLSWITCH = {}, {}


def load_min_v(f):
    """hss load_min with volume: regular session, early closes dropped, one SPY source a day, wicks clamped; (days, O, H, L, C, V)."""
    fs = sorted(glob.glob(os.path.join(H, "mm", "in", "moomoo", "1m", f, "*.parquet")))
    m = pd.concat([pd.read_parquet(x, columns=["time_key", "open", "high", "low", "close", "volume"]) for x in fs], ignore_index=True)
    if f == "SPY":
        tm = pd.to_datetime(m["time_key"]); m = m[(tm.dt.year * 10000 + tm.dt.month * 100 + tm.dt.day) >= 20181120]
        old = pd.concat([pd.read_parquet(x) for x in sorted(glob.glob(os.path.join(HERE, "v33_old", "old", "SPY", "*.parquet")))], ignore_index=True)
        t0 = pd.to_datetime(old["time_key"]); old = old[(t0.dt.year * 10000 + t0.dt.month * 100 + t0.dt.day) < 20181120]
        m = pd.concat([old[["time_key", "open", "high", "low", "close", "volume"]], m], ignore_index=True)
    t = pd.to_datetime(m["time_key"]); m["di"] = (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day).astype(np.int64); m["mm"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
    m = m[(m["mm"] >= 571) & (m["mm"] <= 960) & HO.keep(m["di"].to_numpy()) & ~m["di"].isin(S.EARLY)].drop_duplicates(["di", "mm"], keep="last")
    vol = m.set_index(["di", "mm"])["volume"]
    X = S.WK.clean(m.rename(columns={"di": "date", "mm": "m", "open": "o", "high": "h", "low": "l", "close": "c"})[["date", "m", "o", "h", "l", "c"]])
    m = X.rename(columns={"date": "di", "m": "mm", "o": "open", "h": "high", "l": "low", "c": "close"}); m["volume"] = vol.reindex(pd.MultiIndex.from_arrays([m.di, m.mm])).to_numpy()
    assert m["volume"].notna().all(); WICKS[f] = X.attrs["n_clamped"]                                    # review: guard the re-attachment; clamp count printed
    piv = {k: m.pivot(index="di", columns="mm", values=k).reindex(columns=range(571, 961)) for k in ("open", "high", "low", "close", "volume")}
    ok = piv["close"][571].notna() & piv["close"][960].notna(); days = piv["close"].index[ok].to_numpy()
    C = piv["close"].loc[ok].ffill(axis=1).to_numpy(float)
    O, Hh, L = (np.where(np.isnan(piv[k].loc[ok].to_numpy(float)), C, piv[k].loc[ok].to_numpy(float)) for k in ("open", "high", "low"))
    V = np.nan_to_num(piv["volume"].loc[ok].to_numpy(float)); return days, O, Hh, L, C, V


def segment(days, O, Hh, L, C, V):
    n = len(days); M5, w5 = S.feats(*S.bars(O, Hh, L, C, B5)); M15, w15 = S.feats(*S.bars(O, Hh, L, C, B15))
    nxt_ok = np.array([d + 1 < n and S.NEXT_SES.get(int(days[d])) == int(days[d + 1]) for d in range(n)])
    dH, dL, dC = Hh.max(1), L.min(1), C[:, -1]; dCp = np.r_[np.nan, dC[:-1]]
    tr = np.nanmax(np.c_[dH - dL, np.abs(dH - dCp), np.abs(dL - dCp)], 1); atr = pd.Series(tr).rolling(20).mean().to_numpy(); sma200 = pd.Series(dC).rolling(200).mean().to_numpy()
    tp = (Hh + L + C) / 3; vwap = np.cumsum(tp * V, 1) / np.maximum(np.cumsum(V, 1), 1)
    slot = V.reshape(n, 26, 15).sum(2); smed = pd.DataFrame(slot).shift(1).rolling(20).median().to_numpy()      # same 15-minute slot, 20 sessions before
    runlow = np.minimum.accumulate(L, axis=1)
    vbad = np.zeros(n, bool)                                                                     # review: volume units at the SPY source switch (20 Nov 2018)
    sw = int(np.searchsorted(days, 20181120))
    if 20 <= sw <= n - 20:
        dv = V.sum(1); r = float(np.median(dv[sw:sw + 20]) / max(np.median(dv[sw - 20:sw]), 1)); VOLSWITCH["ratio_after_over_before"] = round(r, 3)
        if not 0.67 <= r <= 1.5: vbad[sw:sw + 20] = True
    NC = len(NAMES); M = np.zeros((n, 26, NC), bool); fe = np.zeros((n, 26), bool); up = np.zeros((n, 26), bool); dn = np.zeros((n, 26), bool); ok = np.zeros((n, 26), bool); amb = 0
    Hf, Lf = Hh.reshape(-1), L.reshape(-1)
    for d in range(1, n):
        q = d - 1; dok = np.isfinite(atr[q]) and np.isfinite(sma200[q]) and int(days[q]) in VIX and nxt_ok[q] and not vbad[d]   # review: q is the previous SESSION
        for k in range(26):
            e = 15 * k + 14; px = C[d, e]; i5, i15 = d * 78 + 3 * k + 2, d * 26 + k
            row = np.zeros(NC, bool); row[:20] = M5[i5]; row[20:40] = M15[i15]
            if np.isfinite(atr[q]) and nxt_ok[q]:
                row[40] = px - dC[q] <= -0.5 * atr[q]; row[41] = px - dC[q] <= -1.0 * atr[q]; row[42] = px <= vwap[d, e] - 0.3 * atr[q]
            row[43] = e >= 15 and L[d, e - 14:e + 1].min() < runlow[d, e - 15]                       # review (must-fix): a NEW low, never true at 09:45
            if np.isfinite(smed[d, k]) and smed[d, k] > 0: row[44] = slot[d, k] >= 2 * smed[d, k]; row[45] = slot[d, k] >= 3 * smed[d, k]
            if dok: row[46] = dC[q] > sma200[q]; row[47] = dC[q] < sma200[q]; row[48] = VIX[int(days[q])] >= 25
            row[49 + KB(k)] = True; M[d, k] = row
            fe[d, k] = bool(dok and np.isfinite(smed[d, k]) and w5[i5] and w15[i15])
            g0 = d * 390 + e + 1
            if g0 + S.HZ > n * 390 or not np.isfinite(atr[q]) or not nxt_ok[d]: continue
            X = S.X_ATR * atr[q]; hu = Hf[g0:g0 + S.HZ] >= px + X; hd = Lf[g0:g0 + S.HZ] <= px - X
            fu = int(np.argmax(hu)) if hu.any() else 10 ** 6; fd = int(np.argmax(hd)) if hd.any() else 10 ** 6; ok[d, k] = True
            if fu == fd and fu < 10 ** 6: amb += 1; continue
            up[d, k] = fu < fd; dn[d, k] = fd < fu
    M &= fe[:, :, None]
    return dict(days=days, M=M, up=up, dn=dn, ok=ok, fe=fe, amb=amb, next_missing=int((~nxt_ok[:-1]).sum()))


def build(f, lo, hi):
    days, O, Hh, L, C, V = load_min_v(f); w = (days >= lo) & (days <= hi); a = (days[w], O[w], Hh[w], L[w], C[w], V[w])
    gaps = np.where(np.diff(pd.to_datetime(pd.Series(a[0]).astype(str)).to_numpy()).astype("timedelta64[D]").astype(int) > 10)[0]; out, s = [], 0
    for e in list(gaps + 1) + [len(a[0])]:
        if e - s > 300: out.append(segment(*(x[s:e] for x in a)))
        s = e
    return out


def combos():
    ix = {k: i for i, k in enumerate(NAMES)}; bad = {frozenset((ix[a], ix[b])) for a, b in CONTRA}; out = []
    for r in (1, 2, 3):
        for c in itertools.combinations(range(len(NAMES)), r):
            if not any(frozenset(p) in bad for p in itertools.combinations(c, 2)): out.append(c)
    return out


def run(disc, conf, cs, keep_detail=False):
    st, base = S.disc_stats(disc, cs, CH=400); sel, info = [], {}
    for dirn in ("UP", "DOWN"):
        for j in np.where(S.passes(st[dirn]))[0]:
            sel.append((dirn, int(j))); n, h = st[dirn][j, :2]; info[(dirn, int(j))] = dict(disc_n=int(n), disc_rate=float(h / n), disc_base=base[dirn])
    surv, detail = S.confirm(conf, cs, sel, keep_detail, info); return sel, surv, detail, base


if __name__ == "__main__":
    cs = combos(); disc = build("SPY", S.D_LO, S.D_HI); conf = {f: build(f, S.C_LO, S.C_HI) for f in S.FUNDS}
    assert not any(int(x) in S.EARLY for v in list(conf.values()) + [disc] for s in v for x in s["days"])
    for v in list(conf.values()) + [disc]:
        for s in v: assert HO.keep(s["days"]).all()
    P("[css] combos", len(cs), "| discovery", [(int(s["days"][0]), int(s["days"][-1]), len(s["days"]), int((s["ok"] & s["fe"]).sum()), s["amb"], s["next_missing"]) for s in disc],
      "| confirmation", {f: [(int(s["days"][0]), int(s["days"][-1]), len(s["days"]), int((s["ok"] & s["fe"]).sum()), s["next_missing"]) for s in v] for f, v in conf.items()},
      "| wicks", WICKS, "| volume switch", VOLSWITCH, "| condition firing share (discovery)", {NAMES[i]: round(float(disc[0]["M"][:, :, i].mean()) * 100, 2) for i in range(len(NAMES))})
    assert len(disc) == 1 and all(len(v) == 1 for v in conf.values())
    _ = S.shifted(disc, conf, np.random.default_rng(0))
    if os.environ.get("CSS_DRY") == "1": raise SystemExit("dry run: data and features only, no rates computed")
    sel, surv, detail, base = run(disc, conf, cs, keep_detail=True); P("[css] real: discovery passes", len(sel), "survivors", len(surv))
    rng = np.random.default_rng(2026); plac = []
    for r in range(S.NPLAC):
        D, C = S.shifted(disc, conf, rng); s2, v2, _, _ = run(D, C, cs); plac.append([len(s2), len(v2)]); P(f"[css] shifted run {r + 1}: discovery {len(s2)}, survivors {len(v2)}")
    Dt = pd.DataFrame(detail)
    if len(Dt): Dt.to_csv(os.path.join(OUT, "css_detail_v1.csv"), index=False)
    out = dict(combos=len(cs), discovery_passes=len(sel), survivors=len(surv), placebo=plac, placebo_max_survivors=int(max(s for _, s in plac)),
               FOUND=bool(len(surv) > max(s for _, s in plac)), base_discovery=base, survivor_list=Dt[Dt.survivor].to_dict("records") if len(Dt) else [])
    json.dump(out, open(os.path.join(OUT, "css_result_v1.json"), "w"), indent=1, default=float); print("CSS_END", {k: out[k] for k in ("combos", "discovery_passes", "survivors", "placebo_max_survivors", "FOUND")})
