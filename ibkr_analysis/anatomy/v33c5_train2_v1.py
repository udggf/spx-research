#!/usr/bin/env python3
"""PREREG_2026-12-06_v3.3-candidate-2016-2018_v1.md: the candidate (plain push, volatile days, no 5-minute rejection wick) on 1 Feb 2016 - 19 Nov 2018.
Rows / outcomes / exits: v2's builder run on converted panel bars (v33_old/old_SPY.npz, parity-checked on 2019-2020). Push, selection and quote code = step 2's
(v33p2_train2_v1.py, audited); u scale = step 3's pooled scale via k; the wick veto = the 5 Dec V2 code. SPY bars END-labelled. Writes v33_out/v33c5_result.json."""
import os, sys, json, glob, time, warnings
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import n6_inputs_lib as L
warnings.filterwarnings("ignore", category=RuntimeWarning)
OUT = os.path.join(HERE, "v33_out"); W = os.path.join(HERE, "v33_old"); P = lambda *a: print(*a, flush=True); T0 = time.time()  # noqa: E731
MODE = os.environ.get("V33C5_MODE", "run"); assert MODE in ("run", "parity")
SUB = "old" if MODE == "run" else "par"                                               # Amendment 1: parity mode rebuilds 2019-2020 from the panel bars
FIRST, LAST = (20160201, 20181119) if MODE == "run" else (20181220, 20201222)
CALL, PUT, FEE_USD = 1, 5, 1.40
QDIR = os.path.join(L.MM, "in", "opra_0dte")
if MODE == "run": assert json.load(open(os.path.join(W, "parity2.json")))["PASS"], "parity (Amendment 1) has not passed"

Z = np.load(os.path.join(W, SUB + "_SPY.npz")); dt = Z["dec_dt"].astype(np.int64); tm = Z["dec_tm"].astype(np.int64); entm = Z["dec_entm"].astype(np.int64)
Y = Z["Y_moves"].astype(np.float64); EXM = Z["Y_exm"].astype(np.int64)
ZV = np.load(os.path.join(W, SUB + "_SPY_vol.npz")); assert (ZV["dec_dt"] == dt).all() and (ZV["dec_tm"] == tm).all(); dvol = ZV["dec_vol"].astype(np.float64)   # v2 build-step code
rows = np.where((dt >= FIRST) & (dt <= LAST))[0]; HO.refuse(dt[rows], "v33c5 rows"); assert np.isfinite(dvol[rows]).all() and (dvol[rows] > 0).all()
P("[v33c5] decision rows %d (%d - %d)" % (len(rows), dt[rows].min(), dt[rows].max()))

