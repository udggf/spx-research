#!/usr/bin/env python3
"""PREREG_2026-12-06_fast-morning-continuation_v1.md: on FAST mornings, buy the same-day ATM option in the direction of SPY's move from the 09:31 close to T
(11:00 / 12:30), at the T+1 ask; sell at the bid 30 / 60 minutes later or at the session's last book. Data, state and quote code = qms_train2_v2.py (reviewed), run
verbatim up to its trade loop. NORMAL mornings reported as a control. Writes qms/fmc_result_v1.json."""
import os
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "qms_train2_v2.py")).read()
_head = _src.split("rows, la_bad, rng = [], 0, np.random.default_rng(7)")[0]; assert len(_head) < len(_src)
import hashlib; HEAD_SHA = hashlib.sha256(_head.encode()).hexdigest()[:16]; exec(_head)                                  # review: the reused code is pinned by its hash in the output
EXITS = {"H30": 30, "H60": 60, "CLOSE": None}
rows, la_bad, rng = [], 0, np.random.default_rng(11)
for d in DAYS:
    if not (20160101 <= d <= 20201222 or 20220110 <= d <= 20231229): continue
    q = quotes(d)
    if q is None: continue
    last = 779 if d in HALF else 959; i = DIX[d]
    for T in TIMES:
        if T + 2 >= last: continue
        st = state(d, T)
        if st not in ("FAST", "NORMAL"): continue
        spot, base = PIV[i, T - 571], PIV[i, 0]
        if not (np.isfinite(spot) and np.isfinite(base)) or spot == base: gap("no_direction"); continue
        side = 1 if spot > base else -1; R = "C" if side > 0 else "P"
        raw2 = RAW.copy(); raw2[i, T - 571 + 1:] = rng.uniform(1, 999, 390 - (T - 571 + 1)); raw2[i + 1:] = rng.uniform(1, 999, raw2[i + 1:].shape)   # look-ahead test
        p2, r2 = build_rvm(raw2); la_bad += int(state(d, T, p2, r2) != st or p2[i, T - 571] != spot or p2[i, 0] != base)
        a = q[(q["qm"] == T) & q["ok"] & (q["right"] == R)]
        if not len(a): gap("no_strike"); continue
        ks = np.array(sorted(a["K"].unique())); K = float(ks[int(np.argmin(np.abs(ks - spot)))]); lg = Leg(q[(q["right"] == R) & (q["K"] == K)])
        fk = pd.DataFrame({"right": R, "K": spot + 0.01, "qm": [T + 1, T + 2, T + 30], "bid": 1.0, "ask": 1.1, "ok": True})          # review 3: fake nearer strikes after T
        a2 = pd.concat([q, fk], ignore_index=True); a2 = a2[(a2["qm"] == T) & a2["ok"] & (a2["right"] == R)]; ks2 = np.array(sorted(a2["K"].unique()))
        la_bad += int(float(ks2[int(np.argmin(np.abs(ks2 - spot)))]) != K)
        j = np.searchsorted(lg.qm, T + 1)
        if not (j < len(lg.qm) and lg.qm[j] == T + 1 and lg.ok[j]): gap("no_entry_book"); continue
        ask = float(lg.ask[j]); cost = 100.0 * ask + COMM
        for ex, h in EXITS.items():
            k = last if h is None else min(T + 1 + h, last); s = lg.at(k)
            if s is None: gap(ex + "_exit_gap"); rows.append(dict(date=d, T=T, state=st, side=side, exit=ex, cost=cost, usd=-cost, dropped=True)); continue
            usd = 100.0 * (s[0] - ask) - COMM - (COMM if s[0] > 0 else 0.0)
            rows.append(dict(date=d, T=T, state=st, side=side, exit=ex, cost=cost, usd=usd, dropped=False, late=s[1] > 3))
