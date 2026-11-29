"""Part B quantitative experiments:
1) Learning curve on 120 Replay Desk calls (n=30,60,90,120; 3-class & 2-class; bias-variance & active-vs-random simulation).
2) Labels vs Inputs ablation (62 baseline vs compact/PCA vs multi-candle structure/retest/wick/VWAP features from clean SPY; linear vs RBF/kNN; human-noise ceiling).
3) Option-P&L sample-size power calculation (normal + empirical bootstrap using real option return distribution, sd~51-57%).
Read-only on existing data; strictly clean SPY (hf_spy_stock_1m_clean.parquet), zero look-ahead.
"""
import os, json, math
import numpy as np
import pandas as pd

AN = r"D:\0dte\ibkr_analysis\anatomy"
IB = r"D:\0dte\ibkr_analysis"
CLEAN_SPY = r"D:\0dte\market_data\hf_spy_stock_1m_clean.parquet"


def fit_pred_softmax(Xtr, ytr, Xte, lam=1.0, K=3, it=400, lr=0.1):
    mu = Xtr.mean(0)
    sd = Xtr.std(0) + 1e-9
    Ztr = (Xtr - mu) / sd
    Zte = (Xte - mu) / sd
    W = np.zeros((Ztr.shape[1], K))
    b = np.zeros(K)
    Y = np.eye(K)[ytr]
    n = len(ytr)
    for _ in range(it):
        L = Ztr @ W + b
        L -= L.max(1, keepdims=True)
        P = np.exp(L)
        P /= P.sum(1, keepdims=True)
        W -= lr * (Ztr.T @ (P - Y) / n + lam * W)
        b -= lr * (P - Y).mean(0)
    Lte = Zte @ W + b
    Lte -= Lte.max(1, keepdims=True)
    Pte = np.exp(Lte)
    Pte /= Pte.sum(1, keepdims=True)
    Ltr = Ztr @ W + b
    tr_acc = (Ltr.argmax(1) == ytr).mean()
    return Pte, tr_acc


def loo_accuracy(X, y, lam=1.0, K=3):
    preds = np.empty(len(y), dtype=int)
    tr_accs = []
    for i in range(len(y)):
        m = np.ones(len(y), dtype=bool)
        m[i] = False
        Pte, ta = fit_pred_softmax(X[m], y[m], X[i:i + 1], lam=lam, K=K, it=400, lr=0.1)
        preds[i] = Pte.argmax(1)[0]
        tr_accs.append(ta)
    return (preds == y).mean(), float(np.mean(tr_accs)), preds


def stratified_sample_idx(y, n, rng):
    idx = []
    classes, counts = np.unique(y, return_counts=True)
    quotas = np.floor(counts / len(y) * n).astype(int)
    # ensure at least 1 per class
    quotas = np.maximum(quotas, 1)
    while quotas.sum() < n:
        rem = (counts / len(y) * n) - quotas
        quotas[np.argmax(rem)] += 1
    while quotas.sum() > n:
        quotas[np.argmax(quotas)] -= 1
    for c, q in zip(classes, quotas):
        pool = np.where(y == c)[0]
        idx.extend(rng.choice(pool, size=min(q, len(pool)), replace=False).tolist())
    return np.array(idx, dtype=int)


