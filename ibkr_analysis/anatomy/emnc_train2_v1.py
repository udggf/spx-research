#!/usr/bin/env python3
"""PREREG_2026-12-06_early-morning-no-confirmation_v1.md: at T (09:35 / 09:40 / 09:45 / 10:00) buy the same-day ATM option in the direction of SPY's move from the 09:31
close to T, no state filter, at the T+1 ask; sell at the bid H = 15 / 30 / 60 minutes later. Data, state and quote code = qms_train2_v2.py (reviewed), run verbatim up to
its trade loop and pinned by hash. Writes qms/emnc_trades_v1.csv, qms/emnc_result_v1.json."""
import os
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "qms_train2_v2.py")).read()
_head = _src.split("rows, la_bad, rng = [], 0, np.random.default_rng(7)")[0]; assert len(_head) < len(_src)
import hashlib; HEAD_SHA = hashlib.sha256(_head.encode()).hexdigest()[:16]; exec(_head)
assert HEAD_SHA == json.load(open(os.path.join(OUT, "fmc_result_v1.json")))["reused_head_sha256_16"], "reused head changed"   # review 2: pinned, not just recorded
TS, HS = (575, 580, 585, 600), (15, 30, 60)
rows, la_bad, rng = [], 0, np.random.default_rng(13)
for d in DAYS:
    if not (20160101 <= d <= 20201222 or 20220110 <= d <= 20231229): continue
    q = quotes(d)
    if q is None: continue
    last = 779 if d in HALF else 959; i = DIX[d]
    for T in TS:
        spot, base = PIV[i, T - 571], PIV[i, 0]
        if not (np.isfinite(spot) and np.isfinite(base) and np.isfinite(RAW[i, 0])): gap("no_bars"); continue
        if spot == base: gap("no_move"); continue
        side = 1 if spot > base else -1; R = "C" if side > 0 else "P"; st = state(d, T) or "NA"
        raw2 = RAW.copy(); raw2[i, T - 571 + 1:] = rng.uniform(1, 999, 390 - (T - 571 + 1)); raw2[i + 1:] = rng.uniform(1, 999, raw2[i + 1:].shape)   # look-ahead test
        p2, r2 = build_rvm(raw2); la_bad += int((state(d, T, p2, r2) or "NA") != st or p2[i, T - 571] != spot or p2[i, 0] != base)
        a = q[(q["qm"] == T) & q["ok"] & (q["right"] == R)]
        if not len(a): gap("no_strike"); continue
        ks = np.array(sorted(a["K"].unique())); K = float(ks[int(np.argmin(np.abs(ks - spot)))]); lg = Leg(q[(q["right"] == R) & (q["K"] == K)])
        fk = pd.DataFrame({"right": R, "K": spot + 0.01, "qm": [T + 1, T + 2, T + 30], "bid": 1.0, "ask": 1.1, "ok": True})          # fake nearer strikes after T
        a2 = pd.concat([q, fk], ignore_index=True); a2 = a2[(a2["qm"] == T) & a2["ok"] & (a2["right"] == R)]; ks2 = np.array(sorted(a2["K"].unique()))
        la_bad += int(float(ks2[int(np.argmin(np.abs(ks2 - spot)))]) != K)
        j = np.searchsorted(lg.qm, T + 1)
        if not (j < len(lg.qm) and lg.qm[j] == T + 1 and lg.ok[j]): gap("no_entry_book"); continue
        ask = float(lg.ask[j]); cost = 100.0 * ask + COMM
        for h in HS:
            k = min(T + 1 + h, last); s = lg.at(k)
            if s is None: gap(f"H{h}_exit_gap"); rows.append(dict(date=d, T=T, H=h, state=st, side=side, cost=cost, usd=-cost, dropped=True)); continue
            usd = 100.0 * (s[0] - ask) - COMM - (COMM if s[0] > 0 else 0.0)
            rows.append(dict(date=d, T=T, H=h, state=st, side=side, cost=cost, usd=usd, dropped=False, late=s[1] > 3))
assert la_bad == 0, f"look-ahead test failed {la_bad}"
X = pd.DataFrame(rows); X.to_csv(os.path.join(OUT, "emnc_trades_v1.csv"), index=False)
P(f"[emnc] rows {len(X)} ({int(X['dropped'].sum())} dropped) on {X['date'].nunique()} days; gaps {GAPS}; look-ahead 0 [{time.time() - T00:.0f}s]")


def cs(x0, n=4000, seed=97):
    x = x0[~x0["dropped"]]
    if not len(x): return {"days": 0}
    g = x.groupby("date"); u = g["usd"].sum(); c = g["cost"].sum(); i_ = np.random.default_rng(seed).integers(0, len(u), (n, len(u)))
    bb = u.to_numpy()[i_].sum(1) / c.to_numpy()[i_].sum(1)
    return {"days": int(len(u)), "ret_per_dollar": float(u.sum() / c.sum()), "lo95": float(np.percentile(bb, 2.5)), "hi95": float(np.percentile(bb, 97.5)),
            "win_pct": float((x["usd"] > 0).mean() * 100), "calls_pct": float((x["side"] > 0).mean() * 100), "mean_cost_usd": float(x["cost"].mean()),
            "dropped": int(x0["dropped"].sum()), "ret_if_dropped_were_minus100": float(x0["usd"].sum() / x0["cost"].sum()),
            "exits_on_late_book": int(x["late"].fillna(False).astype(bool).sum()) if "late" in x else 0}


Bd, Ck = X[X["date"] <= 20201222], X[X["date"] >= 20220110]; out = {"gaps": GAPS, "build": {}, "check_all_cells_info_only": {}}
for T in TS:
    for h in HS:
        out["build"][f"T{T}_H{h}"] = cs(Bd[(Bd["T"] == T) & (Bd["H"] == h)])
ok = [k for k, v in out["build"].items() if v.get("days", 0) >= 30]; best = max(ok, key=lambda k: out["build"][k]["ret_per_dollar"]); out["chosen"] = best
T_, h_ = int(best.split("_")[0][1:]), int(best.split("_")[1][1:])
cc = Ck[(Ck["T"] == T_) & (Ck["H"] == h_)]; out["check"] = cs(cc); out["check_by_year"] = {str(y): cs(g) for y, g in cc.groupby(cc["date"] // 10000)}
for per, Z in (("build", Bd), ("check", Ck)):
    zz = Z[(Z["T"] == T_) & (Z["H"] == h_)]
    out[per + "_by_side"] = {("calls" if s_ > 0 else "puts"): cs(zz[zz["side"] == s_]) for s_ in (1, -1)}
    out[per + "_by_state"] = {s_: cs(g) for s_, g in zz.groupby("state")}
for T in TS:
    for h in HS:
        out["check_all_cells_info_only"][f"T{T}_H{h}"] = cs(Ck[(Ck["T"] == T) & (Ck["H"] == h)])
c = out["check"]; yy = out["check_by_year"]
out["reused_head_sha256_16"] = HEAD_SHA; out["minus100_sign_flip_info_only"] = bool((c.get("ret_per_dollar", 0) > 0) != (c.get("ret_if_dropped_were_minus100", 0) > 0))   # review 7
out["PASS"] = bool(c.get("ret_per_dollar", -1) > 0 and c.get("lo95", -1) > 0 and all(yy.get(y, {}).get("ret_per_dollar", -1) > 0 for y in ("2022", "2023")))
json.dump(out, open(os.path.join(OUT, "emnc_result_v1.json"), "w"), indent=1, default=float); print("EMNC_END")
