# Diagnosis of the A12 result (exploratory, on test folds already read). Reads files only; trains nothing.
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.expanduser("~/mm/ag_work")); os.chdir(os.path.expanduser("~/mm/ag_work"))
import ag_a12_score_train2_v1 as S
from scipy.stats import spearmanr
D = np.load(S.DATA_NPZ); dt = D["dec_dt"]; tm = D["dec_tm"]; Y = D["Y_moves"].astype(np.float64); X = D["Xctx"]
_, inv = np.unique(dt, return_inverse=True); s = np.zeros((inv.max()+1, 6)); np.add.at(s, inv, Y); Ydm = Y - (s/np.bincount(inv)[:, None])[inv]
vix_all = 18.0 + 8.0 * X[:, 43].astype(np.float64)
def t(v, d): return S.cl_t(np.asarray(v, float), np.asarray(d))
def line(name, g): 
    if len(g) < 5: return "  %-26s n=%4d" % (name, len(g))
    return "  %-26s n=%4d  mean %+7.2fc (t %+5.2f)  timing %+7.2fc (t %+5.2f)  fixed-15m %+7.2fc (t %+5.2f)  win %4.1f%%  sd %5.0fc" % (
        name, len(g), g.mv_c.mean(), t(g.mv_c, g.date), g.mv_timing_c.mean(), t(g.mv_timing_c, g.date), g.mv_15m_c.mean(), t(g.mv_15m_c, g.date), (g.mv_c > 0).mean()*100, g.mv_c.std())
trs = []; print("=== 1. INFORMATION: rank correlation of the prediction with the within-day outcome, ALL test rows (not only trades) ===")
for ft in S.FOLDS:
    fid = ft[0]; m = (dt >= ft[5]) & (dt <= ft[6])
    q = np.mean([np.load("a12_preds/fold%d_seed%d.npz" % (fid, sd))["q_te"].astype(np.float32) + 25.0*np.load("a12_preds/fold%d_seed%d.npz" % (fid, sd))["p_te"].astype(np.float32) for sd in (101,102,103,104)], axis=0)
    ics = [spearmanr(q[:, a], Ydm[m][:, a])[0] for a in range(6)]
    # per-day IC of the best-score action, then its mean and t over days
    act = q.argmax(1); sc = q.max(1); ych = Ydm[m][np.arange(m.sum()), act]; dd = dt[m]
    dic = pd.DataFrame(dict(d=dd, s=sc, y=ych)).groupby("d").apply(lambda g: spearmanr(g.s, g.y)[0] if g.s.nunique() > 1 else np.nan).dropna()
    # deciles of score -> outcome of chosen action
    dec = pd.qcut(pd.Series(sc).rank(method="first"), 10, labels=False); dm = pd.Series(ych).groupby(dec).mean().round(1).tolist()
    print(" fold %d: IC per action (call M1,M2,M3 | put M1,M2,M3) %s | daily IC of chosen action %.4f (t %.2f over %d days)" % (fid, np.round(ics, 3).tolist(), dic.mean(), dic.mean()/dic.std()*np.sqrt(len(dic)), len(dic)))
    print("         chosen-action within-day outcome by score decile (low->high), cents: %s" % dm)
    tr, n_td, summ = S.score_ensemble_fold(D, ft, (101,102,103,104)); tr["fold"] = fid
    key = {(int(a), int(b)): i for i, (a, b) in enumerate(zip(dt, tm))}
    tr["vix"] = [vix_all[key[(int(a), int(b))]] for a, b in zip(tr.date_int, tr.tm)]
    trs.append(tr)
