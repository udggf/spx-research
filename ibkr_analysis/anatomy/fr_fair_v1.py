"""Fair read v1: the owner's read rebuilt per the 6 Dec reviews, graded with his exits (PREREG_2026-12-06_fair-read-rebuild_v1.md). 2019-2020."""
import os, sys, json, hashlib
sys.argv = ["x"]; os.environ["FR_MODE"] = "none"
exec(open("fr_engine_train2_v1.py").read().split('if __name__ == "__main__":')[0])                 # data (O0..V0 in ticks, END-labelled 1m), World, Day
_hx = open("fr_hisexit_v1.py").read(); HXH = hashlib.sha256(_hx.encode()).hexdigest()[:16]; assert HXH == "381946db4866cea5", HXH
WORLD = World(O0, H0, L0, C0, V0)
exec(_hx[_hx.index("flat = C0.reshape"):_hx.index("A = pd.read_parquet")])                             # frozen 1m bands + his_exit (unchanged)
Y0, Y1 = 20190101, 20201231
DI = [int(d) for d in DAYS_ALL]; ND = len(DI)
M_FIRST, M_LAST = 576, 930                                                                            # decisions 09:36-15:30 (audit: bar m ends at clock m)


# ---------- candle series across sessions (completed candles only), in time order
def seq_from(Om, Hm, Lm, Cm, n_per_day):
    o, h, l, c = [x.reshape(-1) for x in (Om, Hm, Lm, Cm)]; ok = np.isfinite(c) & np.isfinite(h) & np.isfinite(l) & np.isfinite(o)
    pos = np.flatnonzero(ok); last_valid = np.full(len(c), -1); k = -1
    for f in range(len(c)):
        if ok[f]: k += 1
        last_valid[f] = k
    S = dict(o=o[pos], h=h[pos], l=l[pos], c=c[pos], flat=pos, n=n_per_day, last_valid=last_valid)
    rng_ = S["h"] - S["l"]; U = np.full(len(pos), np.nan); cs = np.concatenate([[0.0], np.cumsum(rng_)])
    for p in range(20, len(pos)): U[p] = (cs[p] - cs[p - 20]) / 20.0                                  # mean of the previous 20 candles (excludes p)
    S["U"] = U
    mid = pd.Series(S["c"]).rolling(20, min_periods=20).mean().to_numpy(); sd = pd.Series(S["c"]).rolling(20, min_periods=20).std(ddof=0).to_numpy()
    S["mid"], S["sd"] = mid, sd
    # zigzag with minimum reversal U (confirmed at candle p) and the trend label at every candle (his rule, strictly)
    trend = np.zeros(len(pos), dtype=int); swl = np.full(len(pos), np.nan); swl_id = np.full(len(pos), -1); swh_id = np.full(len(pos), -1)
    dirn, eh, el = 0, None, None; lows, highs, low_ids, high_ids = [], [], [], []
    for p in range(len(pos)):
        u = U[p]; h_, l_ = S["h"][p], S["l"][p]
        if np.isfinite(u) and u > 0:
            if dirn == 0:
                eh = h_ if eh is None else max(eh, h_); el = l_ if el is None else min(el, l_)
                if eh - l_ >= u: highs.append(eh); high_ids.append(p); dirn, el = -1, l_
                elif h_ - el >= u: lows.append(el); low_ids.append(p); dirn, eh = 1, h_
            elif dirn == 1:
                if h_ > eh: eh = h_
                elif eh - l_ >= u: highs.append(eh); high_ids.append(p); dirn, el = -1, l_
            else:
                if l_ < el: el = l_
                elif h_ - el >= u: lows.append(el); low_ids.append(p); dirn, eh = 1, h_
        if len(lows) >= 2 and len(highs) >= 2 and np.isfinite(u):
            L1, L2 = lows[-2:]; H1, H2 = highs[-2:]; t = 0.5 * u
            up = (L2 >= L1 - t) and (H2 > H1 + t); dn = (H2 <= H1 + t) and (L2 < L1 - t)
            trend[p] = 0 if up == dn else (1 if up else -1)
        if lows: swl[p] = lows[-1]; swl_id[p] = low_ids[-1]
        if highs: swh_id[p] = high_ids[-1]
        S.setdefault("swh", np.full(len(pos), np.nan))[p] = highs[-1] if highs else np.nan
    S["trend"], S["swl"], S["swl_id"], S["swh_id"] = trend, swl, swl_id, swh_id
    return S


