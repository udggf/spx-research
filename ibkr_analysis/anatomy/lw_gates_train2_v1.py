#!/usr/bin/env python3
"""PREREG_2026-12-04_learned-wick-check-and-reentry_v1.md, sections 5-6: Gate 1 (information) and Gate 2 (use on N6) from OOF scores.
Usage: lw_gates_train2_v1.py <mode>   (reads lw_out/oof_<mode>_folds_<rung>.parquet and, if present, oof_<mode>_wf_<rung>.parquet)
Writes lw_out/gates_<mode>.json. In noise mode it also reports the null SD of G(B2) - G(B0)."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lw_common as LC
OUT = os.path.join(HERE, "lw_out"); MODE = sys.argv[1]; SEED, NB = 20261204, 20000
R7 = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA"]
FOLDS = [(1, 20181101, 20191231), (2, 20200101, 20201231), (3, 20220101, 20221231), (4, 20230101, 20231231), (5, 20240101, 20241231), (6, 20250101, 20251119)]
RES = {"mode": MODE}


TRAIN = ["SPY", "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA", "QQQ", "IWM", "DIA", "SMH", "XLF", "XLE", "XLK"]


def load(scheme, rung, tag=""):
    p = os.path.join(OUT, f"oof_{MODE}{tag}_{scheme}_{rung}.parquet")
    return pd.read_parquet(p).set_index(["sym", "di", "m"]) if os.path.exists(p) else None


O = {(sch, r): load(sch, r) for sch in ("folds", "wf") for r in ("B0", "B1", "B2", "N0", "N2")}
OCO = {r: load("folds", r, "_co") for r in ("B0", "B1", "B2", "N0", "N2")}                  # rebuilt-highs-and-lows retrain (audit F3)
PM = pd.concat([LC.push_moments(s).assign(sym=s) for s in ["SPY"] + R7], ignore_index=True)
assert (PM["sym"] == "SPY").sum() == 27070
ALLD = np.sort(pd.concat([pd.read_parquet(os.path.join(OUT, f"feat_{s}.parquet"), columns=["di"]) for s in ["SPY"] + R7])["di"].unique())
BLK = {}
for e, (a, b) in ((1, (0, 20201222)), (2, (20220110, 99999999))):
    ds = ALLD[(ALLD >= a) & (ALLD <= b)]
    for i, d in enumerate(ds): BLK[int(d)] = (e, i // 5)
BIDS = sorted(set(BLK.values())); BIX = {b: i for i, b in enumerate(BIDS)}; BERA = np.array([b[0] for b in BIDS]); NBLK = len(BIDS)


def scored(pm, o):
    """attach out-of-fold score (push direction) and outcome; bucket = lowest 15% within each test fold, ties by a seeded key"""
    x = pm.join(o[["fold", "score", "y"]], on=["sym", "di", "m"]); x = x[np.isfinite(x["y"]) & np.isfinite(x["score"])].copy()
    x["ps"] = x["s"] * x["score"]; x["py"] = x["s"] * x["y"]; key = np.random.default_rng(SEED).random(len(x)); x["key"] = key
    x["bucket"] = False
    for f, g in x.groupby("fold"):
        q = g.sort_values(["ps", "key"]).index[: int(round(0.15 * len(g)))]; x.loc[q, "bucket"] = True
    return x


def G(x): return float(x.loc[x["bucket"], "py"].mean() - x.loc[~x["bucket"], "py"].mean())


def blocksums(x):
    bk = np.array([BIX[BLK[int(d)]] for d in x["di"]]); g = x["bucket"].to_numpy().astype(int); v = x["py"].to_numpy()
    S = np.zeros((NBLK, 2)); N = np.zeros((NBLK, 2)); np.add.at(S, (bk, g), v); np.add.at(N, (bk, g), 1.0); return S, N


def boot_diff(xa, xb):
    """bootstrap of G(a) - G(b) on the same block draws (5-session blocks within era); returns p (diff >= 0) and SD"""
    Sa, Na = blocksums(xa); Sb, Nb = blocksums(xb); rng = np.random.default_rng(SEED); ds = []
    for _ in range(NB // 2000):
        C = np.zeros((2000, NBLK))
        for e in (1, 2):
            ix = np.where(BERA == e)[0]; C[:, ix] = rng.multinomial(len(ix), np.full(len(ix), 1.0 / len(ix)), size=2000)
        def g_(S, N): s = C @ S; n = C @ N; return s[:, 1] / n[:, 1] - s[:, 0] / n[:, 0]
        ds.append(g_(Sa, Na) - g_(Sb, Nb))
    ds = np.concatenate(ds); return float((1 + (ds >= 0).sum()) / (NB + 1)), float(ds.std())


def test(name, big, small):
    ob, os_ = O[("folds", big)], O[("folds", small)]
    if ob is None or os_ is None: RES.setdefault("tests", {})[name] = {"missing": [big, small]}; return None
    spy = PM[PM["sym"] == "SPY"]; kspy = pd.MultiIndex.from_frame(spy[["sym", "di", "m"]])
    for oo in (ob, os_): assert oo["score"].reindex(kspy).notna().all(), "not all 27,070 push moments scored"   # audit F8
    xb, xs = scored(spy, ob), scored(spy, os_); assert len(xb) == len(xs)
    gb, gs = G(xb), G(xs); p, sd = boot_diff(xb, xs); d = gb - gs
    o = {"G_big": gb, "G_small": gs, "diff": d, "p": p, "boot_sd": sd, "n": int(len(xb)), "bucket_n": int(xb["bucket"].sum())}
    for e in (1, 2): o[f"diff_E{e}"] = G(xb[xb["era"] == e]) - G(xs[xs["era"] == e])
    r7 = PM[PM["sym"] != "SPY"]; o["diff_R7"] = G(scored(r7, ob)) - G(scored(r7, os_))
    wb, ws = O[("wf", big)], O[("wf", small)]
    if wb is not None and ws is not None:
        a_, b_ = scored(spy, wb[wb["fold"] > 0]), scored(spy, ws[ws["fold"] > 0]); o["diff_wf"] = G(a_) - G(b_)
    if OCO[big] is not None and OCO[small] is not None: o["diff_co"] = G(scored(spy, OCO[big])) - G(scored(spy, OCO[small]))
    o["cond1"] = gb <= -0.10; o["cond2"] = (d <= -0.05) and (p < 0.01)
    o["cond3_partial"] = all(o.get(k, 1) < 0 for k in ("diff_E1", "diff_E2", "diff_R7", "diff_wf"))
    o["cond3"] = o["cond3_partial"] and o.get("diff_co", 1) < 0
    o["pass"] = bool(o["cond1"] and o["cond2"] and o["cond3"]) if "diff_co" in o else (False if not (o["cond1"] and o["cond2"] and o["cond3_partial"]) else None)
    o["note"] = "pass None = conditions 1, 2 and partial 3 met; the rebuilt-highs-and-lows retrain decides"
    # trip-wires: OOF R^2 gain on all training-symbol rows, skip bucket mean
    def r2(oo):
        z = oo[np.isfinite(oo["y"]) & np.isfinite(oo["score"]) & oo.index.get_level_values("sym").isin(TRAIN)]; return 1 - float(((z["y"] - z["score"]) ** 2).sum() / ((z["y"] - z["y"].mean()) ** 2).sum())
    o["r2_big"], o["r2_small"] = r2(ob), r2(os_); o["trip_r2"] = (o["r2_big"] - o["r2_small"]) > 0.005
    o["bucket_mean"] = float(xb.loc[xb["bucket"], "py"].mean()); o["trip_bucket"] = o["bucket_mean"] < -0.3
    if o["pass"] is True and (o["trip_r2"] or o["trip_bucket"]): o["pass"] = "HELD"               # recheck N2: look-ahead until an audit clears it
    RES.setdefault("tests", {})[name] = o; print(name, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in o.items()}, flush=True); return o


ct = test("C-tree", "B2", "B0"); wt = test("W-tree", "B2", "B1")
if MODE != "real" or (ct and wt and ct["pass"] is True and wt["pass"] is False): test("S-tree (gated)", "B1", "B0")   # prereg section 5: gated
if O[("folds", "N2")] is not None:
    gb0 = G(scored(PM[PM["sym"] == "SPY"], O[("folds", "B0")])); gn0 = G(scored(PM[PM["sym"] == "SPY"], O[("folds", "N0")])) if O[("folds", "N0")] is not None else 9
    test("C-net", "N2", "B0" if gb0 <= gn0 else "N0"); RES["c_net_small"] = "B0" if gb0 <= gn0 else "N0"
if MODE == "noise":
    RES["null_sd_C_tree"] = RES["tests"]["C-tree"]["boot_sd"]; RES["underpowered"] = 0.05 < 2.5 * RES["null_sd_C_tree"]

# ---------------- Gate 2 (real mode: only for a pair that passed Gate 1; rehearsals: shuffled N6 results) ----------------
g6 = pd.read_csv(os.path.join(HERE, "n6_out", "n6_gate_trades_v1.csv")); g6["net"] = g6["result_c"] - 9.0
if MODE != "real": g6["net"] = np.random.default_rng(SEED + 9).permutation(g6["net"].to_numpy())   # rehearsals never touch real N6 results
g6["d"] = np.where(g6["action"] == 1, 1, -1)
g6["m5"] = (np.minimum(g6["tm"], 925) // 5) * 5; g6["ok"] = g6["tm"] >= 590
g6["fold"] = 0
for k, a, b in FOLDS: g6.loc[(g6["date"] >= a) & (g6["date"] <= b), "fold"] = k
kb = pd.read_csv(os.path.join(HERE, "blind_v1", "sealed", "key.csv"))
rev = {(20250407, 620), (20250404, 650), (20220615, 875), (20220504, 875), (20230207, 815), (20250409, 815), (20250407, 600), (20250409, 800),
       (20250407, 615), (20250408, 760), (20250408, 915), (20250409, 920)} | {(int(a), int(b)) for a, b in kb[["date", "tm"]].values}
g6["rev"] = [(int(a), int(b)) in rev for a, b in g6[["date", "tm"]].values]
assert len(g6) == 907 and int(g6["rev"].sum()) == 52 and set(g6["action"].unique()) == {1, 5}   # recheck N4; 1 = call, 5 = put
SD = np.sort(LC.data("SPY")["di"].unique()); BLK2 = {}                                        # Gate 2 blocks from all SPY data days (audit F4)
for e, (a, b) in ((1, (0, 20201222)), (2, (20220110, 99999999))):
    for i, d in enumerate(SD[(SD >= a) & (SD <= b)]): BLK2[int(d)] = (e, i // 5)
B2IDS = sorted(set(BLK2.values())); B2IX = {b: i for i, b in enumerate(B2IDS)}; B2ERA = np.array([b[0] for b in B2IDS])


def gate2(o, frac):
    sc = o.reindex(pd.MultiIndex.from_arrays([np.full(len(g6), "SPY"), g6["date"], g6["m5"]]))["score"].to_numpy()
    x = g6.assign(ps=np.where(g6["ok"], g6["d"] * sc, np.nan)); x["key"] = np.random.default_rng(SEED).random(len(x)); x["skip"] = False
    for f, g in x[np.isfinite(x["ps"])].groupby("fold"):
        q = g.sort_values(["ps", "key"]).index[: int(round(frac * len(g)))]; x.loc[q, "skip"] = True
    own = g6.copy(); own["key"] = x["key"]; own["skip"] = False
    for f, g in own.groupby("fold"):
        q = g.sort_values(["score_c", "key"]).index[: int(round(frac * len(g)))]; own.loc[q, "skip"] = True
    sk, kp = x[x["skip"]], x[~x["skip"]]
    def lt(a_, b_): return bool(a_["net"].mean() < b_["net"].mean()) if len(a_) and len(b_) else None
    e1, e2 = (x["date"] <= 20201222), (x["date"] >= 20220110)
    r = {"scored_share": float(np.isfinite(x["ps"]).mean()), "taken_share": float(len(kp) / len(x)), "value_per_opportunity": float(kp["net"].sum() / len(x)),
         "value_per_trade": float(kp["net"].mean()), "skipped_mean": float(sk["net"].mean()), "unfiltered_vpo": float(x["net"].mean()),
         "own_threshold_vpo": float(own.loc[~own["skip"], "net"].sum() / len(own)),
         "skip_lt_keep_E1": lt(sk[e1[sk.index]], kp[e1[kp.index]]), "skip_lt_keep_E2": lt(sk[e2[sk.index]], kp[e2[kp.index]]),
         "skip_lt_keep_unreviewed": lt(sk[~sk["rev"]], kp[~kp["rev"]])}
    bk = np.array([B2IX[BLK2[int(d)]] for d in x["date"]]); gi = x["skip"].to_numpy().astype(int)
    S = np.zeros((len(B2IDS), 2)); N = np.zeros_like(S); np.add.at(S, (bk, gi), x["net"].to_numpy()); np.add.at(N, (bk, gi), 1.0)
    rng = np.random.default_rng(SEED); ge = 0
    for _ in range(NB // 2000):
        C = np.zeros((2000, len(B2IDS)))
        for e in (1, 2):
            ix = np.where(B2ERA == e)[0]; C[:, ix] = rng.multinomial(len(ix), np.full(len(ix), 1.0 / len(ix)), size=2000)
        ss, nn = C @ S, C @ N; ok = (nn[:, 0] > 0) & (nn[:, 1] > 0)
        dd = np.where(ok, ss[:, 1] / np.where(ok, nn[:, 1], 1) - ss[:, 0] / np.where(ok, nn[:, 0], 1), 0.0); ge += int((dd >= 0).sum())
    r["p_skip_lt_keep"] = (1 + ge) / (NB + 1); return r


PAIRS = {"C-tree": ("B2", "B0"), "W-tree": ("B2", "B1"), "S-tree (gated)": ("B1", "B0"), "C-net": ("N2", RES.get("c_net_small", "B0"))}
G2R = {r for n_, pr in PAIRS.items() if RES.get("tests", {}).get(n_, {}).get("pass") is True for r in pr} if MODE == "real" else {"B0", "B1", "B2", "N0", "N2"}   # section 6: only after a Gate 1 pass
for rung in ("B0", "B1", "B2", "N0", "N2"):
    o = O[("folds", rung)]
    if o is None or rung not in G2R: continue
    RES.setdefault("gate2", {})[rung] = {str(f): gate2(o, f) for f in (0.10, 0.15, 0.25)}
for name, (big, small) in PAIRS.items():
    t = RES.get("tests", {}).get(name)
    if not t or "missing" in t or big not in RES.get("gate2", {}) or small not in RES["gate2"] or (MODE == "real" and t.get("pass") is not True): continue   # recheck N1
    r, rs = RES["gate2"][big]["0.15"], RES["gate2"][small]["0.15"]
    c = [r["skipped_mean"] < 0, r["p_skip_lt_keep"] < 0.05, r["value_per_opportunity"] > r["unfiltered_vpo"], r["value_per_opportunity"] > r["own_threshold_vpo"],
         r["value_per_opportunity"] > rs["value_per_opportunity"]] + [v is not False for v in (r["skip_lt_keep_E1"], r["skip_lt_keep_E2"], r["skip_lt_keep_unreviewed"])]   # empty E1 is vacuous
    t["gate2_conditions"] = c; t["gate2_pass"] = bool(all(c)) and r["scored_share"] >= 0.90; t["gate2_report_only"] = r["scored_share"] < 0.90
json.dump(RES, open(os.path.join(OUT, f"gates_{MODE}.json"), "w"), indent=1, default=str); print("LW_GATES_END")