def run_learning_curve(F):
    print("================ PART B1: LEARNING CURVE & ACTIVE-VS-RANDOM ================")
    fcols = [c for c in F.columns if c not in ("y", "id")]
    X = F[fcols].to_numpy(float)
    y = F["y"].to_numpy(int)  # 0=buy, 1=sell, 2=hold

    for lam in (0.2, 1.0, 3.0):
        print(f"\n3-class learning curve (62 feats, L2={lam}):")
        rng = np.random.default_rng(42)
        ns = [30, 60, 90, 120]
        means, sds, tr_means = [], [], []
        for n in ns:
            if n == len(y):
                acc, ta, preds = loo_accuracy(X, y, lam=lam, K=3)
                means.append(acc); sds.append(0.0); tr_means.append(ta)
                if lam == 1.0:
                    cm = pd.crosstab(pd.Series(y, name="true"), pd.Series(preds, name="pred"))
                    print(f"  n={n:3d} (exact LOO): acc={acc:.1%} (train={ta:.1%})")
                    print("  3-class confusion matrix (0=buy,1=hold,2=sell) at L2=1.0:")
                    for line in str(cm).splitlines():
                        print("    " + line)
                else:
                    print(f"  n={n:3d} (exact LOO): acc={acc:.1%} (train={ta:.1%})")
            else:
                accs, tas = [], []
                for _ in range(50):
                    idx = stratified_sample_idx(y, n, rng)
                    te = np.setdiff1d(np.arange(len(y)), idx)
                    Pte, ta = fit_pred_softmax(X[idx], y[idx], X[te], lam=lam, K=3, it=400, lr=0.1)
                    accs.append((Pte.argmax(1) == y[te]).mean()); tas.append(ta)
                means.append(float(np.mean(accs))); sds.append(float(np.std(accs))); tr_means.append(float(np.mean(tas)))
                print(f"  n={n:3d} (50-split OOS): acc={np.mean(accs):.1%} +/- {np.std(accs):.1%} (train={np.mean(tas):.1%})")
        # Fit simple log-linear extrapolation: acc(n) = a + b * log(n)
        lx = np.log(np.array(ns, float))
        b, a = np.polyfit(lx, np.array(means), 1)
        n75 = np.exp((0.75 - a) / b) if b > 1e-4 else np.inf
        # Fit asymptotic power law: acc(n) = c - d / sqrt(n)
        inv_s = 1.0 / np.sqrt(np.array(ns, float))
        slope_s, c_inf = np.polyfit(inv_s, np.array(means), 1)
        n75_pow = (slope_s / (0.75 - c_inf)) ** 2 if (c_inf > 0.75 and slope_s < 0) else np.inf
        print(f"  Extrapolation (L2={lam}): log-linear slope={b:+.3f}/ln(n) -> n@75%={n75:,.0f} | 1/sqrt(n) asymptote={c_inf:.1%} (n@75%={n75_pow:,.0f})")

    # 2-class Buy vs Sell learning curve (n=98; encoding in CSV: 0=buy, 1=hold, 2=sell)
    bs = y != 1
    X2, y2 = X[bs], (y[bs] == 2).astype(int)  # 0=buy, 1=sell
    print(f"\n2-class (Buy vs Sell, n={len(y2)}) learning curve (62 feats, L2=0.2 & 1.0):")
    for lam2 in (0.2, 1.0):
        rng = np.random.default_rng(43)
        ns2 = [30, 50, 75, len(y2)]
        m2 = []
        for n in ns2:
            if n == len(y2):
                acc, ta, _ = loo_accuracy(X2, y2, lam=lam2, K=2)
                m2.append(acc)
                print(f"  L2={lam2} n={n:3d} (exact LOO): acc={acc:.1%} (train={ta:.1%})")
            else:
                accs, tas = [], []
                for _ in range(50):
                    idx = stratified_sample_idx(y2, n, rng)
                    te = np.setdiff1d(np.arange(len(y2)), idx)
                    Pte, ta = fit_pred_softmax(X2[idx], y2[idx], X2[te], lam=lam2, K=2, it=400, lr=0.1)
                    accs.append((Pte.argmax(1) == y2[te]).mean()); tas.append(ta)
                m2.append(float(np.mean(accs)))
                print(f"  L2={lam2} n={n:3d} (50-split OOS): acc={np.mean(accs):.1%} +/- {np.std(accs):.1%} (train={np.mean(tas):.1%})")
        b2, a2 = np.polyfit(np.log(np.array(ns2, float)), np.array(m2), 1)
        n75_2 = np.exp((0.75 - a2) / b2) if b2 > 1e-4 else np.inf
        _, c_inf2 = np.polyfit(1.0 / np.sqrt(np.array(ns2, float)), np.array(m2), 1)
        print(f"  2-class L2={lam2} extrapolation: log-linear n@75%={n75_2:,.0f} | 1/sqrt(n) asymptote={c_inf2:.1%}")

    # Empirical Active Learning (margin uncertainty sampling) vs Random Sampling simulation on the 120 moments
    print("\nEmpirical Active Learning (smallest-margin query) vs Random on 120 calls (50 splits, 30 held-out test, start=20):")
    rng = np.random.default_rng(44)
    checkpoints = [20, 35, 50, 65, 80, 90]
    res_rand = {k: [] for k in checkpoints}
    res_act = {k: [] for k in checkpoints}
    for _ in range(50):
        test_idx = stratified_sample_idx(y, 30, rng)
        pool_all = np.setdiff1d(np.arange(len(y)), test_idx)
        seed_rel = stratified_sample_idx(y[pool_all], 20, rng)
        seed_idx = pool_all[seed_rel]
        rem_idx = np.setdiff1d(pool_all, seed_idx)
        # Random trajectory
        perm = rng.permutation(rem_idx)
        for k in checkpoints:
            tr_i = np.concatenate([seed_idx, perm[:k - 20]])
            Pte, _ = fit_pred_softmax(X[tr_i], y[tr_i], X[test_idx], lam=1.0, K=3, it=300)
            res_rand[k].append((Pte.argmax(1) == y[test_idx]).mean())
        # Active trajectory (batch of 5 smallest top1-top2 margin)
        tr_a = seed_idx.copy()
        rem_a = rem_idx.copy()
        for k in checkpoints:
            while len(tr_a) < k:
                Ppool, _ = fit_pred_softmax(X[tr_a], y[tr_a], X[rem_a], lam=1.0, K=3, it=250)
                ps = np.sort(Ppool, axis=1)
                margin = ps[:, -1] - ps[:, -2]
                pick = np.argsort(margin)[:min(5, k - len(tr_a))]
                tr_a = np.concatenate([tr_a, rem_a[pick]])
                rem_a = np.delete(rem_a, pick)
            Pte, _ = fit_pred_softmax(X[tr_a], y[tr_a], X[test_idx], lam=1.0, K=3, it=300)
            res_act[k].append((Pte.argmax(1) == y[test_idx]).mean())
    for k in checkpoints:
        print(f"  labeled={k:2d}: Random={np.mean(res_rand[k]):.1%} | Active(margin)={np.mean(res_act[k]):.1%} | diff={np.mean(res_act[k])-np.mean(res_rand[k]):+.1%}")


