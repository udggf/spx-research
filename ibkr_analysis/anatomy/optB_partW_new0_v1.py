"""OPT-B Part W: NEW0 exactly (owner's moomoo formula) on the dip-buy. Local only.  python -I optB_partW_new0_v1.py <anatomy dir> <minute panel>"""
import contextlib, io, os, runpy, sys
import numpy as np, pandas as pd
A, PAN = sys.argv[1], sys.argv[2]
argv0 = sys.argv; sys.argv = ["x", A, PAN]
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(A, "optB_partV_reversal_bb_v1.py"))
sys.argv = argv0
P = lambda *a: print(*a, flush=True)
def cs(x, N):
    return pd.Series(x).ewm(alpha=1 / N, adjust=False).mean().values
def new0(hi, lo, cl):
    def rsv(k):
        hh, ll = pd.Series(hi).rolling(k).max().values, pd.Series(lo).rolling(k).min().values
        return np.where(hh > ll, (cl - ll) / np.where(hh > ll, hh - ll, 1) * 100, 50.0)
    return cs(cs(rsv(8), 3), 3), cs(rsv(21), 5), cs(rsv(55), 5)
ac, ah, al, book, below_bb, r6, d = G["ac"], G["ah"], G["al"], G["book"], G["below_bb"], G["r6"], G["d"]
s_, m_, l_ = new0(ah, al, ac)
P(f"check: max |mid line - Part V stand-in| = {np.nanmax(np.abs(m_ - G['mid'])):.2e}")
bottom = m_ < 20; pit = (s_ < 15) & (m_ < 15) & (l_ < 15)
B15 = G["B15"]; s15, m15, l15 = new0(B15["h"], B15["l"], B15["c"]); pit15 = (s15 < 15) & (m15 < 15) & (l15 < 15)
day_pit = np.zeros(len(d), bool)
for di in np.unique(B15["day"][pit15]):
    if G["dpos"][di] >= 0: day_pit[G["dpos"][di]] = True
run, PD, PM = G["run"], G["PD"], G["PM"]
L = (("W0 book rule", book, PD), ("W1 daily bottom (看底)", book & bottom, PD), ("W2 daily golden pit (黄金坑)", book & pit, PD),
     ("W3 daily band + RSI(6)<25 + golden pit", book & below_bb & (r6 < 25) & pit, PD), ("W0m book rule, minute window", book & G["have_min"], PM),
     ("W4 15-minute golden pit on the signal day", book & day_pit, PM))
R = {}
for lab, mask, per in L:
    R[lab] = {}; P(f"\n{lab}")
    for nm, lo, hi in per:
        s = run(lo, hi, mask); R[lab][nm] = s
        mean = "n/a" if s["mean"] is None else f"{s['mean']:+.2f}%"
        P(f"   {nm:20s} trades {s['trades']:3d} | mean {mean} | edge a year {s['E']:+5.2f} | CAGR {s['cagr']:+5.2f}% | largest drop {s['drop']:5.1f}% | worst {s['worst']:+6.2f}%")
P(f"\nshare of book signal days that are a daily bottom: {book[bottom].sum()}/{book.sum()}; golden pit: {book[pit].sum()}")
