"""Stage 4 S1: single-stock options flow -> same-stock direction to the close (PREREG_STAGE4_S1_single-name-flow_v1.md, fixed before
running). Fast gate only. Model, weights and validation are P2's, unchanged; flow inputs are the audited L3f FlowState code on a renamed
extract (own stock -> "SPY" slot, SPY -> "QQQ" slot, QQQ -> "IWM" slot).
python -I stage4_S1_single_name_flow_v1.py <mm dir> <flow extract (<= 2023-12-31)> <S1 bar extract> <VIX daily csv> <out dir>
"""
import json
import math
import os
import sys
import time

import numpy as np
import pandas as pd

MM, FLOWX, BARS, VIXP, OUT = sys.argv[1:6]
sys.path.insert(0, MM)
from antigravity_replay.a100_run_stage2_minute import NYSE_EARLY_CLOSES  # noqa: E402
from antigravity_replay.a100_run_wave1 import build_k8_paths, calendar_year_cpcv_masks  # noqa: E402
import lightgbm as lgb  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402
from l3f_orderflow_v1 import FLOW_COLS, FlowState  # noqa: E402

np.seterr(all="ignore")
os.makedirs(OUT, exist_ok=True)
T0 = time.time()
P = lambda *a: print(*a, flush=True)  # noqa: E731
MAX_DATE = "2023-12-31"
YEARS = [str(y) for y in range(2016, 2024)]
ROWS_FULL, ROWS_EARLY = [599, 629, 689, 719, 779, 809, 869, 899], [599, 629, 689, 719]
COST_BP = 2.0
LEVEL = 0.9875  # Bonferroni over 4 heads
FLOW_NAMES = ["F_own_nf_15m", "F_own_nf_60m", "F_own_nf_sess", "F_own_np_15m", "F_own_np_60m", "F_own_np_sess", "F_own_pc_sess",
              "F_own_act_15m", "F_spy_np_15m", "F_spy_np_sess", "F_qqq_np_15m", "F_qqq_np_sess",
              "F_own_call_aggr_sess", "F_own_put_aggr_sess", "F_own_np_prevday", "F_own_pc_prevday"]
PRICE_NAMES = ["B_minutes_to_close", "gap_atr", "r_sess_atr", "r_15m_atr", "vwap_h", "R_range_pos", "rv_atr", "qqq_r_sess_atr", "vix_pct252_prev"]
INPUTS = FLOW_NAMES + PRICE_NAMES
assert len(INPUTS) == 25
FLOW_IDX = list(range(16)); PRICE_IDX = list(range(16, 25))
early = set(NYSE_EARLY_CLOSES)
SPLITS, _ = build_k8_paths()

FLRAW = pd.read_parquet(FLOWX)
assert FLRAW.date.max() <= MAX_DATE, "SEAL flow"
BR = pd.read_parquet(BARS)
assert BR.date.max() <= MAX_DATE, "SEAL bars"
VX = pd.read_csv(VIXP); VX["date"] = pd.to_datetime(VX.DATE).dt.strftime("%Y-%m-%d"); VX = VX[VX.date <= MAX_DATE].sort_values("date")
VX["pct252"] = VX.CLOSE.rolling(253, min_periods=253).apply(lambda a: (a[:-1] < a[-1]).mean() + 0.5 * (a[:-1] == a[-1]).mean(), raw=True)
vx_dates, vx_pct = VX.date.values, VX.pct252.values


def vix_prev(d):
    k = np.searchsorted(vx_dates, d) - 1  # last VIX date strictly before d
    return float(vx_pct[k]) if k >= 0 else np.nan


def panel(sym):
    g = BR[BR.symbol == sym]
    days = sorted(g.date.unique()); di = {d: i for i, d in enumerate(days)}
    A = {}
    for c in ("open", "high", "low", "close", "volume"):
        M = np.full((len(days), 390), np.nan); M[g.date.map(di).values, g.minute.values - 570] = g[c].values; A[c] = M
    nb = np.isfinite(A["close"]).sum(1)
    Cf = pd.DataFrame(A["close"]).ffill(axis=1).values  # last close at or before each minute
    dh, dl = np.nanmax(A["high"], 1), np.nanmin(A["low"], 1)
    last_c = np.array([row[np.isfinite(row)][-1] if np.isfinite(row).any() else np.nan for row in A["close"]])
    first_o = np.array([row[np.isfinite(row)][0] if np.isfinite(row).any() else np.nan for row in A["open"]])
    pc = np.r_[np.nan, last_c[:-1]]
    tr = np.maximum.reduce([dh - dl, np.abs(dh - pc), np.abs(dl - pc)]) / pc * 1e4
    atr = pd.Series(tr).shift(1).rolling(20, min_periods=20).mean().values  # prior 20 sessions only
    return dict(days=days, di=di, A=A, nb=nb, Cf=Cf, atr=atr, pc=pc, o930=first_o)