def run_inputs_vs_labels(F):
    print("\n================ PART B2: LABELS vs INPUT REPRESENTATION ABLATION ================")
    fcols = [c for c in F.columns if c not in ("y", "id")]
    X62 = F[fcols].to_numpy(float)
    y = F["y"].to_numpy(int)  # 0=buy, 1=hold, 2=sell
    bs = y != 1
    y2 = (y[bs] == 2).astype(int)

    # 1. Dimensionality / non-linearity checks on existing 62 features
    # PCA inside LOO (zero leakage!)
    for d in (6, 10, 16):
        preds = np.empty(len(y), dtype=int)
        for i in range(len(y)):
            m = np.ones(len(y), dtype=bool); m[i] = False
            mu = X62[m].mean(0); sd = X62[m].std(0) + 1e-9
            Ztr = (X62[m] - mu) / sd; Zte = (X62[i:i + 1] - mu) / sd
            U, S, Vt = np.linalg.svd(Ztr, full_matrices=False)
            Pte, _ = fit_pred_softmax(Ztr @ Vt[:d].T, y[m], Zte @ Vt[:d].T, lam=0.5, K=3, it=350)
            preds[i] = Pte.argmax(1)[0]
        print(f"  Baseline 62 + LOO-PCA(d={d:2d}, L2=0.5): 3-class LOO={(preds==y).mean():.1%}")

    # k-NN and RBF kernel ridge (non-linear check on 62 feats)
    mu0, sd0 = X62.mean(0), X62.std(0) + 1e-9
    for k in (5, 9, 15):
        preds = np.empty(len(y), dtype=int)
        for i in range(len(y)):
            m = np.ones(len(y), dtype=bool); m[i] = False
            mu = X62[m].mean(0); sd = X62[m].std(0) + 1e-9
            Ztr = (X62[m] - mu) / sd; z = (X62[i] - mu) / sd
            dist = np.sqrt(((Ztr - z) ** 2).sum(1))
            nn = np.argsort(dist)[:k]
            w = 1.0 / (dist[nn] + 1e-3)
            scores = np.array([w[y[m][nn] == c].sum() for c in range(3)])
            preds[i] = scores.argmax()
        print(f"  Non-linear k-NN (k={k:2d}, 62 feats): 3-class LOO={(preds==y).mean():.1%}")

    # RBF kernel ridge (non-linear)
    for gamma in (0.005, 0.015, 0.05):
        preds = np.empty(len(y), dtype=int)
        for i in range(len(y)):
            m = np.ones(len(y), dtype=bool); m[i] = False
            mu = X62[m].mean(0); sd = X62[m].std(0) + 1e-9
            Ztr = (X62[m] - mu) / sd; z = (X62[i:i + 1] - mu) / sd
            D2 = ((Ztr[:, None, :] - Ztr[None, :, :]) ** 2).sum(2)
            Kmat = np.exp(-gamma * D2) + 0.5 * np.eye(len(Ztr))
            alpha = np.linalg.solve(Kmat, np.eye(3)[y[m]])
            kvec = np.exp(-gamma * ((Ztr - z) ** 2).sum(1))
            preds[i] = (kvec @ alpha).argmax()
        print(f"  Non-linear RBF Kernel Ridge (gamma={gamma:.3f}, 62 feats): 3-class LOO={(preds==y).mean():.1%}")

    # Nearest-neighbor human consistency diagnostic (how often do closest feature pairs share the owner's call?)
    Zall = (X62 - mu0) / sd0
    Dmat = np.sqrt(((Zall[:, None, :] - Zall[None, :, :]) ** 2).sum(2))
    np.fill_diagonal(Dmat, np.inf)
    nn1 = Dmat.argmin(1)
    nn_dist = Dmat[np.arange(len(y)), nn1]
    q25 = np.quantile(nn_dist, 0.25)
    close_agree = (y[nn1[nn_dist <= q25]] == y[nn_dist <= q25]).mean()
    all_agree = (y[nn1] == y).mean()
    print(f"  1-NN label agreement in 62-feat space: all={all_agree:.1%} | closest 25% pairs={close_agree:.1%} (random baseline={sum((np.bincount(y)/len(y))**2):.1%})")

    # 2. Extract multi-candle SEQUENCE / STRUCTURE features from clean SPY 1m (strictly <= t, zero look-ahead)
    Kkey = json.load(open(os.path.join(IB, "paper_bots", "replay_desk_key_v1.json")))
    h = pd.read_parquet(CLEAN_SPY)
    ny = h.ts.dt.tz_convert("America/New_York")
    S = pd.DataFrame(dict(
        date=ny.dt.strftime("%Y-%m-%d"),
        m=ny.dt.hour * 60 + ny.dt.minute,
        o=h.open.values, h=h.high.values, l=h.low.values, c=h.close.values,
        v=h.volume.values if "volume" in h.columns else np.ones(len(h))
    ))
    S = S[(S.m >= 570) & (S.m < 960)].sort_values(["date", "m"]).reset_index(drop=True)
    by_day = {d: g.reset_index(drop=True) for d, g in S.groupby("date")}

    def agg_tf(df, w):
        if w == 1:
            return df[["m", "o", "h", "l", "c"]].copy()
        b = (df.m - 570) // w
        g = df.assign(b=b).groupby("b", sort=True)
        out = pd.DataFrame(dict(m=570 + w * g.b.first(), o=g.o.first(), h=g.h.max(), l=g.l.min(), c=g.c.last()))
        return out.reset_index(drop=True)

    seq_rows = []
    valid_mask = []
    for mid in F["id"]:
        info = Kkey[mid]
        d = info["date"]
        t = int(info["t"]) if "t" in info else int(info["minute"])
        gday = by_day.get(d)
        if gday is None:
            seq_rows.append([np.nan] * 26); valid_mask.append(False); continue
        # Strictly finished 1m candles with end <= t (start m < t)
        sub = gday[gday.m < t]
        if len(sub) < 20:
            # include previous day for early-morning moments
            dates_sorted = sorted(by_day.keys())
            pos = dates_sorted.index(d)
            prev = by_day[dates_sorted[pos - 1]] if pos > 0 else gday.iloc[:0]
            sub_ext = pd.concat([prev, sub], ignore_index=True)
        else:
            sub_ext = sub
        feats = []
        # VWAP distance & slope on current day
        if len(sub) >= 5:
            tp = (sub.h.values + sub.l.values + sub.c.values) / 3.0
            vol = np.maximum(sub.v.values, 1.0)
            vwap = np.cumsum(tp * vol) / np.cumsum(vol)
            atr10 = np.mean(np.maximum(sub.h.values[-10:] - sub.l.values[-10:], 1e-6))
            feats.append((sub.c.values[-1] - vwap[-1]) / max(atr10, 1e-6))
            feats.append((vwap[-1] - vwap[-min(10, len(vwap))]) / max(atr10, 1e-6))
            # Position in today's range (high/low breakout or retest proximity)
            dhi, dlo = sub.h.max(), sub.l.min()
            drg = max(dhi - dlo, 1e-6)
            feats.append((sub.c.values[-1] - dlo) / drg)
            feats.append((dhi - sub.c.values[-1]) / max(atr10, 1e-6))
            feats.append((sub.c.values[-1] - dlo) / max(atr10, 1e-6))
            # Opening range (first 15m) breakout position
            or15 = sub[sub.m < 585]
            if len(or15) > 0:
                feats.append((sub.c.values[-1] - or15.h.max()) / max(atr10, 1e-6))
                feats.append((sub.c.values[-1] - or15.l.min()) / max(atr10, 1e-6))
            else:
                feats.extend([0.0, 0.0])
        else:
            feats.extend([0.0] * 7)

        # Multi-candle sequence shape on 1m, 5m, 15m (strictly finished bars)
        for w in (1, 5, 15):
            # Take last 2 days + today up to t so 5m/15m always have >= 15 bars
            dates_sorted = sorted(by_day.keys())
            pos = dates_sorted.index(d)
            chunks = []
            for p_idx in range(max(0, pos - 2), pos):
                chunks.append(agg_tf(by_day[dates_sorted[p_idx]], w))
            # Only finished bars of today: end = m + w <= t
            sub_fin = gday[gday.m < t]
            if len(sub_fin) > 0:
                td_bars = agg_tf(sub_fin, w)
                td_bars = td_bars[td_bars.m + w <= t]
                chunks.append(td_bars)
            B = pd.concat(chunks, ignore_index=True)
            B = B.tail(20)
            hi, lo, o, c = B.h.values, B.l.values, B.o.values, B.c.values
            rg = np.maximum(hi - lo, 1e-6)
            # 1) HH/HL minus LH/LL net structure over last 5 bars
            hh = np.sum(np.diff(hi[-6:]) > 0)
            hl = np.sum(np.diff(lo[-6:]) > 0)
            lh = np.sum(np.diff(hi[-6:]) < 0)
            ll = np.sum(np.diff(lo[-6:]) < 0)
            feats.append((hh + hl - lh - ll) / 10.0)
            # 2) Range compression: mean range last 3 / mean range prior 10
            feats.append(np.mean(rg[-3:]) / max(np.mean(rg[-13:-3]), 1e-6))
            # 3) Wick rejection asymmetry over last 3 bars: (lower_wick - upper_wick)/range
            lw = (np.minimum(o[-3:], c[-3:]) - lo[-3:]) / rg[-3:]
            uw = (hi[-3:] - np.maximum(o[-3:], c[-3:])) / rg[-3:]
            feats.append(float(np.mean(lw - uw)))
            # 4) Net body momentum last 3 bars
            feats.append(float(np.mean((c[-3:] - o[-3:]) / rg[-3:])))
            # 5) Position in 20-bar channel (breakout / retest level)
            h20, l20 = hi.max(), lo.min()
            feats.append((c[-1] - l20) / max(h20 - l20, 1e-6))
            # 6) Pullback depth from 10-bar extreme
            h10, l10 = hi[-10:].max(), lo[-10:].min()
            feats.append(((c[-1] - l10) - (h10 - c[-1])) / max(h10 - l10, 1e-6))
        seq_rows.append(feats)
        valid_mask.append(True)

    Xseq = np.array(seq_rows, float)
    Xseq = np.nan_to_num(Xseq, nan=0.0, posinf=0.0, neginf=0.0)
    print(f"\nMulti-candle sequence/structure ablation (25 new sequence/VWAP/level feats, clean SPY, zero look-ahead, valid={sum(valid_mask)}/120):")
    for tag, Xmat in [("Baseline 62 only", X62), ("Sequence/Structure 25 only", Xseq), ("Combined 62+25 = 87", np.hstack([X62, Xseq]))]:
        res3 = []
        for lam in (0.5, 1.0, 3.0):
            a3, _, _ = loo_accuracy(Xmat, y, lam=lam, K=3)
            res3.append(f"L2={lam}:{a3:.1%}")
        a2, _, _ = loo_accuracy(Xmat[bs], y2, lam=1.0, K=2)
        print(f"  {tag:28s} -> 3-class [{', '.join(res3)}] | 2-class(L2=1.0)={a2:.1%}")