O5 = WORLD.o5; H5 = WORLD.h5; L5 = WORLD.l5; C5 = WORLD.c5
S5 = seq_from(O5, H5, L5, C5, 78)
O15 = WORLD.o15; C15 = WORLD.c15; H15 = WORLD.h15.copy(); L15 = WORLD.l15.copy(); H15[~np.isfinite(C15)] = np.nan; L15[~np.isfinite(C15)] = np.nan
S15 = seq_from(O15, H15, L15, C15, 26)
E60 = np.array([630, 690, 750, 810, 870, 930, 960]); C60 = C0[:, E60 - 571]
_c60 = C60.reshape(-1); _ok60 = np.isfinite(_c60); MID60 = np.full(len(_c60), np.nan); SD60 = np.full(len(_c60), np.nan)
MID60[_ok60] = pd.Series(_c60[_ok60]).rolling(20, min_periods=20).mean().to_numpy(); SD60[_ok60] = pd.Series(_c60[_ok60]).rolling(20, min_periods=20).std(ddof=0).to_numpy()


def at(S, i, m, end_of):
    """Sequence position of the last candle of series S completed by the end of minute m (end_of(q) gives candle q's end minute)."""
    n = S["n"]; q = (m - 575) // 5 if n == 78 else (m - 585) // 15
    f = i * n + q
    return S["last_valid"][f] if f >= 0 else -1


def z_of(S, p, side):
    if p < 0 or not np.isfinite(S["mid"][p]) or not S["sd"][p] > 0: return np.nan
    return side * (S["c"][p] - S["mid"][p]) / (2 * S["sd"][p])


def z60(i, m, side):
    q = int((E60 <= m).sum()) - 1; f = i * 7 + q; ks = f
    while ks >= 0 and not np.isfinite(MID60[ks]) and f - ks < 7: ks -= 1
    if ks < 0 or not np.isfinite(MID60[ks]) or not SD60[ks] > 0: return np.nan
    return side * (_c60[ks] - MID60[ks]) / (2 * SD60[ks])


# ---------- zones from 5m candles of today and the two previous sessions, snapshot after each candle
def zone_snapshots(i):
    """Return {seq position p: [zones]} for the 5m candles of session i; a zone = dict(side, lo, hi, anchor, n, last, broken)."""
    lo_f, hi_f = (i - 2) * 78, (i + 1) * 78 - 1
    p0 = S5["last_valid"][max(0, lo_f - 1)] + 1; p1 = S5["last_valid"][hi_f]
    if p1 < p0: return {}
    zones, snaps, pending = [], {}, []
    H, L, C = S5["h"], S5["l"], S5["c"]
    for p in range(max(p0, 4), p1 + 1):
        u = S5["U"][p]
        if not np.isfinite(u): continue
        tol = 0.5 * u
        for z in zones:                                                                                  # breaks
            if z["broken"] or z["n"] < 2: continue
            if (z["side"] > 0 and C[p] < z["lo"] - z["tol"]) or (z["side"] < 0 and C[p] > z["hi"] + z["tol"]): z["broken"] = True
        keep = []
        for (k, side, price, tl) in pending:                                                             # tests confirmed by a rebound within 2 candles
            if p - k > 2: continue
            ok = (C[p] > C[k] and C[p] > price + tl) if side > 0 else (C[p] < C[k] and C[p] < price - tl)
            if ok:
                hit = None
                for z in zones:
                    if z["side"] == side and not z["broken"] and abs(price - z["anchor"]) <= z["tol"] and k - z["last"] >= 3: hit = z; break
                if hit: hit["n"] += 1; hit["lo"] = min(hit["lo"], price); hit["hi"] = max(hit["hi"], price); hit["last"] = k
                else: zones.append(dict(side=side, lo=price, hi=price, anchor=price, tol=tl, n=1, last=k, broken=False))
            else: keep.append((k, side, price, tl))
        pending = keep
        if L[p] <= L[p - 3:p].min(): pending.append((p, 1, L[p], tol))                                  # visits (lowest of the 4 candles ending here)
        if H[p] >= H[p - 3:p].max(): pending.append((p, -1, H[p], tol))
        if S5["flat"][p] // 78 == i: snaps[p] = [dict(z) for z in zones if z["n"] >= 2 and not z["broken"]]
    return snaps


