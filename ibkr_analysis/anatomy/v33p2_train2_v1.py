#!/usr/bin/env python3
"""PREREG_2026-12-06_v3.3-plain-push-2019-2020-real-quotes_v1.md: the plain 5-minute push (step 0's M3 rule, v2's selection and exits) on
20 Dec 2018 - 22 Dec 2020, in SPY cents and as same-day ATM options at REAL bid / ask (OPRA, last trade of each contract-minute with its best bid / ask).
SPY bars END-labelled (m = 571 is the 09:31 bar; bar m ends at clock m:00). Writes v33_out/v33p2_result.json and v33_out/v33p2_trades.csv."""
import os, sys, json, time, warnings
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import n6_inputs_lib as L
warnings.filterwarnings("ignore", category=RuntimeWarning)
OUT = os.path.join(HERE, "v33_out"); os.makedirs(OUT, exist_ok=True); P = lambda *a: print(*a, flush=True); T0 = time.time()  # noqa: E731
FIRST, LAST, CALL, PUT, FEE_USD = 20181220, 20201222, 1, 5, 1.40
QDIR = os.path.join(L.MM, "in", "opra_0dte")

D = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); sym = D["dec_sym"].astype(int)
entm = D["dec_entm"].astype(np.int64); Y = D["Y_moves"].astype(np.float64); EXM = D["Y_exm"].astype(np.int64); dvol = D["dec_vol"].astype(np.float64)
rows = np.where((sym == 0) & (dt >= FIRST) & (dt <= LAST))[0]; HO.refuse(dt[rows], "v33p2 rows"); P("[v33p2] SPY decision rows %d" % len(rows))
assert np.isfinite(dvol[rows]).all() and (dvol[rows] > 0).all()                                                      # audit 6

spy = L.load_rth("SPY", cols=("close", "volume"), first="2018-11", last="2020-12"); spy["di"] = L.date_int(spy["date"])
spy = spy[HO.keep(spy["di"].to_numpy()) & (spy["di"] <= LAST)]; HO.refuse(spy["di"].to_numpy(), "v33p2 bars")
DAYS = np.array(sorted(spy["di"].unique())); DI = {int(d): i for i, d in enumerate(DAYS)}
C0 = spy.pivot(index="di", columns="m", values="close").reindex(index=DAYS, columns=range(571, 961)).to_numpy(float); C = pd.DataFrame(C0).ffill(axis=1).to_numpy()
V = spy.pivot(index="di", columns="m", values="volume").reindex(index=DAYS, columns=range(571, 961)).to_numpy(float)


def prior_median(A, n=20, need=15):
    out = np.full(A.shape, np.nan)
    for i in range(len(A)):
        w = A[max(0, i - n):i]
        if len(w) < need: continue
        out[i] = np.where(np.isfinite(w).sum(0) >= need, np.nanmedian(w, axis=0), np.nan)
    return out


def vsum(Vm):
    s = sum(Vm[:, 4 - k:390 - k] for k in range(5)); return np.concatenate([np.full((len(Vm), 4), np.nan), s], axis=1)   # [:, j] = volume of bars j-4..j


VS = vsum(V); VSREF = prior_median(VS)


def score_rows(rr, Cm, VSm, VSR):
    jj = tm[rr] - 571; di = np.array([DI.get(int(d), -1) for d in dt[rr]]); ok = (di >= 0) & (jj >= 5); d0, j0, j5 = np.maximum(di, 0), np.maximum(jj, 0), np.maximum(jj - 5, 0)
    c0 = np.where(ok, Cm[d0, j0], np.nan); c5 = np.where(ok, Cm[d0, j5], np.nan); push = (c0 - c5) / c0 * 68000.0
    vs = np.where(ok, VSm[d0, j0], np.nan); vr = np.where(ok, VSR[d0, j0], np.nan); vok = np.isfinite(vs) & np.isfinite(vr) & (vs >= vr)
    elig = ok & vok & np.isfinite(push) & (push != 0); su = np.where(elig, np.abs(np.nan_to_num(push)) / dvol[rr], 0.0)
    return su, np.where(elig & (push > 0), CALL, np.where(elig, PUT, -1))


