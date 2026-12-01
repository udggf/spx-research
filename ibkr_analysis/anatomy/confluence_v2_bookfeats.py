"""Cycle 2 book features (owner 1 Dec 2026: "candlestick Nison book formations, MA, EMA, all those from books").
Nison formations WITH their required prior trend (1m / 5m / 15m / daily), MA 5/10/20/60 alignment and crosses, EMA 8/20/60/120/250 hold / break /
rejection, Crabel day types. Causal: decision at minute e uses the closed 1m bar e-1 and TF bars with end <= e; daily patterns use finished days.
Thresholds are operational defaults (Nison gives shapes, not numbers): long body >= 1.3x the 10-bar average body, small <= 0.5x, doji body <= 10% of
range, long shadow >= 2x body, prior trend = 8-bar move of at least 1 ATR(20).   py -3.14 -X utf8 confluence_v2_bookfeats.py"""
import os, json, numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__))
S = pd.read_parquet(os.path.join(AN, "ag_colab_chart_encoder_v1", "upload_to_colab", "spy_1m_clean_2016_2026.parquet"))
S = S[(S.m >= 570) & (S.m < 960)].sort_values(["date", "m"]).reset_index(drop=True)
days = np.array(sorted(S.date.unique())); DI = {d: i for i, d in enumerate(days)}; S["di"] = S.date.map(DI).astype(np.int32)
sh = lambda x, k=1: pd.Series(x).shift(k).to_numpy()
ema = lambda x, n: pd.Series(x).ewm(span=n, adjust=False).mean().to_numpy()
sma = lambda x, n: pd.Series(x).rolling(n, min_periods=n).mean().to_numpy()
rmax = lambda x, n: pd.Series(np.asarray(x, float)).rolling(n, min_periods=1).max().to_numpy()


def patterns(o, h, l, c):
    """Signed Nison formations per bar (value at the bar that completes the pattern). +1 bullish, -1 bearish."""
    rg = np.maximum(h - l, 1e-6); body = np.abs(c - o); up = c > o; dn = c < o; top = np.maximum(o, c); bot = np.minimum(o, c)
    us = h - top; ls = bot - l; ab = np.maximum(pd.Series(body).rolling(10, min_periods=5).mean().shift(1).to_numpy(), 1e-6)
    atr = np.maximum(pd.Series(rg).rolling(20, min_periods=5).mean().shift(1).to_numpy(), 1e-6)
    long_ = body >= 1.3 * ab; small = body <= 0.5 * ab; doji = body <= 0.1 * rg
    mv = sh(c, 1) - sh(c, 9); dtr = mv <= -atr; utr = mv >= atr                       # prior trend BEFORE the pattern's last bar
    o1, c1, h1, l1 = sh(o), sh(c), sh(h), sh(l); b1 = np.abs(c1 - o1); up1 = c1 > o1; dn1 = c1 < o1; long1 = sh(long_.astype(float)) > 0; small1 = sh(small.astype(float)) > 0
    o2, c2 = sh(o, 2), sh(c, 2); up2 = c2 > o2; dn2 = c2 < o2; long2 = sh(long_.astype(float), 2) > 0
    P = {}
    umb = (ls >= 2 * body) & (us <= 0.1 * rg) & (body > 0); inv = (us >= 2 * body) & (ls <= 0.1 * rg) & (body > 0)
    P["hammer"] = (umb & dtr) * 1.0; P["hangman"] = (umb & utr) * -1.0; P["star"] = (inv & utr) * -1.0; P["invham"] = (inv & dtr) * 1.0
    P["engulf"] = ((up & dn1 & (c >= o1) & (o <= c1) & (body > b1) & dtr) * 1.0) - ((dn & up1 & (o >= c1) & (c <= o1) & (body > b1) & utr) * 1.0)
    P["pierce_cloud"] = ((up & dn1 & long1 & (o <= c1) & (c > (o1 + c1) / 2) & (c < o1) & dtr) * 1.0) - ((dn & up1 & long1 & (o >= c1) & (c < (o1 + c1) / 2) & (c > o1) & utr) * 1.0)
    inside = (top <= np.maximum(o1, c1)) & (bot >= np.minimum(o1, c1)) & long1 & small
    P["harami"] = ((inside & dn1 & dtr) * 1.0) - ((inside & up1 & utr) * 1.0)
    mv3 = sh(c, 2) - sh(c, 10); d3 = mv3 <= -sh(atr); u3 = mv3 >= sh(atr)
    P["star3"] = ((dn2 & long2 & small1 & up & (c > (o2 + c2) / 2) & d3) * 1.0) - ((up2 & long2 & small1 & dn & (c < (o2 + c2) / 2) & u3) * 1.0)   # morning / evening star
    P["soldiers"] = ((up & up1 & up2 & (c > c1) & (c1 > c2) & (us <= 0.3 * rg) & long_) * 1.0) - ((dn & dn1 & dn2 & (c < c1) & (c1 < c2) & (ls <= 0.3 * rg) & long_) * 1.0)
    tol = 0.05 * atr
    P["tweezer"] = ((np.abs(l - l1) <= tol) & dtr & up & dn1) * 1.0 - ((np.abs(h - h1) <= tol) & utr & dn & up1) * 1.0
    P["doji_rev"] = ((doji & dtr & (ls >= us)) * 1.0) - ((doji & utr & (us >= ls)) * 1.0)             # doji after a move (dragonfly-type bullish, gravestone-type bearish)
    P["belt"] = ((up & long_ & ((o - l) <= 0.05 * rg) & dtr) * 1.0) - ((dn & long_ & ((h - o) <= 0.05 * rg) & utr) * 1.0)
    P["doji"] = doji * 1.0; P["highwave"] = (small & (us >= body) & (ls >= body) & (rg >= 1.2 * atr)) * 1.0
    return {k: np.nan_to_num(v).astype(np.float32) for k, v in P.items()}