raw = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(os.path.join(W, SUB, "SPY", "*.parquet")))], ignore_index=True)
ts = pd.to_datetime(raw["time_key"]); raw["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(int)
spy = raw[(raw["m"] >= 571) & (raw["m"] <= 960) & (raw["di"] <= LAST)].drop_duplicates(["di", "m"]); HO.refuse(spy["di"].to_numpy(), "v33c5 bars")
DAYS = np.array(sorted(spy["di"].unique())); DI = {int(d): i for i, d in enumerate(DAYS)}
piv = lambda c: spy.pivot(index="di", columns="m", values=c).reindex(index=DAYS, columns=range(571, 961)).to_numpy(float)  # noqa: E731
C0, V, H, Lo = piv("close"), piv("volume"), piv("high"), piv("low"); C = pd.DataFrame(C0).ffill(axis=1).to_numpy()


def prior_median(A, n=20, need=15):
    out = np.full(A.shape, np.nan)
    for i in range(len(A)):
        w = A[max(0, i - n):i]
        if len(w) < need: continue
        out[i] = np.where(np.isfinite(w).sum(0) >= need, np.nanmedian(w, axis=0), np.nan)
    return out


def vsum(Vm):
    s = sum(Vm[:, 4 - k:390 - k] for k in range(5)); return np.concatenate([np.full((len(Vm), 4), np.nan), s], axis=1)


VS = vsum(V); VSREF = prior_median(VS)


def score_rows(rr, Cm, VSm, VSR):                                                    # step 2, unchanged
    jj = tm[rr] - 571; di = np.array([DI.get(int(d), -1) for d in dt[rr]]); ok = (di >= 0) & (jj >= 5); d0, j0, j5 = np.maximum(di, 0), np.maximum(jj, 0), np.maximum(jj - 5, 0)
    c0 = np.where(ok, Cm[d0, j0], np.nan); c5 = np.where(ok, Cm[d0, j5], np.nan); push = (c0 - c5) / c0 * 68000.0
    vs = np.where(ok, VSm[d0, j0], np.nan); vr = np.where(ok, VSR[d0, j0], np.nan); vok = np.isfinite(vs) & np.isfinite(vr) & (vs >= vr)
    elig = ok & vok & np.isfinite(push) & (push != 0); su = np.where(elig, np.abs(np.nan_to_num(push)) / dvol[rr], 0.0)
    return su, np.where(elig & (push > 0), CALL, np.where(elig, PUT, -1))


su, act = score_rows(rows, C, VS, VSREF)
rng = np.random.default_rng(5); bad = 0
for k in rng.choice(len(rows), 300, replace=False):                                 # look-ahead test, step 2's (later bars of the day and all later days spoiled)
    r = rows[k]; i = DI.get(int(dt[r]), -1); j = int(tm[r] - 571)
    if i < 0: continue
    C2, V2 = C0.copy(), V.copy(); C2[i, j + 1:] = rng.uniform(1, 999, 389 - j); V2[i, j + 1:] = rng.uniform(0, 1e9, 389 - j)
    C2[i + 1:] = rng.uniform(1, 999, C2[i + 1:].shape); V2[i + 1:] = rng.uniform(0, 1e9, V2[i + 1:].shape)
    C2 = pd.DataFrame(C2).ffill(axis=1).to_numpy(); VS2 = vsum(V2); s2, a2 = score_rows(np.array([r]), C2, VS2, prior_median(VS2))
    bad += int(not (np.isclose(s2[0], su[k]) and a2[0] == act[k]))
assert bad == 0; P("[v33c5] look-ahead test 0 of 300 changed")


def simulate(rr, su, act):                                                           # step 0's copy of v2's selection (parity-verified)
    o = np.lexsort((tm[rr], dt[rr])); rr, su, act = rr[o], su[o], act[o]; d = dt[rr]; days = np.unique(d); byday = {x: np.where(d == x)[0] for x in days}; tr = []
    for i, x in enumerate(days):
        if i < 20: continue
        thr = float(np.quantile(np.concatenate([su[byday[y]] for y in days[max(0, i - 60):i]]), 0.98)); busy = -1
        for k in byday[x]:
            if su[k] >= thr and su[k] > 0.0 and tm[rr[k]] >= busy:
                r = rr[k]; a = int(act[k]); busy = int(EXM[r, a]); tr.append((int(x), int(tm[r]), a, int(entm[r]), int(EXM[r, a]), float(su[k]), float(Y[r, a])))
    return pd.DataFrame(tr, columns=["date", "tm", "action", "entm", "exm", "su", "result_c"])


T = simulate(rows, su, act); assert (T["action"] != -1).all() and (T["exm"] > T["entm"]).all() and (T["entm"] > T["tm"]).all() and np.isfinite(T["result_c"]).all()
T["side"] = np.where(T["action"] == CALL, 1, -1); T["right"] = np.where(T["action"] == CALL, "C", "P")
T["spy_in"] = [C0[DI[int(d)], int(m) - 571] if np.isfinite(C0[DI[int(d)], int(m) - 571]) else C[DI[int(d)], int(m) - 571] for d, m in zip(T["date"], T["entm"])]

# volatile days: u = SPY dec_vol / (k x median SPY dec_vol of earlier sessions, >= 60); k from v2's dataset rows of 2019-2020 (volatility levels only)
DD = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); ddt = DD["dec_dt"].astype(np.int64); dsym = DD["dec_sym"].astype(int); dvv = DD["dec_vol"].astype(float)
mk = (ddt >= 20190101) & (ddt <= 20201222); K = float(np.median(dvv[mk]) / np.median(dvv[mk & (dsym == 0)]))
day = pd.Series(dvol[rows]).groupby(dt[rows]).agg(["min", "max"]); assert np.allclose(day["min"], day["max"]); dv = day["min"]
allday = pd.Series(dvol).groupby(dt).first(); allday = allday[allday.index <= LAST]                                  # every built session (from Feb 2016)
ref = pd.Series([np.median(allday.to_numpy()[:i]) if i >= 60 else np.nan for i in range(len(allday))], index=allday.index)
T["u"] = (allday / (K * ref)).reindex(T["date"]).to_numpy()
T["band"] = np.where(~np.isfinite(T["u"]), "none", np.where(T["u"] >= 1.3, "volatile", np.where(T["u"] < 0.8, "calm", "normal")))


def v2wick(h, l, c, em, side):                                                     # verbatim 5 Dec V2
    e = em - (em % 5)
    def cnd(end):
        j1 = end - 571; j0 = j1 - 4
        if j0 < 0: return None
        hh, ll = h[j0:j1 + 1], l[j0:j1 + 1]
        if not (np.isfinite(hh).all() and np.isfinite(ll).all() and np.isfinite(c[j1])): return None
        return hh.max(), ll.min(), c[j1]
    cur = cnd(e); prev = [cnd(e - 5 * q) for q in (1, 2, 3)]
    if cur is None or any(p is None for p in prev): return False
    if side < 0:
        old = min(p[1] for p in prev); return bool(cur[1] < old and cur[2] > old)
    old = max(p[0] for p in prev); return bool(cur[0] > old and cur[2] < old)


