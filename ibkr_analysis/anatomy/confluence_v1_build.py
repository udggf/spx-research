"""Confluence model v1, step 1: features (trend / TA / pattern / levels blocks) + quick-exit labels for every decision minute, SPY 2016-2026.
Market data only. Plan: PLAN_2026-12-01_confluence-model-0dte_v1.md. Decision at minute e uses the closed 1m bar e-1 and TF bars with end <= e.
  py -3.14 -X utf8 confluence_v1_build.py   ->  confluence_v1_feats.parquet"""
import os, numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__))
S = pd.read_parquet(os.path.join(AN, "ag_colab_chart_encoder_v1", "upload_to_colab", "spy_1m_clean_2016_2026.parquet"))
S = S[(S.m >= 570) & (S.m < 960)].sort_values(["date", "m"]).reset_index(drop=True)
days = np.array(sorted(S.date.unique())); DI = {d: i for i, d in enumerate(days)}; S["di"] = S.date.map(DI).astype(np.int32)
sma_cn = lambda x, n: pd.Series(x).ewm(alpha=1.0 / n, adjust=False).mean().to_numpy()
ema = lambda x, n: pd.Series(x).ewm(span=n, adjust=False).mean().to_numpy()
roll = lambda x, n, f: getattr(pd.Series(x).rolling(n, min_periods=max(2, n // 2)), f)().to_numpy()


def tf_table(w):
    if w == 1:
        g = S[["di", "m", "o", "h", "l", "c", "v"]].copy(); g["endm"] = g.m + 1
    else:
        g = S.assign(b=(S.m - 570) // w).groupby(["di", "b"], sort=False).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"), v=("v", "sum")).reset_index()
        g["endm"] = np.minimum(570 + w * (g.b + 1), 960)
    o, h, l, c, v = (g[k].to_numpy(float) for k in "ohlcv"); rg = np.maximum(h - l, 1e-6)
    atr = np.maximum(roll(rg, 20, "mean"), 1e-4); mid = roll(c, 20, "mean"); sd = np.maximum(roll(c, 20, "std"), 1e-5)
    dc = np.diff(c, prepend=c[0]); rsi = 100 * sma_cn(np.maximum(dc, 0), 6) / np.maximum(sma_cn(np.abs(dc), 6), 1e-9)
    def rsv(n):
        L = roll(l, n, "min"); H = roll(h, n, "max"); return (c - L) / np.maximum(H - L, 1e-6) * 100
    n0m = sma_cn(np.nan_to_num(rsv(21), nan=50), 5); n0s = sma_cn(sma_cn(np.nan_to_num(rsv(8), nan=50), 3), 3); n0l = sma_cn(np.nan_to_num(rsv(55), nan=50), 5)
    dif = ema(c, 12) - ema(c, 26); mh = 2 * (dif - ema(dif, 9)) / atr
    e8, e20, e60, e120, e250 = (ema(c, n) for n in (8, 20, 60, 120, 250))
    stack = (np.sign(e8 - e20) + np.sign(e20 - e60) + np.sign(e60 - e120) + np.sign(e120 - e250)) / 4
    medv = np.maximum(pd.Series(v).rolling(20, min_periods=5).median().shift(1).to_numpy(), 1.0); medr = np.maximum(pd.Series(rg).rolling(20, min_periods=5).median().shift(1).to_numpy(), 1e-4)
    F = dict(bb=np.clip((c - mid) / (2 * sd), -3, 3), rsi=rsi / 100 - 0.5, n0m=n0m / 100 - 0.5, n0s=n0s / 100 - 0.5, n0l=n0l / 100 - 0.5, macd=np.clip(mh, -4, 4),
             stack=stack, de20=np.clip((c - e20) / atr, -6, 6), de60=np.clip((c - e60) / atr, -8, 8), body=(c - o) / rg, uw=(h - np.maximum(o, c)) / rg, lw=(np.minimum(o, c) - l) / rg,
             rgrel=np.clip(rg / medr, 0, 6), slope=np.clip((mid - pd.Series(mid).shift(5).to_numpy()) / atr, -6, 6), vsurge=np.clip(v / medv, 0, 8),
             dbb3=np.clip(np.clip((c - mid) / (2 * sd), -3, 3) - pd.Series(np.clip((c - mid) / (2 * sd), -3, 3)).shift(3).to_numpy(), -3, 3))
    key = g.di.to_numpy(np.int64) * 1000 + g.endm.to_numpy(np.int64)
    return key, F, dict(atr=atr, mid=mid, h=h, l=l, c=c, o=o)


K1, F1, R1 = tf_table(1); n = len(S); q = S.di.to_numpy(np.int64) * 1000 + (S.m.to_numpy(np.int64) + 1)
out = {}; blk = {}                      # feature -> array ; feature -> block (T trend, A ta, P pattern, L levels/lean)
def put(name, arr, b): out[name] = np.asarray(arr, np.float32); blk[name] = b
TA_KEYS = ("bb", "rsi", "n0m", "n0s", "n0l", "macd", "vsurge", "dbb3"); TR_KEYS = ("stack", "de20", "de60", "slope"); PA_KEYS = ("body", "uw", "lw", "rgrel")
for k in TA_KEYS: put(f"A_1m_{k}", F1[k], "A")
for k in TR_KEYS: put(f"T_1m_{k}", F1[k], "T")
for k in PA_KEYS: put(f"P_1m_{k}", F1[k], "P")
ATR = {1: R1["atr"]}
for w, tag in ((5, "5m"), (15, "15m"), (60, "1h")):
    K, F, R = tf_table(w); ix = np.searchsorted(K, q, side="right") - 1; ok = ix >= 0; ix = np.clip(ix, 0, len(K) - 1)
    for k in TA_KEYS: put(f"A_{tag}_{k}", np.where(ok, F[k][ix], np.nan), "A")
    for k in TR_KEYS: put(f"T_{tag}_{k}", np.where(ok, F[k][ix], np.nan), "T")
    for k in PA_KEYS: put(f"P_{tag}_{k}", np.where(ok, F[k][ix], np.nan), "P" if w == 5 else "T")   # 15m / 1h candle shape = trend confirmation
    ATR[w] = np.where(ok, R["atr"][ix], np.nan)
    if w == 15:
        sh = pd.Series(R["h"]).rolling(20, min_periods=5).max().to_numpy(); sl = pd.Series(R["l"]).rolling(20, min_periods=5).min().to_numpy()
        sw_hi, sw_lo = np.where(ok, sh[ix], np.nan), np.where(ok, sl[ix], np.nan)
c = S.c.to_numpy(float); h = S.h.to_numpy(float); l = S.l.to_numpy(float); o = S.o.to_numpy(float); v = S.v.to_numpy(float); m = S.m.to_numpy(); di = S.di.to_numpy()
a15 = np.maximum(ATR[15], 1e-4)
# ---- per-day running values
g = S.groupby("di", sort=False)
day_o = g.o.transform("first").to_numpy(); hod = g.h.cummax().to_numpy(); lod = g.l.cummin().to_numpy(); tp = (h + l + c) / 3
vwap = (pd.Series(tp * v).groupby(S.di).cumsum() / pd.Series(v).groupby(S.di).cumsum().clip(lower=1)).to_numpy()
D = S.groupby("di").agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"))
dH, dL, dC = D.h.to_numpy(), D.l.to_numpy(), D.c.to_numpy(); adr20 = pd.Series(dH - dL).rolling(20, min_periods=10).mean().shift(1).to_numpy()
pH = np.r_[np.nan, dH[:-1]][di]; pL = np.r_[np.nan, dL[:-1]][di]; pC = np.r_[np.nan, dC[:-1]][di]; ADR = adr20[di]
adr_rank = pd.Series(adr20 / pd.Series(dC).shift(1).to_numpy()).rolling(250, min_periods=60).rank(pct=True).to_numpy()[di]
# daily Bollinger / EMA stack / RSI with the forming price
s19 = pd.Series(dC).rolling(19).sum().shift(1).to_numpy()[di]; q19 = pd.Series(dC ** 2).rolling(19).sum().shift(1).to_numpy()[di]
dmu = (s19 + c) / 20; dsd = np.sqrt(np.maximum((q19 + c * c) / 20 - dmu ** 2, 1e-10)); put("T_D_bb", np.clip((c - dmu) / (2 * dsd), -3, 3), "T")
for nme in (8, 20, 60, 120, 250):
    e_prev = np.r_[np.nan, ema(dC, nme)[:-1]][di]; put(f"T_D_de{nme}", np.clip((c - e_prev) / np.maximum(ADR, 1e-4), -8, 8), "T")
dd = np.diff(dC, prepend=dC[0]); r2 = 100 * sma_cn(np.maximum(dd, 0), 2) / np.maximum(sma_cn(np.abs(dd), 2), 1e-9); r2sum = pd.Series(r2).rolling(2).sum().shift(1).to_numpy()[di]
put("L_rsi2sum", r2sum / 200 - 0.5, "L")
rng_d = np.maximum(hod - lod, 1e-4)
put("T_D_body", (c - day_o) / rng_d, "T"); put("T_D_lowtail", (np.minimum(day_o, c) - lod) / rng_d, "T"); put("T_D_uptail", (hod - np.maximum(day_o, c)) / rng_d, "T")
# forming 4h candle (09:30-13:29, 13:30-16:00) + 4h Bollinger with forming price
blk4 = (m >= 810).astype(int); g4 = S.assign(b4=blk4).groupby(["di", "b4"], sort=False)
o4 = g4.o.transform("first").to_numpy(); h4 = g4.h.cummax().to_numpy(); l4 = g4.l.cummin().to_numpy(); r4 = np.maximum(h4 - l4, 1e-4)
put("T_4h_body", (c - o4) / r4, "T"); put("T_4h_lowtail", (np.minimum(o4, c) - l4) / r4, "T"); put("T_4h_uptail", (h4 - np.maximum(o4, c)) / r4, "T")
C4 = S.assign(b4=blk4).groupby(["di", "b4"], sort=False).c.last().reset_index(); k4 = C4.di.to_numpy(np.int64) * 10 + C4.b4.to_numpy(np.int64) + 1
c4 = C4.c.to_numpy(float); s4 = pd.Series(c4).rolling(19).sum().to_numpy(); q4 = pd.Series(c4 ** 2).rolling(19).sum().to_numpy()
i4 = np.clip(np.searchsorted(k4, di.astype(np.int64) * 10 + blk4, side="right") - 1, 0, len(k4) - 1)      # last COMPLETED 4h block before the forming one
mu4 = (s4[i4] + c) / 20; sd4 = np.sqrt(np.maximum((q4[i4] + c * c) / 20 - mu4 ** 2, 1e-10)); put("T_4h_bb", np.clip((c - mu4) / (2 * sd4), -3, 3), "T")
# ---- levels / lean
put("L_prevH", np.clip((pH - c) / a15, -30, 30), "L"); put("L_prevL", np.clip((c - pL) / a15, -30, 30), "L"); put("L_prevC", np.clip((c - pC) / a15, -30, 30), "L")
put("L_gap", np.clip((day_o - pC) / np.maximum(ADR, 1e-4), -3, 3), "L")
orh = S[S.m < 600].groupby("di").h.max().reindex(range(len(days))).to_numpy()[di]; orl = S[S.m < 600].groupby("di").l.min().reindex(range(len(days))).to_numpy()[di]
put("L_orH", np.where(m >= 599, np.clip((orh - c) / a15, -30, 30), np.nan), "L"); put("L_orL", np.where(m >= 599, np.clip((c - orl) / a15, -30, 30), np.nan), "L")
put("L_hod", np.clip((hod - c) / a15, 0, 30), "L"); put("L_lod", np.clip((c - lod) / a15, 0, 30), "L"); put("L_pos", (c - lod) / rng_d, "L")
put("L_vwap", np.clip((c - vwap) / a15, -15, 15), "L"); put("L_swH", np.clip((sw_hi - c) / a15, -10, 30), "L"); put("L_swL", np.clip((c - sw_lo) / a15, -10, 30), "L")
put("L_rng_adr", np.clip(rng_d / np.maximum(ADR, 1e-4), 0, 4), "L"); put("L_adr_rank", adr_rank, "L"); put("L_tclose", (960 - (m + 1)) / 390.0, "L")
put("L_is1011", ((m + 1 >= 600) & (m + 1 <= 660)).astype(float), "L")
ret1 = pd.Series(c).pct_change().to_numpy(); ret1[np.r_[True, di[1:] != di[:-1]]] = 0.0
put("L_vol60", np.clip(pd.Series(ret1).rolling(60, min_periods=20).std().to_numpy() * 1e4, 0, 30), "L")
path = pd.Series(np.abs(np.where(np.r_[True, di[1:] != di[:-1]], 0.0, np.diff(c, prepend=c[0])))).groupby(S.di).cumsum().to_numpy()
put("L_eff", np.clip((c - day_o) / np.maximum(path, 1e-4), -1, 1), "L")
first_sig = np.zeros(n)
# ---- pattern confirmation block (1m)
body1, uw1, lw1, rgrel1 = F1["body"], F1["uw"], F1["lw"], F1["rgrel"]
solid = np.where((np.abs(body1) >= 0.6) & (rgrel1 >= 1.0), np.sign(body1), 0.0); put("P_solid1", solid, "P")
put("P_solid_sum3", pd.Series(solid).rolling(3).sum().to_numpy(), "P")
put("P_rej_lo5", pd.Series((lw1 >= 0.5).astype(float)).rolling(5).sum().to_numpy(), "P"); put("P_rej_hi5", pd.Series((uw1 >= 0.5).astype(float)).rolling(5).sum().to_numpy(), "P")
am = np.sign(c - R1["mid"]); put("P_midcross3", am - pd.Series(am).shift(3).to_numpy(), "P")
ph5 = pd.Series(h).rolling(5).max().shift(1).to_numpy(); pl5 = pd.Series(l).rolling(5).min().shift(1).to_numpy()
put("P_brk5", np.where(c > ph5, 1.0, np.where(c < pl5, -1.0, 0.0)), "P")
put("P_brk_hod", ((h >= hod - 1e-9) & (m > 585)).astype(float), "P"); put("P_brk_lod", ((l <= lod + 1e-9) & (m > 585)).astype(float), "P")
put("P_chase_up", ((out["A_1m_bb"] > 1.0) | (out["A_5m_bb"] > 1.0)).astype(float), "P"); put("P_chase_dn", ((out["A_1m_bb"] < -1.0) | (out["A_5m_bb"] < -1.0)).astype(float), "P")
put("P_all_stretch", (np.sign(out["A_1m_bb"]) * np.minimum.reduce([np.abs(out["A_1m_bb"]), np.abs(out["A_5m_bb"]), np.abs(out["A_15m_bb"]), np.abs(out["A_1h_bb"])])), "P")
# hand-countable agreement scores (the model may use or ignore them)
put("T_agree", (np.sign(out["T_D_body"]) + np.sign(out["T_4h_body"]) + np.sign(out["T_1h_stack"]) + np.sign(out["T_15m_stack"]) + np.sign(out["T_1h_slope"]) + np.sign(out["T_15m_slope"])) / 6, "T")
# ---- quick-exit label per side: +8% / -11% of an estimated ATM premium, 15-minute limit, checked on 1m closes
rem = np.maximum(960 - (m + 1), 5); P_est = np.maximum(0.25 * ADR * np.sqrt(rem / 390.0), 0.03)
yc = np.full(n, np.nan); yp = np.full(n, np.nan); done_c = np.zeros(n, bool); done_p = np.zeros(n, bool); last = np.zeros(n)
for j in range(1, 16):
    cj = np.r_[c[j:], np.full(j, np.nan)]; same = np.r_[di[j:] == di[:-j], np.zeros(j, bool)]
    r = np.where(same, 0.5 * (cj - c) / P_est * 100.0, np.nan); last = np.where(same, r, last)
    hit = same & ~done_c & ((r >= 8) | (r <= -11)); yc[hit] = np.clip(r[hit], -25, 25); done_c |= hit
    hit = same & ~done_p & ((-r >= 8) | (-r <= -11)); yp[hit] = np.clip(-r[hit], -25, 25); done_p |= hit
yc = np.where(done_c, yc, np.clip(last, -25, 25)); yp = np.where(done_p, yp, np.clip(-last, -25, 25))
e = m + 1; keep = (e >= 585) & (e <= 930) & (di >= 260) & np.isfinite(ADR)
O = pd.DataFrame({"date": S.date.values, "e": e.astype(np.int16), "c": c.astype(np.float32), "P_est": P_est.astype(np.float32), "y_call": yc.astype(np.float32), "y_put": yp.astype(np.float32)})
for k, a in out.items(): O[k] = a
O = O[keep].reset_index(drop=True); O.to_parquet(os.path.join(AN, "confluence_v1_feats.parquet"), index=False)
pd.Series(blk).to_json(os.path.join(AN, "confluence_v1_blocks.json"))
nb = pd.Series(blk).value_counts().to_dict()
print(f"rows {len(O):,} | days {O.date.nunique()} ({O.date.min()}..{O.date.max()}) | features {len(out)} by block {nb}")
print(f"label means: call {O.y_call.mean():+.3f}  put {O.y_put.mean():+.3f} | call take-rate {(O.y_call>=8).mean():.1%} cut-rate {(O.y_call<=-11).mean():.1%} | NaN share {O[list(out)].isna().mean().mean():.3%}")
print("median P_est by hour:", O.groupby(O.e // 60).P_est.median().round(2).to_dict())
