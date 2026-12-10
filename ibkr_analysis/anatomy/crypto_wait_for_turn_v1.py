"""PREREG_2026-12-08_crypto-wait-for-turn_v1.md: (A) A1 - A3 on the 574 live-rule trades; (B) B1 / B0 mid-window entries on real taker prints."""
import json, os
import numpy as np
import pandas as pd
exec(open("crypto_cap_real_fee_v1.py").read().split("chk = trades")[0])   # noqa: S102  J, f07, fpub, stats(), trades()

# ---------------- (A)
RV = pd.concat([pd.read_parquet("realask_solxrp_rows_v2.parquet")[["coin", "t0", "r1m", "r15m", "H30"]],
                pd.read_parquet("panel_dev_v1.parquet", columns=["coin", "t0", "r1m", "r15m", "H30"])]).drop_duplicates(["coin", "t0"])
X = trades(f07, 0.03).reset_index(drop=True); assert len(X) == 574  # noqa: F821
J2 = J.set_index(["coin", "t0"])  # noqa: F821
sup = np.array([bool(np.isclose(x.ask, J2.loc[(x.coin, x.t0), "ask_up"])) and not (np.isclose(x.ask, J2.loc[(x.coin, x.t0), "ask_dn"]) and
                not np.isclose(J2.loc[(x.coin, x.t0), "ask_up"], J2.loc[(x.coin, x.t0), "ask_dn"])) for x in X.itertuples()])
X = X.merge(RV, on=["coin", "t0"], how="left"); sg = np.where(sup, 1, -1)
against1 = (sg * X.r1m.values < 0); rev = (sg * X.r15m.values < 0); against30 = (sg * X.H30.values < 0)
print(f"(A) last minute still against us: {against1.sum()} trades, won {X.won[against1].mean():.0%}, {X.ret[against1].mean():+.1%}; "
      f"already turned: {(~against1).sum()}, won {X.won[~against1].mean():.0%}, {X.ret[~against1].mean():+.1%}")
F = stats(X); L = (X.won == 0).values; rng = np.random.default_rng(0)  # noqa: F821
print(f"flat: total {F['total']:+.1f}, Sharpe {F['sharpe']:.1f}, worst day {F['worst']:+.1f}, drop {F['drop']:.1f}, weeks {F['wk']}")
for nm, skip in (("A1", against1), ("A2", against1 & rev), ("A3", against30)):
    keep = ~skip; S = stats(X[keep]); better = sum(a_ > b_ for a_, b_ in zip(S["wk"], F["wk"]))  # noqa: F821
    rnd = [stats(X.iloc[rng.choice(len(X), keep.sum(), replace=False)])["sharpe"] for _ in range(2000)]  # noqa: F821
    pct = float(np.mean(np.array(rnd) < S["sharpe"]))
    q = S["sharpe"] >= F["sharpe"] + 1.0 and S["total"] >= 0.9 * F["total"] and S["drop"] <= F["drop"] + 1e-9 and better >= 2 and pct >= 0.95
    print(f"  {nm}: trades {S['n']} | removed losses {int((skip & L).sum())}, wins {int((skip & ~L).sum())} | total {S['total']:+.1f} ({100 * S['total'] / F['total']:.0f}%) | "
          f"Sharpe {S['sharpe']:.1f} | worst day {S['worst']:+.1f} | drop {S['drop']:.1f} | weeks {S['wk']} ({better}/3) | beats {pct:.0%} | {'QUALIFIES' if q else 'no'}")

# ---------------- (B)
bnc = {}


def secs(coin, t0):
    day = pd.to_datetime(t0, unit="s").strftime("%Y-%m-%d")
    if (coin, day) not in bnc:
        f = f"{coin}/{day}.parquet"; d = pd.read_parquet(f) if os.path.exists(f) else None
        bnc[(coin, day)] = None if d is None else pd.Series(((d.high + d.low) / 2).values, index=d.ts.values)
        if len(bnc) > 8: bnc.pop(next(iter(bnc)))
    return bnc[(coin, day)]


def run(path, new_rule):
    W = json.load(open(path)); rows = []
    for w in W:
        if w.get("up") is None: continue
        t0, coin = w["t0"], w["coin"]; s = secs(coin, t0)
        if s is None: continue
        g = lambda a, b: s.loc[(s.index >= a) & (s.index < b)]  # noqa: E731
        st = g(t0 - 60, t0).mean() if new_rule else (g(t0, t0 + 1).mean() if len(g(t0, t0 + 1)) else np.nan)
        if not np.isfinite(st): continue
        buys = [p for p in w["prints"] if p[2] == "BUY"]
        for mode in ("B1", "B0"):
            for chk in (180, 300, 420):
                now = g(t0 + chk - 1, t0 + chk).mean(); m60 = g(t0 + chk - 60, t0 + chk - 59).mean(); m10 = g(t0 + chk - 10, t0 + chk - 9).mean()
                if not all(np.isfinite([now, m60, m10])): continue
                dev = (now / st - 1) * 1e4; b60 = (now / m60 - 1) * 1e4; b10 = (now / m10 - 1) * 1e4
                side = None
                if dev <= -10 and (mode == "B0" or (b60 >= 3 and b10 > 0)): side = "up"
                if dev >= 10 and (mode == "B0" or (b60 <= -3 and b10 < 0)): side = "dn"
                if side is None: continue
                tok = w["tok_up"] if side == "up" else w["tok_dn"]
                pr = sorted((p for p in buys if p[1] == tok and t0 + chk + 1 <= p[0] <= t0 + chk + 15 and p[3] <= 0.90), key=lambda p: p[0])
                if not pr: continue
                px = pr[0][3]; won = float((w["up"] == 1) == (side == "up"))
                fee_pub = (0.05 if coin == "BTC" else 0.01) * px * (1 - px)
                rows.append(dict(mode=mode, coin=coin, t0=t0, chk=chk, px=px, won=won, r07=won / (px + 0.07 * px * (1 - px)) - 1, rpub=won / (px + fee_pub) - 1))
                break
    return pd.DataFrame(rows)


for path, new_rule, lab in (("prints_dev_dec4_6_v1.json", True, "NEW rule 4 - 6 Dec (the judge)"), ("prints_oldrule_nov16_dec4_v1.json", False, "OLD rule 16 Nov - 4 Dec")):
    R = run(path, new_rule); print(f"(B) {lab}:")
    res = {}
    for mode in ("B1", "B0"):
        x = R[R["mode"] == mode]
        if len(x) < 2: print(f"  {mode}: {len(x)} entries"); continue
        t = x.r07.mean() / x.r07.std() * np.sqrt(len(x)); res[mode] = (len(x), x.r07.mean())
        print(f"  {mode}: entries {len(x)}, won {x.won.mean():.0%}, mean price {x.px.mean():.3f}, {x.r07.mean():+.1%} a trade (fee 0.07; published {x.rpub.mean():+.1%}), t {t:.2f}; "
              f"by check second " + ", ".join(f"{c}: {len(g)} {g.r07.mean():+.1%}" for c, g in x.groupby("chk")))
    if new_rule:
        ok = "B1" in res and res["B1"][0] >= 30 and res["B1"][1] >= 0.04 and ("B0" not in res or res["B1"][1] > res["B0"][1])
        print(f"  new-rule bar: {'MET' if ok else 'not met'} (old-rule look printed below must also be non-negative)")
