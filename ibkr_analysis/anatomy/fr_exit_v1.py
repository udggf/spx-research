"""Owner's profit-taking exits on full-read arm A trades, 2019-2020 screen (PREREG_2026-12-06_band-profit-exit_v1.md). Engine unchanged."""
import os, sys, json, hashlib
sys.argv = ["x"]; os.environ["FR_MODE"] = "none"
exec(open("fr_engine_train2_v1.py").read().split('if __name__ == "__main__":')[0])
_h = hashlib.sha256(open("fr_engine_train2_v1.py", "rb").read()).hexdigest()[:16]; assert _h == "059c7ca342e2c470", _h
WORLD = World(O0, H0, L0, C0, V0)
DAYS = [d for d in ALLD if TRAIN(d) and 20190101 <= d <= 20201231]; assert DAYS and max(DAYS) <= 20201231
flat = C0.reshape(-1); ok = np.isfinite(flat); MID = np.full(flat.shape, np.nan); SD = np.full(flat.shape, np.nan)
s_ = pd.Series(flat[ok]); MID[ok] = s_.rolling(20, min_periods=20).mean().to_numpy(); SD[ok] = s_.rolling(20, min_periods=20).std(ddof=0).to_numpy()
UP, DN = (MID + 2 * SD).reshape(C0.shape), (MID - 2 * SD).reshape(C0.shape)                          # 1m band at each bar, using closes up to and including it
CAL = json.load(open(os.path.join(OUT, "calib.json"))); CA = CAL["c_A"]
assert DAYS == [d for d in ALLD if 20190101 <= d <= 20201231]


def big_engulf_against(o, c, j, side):
    if j < 20 or not (np.isfinite(o[j]) and np.isfinite(c[j]) and np.isfinite(o[j - 1]) and np.isfinite(c[j - 1])): return False
    if side * (c[j] - o[j]) >= 0: return False
    if not (max(o[j], c[j]) >= max(o[j - 1], c[j - 1]) and min(o[j], c[j]) <= min(o[j - 1], c[j - 1])): return False
    mb = np.nanmean(np.abs(c[j - 20:j] - o[j - 20:j]))
    return bool(np.isfinite(mb) and mb > 0 and abs(c[j] - o[j]) >= 1.5 * mb)


def reversal_sign(o, c, j, side):
    """Amendment 1: two 1m candles in a row closing against the position, or the big engulfing against it."""
    two = j >= 1 and all(np.isfinite(o[k]) and np.isfinite(c[k]) and side * (c[k] - o[k]) < 0 for k in (j - 1, j))
    return bool(two or big_engulf_against(o, c, j, side))


def solid_against(o, c, h, l, k, side):
    """Amendment 2: candle k closes against the position and its wick toward the trade is smaller than its body."""
    if not (np.isfinite(o[k]) and np.isfinite(c[k]) and np.isfinite(h[k]) and np.isfinite(l[k])) or side * (c[k] - o[k]) >= 0: return False
    body = abs(c[k] - o[k]); wick = (h[k] - max(o[k], c[k])) if side < 0 else (min(o[k], c[k]) - l[k])
    return bool(wick < body)