assert la_bad == 0, f"look-ahead test failed {la_bad}"
X = pd.DataFrame(rows); X.to_csv(os.path.join(OUT, "fmc_trades_v1.csv"), index=False)
P(f"[fmc] rows {len(X)} ({int(X['dropped'].sum())} dropped) on {X['date'].nunique()} days; gaps {GAPS}; look-ahead 0 [{time.time() - T00:.0f}s]")


def cs(x0, n=4000, seed=93):
    x = x0[~x0["dropped"]]
    if not len(x): return {"days": 0}
    g = x.groupby("date"); u = g["usd"].sum(); c = g["cost"].sum(); i_ = np.random.default_rng(seed).integers(0, len(u), (n, len(u)))
    bb = u.to_numpy()[i_].sum(1) / c.to_numpy()[i_].sum(1)
    return {"days": int(len(u)), "ret_per_dollar": float(u.sum() / c.sum()), "lo95": float(np.percentile(bb, 2.5)), "hi95": float(np.percentile(bb, 97.5)),
            "win_pct": float((x["usd"] > 0).mean() * 100), "calls_pct": float((x["side"] > 0).mean() * 100), "dropped": int(x0["dropped"].sum()),
            "ret_if_dropped_were_0": float(x0["usd"].sum() / x0["cost"].sum()), "exits_on_late_book": int(x["late"].fillna(False).astype(bool).sum()) if "late" in x else 0}


Bd, Ck = X[X["date"] <= 20201222], X[X["date"] >= 20220110]; out = {"gaps": GAPS, "build": {}, "check": {}, "control_normal": {}}
for T in TIMES:
    for ex in EXITS:
        sel = lambda Z, s_: Z[(Z["T"] == T) & (Z["exit"] == ex) & (Z["state"] == s_)]  # noqa: E731
        out["build"][f"T{T}_{ex}"] = cs(sel(Bd, "FAST")); out["control_normal"][f"T{T}_{ex}"] = {"build": cs(sel(Bd, "NORMAL"))}
ok = [k for k, v in out["build"].items() if v.get("days", 0) >= 30]; best = max(ok, key=lambda k: out["build"][k]["ret_per_dollar"]); out["chosen"] = best
T_, ex_ = int(best.split("_")[0][1:]), best.split("_")[1]
cc = Ck[(Ck["T"] == T_) & (Ck["exit"] == ex_) & (Ck["state"] == "FAST")]; out["check"][best] = cs(cc)
out["check"]["by_year"] = {str(y): cs(g) for y, g in cc.groupby(cc["date"] // 10000)}
# Amendment 1 (review): 2022-2023 is partly seen (the quiet-morning study read the 11:00 fast-morning PUT); calls on up mornings are the unseen part.
for per, Z in (("build", Bd), ("check", Ck)):
    zz = Z[(Z["T"] == T_) & (Z["exit"] == ex_)]
    out[per + "_by_side"] = {("calls" if s_ > 0 else "puts"): cs(zz[(zz["state"] == "FAST") & (zz["side"] == s_)]) for s_ in (1, -1)}
    out[per + "_by_year_side"] = {f"{y}_{'calls' if s_ > 0 else 'puts'}": cs(g) for (y, s_), g in zz[zz["state"] == "FAST"].groupby([zz["date"] // 10000, "side"])}
    out[per + "_normal_control_chosen_cell"] = cs(zz[zz["state"] == "NORMAL"])
c = out["check"][best]; cu = out["check_by_side"]["calls"]
out["zero_bound_sign_flip"] = bool((c.get("ret_per_dollar", 0) > 0) != (c.get("ret_if_dropped_were_0", 0) > 0)); out["reused_head_sha256_16"] = HEAD_SHA
out["PASS"] = bool(c.get("ret_per_dollar", -1) > 0 and c.get("lo95", -1) > 0 and cu.get("ret_per_dollar", -1) > 0)
json.dump(out, open(os.path.join(OUT, "fmc_result_v1.json"), "w"), indent=1, default=float); print("FMC_END")
