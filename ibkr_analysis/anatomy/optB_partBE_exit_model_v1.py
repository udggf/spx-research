"""OPT-B Part BE: a learned exit model (optimal stopping by regression) for Dip-buy calls v2.0. Laptop.
Train 1994-2013 on Black-Scholes estimated call paths; test 2014-2025 on real SPY quotes.
py -3.14 -I -X utf8 optB_partBE_exit_model_v1.py <anatomy dir> <spy option parquet>"""
import io, contextlib, json, os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds

A, OPT = sys.argv[1], sys.argv[2]; OUTD = os.path.join(A, "optB_out_v1"); CO = 0.007
P = lambda *a: print(*a, flush=True)  # noqa: E731
src = open(os.path.join(A, "optB_partBC_position_mgmt_v1.py"), encoding="utf-8").read().split("ALLT = {}")[0]
argv0 = sys.argv; sys.argv = ["x", A, OPT]; NS = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(src, "bc", "exec"), NS)
sys.argv = argv0
d, c, ac, vix, x0, bs_call, dt_, skew, SIG_A, SIG_B = (NS[k] for k in ("d", "c", "ac", "vix", "x0", "bs_call", "dt_", "skew", "SIG_A", "SIG_B"))
BBNS = NS["G"]; SIG_C = BBNS["VER"]["v1.2"] & ~BBNS["deep0"] & ~BBNS["hv"]
n = len(d); sma5 = pd.Series(ac).rolling(5).mean().values
s_ = pd.Series(ac).diff(); u_ = s_.clip(lower=0).ewm(alpha=0.5, adjust=False).mean(); dn_ = (-s_.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean()
rsi2 = (100 * u_ / (u_ + dn_)).values
TR = {"A": dict(sig=SIG_A, m=1.05, md=30, base="X4"), "B": dict(sig=SIG_B, m=1.02, md=7, base="X0"), "C": dict(sig=SIG_C, m=1.00, md=7, base="X0")}
HMAX = 10


def base_k(i, tg):
    return x0(i) if TR[tg]["base"] == "X0" else min(i + 5, n - 1)


def entries(lo, hi):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); out = []; busy = -1
    for i in range(t0, t1 + 1):
        if i <= busy:
            continue
        for tg in ("A", "B", "C"):
            if TR[tg]["sig"][i]:
                out.append((i, tg)); busy = base_k(i, tg); break
    return out


def feats(i, t, tg, K, val, exp_days0, exp_days_left):
    j = i + t
    return [t, val, c[j] / c[i] - 1, c[j] / c[j - 1] - 1, ac[j] / sma5[j] - 1, rsi2[j] / 100, vix[j] / vix[i] - 1, K / c[j],
            exp_days_left / max(exp_days0, 1), 1.0 if tg == "A" else 0.0, 1.0 if tg == "B" else 0.0]


def build_est(lo, hi):
    E = entries(lo, hi); paths = []
    for q, (i, tg) in enumerate(E):
        T = TR[tg]; K = round(T["m"] * c[i]); cal0 = T["md"] + 2; paid = bs_call(c[i], K, cal0 / 365, skew(c[i], K, vix[i])) * 1.03
        nxt = E[q + 1][0] if q + 1 < len(E) else n - 1
        L = min(HMAX, nxt - i, n - 1 - i); L = max(t for t in range(1, L + 1) if (dt_[i + t] - dt_[i]).days <= cal0) if any((dt_[i + t] - dt_[i]).days <= cal0 for t in range(1, L + 1)) else 0
        if L < 1 or not np.isfinite(paid) or paid <= 0:
            continue
        val, F = [np.nan], [None]
        for t in range(1, L + 1):
            el = (dt_[i + t] - dt_[i]).days
            v = (bs_call(c[i + t], K, max(cal0 - el, 0) / 365, skew(c[i + t], K, vix[i + t])) * 0.97 - 2 * CO) / paid
            val.append(v); F.append(feats(i, t, tg, K, v, cal0, cal0 - el))
        paths.append(dict(i=i, tg=tg, L=L, val=np.array(val), F=F, kb=min(base_k(i, tg) - i, L), date=d[i]))
    return paths


