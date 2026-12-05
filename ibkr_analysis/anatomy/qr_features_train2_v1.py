#!/usr/bin/env python3
"""PREREG_2026-12-05_quote-rejection-at-levels_v1.md: inputs per level touch, all known at the decision (touch + 5 s). NO outcome here.
P = price-only inputs, Q = quote and trade inputs of the 10 s around the touch. Everything is multiplied by the touch side, so up- and down-touches look the same.
Usage: qr_features_train2_v1.py  -> qr_out/feat_dev_v1.parquet"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lw_common as LC
OUT = os.path.join(HERE, "qr_out"); W = sys.argv[1] if len(sys.argv) > 1 else "dev"; E = pd.read_csv(os.path.join(OUT, f"events_{W}_v2.csv")); px = LC.Px(LC.data("SPY"))
D10 = np.full_like(px.CM, np.nan); D10[:, :-11] = px.CM[:, 11:] - px.CM[:, 1:-10]; U = np.full_like(D10, np.nan)                                     # typical 10-minute move at this clock minute, prior 20 sessions, at least 15 of them
for e_ in (1, 2): ix_ = np.where(px.era == e_)[0]; U[ix_] = np.sqrt(pd.DataFrame(D10[ix_] ** 2).rolling(20, min_periods=15).mean().shift(1).to_numpy())
BAD = set("CHNMPQRTUVWZ47")                                                                  # not regular prints: late, average-price, derivatively priced, prior-reference and extended-hours trades
FS = pd.read_parquet(os.path.join(HERE, "lw_out", "feat_SPY.parquet")); SG = {"b0_rsi5": 1, "b0_rsi15": 1, "b0_rsi60": 1, "b0_z5": 1, "b0_z15": 1, "b0_e5_20": 1, "b0_e15_20": 1, "b0_ed_20": 1, "b0_stack5": 1}
FS = FS[["di", "m"] + list(SG) + ["b0_v", "b0_vol5"]].sort_values(["di", "m"]); BY = {d: g for d, g in FS.groupby("di")}
rows = []; drop = {"no_file": 0, "no_quotes": 0, "no_touch": 0, "no_unit": 0}
E["prior_touches"] = E.groupby(["di", "side"]).cumcount()
for i, (di, m, s, lev, lv, pt) in enumerate(zip(E["di"], E["m"], E["side"], E["lt"], E["price"], E["prior_touches"])):
    f = os.path.join(OUT, "sec", f"{di}_{m:03d}_{'u' if s > 0 else 'd'}.npz")
    if not os.path.exists(f): drop["no_file"] += 1; continue
    z = np.load(f)
    assert int(z["di"]) == di and int(z["m"]) == m and int(z["side"]) == s and abs(float(z["level"]) - lv) < 1e-6, "file does not belong to this event"
    if len(z["t"]) < 20: drop["no_quotes"] += 1; continue
    t, bp, ap, bs, as_ = [z[k].astype(float) for k in ("t", "bp", "ap", "bs", "as_")]; ok = (bp > 0) & (ap > 0) & (ap >= bp) & (ap - bp < 0.5); t, bp, ap, bs, as_ = t[ok], bp[ok], ap[ok], bs[ok], as_[ok]; mid = np.round((bp + ap) / 2, 4)
    good = np.array([not (set(str(c)) & BAD) for c in z["cond"]], bool) if len(z["cond"]) else np.zeros(0, bool); tt, tp, tv = [z[x].astype(float)[good] for x in ("tt", "tp", "tv")]; k = px.row[di]; j = m - 571; u = U[k, j]
    if not (np.isfinite(u) and u > 0): drop["no_unit"] += 1; continue
    hit = np.where((tt >= 20) & (tt < 80) & (s * (tp - lv) >= -1e-4))[0]                         # first regular trade at the level inside the touch minute (seconds 20 - 80 of the window)
    if not len(hit): drop["no_touch"] += 1; continue
    t0 = tt[hit[0]]; hq = int(np.searchsorted(t, t0, side="right")) - 1
    if hq < 0: drop["no_quotes"] += 1; continue
    t0 = float(t0); td = t0 + 5.0; a, b = (t >= t0 - 5) & (t < t0), (t >= t0) & (t <= td)
    if a.sum() < 3 or b.sum() < 3: drop["no_quotes"] += 1; continue
    ah, op = (as_, bs) if s > 0 else (bs, as_); pk = ap if s > 0 else bp; nm = mid[np.where(t <= td)[0][-1]]; n0 = np.where(b)[0]; w = np.where(t <= td)[0][-1]
    ext = np.max(s * mid[b]); rec = dict(i=i, di=di, m=m, side=s, era=int(px.era[k]), lt=lev, t0=float(t0), td=float(td), clock=(m - 570) / 390.0, u10=float(u), prior=float(pt),
        pierce=float((ext - s * lv) / u), back=float((ext - s * nm) / u), speed20=float(s * (mid[hq] - mid[np.searchsorted(t, t0 - 20)]) / u) if t0 > 20 else np.nan)
    hf = px.CM[k]; 
    for q in (1, 5, 15, 30): rec[f"ret{q}"] = float(s * (hf[j - 1] - hf[j - 1 - q]) / u) if j - 1 - q >= 0 and np.isfinite(hf[j - 1] - hf[j - 1 - q]) else np.nan   # finished minutes only (j-1 = the minute before the touch minute)
    run = 0
    while j - 2 - run >= 0 and run < 10 and s * (hf[j - 1 - run] - hf[j - 2 - run]) > 0: run += 1
    rec["run"] = float(run); g = BY.get(di); c = g[(g["m"] <= m - 1) & (g["m"] >= m - 6)] if g is not None else None
    for col, sg in SG.items(): rec["f_" + col[3:]] = float(s * (c[col].iloc[-1]) * sg) if c is not None and len(c) else np.nan
    rec["f_v"] = float(c["b0_v"].iloc[-1]) if c is not None and len(c) else np.nan; rec["f_vol5"] = float(c["b0_vol5"].iloc[-1]) if c is not None and len(c) else np.nan
    # quotes and trades: "ahead" = the side price is pushing into (ask for an up-touch, bid for a down-touch)
    lr = lambda x, y: float(np.log((x + 1) / (y + 1)))  # noqa: E731
    sp = ap - bp; mp = (ap * bs + bp * as_) / np.maximum(bs + as_, 1); A0, A1 = ah[a].mean(), ah[b].mean()
    rec["q_ahead_vs_behind_pre"] = lr(ah[a].mean(), op[a].mean()); rec["q_ahead_vs_behind_now"] = lr(ah[w], op[w]); rec["q_ahead_change"] = lr(A1, A0); rec["q_behind_change"] = lr(op[b].mean(), op[a].mean())
    pkp = np.max(s * pk[b]); at = b & (np.abs(s * pk - pkp) < 0.0051); sz = ah[at]; d = np.diff(sz); rec["q_refill"] = float(np.sum(d > 0) / max(len(sz), 1)); rec["q_peak_share"] = float(at.sum() / max(b.sum(), 1)); rec["q_peak_size"] = lr(sz.mean() if len(sz) else 0, A0)
    rec["q_spread_pre"], rec["q_spread_now"] = float(sp[a].mean()), float(sp[w]); rec["q_micro_now"] = float(s * (mp[w] - mid[w]) / u); rec["q_updates"] = float(np.log1p(b.sum()) - np.log1p(a.sum()))
    ix = np.clip(np.searchsorted(t, tt, side="right") - 1, 0, len(t) - 1); mq = mid[ix] if len(tt) else np.zeros(0); sgn = np.where(tp > mq, 1.0, np.where(tp < mq, -1.0, 0.0))
    for nm_, lo, hi in (("pre", t0 - 5, t0), ("post", t0, td)):
        k_ = (tt >= lo) & (tt <= hi) if nm_ == "post" else (tt >= lo) & (tt < hi); vv = tv[k_]; rec[f"q_flow_{nm_}"] = float(s * np.sum(vv * sgn[k_]) / max(vv.sum(), 1.0)); rec[f"q_vol_{nm_}"] = float(np.log1p(vv.sum()))
    kl = (tt >= t0) & (tt <= td); rec["q_share_at_level"] = float(np.sum(tv[kl] * (s * tp[kl] >= s * lv - 0.0051)) / max(tv[kl].sum(), 1.0))
    rows.append(rec)
F = pd.DataFrame(rows); F.to_parquet(os.path.join(OUT, f"feat_{W}_v2.parquet"), index=False); Q = [c for c in F if c.startswith("q_")]; Pp = [c for c in F if c not in Q and c not in ("i", "di", "m", "era", "t0", "td", "u10")]
print("events with inputs", len(F), "dropped", drop, "| price inputs", len(Pp), "quote inputs", len(Q)); print(F[Q + Pp].describe().T[["mean", "std", "min", "max"]].round(3).to_string()); print("NaN share max", round(float(F[Q + Pp].isna().mean().max()), 3)); print("QR_FEAT_END")