def relevant(zs, ref, price, tol, top=5):
    """Up to 5 levels nearest to price: unbroken 2-test floors / ceilings and the prior-day high, low, close (each with a stable key)."""
    lv = [dict(side=z["side"], lo=z["lo"], hi=z["hi"], tol=z["tol"], key=("z", z["side"], float(z["anchor"]))) for z in zs]
    for r in ref:
        sd_ = 1 if r <= price else -1; lv.append(dict(side=sd_, lo=r, hi=r, tol=tol, key=("r", sd_, float(r))))          # audit: side in the key
    dist = lambda z: 0.0 if z["lo"] <= price <= z["hi"] else min(abs(price - z["lo"]), abs(price - z["hi"]))
    lv = sorted(lv, key=dist)
    return lv[:top] if top else lv


def is_eng(o_, c_, j, side, k=2.0):
    if j < 1 or not all(np.isfinite(x) for x in (o_[j], c_[j], o_[j - 1], c_[j - 1])): return False
    return side * (c_[j] - o_[j]) > 0 and side * (c_[j - 1] - o_[j - 1]) < 0 and max(o_[j], c_[j]) >= max(o_[j - 1], c_[j - 1]) \
        and min(o_[j], c_[j]) <= min(o_[j - 1], c_[j - 1]) and abs(c_[j] - o_[j]) >= k * abs(c_[j - 1] - o_[j - 1])