T = pd.concat(trs, ignore_index=True); W = T[T.fold <= 4]
print("\n=== 2. WHERE THE TRADES WIN AND LOSE (walk-forward folds 1-4, %d trades; fold 5 shown apart) ===" % len(W))
print(" by side:");  [print(line(n, W[W.side == v])) for n, v in (("calls", 1), ("puts", -1))]
print(" by exit style chosen:"); [print(line(S.STYLE_NAMES[v], W[W["style"] == v])) for v in (0, 1, 2)]
print(" by entry time (NY):"); [print(line(n, W[(W.tm >= a) & (W.tm < b)])) for n, a, b in (("09:45-10:30", 585, 630), ("10:30-12:00", 630, 720), ("12:00-14:00", 720, 840), ("14:00-15:40", 840, 941))]
print(" by prior-close VIX:"); [print(line(n, W[(W.vix >= a) & (W.vix < b)])) for n, a, b in (("VIX under 16", 0, 16), ("VIX 16-22", 16, 22), ("VIX over 22", 22, 999))]
print(" by hold time:"); [print(line(n, W[(W.hold_m >= a) & (W.hold_m < b)])) for n, a, b in (("under 15 min", 0, 15), ("15-60 min", 15, 60), ("60-180 min", 60, 180), ("over 180 min", 180, 9999))]
print(" 1st / 2nd trade of the day:"); W2 = W.assign(k=W.groupby("date").cumcount()); [print(line("trade #%d of the day" % (v+1), W2[W2.k == v])) for v in (0, 1)]
print(" by score (within fold, thirds):"); W3 = W.assign(r=W.groupby("fold").score.rank(pct=True)); [print(line(n, W3[(W3.r > a) & (W3.r <= b)])) for n, a, b in (("lowest third", 0, 1/3), ("middle third", 1/3, 2/3), ("highest third", 2/3, 1))]
print(" fold 5 (Nov 2025-Apr 2026):"); F = T[T.fold == 5]; print(line("all", F)); [print(line(n, F[F.side == v])) for n, v in (("calls", 1), ("puts", -1))]
print("\n=== 3. SIZE OF WINS AND LOSSES (folds 1-4) ===")
w = W.mv_c; print("  win %.1f%% | avg win %+.1fc | avg loss %+.1fc | median %+.1fc | worst 5%% of trades average %+.1fc | best 5%% average %+.1fc" % ((w > 0).mean()*100, w[w > 0].mean(), w[w <= 0].mean(), w.median(), w[w <= w.quantile(.05)].mean(), w[w >= w.quantile(.95)].mean()))
print("  day-clustered standard error of the mean: %.2fc on %d trades over %d days -> a true +10c edge would show t = %.2f; t = 3 needs about %.0f times as many trade-days" % (w.mean()/t(w, W.date), len(W), W.date.nunique(), 10/(w.mean()/t(w, W.date)), (3/(10/(w.mean()/t(w, W.date))))**2))
f15 = W.mv_15m_c; print("  same entries with a fixed 15-minute exit: mean %+.2fc, sd %.0fc, t %+.2f (chosen exits: mean %+.2fc, sd %.0fc, t %+.2f)" % (f15.mean(), f15.std(), t(f15, W.date), w.mean(), w.std(), t(w, W.date)))
print("\n=== 4. OPTION COSTS on the fold-5 trades (real SPY 1DTE / 0DTE at-the-money quotes) ===")
Q = pd.read_parquet(S.QUOTES_PARQ)
for dte in (1, 0):
    qd = {d: g for d, g in Q[Q.dte == dte].groupby("date")}; rows = []
    for r in F.itertuples():
        g = qd.get(r.date)
        if g is None: continue
        ge = g[g.minute == r.ent_m]
        if not len(ge): continue
        c = ge[ge.is_call == 1].set_index("K"); p = ge[ge.is_call == 0].set_index("K"); ks = c.index.intersection(p.index)
        if not len(ks): continue
        cm = (c.loc[ks, "bid"].clip(lower=0).fillna(0) + c.loc[ks, "ask"]) / 2; pm = (p.loc[ks, "bid"].clip(lower=0).fillna(0) + p.loc[ks, "ask"]) / 2
        K = (cm - pm).abs().idxmin(); leg = c if r.side > 0 else p; a_in = float(leg.loc[K, "ask"]); b_in = max(float(np.nan_to_num(leg.loc[K, "bid"])), 0.0)
        gx = g[(g.is_call == (1 if r.side > 0 else 0)) & ((g.K - K).abs() < 1e-3) & (g.minute == min(int(r.ex_m), 955))]
        if not len(gx) or not (a_in > 0): continue
        b_out = max(float(np.nan_to_num(gx.bid.iloc[0])), 0.0); a_out = float(gx.ask.iloc[0]); m_in = (a_in + b_in)/2; m_out = (a_out + b_out)/2
        rows.append(dict(date=r.date, prem=a_in, spread_pct=(a_in - b_in)/a_in*100, comm_pct=1.4/(a_in*100)*100, net=(b_out - a_in - 0.014)/a_in*100, mid=(m_out - m_in)/m_in*100, spy_c=r.mv_c, hold=r.hold_m))
    O = pd.DataFrame(rows)
    print("  %dDTE: %d trades | premium paid avg $%.2f | bid-ask spread at entry avg %.2f%% of premium | commission %.2f%% | return at mid prices, no costs %+.2f%% (t %+.2f) | return ask-in bid-out with commission %+.2f%% (t %+.2f) | so costs take %.2f%% a trade" % (
        dte, len(O), O.prem.mean(), O.spread_pct.mean(), O.comm_pct.mean(), O.mid.mean(), t(O.mid, O.date), O.net.mean(), t(O.net, O.date), O.mid.mean() - O.net.mean()))
    print("        SPY move on these trades %+.2fc; premium $%.2f = %d cents, so the cost of %.2f%% equals about %.1f cents of option price = roughly %.0f cents of SPY move at delta 0.5" % (O.spy_c.mean(), O.prem.mean(), O.prem.mean()*100, O.mid.mean() - O.net.mean(), (O.mid.mean() - O.net.mean())/100*O.prem.mean()*100, (O.mid.mean() - O.net.mean())/100*O.prem.mean()*100/0.5))