def ma_ema(o, h, l, c):
    F = {}
    m5, m10, m20, m60 = (sma(c, n) for n in (5, 10, 20, 60))
    F["ma_align"] = (np.sign(m5 - m10) + np.sign(m10 - m20) + np.sign(m20 - m60)) / 3
    F["ma_px"] = (np.sign(c - m5) + np.sign(c - m10) + np.sign(c - m20) + np.sign(c - m60)) / 4
    for a, b, nm in ((m5, m20, "x5_20"), (m20, m60, "x20_60")):
        cr = np.sign(a - b) - np.sign(sh(a) - sh(b)); F["ma_" + nm] = np.sign(np.nan_to_num(pd.Series(cr).rolling(5, min_periods=1).sum().to_numpy()))
    hold = np.zeros(len(c)); brk_dn = np.zeros(len(c)); rej = np.zeros(len(c)); brk_up = np.zeros(len(c)); res_hold = np.zeros(len(c))
    top = np.maximum(o, c); bot = np.minimum(o, c); c1 = sh(c)
    for nme in (8, 20, 60, 120, 250):
        e = ema(c, nme); e1 = sh(e)
        hold += ((l <= e) & (bot >= e) & (c1 >= e1)); brk_dn += ((c < e) & (c1 >= e1)); brk_up += ((c > e) & (c1 <= e1))
        rej += ((h >= e) & (top <= e) & (c1 <= e1))                                                         # rally into the EMA from below, body stays below
    for nm, a in (("ema_hold", hold), ("ema_brk_dn", brk_dn), ("ema_brk_up", brk_up), ("ema_rej", rej)):
        F[nm] = rmax(a, 3)
    F["ema_net"] = np.nan_to_num(F["ema_hold"] + F["ema_brk_up"] - F["ema_brk_dn"] - F["ema_rej"])
    return {k: np.nan_to_num(v).astype(np.float32) for k, v in F.items()}