def manage_x(day, entry_m, side, stop, cut, score_fn, by_m, mode):
    """engine.manage with the extra exits of `mode` ('', 'B', 'E', 'BE'); returns (exit_m, bp, reason)."""
    o, c, h, l = day.o, day.c, day.h, day.l; i = day.i; je = entry_m - 571 + 1
    if je >= 390 or not np.isfinite(o[je]): return None, None, None
    px_in = o[je]; nb = np.flatnonzero(np.isfinite(c)); last_bar = 571 + int(nb[-1]); touched = set(); armed = False
    for m in range(entry_m + 1, last_bar + 1):
        j = m - 571
        if not np.isfinite(c[j]): continue
        for zz in day.zones_at(m - 1, -side, kinds=("zone5", "zone1")):
            edge = zz["lo"] if side > 0 else zz["hi"]
            if (side > 0 and h[j] >= edge) or (side < 0 and l[j] <= edge): touched.add(round(edge, 6))
        at_band = side * (c[j] - px_in) > 0 and ((side > 0 and h[j] >= UP[i, j]) or (side < 0 and l[j] <= DN[i, j]))
        reason = None
        if m % 5 == 0:
            c5 = day.w.c5[day.i, (m - 575) // 5]
            if np.isfinite(c5) and side * (c5 - stop) < 0: reason = "stop"
            elif touched and np.isfinite(c5) and any(side * (c5 - ed) < 0 for ed in touched): reason = "ceiling"
        if reason is None and mode in ("B", "BE") and side * (c[j] - px_in) > 0 and ((side > 0 and h[j] >= UP[i, j]) or (side < 0 and l[j] <= DN[i, j])): reason = "band"
        if reason is None and mode in ("E", "BE") and big_engulf_against(o, c, j, side): reason = "engulf"
        if reason is None and mode == "R" and reversal_sign(o, c, j, side): reason = "reversal"
        if reason is None and mode == "W":
            if side * (c[j] - px_in) > 0:
                if reversal_sign(o, c, j, side): reason = "w_profit"
            elif (j >= 2 and all(solid_against(o, c, h, l, k, side) for k in (j - 2, j - 1, j))) or big_engulf_against(o, c, j, side): reason = "w_loss"
        if reason is None and mode == "BR" and armed and reversal_sign(o, c, j, side): reason = "band_reversal"
        armed = armed or at_band                                                                     # XBR: armed at the close of a band bar, exits from the next bar on
        if reason is None and m >= entry_m + HOLD: reason = "time"
        if reason is None and by_m is not None and score_fn is not None and any(cd["side"] == -side and score_fn(cd) >= cut for cd in by_m.get(m, [])): reason = "opposite"
        if reason is None and m == last_bar: reason = "close"
        if reason:
            jx = j + 1; px_out = o[jx] if jx < 390 and np.isfinite(o[jx]) else c[j]
            return m, side * (px_out / px_in - 1.0) * 1e4, reason
    return None, None, None


CBY = by_day(load_cands()[lambda x: x["di"].map(lambda d: 20190101 <= d <= 20201231)])


def job(args):
    d, = args; day = Day(WORLD, d); cs = from_rows(CBY.get(d, [])); bm = {}
    for cd in cs: bm.setdefault(cd["m"], []).append(cd)
    out = []
    for t in run_book(day, cs, clarity, CA, 0.05):
        best = max(bm[t["m"]], key=clarity); r = dict(di=d, m=t["m"], side=t["side"], bp_book=t["bp"])
        for mode, nm in (("", "OWN"), ("B", "XB"), ("E", "XE"), ("BE", "XBE"), ("R", "XR"), ("BR", "XBR"), ("W", "XW")):
            xm, bp, why = manage_x(day, t["m"], t["side"], best["stop"], CA, clarity, bm, mode)
            r.update({f"{nm}_bp": bp, f"{nm}_hold": (xm - t["m"]) if xm is not None else None, f"{nm}_why": why})
        out.append(r)
    return out


def paired(T, a, b="OWN_bp"):
    x = T.dropna(subset=[a, b]).assign(df=lambda z: z[a] - z[b]); g = x.groupby("di")["df"]; sm, cn = g.sum().to_numpy(), g.count().to_numpy()
    bi = np.random.default_rng(9).integers(0, len(sm), (4000, len(sm))); bt = sm[bi].sum(1) / cn[bi].sum(1)
    return {"n": int(len(x)), "days": int(x["di"].nunique()), "mean_diff": float(x["df"].mean()), "lb": float(np.percentile(bt, 2.5)),
            "y2019": float(x[x.di < 20200101]["df"].mean()), "y2020": float(x[x.di >= 20200101]["df"].mean()),
            "mean_variant": float(x[a].mean()), "mean_own": float(x[b].mean())}


if __name__ == "__main__":
    T = pd.DataFrame([r_ for rr in run_pool(job, [(d,) for d in DAYS]) for r_ in rr])
    T.to_parquet(os.path.join(OUT, "exit_trades_2019_2020.parquet"))
    rate = len(T) / len(DAYS)
    if abs(rate / CAL["rate_at_cA"] - 1) > 0.01: raise SystemExit(f"trade set differs from the calibrated arm A: {rate} vs {CAL['rate_at_cA']}")
    out = {"trades": int(len(T)), "rate": rate, "days": int(T["di"].nunique()), "own_matches_book_max_abs": float((T["OWN_bp"] - T["bp_book"]).abs().max())}
    if out["own_matches_book_max_abs"] > 1e-9: raise SystemExit(f"OWN does not reproduce the book: {out}")
    for v in ("XB", "XE", "XBE", "XR", "XBR", "XW"):
        S = paired(T, f"{v}_bp"); early = T[f"{v}_hold"] < T["OWN_hold"]                         # audit (Qwen 1): strictly earlier than OWN
        S.update(early_share=float(early.mean()), mean_hold=float(T[f"{v}_hold"].mean()), own_hold=float(T["OWN_hold"].mean()),
                 early_trades_variant_bp=float(T.loc[early, f"{v}_bp"].mean()) if early.any() else None,
                 early_trades_own_bp=float(T.loc[early, "OWN_bp"].mean()) if early.any() else None,
                 by_side={str(k): paired(g, f"{v}_bp") for k, g in T.groupby("side")})
        out[v] = S
    for v in ("XB", "XBR"):                                                                           # amendment 1: two primaries, bound at 1.25%
        x = T.dropna(subset=[f"{v}_bp", "OWN_bp"]).assign(df=lambda z: z[f"{v}_bp"] - z["OWN_bp"]); g = x.groupby("di")["df"]; sm, cn = g.sum().to_numpy(), g.count().to_numpy()
        bt = sm[(bi := np.random.default_rng(10).integers(0, len(sm), (4000, len(sm))))].sum(1) / cn[bi].sum(1); lb = float(np.percentile(bt, 1.25)); s = out[v]
        out[v]["lb_1_25"] = lb; out[f"{v}_worth_carrying_forward"] = bool(s["mean_diff"] > 0 and lb > 0 and s["y2019"] > 0 and s["y2020"] > 0)
    json.dump(out, open(os.path.join(OUT, "exit_2019_2020.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