wk, la = [], 0
for t in T.itertuples():
    k = DI[int(t.date)]; a = v2wick(H[k], Lo[k], C0[k], int(t.entm), int(t.side)); wk.append(a); j = int(t.entm) - 571
    h2, l2, c2 = H[k].copy(), Lo[k].copy(), C0[k].copy(); h2[j + 1:] = np.nan; l2[j + 1:] = np.nan; c2[j + 1:] = np.nan; la += int(a != v2wick(h2, l2, c2, int(t.entm), int(t.side)))
assert la == 0; T["wick"] = wk; T["cand"] = (T["band"] == "volatile") & ~T["wick"]

if MODE == "parity":                                                                 # Amendment 1 checks against the moomoo-based steps 2-4, then stop
    S2 = pd.read_csv(os.path.join(OUT, "v33p2_trades.csv")); assert len(S2) == 525
    k0 = set(zip(S2["date"], S2["tm"], S2["action"])); k1 = set(zip(T["date"], T["tm"], T["action"])); rep = len(k0 & k1) / len(k0); extra = len(k1 - k0) / len(k0)
    m = (ddt <= 20201222) & HO.keep(ddt); pdt, pvv = ddt[m], dvv[m]; o_ = np.argsort(pdt, kind="stable"); pdt, pvv = pdt[o_], pvv[o_]; sess = np.unique(pdt)   # step 3's pooled u
    spy_day = pd.Series(dvv[m & (dsym == 0)]).groupby(ddt[m & (dsym == 0)]).first()
    ref3 = pd.Series([np.median(pvv[:np.searchsorted(pdt, d)]) if int(np.searchsorted(sess, d)) >= 60 else np.nan for d in spy_day.index], index=spy_day.index)
    u3 = (spy_day / ref3); M = T.merge(S2[["date", "tm", "action"]], on=["date", "tm", "action"])
    M["u3"] = u3.reindex(M["date"]).to_numpy(); M["band3"] = np.where(~np.isfinite(M["u3"]), "none", np.where(M["u3"] >= 1.3, "volatile", np.where(M["u3"] < 0.8, "calm", "normal")))
    mo = L.load_rth("SPY", cols=("high", "low", "close"), first="2018-11", last="2020-12"); mo["di"] = L.date_int(mo["date"]); mo = mo[(mo["di"] <= 20201222) & HO.keep(mo["di"].to_numpy())]
    MD = np.array(sorted(mo["di"].unique())); MI = {int(d): i for i, d in enumerate(MD)}
    mp_ = lambda c: mo.pivot(index="di", columns="m", values=c).reindex(index=MD, columns=range(571, 961)).to_numpy(float)  # noqa: E731
    MH, ML, MC = mp_("high"), mp_("low"), mp_("close")
    M["wick_mo"] = [v2wick(MH[MI[int(d)]], ML[MI[int(d)]], MC[MI[int(d)]], int(e), int(s)) for d, e, s in zip(M["date"], M["entm"], M["side"])]
    both = M[(M["band"] != "none") & (M["band3"] != "none")]
    out = {"trades_panel": int(len(T)), "step2_trades": 525, "reproduced_pct": round(100 * rep, 2), "extra_pct": round(100 * extra, 2), "matched": int(len(M)),
           "band_compared": int(len(both)), "band_agree_pct": round(100 * float((both["band"] == both["band3"]).mean()), 2),
           "band_crosstab": pd.crosstab(both["band"], both["band3"]).to_dict(), "wick_agree_pct": round(100 * float((M["wick"] == M["wick_mo"]).mean()), 2),
           "wick_panel": int(M["wick"].sum()), "wick_moomoo": int(M["wick_mo"].sum()), "K": K}
    out["PASS"] = bool(rep >= 0.90 and extra <= 0.10 and out["band_agree_pct"] >= 90 and out["wick_agree_pct"] >= 95)
    json.dump(out, open(os.path.join(W, "parity2.json"), "w"), indent=1, default=str); P(json.dumps(out, indent=1, default=str)); sys.exit(0)