def table(w):
    if w == 1:
        g = S[["di", "m", "o", "h", "l", "c"]].copy(); g["endm"] = g.m + 1
    else:
        g = S.assign(b=(S.m - 570) // w).groupby(["di", "b"], sort=False).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last")).reset_index()
        g["endm"] = np.minimum(570 + w * (g.b + 1), 960)
    return g.di.to_numpy(np.int64) * 1000 + g.endm.to_numpy(np.int64), tuple(g[k].to_numpy(float) for k in "ohlc")


q = S.di.to_numpy(np.int64) * 1000 + (S.m.to_numpy(np.int64) + 1); out = {}; blk = {}
for w, tag, win in ((1, "1m", 5), (5, "5m", 2), (15, "15m", 1)):
    K, (o, h, l, c) = table(w); Pt = patterns(o, h, l, c); Mt = ma_ema(o, h, l, c)
    ix = np.searchsorted(K, q, side="right") - 1; ok = ix >= 0; ix = np.clip(ix, 0, len(K) - 1)
    bull = np.zeros(len(K)); bear = np.zeros(len(K))
    for k, v in Pt.items():
        if k in ("doji", "highwave"):
            a = rmax(v, win)
        else:
            a = rmax(np.maximum(v, 0), win) - rmax(np.maximum(-v, 0), win); bull += np.maximum(v, 0); bear += np.maximum(-v, 0)   # fired within the last `win` bars
        out[f"N_{tag}_{k}"] = np.where(ok, a[ix], 0).astype(np.float32); blk[f"N_{tag}_{k}"] = "N"
    out[f"N_{tag}_bull"] = np.where(ok, rmax(bull, win)[ix], 0).astype(np.float32); out[f"N_{tag}_bear"] = np.where(ok, rmax(bear, win)[ix], 0).astype(np.float32)
    blk[f"N_{tag}_bull"] = blk[f"N_{tag}_bear"] = "N"
    for k, v in Mt.items():
        out[f"M_{tag}_{k}"] = np.where(ok, v[ix], 0).astype(np.float32); blk[f"M_{tag}_{k}"] = "M"
# daily: yesterday's finished candle patterns, MA alignment, Crabel day types (all from finished days)
D = S.groupby("di").agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last")); do, dh, dl, dc = (D[k].to_numpy(float) for k in "ohlc")
Pd = patterns(do, dh, dl, dc); Md = ma_ema(do, dh, dl, dc); di = S.di.to_numpy()
prev = lambda a: np.r_[0.0, a[:-1]][di].astype(np.float32)
bull = np.zeros(len(D)); bear = np.zeros(len(D))
for k, v in Pd.items():
    out[f"N_D_{k}"] = prev(v); blk[f"N_D_{k}"] = "N"
    if k not in ("doji", "highwave"): bull += np.maximum(v, 0); bear += np.maximum(-v, 0)
out["N_D_bull"] = prev(bull); out["N_D_bear"] = prev(bear); blk["N_D_bull"] = blk["N_D_bear"] = "N"
for k, v in Md.items():
    out[f"M_D_{k}"] = prev(v); blk[f"M_D_{k}"] = "M"
rg = dh - dl; nr7 = (rg <= pd.Series(rg).rolling(7).min().to_numpy() + 1e-12).astype(float); insd = ((dh <= sh(dh)) & (dl >= sh(dl))).astype(float)
out["C_D_nr7"] = prev(nr7); out["C_D_inside"] = prev(insd); out["C_D_wide"] = prev((rg >= 1.5 * np.nan_to_num(sma(rg, 20), nan=1e9)).astype(float))
out["C_D_closepos"] = prev((dc - dl) / np.maximum(rg, 1e-6)); blk.update({k: "C" for k in ("C_D_nr7", "C_D_inside", "C_D_wide", "C_D_closepos")})
e = S.m.to_numpy() + 1; keep = (e >= 585) & (e <= 930) & (di >= 260)
O = pd.DataFrame({"date": S.date.values[keep], "e": e[keep].astype(np.int16), **{k: v[keep] for k, v in out.items()}})
O.to_parquet(os.path.join(AN, "confluence_v2_bookfeats.parquet"), index=False); json.dump(blk, open(os.path.join(AN, "confluence_v2_bookblocks.json"), "w"))
print(f"rows {len(O):,} | book features {len(out)} | blocks {pd.Series(blk).value_counts().to_dict()}")
fr = {k: float((O[k] != 0).mean()) for k in out if k.startswith("N_1m_") or k.startswith("N_15m_")}
print("share of minutes with each formation active:", {k: round(v * 100, 1) for k, v in fr.items()})