su, act = score_rows(rows, C, VS, VSREF)
# look-ahead test (audit 4): every SPY price and volume after the decision bar spoiled (rest of the day AND all later days), the volume reference
# recomputed from the spoiled volumes; on 300 random rows the score and side must not change
rng = np.random.default_rng(5); bad = 0
for k in rng.choice(len(rows), 300, replace=False):
    r = rows[k]; i = DI.get(int(dt[r]), -1); j = int(tm[r] - 571)
    if i < 0: continue
    C2, V2 = C0.copy(), V.copy(); C2[i, j + 1:] = rng.uniform(1, 999, 389 - j); V2[i, j + 1:] = rng.uniform(0, 1e9, 389 - j)
    C2[i + 1:] = rng.uniform(1, 999, C2[i + 1:].shape); V2[i + 1:] = rng.uniform(0, 1e9, V2[i + 1:].shape)
    C2 = pd.DataFrame(C2).ffill(axis=1).to_numpy(); VS2 = vsum(V2); s2, a2 = score_rows(np.array([r]), C2, VS2, prior_median(VS2))
    bad += int(not (np.isclose(s2[0], su[k]) and a2[0] == act[k]))
P("[v33p2] look-ahead test: %d of 300 changed" % bad); assert bad == 0


def simulate(rr, su, act):
    """Step 0's copy of v2's selection (parity-verified there)."""
    o = np.lexsort((tm[rr], dt[rr])); rr, su, act = rr[o], su[o], act[o]; d = dt[rr]; days = np.unique(d); byday = {x: np.where(d == x)[0] for x in days}; tr = []
    for i, x in enumerate(days):
        if i < 20: continue
        thr = float(np.quantile(np.concatenate([su[byday[y]] for y in days[max(0, i - 60):i]]), 0.98)); busy = -1
        for k in byday[x]:
            if su[k] >= thr and su[k] > 0.0 and tm[rr[k]] >= busy:
                r = rr[k]; a = int(act[k]); busy = int(EXM[r, a]); tr.append((int(x), int(tm[r]), a, int(entm[r]), int(EXM[r, a]), float(su[k]), float(Y[r, a])))
    return pd.DataFrame(tr, columns=["date", "tm", "action", "entm", "exm", "su", "result_c"])


T = simulate(rows, su, act); assert (T["action"] != -1).all() and (T["exm"] > T["entm"]).all() and (T["entm"] > T["tm"]).all(); HO.refuse(T["date"].to_numpy(), "v33p2 trades")
T["spy_in"] = [C0[DI[int(d)], int(m) - 571] if np.isfinite(C0[DI[int(d)], int(m) - 571]) else C[DI[int(d)], int(m) - 571] for d, m in zip(T["date"], T["entm"])]
T["right"] = np.where(T["action"] == CALL, "C", "P"); P("[v33p2] trades %d (calls %.0f%%) [%.0fs]" % (len(T), 100 * (T["action"] == CALL).mean(), time.time() - T0))


