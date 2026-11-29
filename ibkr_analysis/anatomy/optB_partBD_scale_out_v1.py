"""OPT-B Part BD: combined position management with partial exits (two halves), deep (B) and fear (A) triggers. Laptop.
py -3.14 -I -X utf8 optB_partBD_scale_out_v1.py <anatomy dir> <spy option parquet>"""
import io, contextlib, json, os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds

A, OPT = sys.argv[1], sys.argv[2]; OUTD = os.path.join(A, "optB_out_v1"); CO = 0.007
P = lambda *a: print(*a, flush=True)  # noqa: E731
src = open(os.path.join(A, "optB_partBC_position_mgmt_v1.py"), encoding="utf-8").read().split("ALLT = {}")[0]
argv0 = sys.argv; sys.argv = ["x", A, OPT]; G = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(src, "bc", "exec"), G)
sys.argv = argv0
d, c, vix, x0, bs_call, dt_, skew, SIG_A, SIG_B = G["d"], G["c"], G["vix"], G["x0"], G["bs_call"], G["dt_"], G["skew"], G["SIG_A"], G["SIG_B"]
n = len(d)
TRIG = {"B": dict(sig=SIG_B, m=1.02, md=7, base="X0", tgt=0.01), "A": dict(sig=SIG_A, m=1.05, md=30, base="X4", tgt=0.02)}
DESIGNS = ("BASE", "S1", "S2", "S3", "S4")


def base_k(i, T):
    return x0(i) if T["base"] == "X0" else min(i + 5, n - 1)


def entries(T, lo, hi):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); out = []; busy = -1
    for i in range(t0, t1 + 1):
        if i <= busy or not T["sig"][i]:
            continue
        last = max(base_k(i, T), min(i + 5, n - 1)); out.append(i); busy = last          # one position at a time, blocked until the latest possible exit
    return out


def run(i, T, design, value):
    """value(j) -> sellable price of the call at close j (None if unknown). returns (ret, early_sold)."""
    paid = value("buy"); kb = base_k(i, T); k5 = min(i + 5, n - 1)
    if paid is None or paid <= 0:
        return None

    def at(j):
        v = value(j); return v

    def half_exit(rule):
        if rule == "X0":
            return kb
        if rule == "D5":
            return k5
        if rule == "X0cap5":
            return min(kb, k5)
        if rule == "CALL150":
            for j in range(i + 1, max(kb, k5) + 1):
                v = at(j)
                if v is not None and v >= 1.5 * paid:
                    return j
            return kb
        if rule == "SPYT":
            for j in range(i + 1, max(kb, k5) + 1):
                if c[j] >= c[i] * (1 + T["tgt"]):
                    return j
            return kb
        raise ValueError(rule)
    if design == "BASE":
        k = kb; v = at(k)
        return (None if v is None else ((v - paid - 2 * CO) / paid, False))
    plan = {"S1": ("CALL150", "X0"), "S2": ("SPYT", "X0cap5"), "S3": ("X0", "D5"), "S4": ("CALL150", "X0")}[design]
    j1 = half_exit(plan[0]); j2 = half_exit(plan[1])
    if design == "S4" and j1 < kb:                                     # break-even stop on the second half after the first is sold
        for j in range(j1 + 1, kb + 1):
            v = at(j)
            if v is not None and v <= paid:
                j2 = j; break
    v1, v2 = at(j1), at(j2)
    if v1 is None or v2 is None:
        return None
    r = ((v1 - paid - 2 * CO) / paid + (v2 - paid - 2 * CO) / paid) / 2
    return r, j1 < j2


def est_value(i, T):
    K = round(T["m"] * c[i]); T0 = (T["md"] + 2) / 365

    def v(j):
        if j == "buy":
            return bs_call(c[i], K, T0, skew(c[i], K, vix[i])) * 1.03
        el = (dt_[j] - dt_[i]).days
        return bs_call(c[j], K, max(T0 - el / 365, 0), skew(c[j], K, vix[j])) * 0.97
    return v


# real quotes
need = set()
for T in TRIG.values():
    for i in entries(T, "2014-01-02", "2025-12-23"):
        need |= set(d[i:i + 12])
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index(); qd = set(Q.index.get_level_values(0))


def real_value(i, T):
    if d[i] not in qd:
        return None
    day = Q.loc[d[i]]; exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= T["md"])
    if not exps:
        return None
    ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid)]
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - T["m"] * c[i]))])
    if abs(K - T["m"] * c[i]) > max(2.0, 0.006 * c[i]):
        return None
    ask = float(np.atleast_1d(ch.loc[K, "ask"])[0]); last_ok = max(j for j in range(i, min(i + 12, n)) if d[j] <= ex)

    def v(j):
        if j == "buy":
            return ask
        jj = min(j, last_ok)
        try:
            b = float(np.atleast_1d(Q.loc[(d[jj], ex, K), "bid"])[0])
        except KeyError:
            return None
        return b if np.isfinite(b) else None
    return v


RES = {}
for tg, T in TRIG.items():
    P(f"\nTRIGGER {tg}: 1994-2013 estimate mean | real 2014-2025: n, winners, mean, money a year at 10% (2014-19 / 2020-25), half 1 sold early")
    best = None
    for ds_ in DESIGNS:
        e = [run(i, T, ds_, est_value(i, T)) for i in entries(T, "1994-01-03", "2013-12-31")]; e = np.array([x[0] for x in e if x is not None and np.isfinite(x[0])])
        rows = []
        for i in entries(T, "2014-01-02", "2025-12-23"):
            v = real_value(i, T)
            if v is None:
                continue
            x = run(i, T, ds_, v)
            if x is not None:
                rows.append((d[i], x[0], x[1]))
        a = np.array([r for t, r, _ in rows if t < "2020"]); b = np.array([r for t, r, _ in rows if t >= "2020"]); al = np.r_[a, b]
        ga = np.log(1 + 0.10 * a).sum() / 6 * 100; gb = np.log(1 + 0.10 * b).sum() / 6 * 100
        R = RES[f"{tg} {ds_}"] = dict(est=round(float(e.mean() * 100), 1), n=len(al), win=round(float((al > 0).mean() * 100)), mean=round(float(al.mean() * 100), 1),
                                     money_a=round(float(ga), 2), money_b=round(float(gb), 2), early=round(float(np.mean([x for _, _, x in rows]) * 100)))
        P(f"   {ds_:5s} est {R['est']:+6.1f}% | n {R['n']} win {R['win']}% mean {R['mean']:+6.1f}% | money {R['money_a']:+5.2f}% / {R['money_b']:+5.2f}% | early {R['early']}%")
        if ds_ != "BASE" and (best is None or R["est"] > RES[f"{tg} {best}"]["est"]):
            best = ds_
    b0, ch = RES[f"{tg} BASE"], RES[f"{tg} {best}"]
    ok = ch["money_a"] > b0["money_a"] and ch["money_b"] > b0["money_b"]
    RES[f"{tg} verdict"] = dict(chosen=best, confirmed=bool(ok)); P(f"   -> chosen on 1994-2013: {best}; CONFIRMED vs base: {ok}")
json.dump(RES, open(os.path.join(OUTD, "optB_partBD_result_v1.json"), "w"), indent=1)
P("done")