def build_real(lo, hi):
    E = entries(lo, hi); need = set()
    for i, tg in E:
        need |= set(d[i:i + HMAX + 1])
    Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas().drop_duplicates()
    Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index(); qd = set(Q.index.get_level_values(0))
    paths = []; dropped = 0
    for q, (i, tg) in enumerate(E):
        T = TR[tg]
        if d[i] not in qd:
            dropped += 1; continue
        day = Q.loc[d[i]]; exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= T["md"])
        if not exps:
            dropped += 1; continue
        ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid)]
        if not len(ch):
            dropped += 1; continue
        K = float(ch.index.values[np.argmin(np.abs(ch.index.values - T["m"] * c[i]))])
        if abs(K - T["m"] * c[i]) > max(2.0, 0.006 * c[i]):
            dropped += 1; continue
        paid = float(np.atleast_1d(ch.loc[K, "ask"])[0]); cal0 = (pd.Timestamp(ex) - pd.Timestamp(d[i])).days
        nxt = E[q + 1][0] if q + 1 < len(E) else n - 1
        L = min(HMAX, nxt - i, n - 1 - i); ok = [t for t in range(1, L + 1) if d[i + t] <= ex]
        if not ok:
            dropped += 1; continue
        L = ok[-1]; val, F = [np.nan], [None]
        for t in range(1, L + 1):
            try:
                b = float(np.atleast_1d(Q.loc[(d[i + t], ex, K), "bid"])[0])
            except KeyError:
                b = np.nan
            v = (b - 2 * CO) / paid if np.isfinite(b) else np.nan
            val.append(v); F.append(feats(i, t, tg, K, v, cal0, (pd.Timestamp(ex) - pd.Timestamp(d[i + t])).days))
        val = np.array(val)
        if not np.isfinite(val[1:]).any():
            dropped += 1; continue
        paths.append(dict(i=i, tg=tg, L=L, val=val, F=F, kb=min(base_k(i, tg) - i, L), date=d[i]))
    return paths, dropped


def sell_value(p, t):
    """value if the sale is decided at t: the bid at t, or the last available bid before it if t has none (only used at forced exits)."""
    v = p["val"][t]
    if np.isfinite(v):
        return v
    prev = p["val"][1:t + 1]; prev = prev[np.isfinite(prev)]
    return prev[-1] if len(prev) else np.nan


def policy_exit(p, beta, mu, sd):
    for t in range(1, p["L"]):
        v = p["val"][t]
        if not np.isfinite(v):
            continue
        if beta is None:
            continue
        x = (np.array(p["F"][t]) - mu) / sd; cont = beta[0] + x @ beta[1:]
        if v >= cont:
            return t
    return p["L"]


def fit(paths, rounds=6, lam=1.0):
    X = np.array([p["F"][t] for p in paths for t in range(1, p["L"]) if np.isfinite(p["val"][t])])
    mu, sd = X.mean(0), X.std(0); sd[sd == 0] = 1.0; beta = None
    for _ in range(rounds):
        rows, ys = [], []
        for p in paths:
            for t in range(1, p["L"]):
                if not np.isfinite(p["val"][t]):
                    continue
                # value of continuing at t = value at the policy's exit among s > t
                e = p["L"]
                if beta is not None:
                    for s in range(t + 1, p["L"]):
                        v = p["val"][s]
                        if np.isfinite(v):
                            x = (np.array(p["F"][s]) - mu) / sd
                            if v >= beta[0] + x @ beta[1:]:
                                e = s; break
                rows.append((np.array(p["F"][t]) - mu) / sd); ys.append(sell_value(p, e))
        Z = np.c_[np.ones(len(rows)), np.array(rows)]; y = np.array(ys); R = lam * np.eye(Z.shape[1]); R[0, 0] = 0
        beta = np.linalg.solve(Z.T @ Z + R, Z.T @ y)
    return beta, mu, sd