def quotes(d):
    s = "%d-%02d-%02d" % (d // 10000, d // 100 % 100, d % 100); f = os.path.join(QDIR, s + ".parquet")
    if not os.path.exists(f): return None
    HO.refuse(np.array([d]), "v33p2 quote file")
    q = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"]).reset_index(); body = q["symbol"].str.strip().str[-15:]   # keeps ts_recv (audit 1)
    q = q[body.str[:6] == s[2:4] + s[5:7] + s[8:10]].copy(); body = body[q.index]                                     # same-day expiry only
    q["right"] = body.str[6].to_numpy(); q["strike"] = body.str[7:].astype(float).to_numpy() / 1000.0
    assert not q.duplicated(["symbol", "ts_recv"]).any()
    # cbbo-1m: the bid / ask are the book at the END of the minute, stamped ts_recv (on whole minutes); ts_event is only the last trade and can be stale
    ny = q["ts_recv"].dt.tz_convert("America/New_York"); q["sec"] = (ny.dt.hour * 3600 + ny.dt.minute * 60 + ny.dt.second + ny.dt.microsecond / 1e6).to_numpy()
    return q.sort_values("sec", kind="stable").reset_index(drop=True)


recs = []
for d, td in T.groupby("date"):
    q = quotes(int(d))
    for _, r in td.iterrows():
        rec = {"date": int(d), "tm": int(r["tm"]), "has_file": q is not None, "priced": False}
        if q is not None:
            t_in, t_out = r["entm"] * 60.0, r["exm"] * 60.0; g = q[q["right"] == r["right"]]; near = g[(g["sec"] <= t_in) & (g["sec"] >= t_in - 180) & (g["ask_px_00"] > 0)]
            if len(near):
                ks = near["strike"].unique(); K = float(ks[np.argmin(np.abs(ks - r["spy_in"]))]); gk = g[g["strike"] == K]
                qi = gk[(gk["sec"] <= t_in) & (gk["sec"] >= t_in - 180)]                                                   # audit 3: the last quote, whatever its ask
                lo = max(t_out - 180, t_in + 1e-6); qo = gk[(gk["sec"] <= t_out) & (gk["sec"] >= lo)]; late = False        # audit 2: exit quote after the entry
                if not len(qo): qo = gk[(gk["sec"] <= t_out) & (gk["sec"] >= max(t_out - 900, t_in + 1e-6))]; late = True
                ask = float(qi["ask_px_00"].iloc[-1]) if len(qi) else np.nan
                if len(qi) and len(qo) and np.isfinite(ask) and ask > 0:
                    bid = float(np.nan_to_num(qo["bid_px_00"].iloc[-1]))
                    rec.update(priced=True, strike=K, ask_in=ask, bid_out=bid, exit_quote_late=late, usd=100.0 * (bid - ask) - FEE_USD, prem=100.0 * ask)
        recs.append(rec)
Q = pd.DataFrame(recs); T = T.merge(Q, on=["date", "tm"], how="left", validate="1:1"); T["year"] = T["date"] // 10000
T["covid"] = (T["date"] >= 20200224) & (T["date"] <= 20200430); T.to_csv(os.path.join(OUT, "v33p2_trades.csv"), index=False)
P("[v33p2] with a same-day quote file %d, priced %d, exit quote late %d [%.0fs]" % (int(T["has_file"].sum()), int(T["priced"].sum()), int(T.get("exit_quote_late", pd.Series(dtype=bool)).fillna(False).sum()), time.time() - T0))


def cr1(v, g):
    v = np.asarray(v, float); s = pd.Series(v - v.mean()).groupby(np.asarray(g)).sum().to_numpy(); G = len(s)
    return float(np.sqrt((s ** 2).sum()) / len(v) * np.sqrt(G / max(G - 1, 1))) if G > 1 else float("nan")


def cents(x):
    return {"n": int(len(x)), "mean": round(float(x["result_c"].mean()), 2), "se": round(cr1(x["result_c"], x["date"]), 2)} if len(x) > 1 else {"n": int(len(x))}


def money(x, n=4000, seed=21):
    x = x[x["priced"] == True]  # noqa: E712
    if len(x) < 10: return {"n": int(len(x))}
    days = np.unique(x["date"]); g = x.groupby("date"); u = g["usd"].sum().reindex(days).to_numpy(); p = g["prem"].sum().reindex(days).to_numpy()
    i = np.random.default_rng(seed).integers(0, len(days), (n, len(days))); b = 100.0 * u[i].sum(1) / p[i].sum(1)
    return {"n": int(len(x)), "days": int(len(days)), "usd_mean": round(float(x["usd"].mean()), 2), "usd_se": round(cr1(x["usd"], x["date"]), 2), "prem_mean": round(float(x["prem"].mean()), 1),
            "rop_pct": round(100.0 * float(x["usd"].sum() / x["prem"].sum()), 2), "lo95": round(float(np.percentile(b, 2.5)), 2), "hi95": round(float(np.percentile(b, 97.5)), 2),
            "win_pct": round(100 * float((x["usd"] > 0).mean()), 1)}


out = {"trades": int(len(T)), "spy_cents": {"all": cents(T), "2019": cents(T[T["year"] == 2019]), "2020": cents(T[T["year"] == 2020]), "without_covid": cents(T[~T["covid"]])},
       "options_real_bid_ask": {"all": money(T), "2019": money(T[T["year"] == 2019]), "2020": money(T[T["year"] == 2020]), "without_covid": money(T[~T["covid"]])},
       "look_ahead_changed": bad, "counts": {"n_with_file": int(T["has_file"].sum()), "n_priced": int((T["priced"] == True).sum()),  # noqa: E712  (audit 5)
                                             "n_unpriced_with_file": int((T["has_file"] & (T["priced"] != True)).sum()),  # noqa: E712
                                             "n_exit_late": int(T["exit_quote_late"].fillna(False).astype(bool).sum()) if "exit_quote_late" in T else 0}}
m = out["options_real_bid_ask"]
out["PASS"] = bool(m["all"].get("lo95", -1) > 0 and m["all"].get("rop_pct", -1) > 0 and m["2019"].get("rop_pct", -1) > 0 and m["2020"].get("rop_pct", -1) > 0 and m["without_covid"].get("rop_pct", -1) > 0)
json.dump(out, open(os.path.join(OUT, "v33p2_result.json"), "w"), indent=1, default=float); P(json.dumps(out, indent=1, default=float)); P("V33P2_END [%.0fs]" % (time.time() - T0))