def quotes(d):                                                                     # step 2's (ts_recv timing)
    s = "%d-%02d-%02d" % (d // 10000, d // 100 % 100, d % 100); f = os.path.join(QDIR, s + ".parquet")
    if not os.path.exists(f): return None
    HO.refuse(np.array([d]), "v33c5 quote file")
    q = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"]).reset_index(); body = q["symbol"].str.strip().str[-15:]
    q = q[body.str[:6] == s[2:4] + s[5:7] + s[8:10]].copy(); body = body[q.index]
    q["right"] = body.str[6].to_numpy(); q["strike"] = body.str[7:].astype(float).to_numpy() / 1000.0; assert not q.duplicated(["symbol", "ts_recv"]).any()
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
                ks = near["strike"].unique(); Kk = float(ks[np.argmin(np.abs(ks - r["spy_in"]))]); gk = g[g["strike"] == Kk]
                qi = gk[(gk["sec"] <= t_in) & (gk["sec"] >= t_in - 180)]
                lo = max(t_out - 180, t_in + 1e-6); qo = gk[(gk["sec"] <= t_out) & (gk["sec"] >= lo)]; late = False
                if not len(qo): qo = gk[(gk["sec"] <= t_out) & (gk["sec"] >= max(t_out - 900, t_in + 1e-6))]; late = True
                ask = float(qi["ask_px_00"].iloc[-1]) if len(qi) else np.nan
                if len(qi) and len(qo) and np.isfinite(ask) and ask > 0:
                    bid = float(np.nan_to_num(qo["bid_px_00"].iloc[-1])); rec.update(priced=True, ask_in=ask, bid_out=bid, exit_quote_late=late, usd=100.0 * (bid - ask) - FEE_USD, prem=100.0 * ask)
        recs.append(rec)
T = T.merge(pd.DataFrame(recs), on=["date", "tm"], how="left", validate="1:1"); T["year"] = T["date"] // 10000; T.to_csv(os.path.join(OUT, "v33c5_trades.csv"), index=False)
_pa = T.loc[T["priced"] == True, "ask_in"]; assert len(_pa) and 0.05 <= float(_pa.median()) <= 10.0, "implausible option price scale"   # audit hardening  # noqa: E712
P("[v33c5] priced sample:\n" + T.loc[T["priced"] == True, ["date", "tm", "right", "spy_in", "ask_in", "bid_out", "usd"]].head(5).to_string())  # noqa: E712


def cr1(v, g):
    v = np.asarray(v, float); s = pd.Series(v - v.mean()).groupby(np.asarray(g)).sum().to_numpy(); G = len(s)
    return float(np.sqrt((s ** 2).sum()) / len(v) * np.sqrt(G / max(G - 1, 1))) if G > 1 else float("nan")


def summ(x, n=4000, seed=41):
    o = {"trades": int(len(x)), "spy_c": round(float(x["result_c"].mean()), 2) if len(x) else None, "spy_se": round(cr1(x["result_c"], x["date"]), 2) if len(x) > 1 else None}
    p = x[x["priced"] == True]; o["priced"] = int(len(p))  # noqa: E712
    if len(p) >= 10:
        days = np.unique(p["date"]); g = p.groupby("date"); u = g["usd"].sum().reindex(days).to_numpy(); pr = g["prem"].sum().reindex(days).to_numpy()
        i = np.random.default_rng(seed).integers(0, len(days), (n, len(days))); b = 100.0 * u[i].sum(1) / pr[i].sum(1)
        o.update(rop_pct=100.0 * float(p["usd"].sum() / p["prem"].sum()), lo95=float(np.percentile(b, 2.5)), hi95=float(np.percentile(b, 97.5)), usd_mean=float(p["usd"].mean()), days=int(len(days)))
    return o


out = {"trades": int(len(T)), "K": K, "look_ahead_score_bad": bad, "look_ahead_wick_bad": la, "with_quote_file": int(T["has_file"].sum()), "priced": int((T["priced"] == True).sum()),  # noqa: E712
       "bands": T["band"].value_counts().to_dict(), "wick_vetoed": int(T["wick"].sum()),
       "unpriced_with_file": int((T["has_file"] & (T["priced"] != True)).sum()), "exit_quote_late": int(T["exit_quote_late"].fillna(False).astype(bool).sum())}  # noqa: E712
for nm, x in (("all", T), ("volatile", T[T["band"] == "volatile"]), ("candidate", T[T["cand"]]), ("normal", T[T["band"] == "normal"]), ("calm", T[T["band"] == "calm"]),
              ("all_without_wick", T[~T["wick"]])):
    out[nm] = summ(x); out[nm]["by_year"] = {str(y): summ(g) for y, g in x.groupby("year")}
c = out["candidate"]; yrs = [v for v in c["by_year"].values() if v["priced"] >= 10]
out["PASS"] = bool(c.get("lo95", -1) > 0 and c.get("rop_pct", -1) > 0 and c["priced"] >= 40 and all(v.get("rop_pct", -1) > 0 for v in yrs))
json.dump(out, open(os.path.join(OUT, "v33c5_result.json"), "w"), indent=1, default=float); P(json.dumps(out, indent=1, default=float)); P("V33C5_END [%.0fs]" % (time.time() - T0))