def evaluate(paths, beta, mu, sd, label, folds):
    out = {}
    for name, sel in (("A+B", ("A", "B")), ("A", ("A",)), ("B", ("B",)), ("C", ("C",)), ("A+B+C", ("A", "B", "C"))):
        ps = [p for p in paths if p["tg"] in sel]
        if not ps:
            continue
        rb = np.array([sell_value(p, p["kb"]) - 1 for p in ps]); em = [policy_exit(p, beta, mu, sd) for p in ps]
        rm = np.array([sell_value(p, e) - 1 for p, e in zip(ps, em)]); dts = np.array([p["date"] for p in ps])
        ok = np.isfinite(rb) & np.isfinite(rm); rb, rm, dts = rb[ok], rm[ok], dts[ok]; em = np.array(em)[ok]; kb = np.array([p["kb"] for p in ps])[ok]
        o = dict(n=int(len(rb)), base_mean=round(float(rb.mean() * 100), 1), model_mean=round(float(rm.mean() * 100), 1), base_win=round(float((rb > 0).mean() * 100)),
                 model_win=round(float((rm > 0).mean() * 100)), base_days=round(float(kb.mean()), 1), model_days=round(float(em.mean()), 1),
                 earlier=round(float((em < kb).mean() * 100)), later=round(float((em > kb).mean() * 100)))
        for fn, lo, hi, yrs in folds:
            m = (dts >= lo) & (dts <= hi)
            o[f"base_{fn}"] = round(float(np.log(np.maximum(1 + 0.10 * rb[m], 1e-9)).sum() / yrs * 100), 2)
            o[f"model_{fn}"] = round(float(np.log(np.maximum(1 + 0.10 * rm[m], 1e-9)).sum() / yrs * 100), 2)
        out[name] = o
        P(f"   {label} {name:6s} n {o['n']:3d} | mean {o['base_mean']:+6.1f}% -> {o['model_mean']:+6.1f}% | winners {o['base_win']}% -> {o['model_win']}% | days {o['base_days']} -> {o['model_days']} "
          f"(sold earlier {o['earlier']}%, later {o['later']}%) | money a year: " + " ; ".join(f"{fn} {o['base_' + fn]:+.2f} -> {o['model_' + fn]:+.2f}" for fn, *_ in folds))
    return out


TRAIN = build_est("1994-01-03", "2013-12-31"); P(f"training paths 1994-2013 (estimated calls): {len(TRAIN)} trades, {sum(p['L'] - 1 for p in TRAIN)} decision days")
beta, mu, sd = fit(TRAIN)
names = ["days held", "call value / paid", "SPY since entry", "SPY today", "close vs 5-day avg", "RSI2", "VIX change", "strike / spot", "expiry time left", "trigger A", "trigger B"]
P("model (standardised weights on the predicted value of continuing): " + ", ".join(f"{nm} {b:+.3f}" for nm, b in zip(names, beta[1:])) + f" | constant {beta[0]:+.3f}")
RES = {"beta": beta.tolist()}
P("\nIN SAMPLE 1994-2013 (estimated calls): baseline exit -> exit model")
RES["train"] = evaluate(TRAIN, beta, mu, sd, "train", (("1994-2003", "1994", "2003-12-31", 10), ("2004-2013", "2004", "2013-12-31", 10)))
TEST, dropped = build_real("2014-01-02", "2025-12-23"); P(f"\nTEST 2014-2025 (REAL quotes, never used in the fit): {len(TEST)} trades ({dropped} dropped for missing quotes): baseline exit -> exit model")
RES["test"] = evaluate(TEST, beta, mu, sd, "test ", (("2014-19", "2014", "2019-12-31", 6), ("2020-25", "2020", "2025-12-31", 6)))
t = RES["test"]["A+B"]; ok = t["model_2014-19"] > t["base_2014-19"] and t["model_2020-25"] > t["base_2020-25"]
RES["confirmed"] = bool(ok)
P(f"\nREADING (fixed): A+B money a year, model vs baseline: 2014-19 {t['model_2014-19']:+.2f} vs {t['base_2014-19']:+.2f}; 2020-25 {t['model_2020-25']:+.2f} vs {t['base_2020-25']:+.2f} -> CONFIRMED: {ok}")
json.dump(RES, open(os.path.join(OUTD, "optB_partBE_result_v1.json"), "w"), indent=1)
P("done")