def run_power_math():
    print("\n================ PART B3: OPTION-P&L SAMPLE SIZE & POWER MATH ================")
    P = pd.read_csv(os.path.join(AN, "owner_calls_options", "owner_calls_priced_v1.csv"))
    r_all = P["own"].dropna().to_numpy(float)
    r_late = P[P.late == True]["own"].dropna().to_numpy(float)
    r_60 = P[P.h == 60]["own"].dropna().to_numpy(float)
    r_5 = P[P.h == 5]["own"].dropna().to_numpy(float)

    print(f"Empirical real-option return distribution (owner_calls_priced_v1.csv):")
    for name, arr in [("All priced", r_all), ("Late (m069-119)", r_late), ("h=60m", r_60), ("h=5m", r_5)]:
        sd = arr.std(ddof=1)
        sk = pd.Series(arr).skew()
        print(f"  {name:16s}: n={len(arr):2d}, mean={arr.mean():+6.2f}%, sd={sd:5.1f}%, skew={sk:+.2f}, min={arr.min():+6.1f}%, max={arr.max():+6.1f}%")

    # Normal-approx N for 80% power at alpha=0.05 (one-sided z=1.645+0.842=2.487; two-sided z=1.960+0.842=2.802)
    # Using sd = 57.1% (late calls) AND sd = 51.3% (all priced)
    z1 = 1.6449 + 0.8416
    z2 = 1.9600 + 0.8416
    print("\nRequired N for 80% power (alpha=0.05) using sd=57.1% (late calls) vs sd=51.3% (all):")
    print(f"  {'True edge (mu)':>14s} | {'N (1-sided, sd=57%)':>19s} | {'N (2-sided, sd=57%)':>19s} | {'N (1-sided, sd=51%)':>19s} | {'Empiric boot N (1-s, >0)':>24s}")
    centered = r_late - r_late.mean()
    rng = np.random.default_rng(77)
    for mu in (5.0, 8.0, 10.0, 12.0, 15.0, 20.0):
        n1_57 = math.ceil((z1 * 57.1 / mu) ** 2)
        n2_57 = math.ceil((z2 * 57.1 / mu) ** 2)
        n1_51 = math.ceil((z1 * 51.3 / mu) ** 2)
        n_boot = None
        for cand in sorted(set([max(10, int(n1_57 * f)) for f in (0.6, 0.75, 0.9, 1.0, 1.15, 1.3, 1.5)])):
            draws = rng.choice(centered, size=(2000, cand), replace=True) + mu
            tstats = draws.mean(1) / (draws.std(1, ddof=1) / np.sqrt(cand))
            crit = 1.645 + 1.5 / max(cand - 1, 1)
            if (tstats > crit).mean() >= 0.80:
                n_boot = cand
                break
        nb_str = f"~{n_boot}" if n_boot else f">{int(n1_57*1.5)}"
        print(f"  {mu:+13.1f}% | {n1_57:19d} | {n2_57:19d} | {n1_51:19d} | {nb_str:>24s}")

    # Compare SNR of underlying SPY move vs real 0DTE option return on the same priced calls!
    s_all = P["spy_move"].dropna().to_numpy(float)
    s_60 = P[P.h == 60]["spy_move"].dropna().to_numpy(float)
    s_late = P[P.late == True]["spy_move"].dropna().to_numpy(float)
    print(f"\nSNR comparison (mean/sd per trade) on SAME priced trades:")
    print(f"  All (n={len(r_all)}):  Option={r_all.mean()/r_all.std(ddof=1):+.3f} (mean {r_all.mean():+.2f}%, sd {r_all.std(ddof=1):.1f}%) | SPY={s_all.mean()/s_all.std(ddof=1):+.3f} (mean {s_all.mean():+.4f}%, sd {s_all.std(ddof=1):.3f}%)")
    print(f"  Late (n={len(r_late)}): Option={r_late.mean()/r_late.std(ddof=1):+.3f} (mean {r_late.mean():+.2f}%, sd {r_late.std(ddof=1):.1f}%) | SPY={s_late.mean()/s_late.std(ddof=1):+.3f} (mean {s_late.mean():+.4f}%, sd {s_late.std(ddof=1):.3f}%)")
    print(f"  h=60m (n={len(r_60)}): Option={r_60.mean()/r_60.std(ddof=1):+.3f} (mean {r_60.mean():+.2f}%, sd {r_60.std(ddof=1):.1f}%) | SPY={s_60.mean()/s_60.std(ddof=1):+.3f} (mean {s_60.mean():+.4f}%, sd {s_60.std(ddof=1):.3f}%)")


if __name__ == "__main__":
    F = pd.read_csv(os.path.join(AN, "owner_copy_model_v1_features.csv"))
    run_learning_curve(F)
    run_inputs_vs_labels(F)
    run_power_math()
