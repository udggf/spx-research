# power of an all-rows statistic, on REHEARSAL outcomes only: out-of-fold squared-error gain of the larger over the smaller model, 5-session day blocks
import os, numpy as np, pandas as pd
os.chdir(os.path.expanduser("~/mm/ag_work/lw_out")); TR = ["SPY","AAPL","MSFT","NVDA","AMZN","GOOGL","META","TSLA","QQQ","IWM","DIA","SMH","XLF","XLE","XLK"]
def load(mode, r): return pd.read_parquet(f"oof_{mode}_folds_{r}.parquet")
for mode in ("noise", "planted", "planted_shuf"):
    fr = {r: load(mode, r) for r in (("B0", "B1", "B2") if mode == "noise" else ("B0", "B1", "B2", "N0", "N2"))}; b = fr["B0"]
    keep = b["sym"].isin(TR).to_numpy() & np.isfinite(b["y"].to_numpy()); y = b["y"].to_numpy()[keep]; di = b["di"].to_numpy()[keep]; sy = b["sym"].to_numpy()[keep]
    days, ix = np.unique(di, return_inverse=True); blk = np.where(days <= 20201222, np.arange(len(days)) // 5, 10000 + np.arange(len(days)) // 5); ub, bi = np.unique(blk, return_inverse=True)
    for big, small in (("B2", "B0"), ("B2", "B1"), ("B1", "B0"), ("N2", "B0"), ("N2", "N0")):
        if big not in fr or small not in fr: continue
        sb, ss = fr[big]["score"].to_numpy()[keep], fr[small]["score"].to_numpy()[keep]; out = []
        for m_ in (np.ones(len(y), bool), sy == "SPY"):
            g = ((y - ss) ** 2 - (y - sb) ** 2) * m_; S = np.bincount(bi[ix], g, len(ub)); N = np.bincount(bi[ix], m_.astype(float), len(ub))
            est = S.sum() / N.sum(); se = np.sqrt(((S - est * N) ** 2).sum()) / N.sum(); out.append("%s gain %.5f z %.2f" % ("ALL" if m_.all() else "SPY", est, est / se))
        print(mode, big, "vs", small, "|", " | ".join(out), flush=True)