def day_job(args):
    d, = args; i = ROW[d]; n = DI.index(d)
    if n < 3: return []
    day = Day(WORLD, d); o, h, l, c = day.o, day.h, day.l, day.c
    snaps = zone_snapshots(i)
    pi = ROW[DI[n - 1]]; pc = C0[pi][np.isfinite(C0[pi])]
    if not len(pc): return []
    pdh, pdl, pdc = np.nanmax(H0[pi]), np.nanmin(L0[pi]), pc[-1]
    j0 = int(np.flatnonzero(np.isfinite(o))[0]); gap = -1 if o[j0] < pdl else (1 if o[j0] > pdh else 0)
    out, free_at = [], -1
    armed, used = {}, set()                                                                              # amendment 1: one entry per visit
    armed_at = {}
    for m in range(571, M_LAST + 1):
        j = m - 571
        if j < 3 or not np.isfinite(c[j]): continue
        p5 = at(S5, i, m, None); p15 = at(S15, i, m, None)
        if p5 < 0 or p15 < 0 or p5 not in snaps: continue
        u5 = S5["U"][p5]
        if not np.isfinite(u5) or u5 <= 0: continue
        tol = 0.5 * u5; t5, t15 = S5["trend"][p5], S15["trend"][p15]
        for z in relevant(snaps[p5], (pdh, pdl, pdc), c[j], tol, top=None):                             # audit 2 (Kimi 1): arming tracked on every bar
            if (z["side"] > 0 and c[j] > z["hi"] + u5) or (z["side"] < 0 and c[j] < z["lo"] - u5):
                if not armed.get(z["key"], False): armed[z["key"]] = True; armed_at[z["key"]] = m
        if m < M_FIRST or m <= free_at: continue
        cands = []
        rel = relevant(snaps[p5], (pdh, pdl, pdc), c[j], tol)
        five_close = (m - 575) % 5 == 0 and S5["flat"][p5] == i * 78 + (m - 575) // 5
        for side in (1, -1):
            setups = []; fired_keys = []
            floors = [z for z in rel if z["side"] == side and armed.get(z["key"], False) and armed_at.get(z["key"], 10 ** 6) < m - 2]   # armed before the visit
            near = lambda price: any(z["lo"] - z["tol"] <= price <= z["hi"] + z["tol"] for z in floors)
            ext = (lambda k: l[k]) if side > 0 else (lambda k: h[k])
            # S1 floor bounce
            touched = [z for z in floors if any(z["lo"] - z["tol"] <= ext(k) <= z["hi"] + z["tol"] for k in (j - 2, j - 1, j))]
            if touched and side * (c[j] - o[j]) > 0 and side * (c[j] - c[j - 1]) > 0 \
                    and all(side * (c[j] - (z["lo"] if side > 0 else z["hi"])) > -z["tol"] for z in touched):
                setups.append("S1"); fired_keys += [z["key"] for z in touched]
            # S2 pullback-hold
            if t5 == side and p5 >= 3:
                last3 = range(p5 - 2, p5 + 1); sw = S5["swl"][p5] if side > 0 else S5["swh"][p5]; sw_id = int(S5["swl_id"][p5] if side > 0 else S5["swh_id"][p5])
                if np.isfinite(sw) and any(side * (S5["c"][q] - S5["o"][q]) < 0 for q in last3) and \
                        all(side * ((S5["l"][q] if side > 0 else S5["h"][q]) - sw) > 0 for q in last3) and side * (c[j] - o[j]) > 0 and \
                        side * (c[j] - (h[j - 1] if side > 0 else l[j - 1])) > 0 and ("p", side, sw_id) not in used:
                    setups.append("S2"); fired_keys.append(("p", side, sw_id))
            # S3 break (at a 5m close): the opposing side's zone broken
            if five_close and t5 != -side and (p5 - 1) in snaps:                                       # zones as they stood before this candle
                opp = [z for z in relevant(snaps[p5 - 1], (pdh, pdl, pdc), S5["c"][p5 - 1], tol) if z["side"] == -side]
                brk = [z for z in opp if side * (S5["c"][p5] - (z["hi"] if side > 0 else z["lo"])) > z["tol"] and ("b",) + z["key"] not in used]
                if brk: setups.append("S3"); fired_keys += [("b",) + z["key"] for z in brk]
            # S4 massive engulfing at a floor (1m, or the 5m candle closing at m)
            e1 = is_eng(o, c, j, side) and near(ext(j)); px5 = S5["l"][p5] if side > 0 else S5["h"][p5]
            e5 = five_close and p5 >= 1 and is_eng(S5["o"], S5["c"], p5, side) and near(px5)
            if e1 or e5:
                setups.append("S4"); fired_keys += [z["key"] for z in floors if (e1 and z["lo"] - z["tol"] <= ext(j) <= z["hi"] + z["tol"]) or (e5 and z["lo"] - z["tol"] <= px5 <= z["hi"] + z["tol"])]
            if not setups: continue
            veto = []
            if any(s in ("S1", "S4") for s in setups) and not any(s in ("S2", "S3") for s in setups) and (t5 == -side or t15 == -side): veto.append("trend")
            zs = [z_of(S5, p5, side), z_of(S15, p15, side), z60(i, m, side)]
            if np.isfinite(zs).any() and np.nanmax(zs) >= 1: veto.append("stretch")
            if t5 == -side:
                for k in (j - 2, j - 1, j):
                    hitb = (l[k] <= DN[i, k]) if side < 0 else (h[k] >= UP[i, k])
                    if hitb and any(((c[k2] >= MID.reshape(C0.shape)[i, k2]) if side < 0 else (c[k2] <= MID.reshape(C0.shape)[i, k2])) for k2 in range(k, j + 1)):
                        veto.append("bandhold"); break
            if gap == -side and not (np.isfinite(S15["mid"][p15]) and side * (S15["c"][p15] - S15["mid"][p15]) > 0): veto.append("gap")
            z15 = z_of(S15, p15, 1)
            if t15 == 0 and np.isfinite(z15) and abs(z15) >= 0.8: veto.append("unclear15")
            rec = dict(di=d, m=m, side=side, setups="+".join(setups), veto="+".join(veto), t5=int(t5), t15=int(t15))
            if veto: out.append(rec); continue
            cands.append((side, rec, fired_keys))
        if len(cands) == 2:                                                                              # audit 2 (Kimi 2): call and put both clear -> wait
            for _, rec, _f in cands: rec["veto"] = "conflict"; out.append(rec)
            continue
        if len(cands) == 1:
            side, rec, fired_keys = cands[0]
            pct, hold = his_exit(day, m, side); alt, _ = his_exit(day, m, -side)
            if pct is None or alt is None: continue
            rec.update(pct=pct * 100, alt=alt * 100, hold=hold, taken=True); out.append(rec)
            for k_ in fired_keys:                                                                        # amendment 1: the visit / pullback / break is used
                if k_[0] in ("z", "r"): armed[k_] = False; armed_at.pop(k_, None)
                else: used.add(k_)
            free_at = m + hold
    return out


