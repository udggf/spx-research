"""Z6: a same-day call on the day after a fear-dip signal, 2016-2023 (PREREG_2026-11-26_zdte-search_v1.md, section Z6). Laptop.
py -3.14 -I -X utf8 zdte_z6_morning_after_fear_v1.py <anatomy dir> <spy option parquet> <rev0_mm dir>"""
import contextlib, io, json, os, sys
import numpy as np, pandas as pd

A, OPT, MM = sys.argv[1:4]; OUT = os.path.join(A, "optB_out_v1", "zdte_v1"); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, MM)
from context_lib import Panel  # noqa: E402

np.seterr(all="ignore"); OPTD = f"{MM}/in/opra_0dte"; NS = 392; CO = 0.007; TOL = 2
LOG = open(os.path.join(OUT, "z6.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


src = open(os.path.join(A, "optB_partBE_exit_model_v1.py"), encoding="utf-8").read().split("TRAIN = build_est")[0]
argv0 = sys.argv; sys.argv = ["x", A, OPT]; NSP = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(src, "be", "exec"), NSP)
sys.argv = argv0
d, TR, vix = NSP["d"], NSP["TR"], NSP["vix"]; sigA = np.asarray(TR["A"]["sig"], bool); n = len(d)
after = {d[k + 1]: (d[k], float(vix[k])) for k in range(n - 1) if sigA[k]}          # trade day -> (signal day, VIX at the signal)
PAN = Panel(f"{MM}/in/spy_1m_2016_2023_panel.parquet"); GC = PAN.G["close"]; DAYS = [str(x) for x in PAN.DAYS]; DI = {x: i for i, x in enumerate(DAYS)}
didx = {x: k for k, x in enumerate(d)}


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


def at(Q, k, s0):
    for s in range(s0, min(s0 + TOL, NS - 1) + 1):
        if Q["V"][0, k, s]:
            return float(Q["B"][0, k, s]), float(Q["A"][0, k, s])
    return None


st = lambda hm: int(hm[:2]) * 60 + int(hm[3:]) - 570
CELLS = [("0935", "09:35", 0), ("0935_ITM1", "09:35", -1), ("0935_OTM1", "09:35", 1), ("1000", "10:00", 0)]
EXITS = {"1555": "15:55", "1200": "12:00"}
ROWS = []; SK = dict(signal_days=int(sigA[(d >= "2016-01-01") & (d <= "2023-12-28")].sum()), no_expiry=0)
for date in DAYS:
    Q = load_day(date)
    if Q is None:
        if date in after:
            SK["no_expiry"] += 1
        continue
    i = DI[date]; K = Q["K"]; row = dict(date=date, year=date[:4], sig=date in after, sig_day=after.get(date, ("", np.nan))[0], vix_sig=after.get(date, ("", np.nan))[1],
                                        k=didx.get(date, -1), spy_0935_1555=float(GC[i, 384] / GC[i, 4] - 1))
    for cell, t0, off in CELLS:
        e = st(t0); S = float(GC[i, e - 1]); ka = int(np.argmin(np.abs(K - S))); kx = ka + off
        if kx < 0 or kx >= len(K) or K[kx] - K[ka] != off:
            continue
        q0 = at(Q, kx, e + 1)
        if q0 is None or q0[1] < 0.05:
            continue
        for xn, t1 in EXITS.items():
            if st(t1) <= e + 1:
                continue
            q1 = at(Q, kx, st(t1)); how = 0
            if q1 is None:
                v = max(float(GC[i, min(st(t1) - 1, 389)]) - float(K[kx]), 0.0); q1 = (v, v); how = 1
            m0 = (q0[0] + q0[1]) / 2
            row.update({f"{cell}_{xn}_r": (q1[0] - q0[1] - 2 * CO) / q0[1], f"{cell}_{xn}_mid": ((q1[0] + q1[1]) / 2 - m0) / m0, f"{cell}_{xn}_usd": (q1[0] - q0[1] - 2 * CO) * 100,
                        f"{cell}_{xn}_intr": how})
        row.update({f"{cell}_ask": q0[1], f"{cell}_spr": (q0[1] - q0[0]) / ((q0[0] + q0[1]) / 2), f"{cell}_pct_spot": q0[1] / S})
    ROWS.append(row)
T = pd.DataFrame(ROWS); T.to_csv(os.path.join(OUT, "z6_trades.csv"), index=False)
G = T[T.sig].sort_values("date").copy(); ep = []; e = 0; last = None
for k in G.k.values:
    if last is not None and k - last >= 10:
        e += 1
    ep.append(e); last = k
G["episode"] = ep
rng = np.random.default_rng(26)


def stats(g, col, ref=None):
    gg = g.dropna(subset=[col]); x = gg[col].values
    if len(x) < 5:
        return None
    eps = gg.groupby("episode")[col].agg(["sum", "size"]); S_, N_ = eps["sum"].values, eps["size"].values; m = len(eps)
    idx = rng.integers(0, m, (10000, m)); bm = S_[idx].sum(1) / N_[idx].sum(1)
    o = dict(n=int(len(x)), episodes=int(m), win=round(100 * float((x > 0).mean()), 1), mean=round(100 * float(x.mean()), 1), median=round(100 * float(np.median(x)), 1),
             lb95=round(100 * float(np.percentile(bm, 5)), 1), wo2=round(100 * float(np.sort(x)[:-2].mean()), 1), ep_pos=round(100 * float((eps["sum"] > 0).mean()), 0))
    if ref is not None:
        r = ref.dropna().values; rm = r[rng.integers(0, len(r), (10000, len(r)))].mean(1); o.update(ref_mean=round(100 * float(r.mean()), 1), ref_n=int(len(r)), gap_lb95=round(100 * float(np.percentile(bm - rm, 5)), 1))
    return o


RES = dict(skips=SK, traded=int(len(G)), episodes=int(G.episode.nunique()) if len(G) else 0)
P(f"fear signal days 2016-2023: {SK['signal_days']}; next day had no same-day expiry: {SK['no_expiry']}; traded days {len(G)} in {RES['episodes']} episodes; reference days {int((~T.sig).sum())}")
if len(G):
    P(f"on the traded days: SPY 09:35 -> 15:55 {1e4 * G.spy_0935_1555.mean():+.1f} bp (reference days {1e4 * T[~T.sig].spy_0935_1555.mean():+.1f} bp); the at-the-money call cost ${100 * G['0935_ask'].mean():.0f} "
      f"= {100 * G['0935_pct_spot'].mean():.2f}% of SPY, spread {100 * G['0935_spr'].median():.1f}% of mid (reference ${100 * T[~T.sig]['0935_ask'].mean():.0f}, {100 * T[~T.sig]['0935_spr'].median():.1f}%)")
for cell, t0, off in CELLS:
    for xn in EXITS:
        col = f"{cell}_{xn}_r"
        if col not in G:
            continue
        s = stats(G, col, T[~T.sig][col]); RES[f"{cell}|{xn}"] = s
        if s:
            P(f"   {cell:10s} -> {EXITS[xn]}: N {s['n']:3d} ({s['episodes']} episodes) win {s['win']:5.1f}% mean {s['mean']:+7.1f}% median {s['median']:+7.1f}% (mid {100 * G[f'{cell}_{xn}_mid'].mean():+.1f}%, ${G[f'{cell}_{xn}_usd'].mean():+.0f} a contract) | "
              f"bound95 {s['lb95']:+7.1f} | wo2 {s['wo2']:+7.1f} | episodes positive {s['ep_pos']:.0f}% | reference {s['ref_mean']:+.1f}% ({s['ref_n']}), gap bound {s['gap_lb95']:+.1f}")
if len(G):
    P("\nprimary, trade by trade (date, signal day, VIX, episode, SPY 09:35->15:55, call paid, result):")
    for _, r in G.iterrows():
        P(f"   {r.date} (signal {r.sig_day}, VIX {r.vix_sig:.1f}, ep {r.episode}) SPY {1e4 * r.spy_0935_1555:+6.0f} bp | paid ${100 * r.get('0935_ask', np.nan):.0f} | {100 * r.get('0935_1555_r', np.nan):+7.1f}%")
s = RES.get("0935|1555")
lead = bool(s and s["mean"] > 0 and s["lb95"] > 0 and s["wo2"] > 0 and s["ep_pos"] >= 60 and s["gap_lb95"] > 0)
RES["LEAD"] = lead; P(f"\nPRIMARY (at the money, 09:35 -> 15:55) LEAD: {lead}")
json.dump(RES, open(os.path.join(OUT, "z6_result.json"), "w"), indent=1, default=str); P("done")