QQ = panel("QQQ")
RES, OUTROWS = {}, {}
for STOCK in ("AAPL", "TSLA"):
    S = panel(STOCK)
    FLs = FLRAW[FLRAW.symbol.isin([STOCK, "SPY", "QQQ"])].copy()
    FLs["symbol"] = FLs.symbol.map({STOCK: "SPY", "SPY": "QQQ", "QQQ": "IWM"})
    FS = FlowState(FLs, max_date=MAX_DATE)
    fdays = set(FS.days)
    recs = []
    for d in S["days"]:
        i = S["di"][d]
        if d < "2016-01-01" or S["nb"][i] < 300 or d not in fdays or d not in QQ["di"]:
            continue
        ec = d in early; flat = 777 if ec else 957; close_min = 780 if ec else 960
        O, Cf = S["A"]["open"][i], S["Cf"][i]
        for m in (ROWS_EARLY if ec else ROWS_FULL):
            ent, ex = O[m + 1 - 570], O[flat + 1 - 570]
            if not (np.isfinite(ent) and np.isfinite(ex)) or not np.isfinite(Cf[m - 570]):
                continue
            recs.append(dict(date=d, day_i=i, minute=m, ent=ent, ex=ex, close_min=close_min))
    E = pd.DataFrame(recs)
    n = len(E); dates = E.date.values; mins = E.minute.values; dix = E.day_i.values
    lng = (E.ex.values - E.ent.values) / E.ent.values - COST_BP * 1e-4
    sht = (E.ent.values - E.ex.values) / E.ent.values - COST_BP * 1e-4
    # ---- price context
    atr_bp = S["atr"][dix]; af = atr_bp * 1e-4
    af_safe = np.where(np.isfinite(af) & (af > 1e-8), af, np.nanmedian(af))
    cm = np.array([S["Cf"][i][m - 570] for i, m in zip(dix, mins)])
    c15 = np.array([S["Cf"][i][m - 15 - 570] for i, m in zip(dix, mins)])
    o930 = S["o930"][dix]
    X = {}
    X["B_minutes_to_close"] = (E.close_min.values - (mins + 1)).astype(float)
    X["gap_atr"] = ((o930 / S["pc"][dix] - 1) * 1e4) / atr_bp
    X["r_sess_atr"] = np.clip((cm / o930 - 1) / (af_safe * np.sqrt((mins - 569.0) / 390.0)), -4, 4)
    X["r_15m_atr"] = np.clip((cm / c15 - 1) / (af_safe * math.sqrt(15 / 390)), -4, 4)
    vw, rpos, rv = np.full(n, np.nan), np.full(n, np.nan), np.full(n, np.nan)
    for k, (i, m) in enumerate(zip(dix, mins)):
        j = m - 570 + 1
        h, l, c, v = S["A"]["high"][i][:j], S["A"]["low"][i][:j], S["A"]["close"][i][:j], S["A"]["volume"][i][:j]
        ok = np.isfinite(h) & np.isfinite(l) & np.isfinite(c) & np.isfinite(v)
        if ok.sum() > 5 and v[ok].sum() > 0:
            vw[k] = np.sum((h[ok] + l[ok] + c[ok]) / 3 * v[ok]) / v[ok].sum()
        hi, lo = np.nanmax(h), np.nanmin(l)
        rpos[k] = (cm[k] - lo) / (hi - lo) if hi > lo else 0.5
        cf = S["Cf"][i][max(0, j - 61):j]
        lr = np.diff(np.log(cf)); lr = lr[np.isfinite(lr)]
        rv[k] = np.std(lr) * math.sqrt(390) * 1e4 if len(lr) >= 20 else np.nan
    X["vwap_h"] = (1e4 * (cm - vw) / cm) / (atr_bp * math.sqrt(60 / 390))
    X["R_range_pos"] = rpos
    X["rv_atr"] = rv / atr_bp
    qi = np.array([QQ["di"][d] for d in dates])
    qaf = QQ["atr"][qi] * 1e-4; qaf = np.where(np.isfinite(qaf) & (qaf > 1e-8), qaf, np.nanmedian(qaf))
    qcm = np.array([QQ["Cf"][i][m - 570] for i, m in zip(qi, mins)])
    X["qqq_r_sess_atr"] = np.clip((qcm / QQ["o930"][qi] - 1) / (qaf * np.sqrt((mins - 569.0) / 390.0)), -4, 4)
    X["vix_pct252_prev"] = np.array([vix_prev(d) for d in dates])
    # ---- own flow (audited L3f code on the renamed extract) + decomposed inputs (P2 code)
    FLW = FS.feats(dates, mins - 570)
    ren = dict(zip(FLOW_COLS, ["F_own_nf_15m", "F_own_nf_60m", "F_own_nf_sess", "F_own_np_15m", "F_own_np_60m", "F_own_np_sess",
                               "F_own_pc_sess", "F_own_act_15m", "F_spy_np_15m", "F_spy_np_sess", "F_qqq_np_15m", "F_qqq_np_sess"]))
    for c in FLOW_COLS:
        X[ren[c]] = FLW[:, FLOW_COLS.index(c)]
    FL = FLs[(FLs["mod"] >= 570) & (FLs["mod"] <= 970) & ((FLs["mod"] - 570) % 5 == 0)].copy()
    FL["k"] = ((FL["mod"] - 570) // 5).astype(int)
    DAYS, DI = FS.days, FS.fdi
    g = FL[FL.symbol == "SPY"]  # the own stock
    have = np.zeros(len(DAYS), bool); have[[DI[d] for d in g.date.unique()]] = True
    CS = {}
    for q, col in {"cap": "call_ask_premium", "cbp": "call_bid_premium", "cp": "call_premium", "pap": "put_ask_premium",
                   "pbp": "put_bid_premium", "pp": "put_premium", "cv": "call_volume", "pv": "put_volume"}.items():
        Mq = np.zeros((len(DAYS), 81)); Mq[g.date.map(DI).values, g.k.values] = g[col].fillna(0.0).values
        C = np.concatenate([np.zeros((len(DAYS), 1)), np.cumsum(Mq, axis=1)], axis=1); C[~have] = np.nan; CS[q] = C
    fdi = np.array([DI.get(d, -1) for d in dates]); okd = fdi >= 0; fds = np.where(okd, fdi, 0)
    nb5 = np.clip((mins - 570 + 1) // 5, 0, 81)
    ws = lambda q: np.where(okd, CS[q][fds, nb5], np.nan)  # noqa: E731  session so far

    def ratio(num, den):
        return np.where(np.isfinite(den), np.where(den > 0, num / np.where(den > 0, den, 1.0), 0.0), np.nan)

    X["F_own_call_aggr_sess"] = ratio(ws("cap") - ws("cbp"), ws("cp"))
    X["F_own_put_aggr_sess"] = ratio(ws("pap") - ws("pbp"), ws("pp"))
    chk = ratio(ws("cap") - ws("cbp") - (ws("pap") - ws("pbp")), ws("cp") + ws("pp"))
    assert np.nanmax(np.abs(chk - X["F_own_np_sess"])) < 1e-9, "decomposed flow does not reproduce L3f"
    okp = okd & (fdi > 0); dp = np.where(okp, fdi - 1, 0)
    full = lambda q: np.where(okp, CS[q][dp, 81], np.nan)  # noqa: E731
    X["F_own_np_prevday"] = ratio(full("cap") - full("cbp") - (full("pap") - full("pbp")), full("cp") + full("pp"))
    X["F_own_pc_prevday"] = np.log((full("pv") + 1.0) / (full("cv") + 1.0))
    XA = np.column_stack([X[c] for c in INPUTS])
    miss = {c: round(float(np.isnan(X[c]).mean()), 4) for c in INPUTS}
    P(f"{STOCK}: {n:,} rows, {len(np.unique(dates))} days; missing {miss} ({time.time() - T0:.0f}s)")
    # SHUFFLE control: flow inputs permuted across days within (year, minute)
    rng = np.random.default_rng(11); XS = XA.copy(); yrs = np.array([d[:4] for d in dates])
    for (yy, mm), idx in pd.DataFrame(dict(y=yrs, m=mins)).groupby(["y", "m"]).indices.items():
        XS[np.ix_(idx, FLOW_IDX)] = XA[np.ix_(rng.permutation(idx), FLOW_IDX)]
    year_bounds = {yi: (int(dix[yrs == y].min()), int(dix[yrs == y].max())) for yi, y in enumerate(YEARS)}

    def robust(Xtr, Xte):
        med = np.nanmedian(Xtr, axis=0); q75, q25 = np.nanpercentile(Xtr, 75, axis=0), np.nanpercentile(Xtr, 25, axis=0)
        iqr = np.where((q75 - q25) > 1e-12, q75 - q25, 1.0); med = np.where(np.isfinite(med), med, 0.0)
        z = lambda M_: np.nan_to_num(np.clip((M_ - med) / iqr, -4, 4), nan=0.0)  # noqa: E731
        return z(Xtr), z(Xte)

    def fit_predict(Ztr, ytr, wtr, Zte, seed, fidx=None):
        lr = LogisticRegression(C=0.005, max_iter=2000).fit(Ztr, ytr, sample_weight=wtr)
        gb = lgb.LGBMClassifier(max_depth=2, num_leaves=4, min_child_samples=150, n_estimators=100, learning_rate=0.03, subsample=0.8,
                                subsample_freq=1, colsample_bytree=0.8, reg_lambda=25.0, random_state=seed, verbose=-1)
        gb.fit(Ztr, ytr, sample_weight=wtr)
        p = 0.5 * (lr.predict_proba(Zte)[:, 1] + gb.predict_proba(Zte)[:, 1])
        if fidx is None:
            return p, None
        c_lr = np.abs(Zte * lr.coef_[0]); c_gb = np.abs(gb.booster_.predict(Zte, pred_contrib=True)[:, :-1])
        return p, dict(lr=float(c_lr[:, fidx].sum(1).mean() / max(c_lr.sum(1).mean(), 1e-12)),
                       gb=float(c_gb[:, fidx].sum(1).mean() / max(c_gb.sum(1).mean(), 1e-12)))

    def train_weights(net, y, mm_, af_):
        af_ = np.where(np.isfinite(af_) & (af_ > 1e-8), af_, np.nanmedian(af_))
        w = np.minimum(np.abs(net) / af_, 3.0)
        w = np.where(np.isfinite(w) & (w > 0), w, np.nanmedian(w[np.isfinite(w) & (w > 0)]))
        nn = len(w)
        for _ in range(20):
            for m_ in np.unique(mm_):
                k = mm_ == m_; w[k] *= (nn / len(np.unique(mm_))) / w[k].sum()
            for c in (0, 1):
                k = y == c; w[k] *= (nn / 2.0) / w[k].sum()
        return w * nn / w.sum()

    ud, inv = np.unique(dates, return_inverse=True)
    order = np.argsort(inv, kind="stable"); st = np.searchsorted(inv[order], np.arange(len(ud))); en = np.r_[st[1:], len(inv)]
    BOOT = [np.concatenate([order[st[k]:en[k]] for k in r]) for r in np.random.default_rng(7).integers(0, len(ud), (2000, len(ud)))]

    def judge(y, p, p_ref=None):
        auc = roc_auc_score(y, p); b, bd = [], []
        for idx in BOOT:
            if len(np.unique(y[idx])) == 2:
                a = roc_auc_score(y[idx], p[idx]); b.append(a)
                if p_ref is not None:
                    bd.append(a - roc_auc_score(y[idx], p_ref[idx]))
        q = [100 * (1 - LEVEL) / 2, 100 * (1 + LEVEL) / 2]
        per = {k: round(float(roc_auc_score(y[yrs == k], p[yrs == k])), 4) for k in YEARS}
        r = dict(auc_oos=round(float(auc), 4), ci=[round(float(v), 4) for v in np.percentile(b, q)], ci_level=LEVEL,
                 years_above_half=int(sum(v > 0.5 for v in per.values())), auc_by_year=per,
                 auc_by_minute={int(m_): round(float(roc_auc_score(y[mins == m_], p[mins == m_])), 4) for m_ in np.unique(mins)})
        if p_ref is not None:
            r["delta_vs_price"] = round(float(auc - roc_auc_score(y, p_ref)), 4)
            r["delta_ci"] = [round(float(v), 4) for v in np.percentile(bd, q)]
        return r

    RES[STOCK] = {}
    for head, net in (("long", lng), ("short", sht)):
        y = (net > 0).astype(int); out = {}
        for var, XX, cols in (("PRICE", XA, PRICE_IDX), ("FLOW", XA, list(range(25))), ("SHUFFLE", XS, list(range(25)))):
            preds = np.full((n, len(SPLITS)), np.nan); shares = []
            for s_i, sp in enumerate(SPLITS):
                tr, te, _ = calendar_year_cpcv_masks(yrs, dix, dix, sp, year_bounds)
                tri, tei = np.where(tr)[0], np.where(te)[0]
                Ztr, Zte = robust(XX[np.ix_(tri, cols)], XX[np.ix_(tei, cols)])
                w = train_weights(net[tri], y[tri], mins[tri], af[tri])
                fidx = [cols.index(j) for j in FLOW_IDX] if var != "PRICE" else None
                preds[tei, s_i], sh = fit_predict(Ztr, y[tri], w, Zte, 42 + s_i, fidx)
                if sh:
                    shares.append(sh)
            assert (np.isfinite(preds).sum(1) == 7).all()
            out[var] = np.nanmean(preds, axis=1)
            if var == "FLOW":
                Zall, _ = robust(XA, XA)
                p_in = fit_predict(Zall, y, train_weights(net, y, mins, af), Zall, 42)[0]
                fshare = dict(lr=round(float(np.mean([s["lr"] for s in shares])), 3), gb=round(float(np.mean([s["gb"] for s in shares])), 3))
        rP, rF, rS = judge(y, out["PRICE"]), judge(y, out["FLOW"], out["PRICE"]), judge(y, out["SHUFFLE"], out["PRICE"])
        rF["auc_in_sample"] = round(float(roc_auc_score(y, p_in)), 4); rF["is_oos_gap"] = round(rF["auc_in_sample"] - rF["auc_oos"], 4)
        dec = pd.Series(y).groupby(pd.qcut(pd.Series(out["FLOW"]).rank(method="first"), 10, labels=False)).mean()
        rF.update(n=n, base_rate=round(float(y.mean()), 4), top10_win=round(float(dec.iloc[-1]), 4), bottom10_win=round(float(dec.iloc[0]), 4),
                  flow_share=fshare)
        rF["PASS"] = bool(rF["auc_oos"] >= 0.60 and rF["ci"][0] > 0.5 and rF["years_above_half"] >= 7 and rF["is_oos_gap"] <= 0.05
                          and rF["delta_ci"][0] > 0)
        RES[STOCK][head] = dict(FLOW=rF, PRICE=rP, SHUFFLE_control=rS)
        P(f"{STOCK} {head}: FLOW {rF['auc_oos']} {rF['ci']} ({rF['years_above_half']}/8, gap {rF['is_oos_gap']}) | PRICE {rP['auc_oos']} | "
          f"Delta {rF['delta_vs_price']} {rF['delta_ci']} | SHUFFLE {rS['auc_oos']} | top10 {rF['top10_win']} vs base {rF['base_rate']} | "
          f"flow share {fshare} | PASS {rF['PASS']} ({time.time() - T0:.0f}s)")
        P(f"   by year {rF['auc_by_year']}\n   by minute {rF['auc_by_minute']}")
        pd.DataFrame(dict(date=dates, minute=mins, y=y, net=net, p_flow=out["FLOW"], p_price=out["PRICE"], p_shuffle=out["SHUFFLE"])).to_parquet(
            os.path.join(OUT, f"S1_{STOCK}_{head}_oos_v1.parquet"))
json.dump(dict(prereg="PREREG_STAGE4_S1_single-name-flow_v1.md", results=RES, ledger="428,619 -> 428,627", elapsed_s=round(time.time() - T0, 1)),
          open(os.path.join(OUT, "S1_summary_v1.json"), "w"), indent=1)
P(f"done in {time.time() - T0:.0f}s")