def stat(x, col):
    x = x.dropna(subset=[col])
    if len(x) < 20: return {"n": int(len(x)), "insufficient": True, "mean_bp": float("nan"), "lb": float("nan"), "y2019": float("nan"), "y2020": float("nan")}
    g = x.groupby("di")[col]; sm, cn = g.sum().to_numpy(), g.count().to_numpy(); bt = sm[(bi := np.random.default_rng(51).integers(0, len(sm), (4000, len(sm))))].sum(1) / cn[bi].sum(1)
    return {"n": int(len(x)), "days": int(x["di"].nunique()), "mean_bp": float(x[col].mean()), "lb": float(np.percentile(bt, 2.5)), "win": float((x[col] > 0).mean()),
            "y2019": float(x[x.di < 20200101][col].mean()), "y2020": float(x[x.di >= 20200101][col].mean())}


if __name__ == "__main__":
    days = [d for d in DI if Y0 <= d <= Y1]
    A = pd.DataFrame([r for rr in run_pool(day_job, [(d,) for d in days]) for r in rr]); A.to_parquet(os.path.join(OUT, "fair_v1_2019_2020.parquet"))
    T = A[A.get("taken", False) == True].copy() if "taken" in A else A.iloc[0:0]                                      # noqa: E712
    T["skill"] = T["pct"] - (T["pct"] + T["alt"]) / 2.0; T["always_call"] = np.where(T["side"] > 0, T["pct"], T["alt"])
    out = {"days": len(days), "signals": int(len(A)), "vetoed": int((A["veto"] != "").sum()), "trades": int(len(T)), "per_day": float(len(T) / len(days)),
           "count_first_ok": bool(len(T) >= 150), "result": stat(T, "pct"), "side_skill": stat(T, "skill"), "always_call_same_moments": stat(T, "always_call"),
           "median_hold_min": float(T["hold"].median()) if len(T) else None,
           "by_setup": {k: stat(g, "pct") for k, g in T.groupby("setups")}, "calls": stat(T[T.side == 1], "pct"), "puts": stat(T[T.side == -1], "pct"),
           "veto_counts": {k: int(v) for k, v in A.loc[A["veto"] != "", "veto"].str.split("+").explode().value_counts().items()}, "hisexit_sha": HXH}
    r, s = out["result"], out["side_skill"]
    out["pass"] = bool(out["count_first_ok"] and not r.get("insufficient") and r["mean_bp"] > 0 and r["lb"] > 0 and s["mean_bp"] > 0 and s["lb"] > 0
                       and r["y2019"] > 0 and r["y2020"] > 0 and s["y2019"] > 0 and s["y2020"] > 0)
    json.dump(out, open(os.path.join(OUT, "fair_v1_2019_2020.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
