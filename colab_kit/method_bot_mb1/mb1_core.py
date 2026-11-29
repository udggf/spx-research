"""MB1 method bot, A100 notebook source (cells split on '# %% ' markers by build_mb1_nb.py). Rules: PREREG_2026-11-29_method-bot-mb1_v1.md.
Market candles only (cr1_spy_bars.npz); nothing of the owner's is in here. The owner's process as rules; numbers searched for money."""
# %% 1. Setup and upload cr1_spy_bars.npz
import itertools, math, os, time
import numpy as np, pandas as pd, torch
from numpy.lib.stride_tricks import sliding_window_view as swv
DEV = "cuda" if torch.cuda.is_available() else "cpu"; print("device", DEV, torch.cuda.get_device_name(0) if DEV == "cuda" else "")
if not os.path.exists("cr1_spy_bars.npz"):
    from google.colab import files; files.upload()
Z = np.load("cr1_spy_bars.npz"); DAYS = Z["days"].astype(str); B1 = Z["bars"].astype(np.float64); N = len(DAYS)
FIND = (DAYS >= "2017-01-03") & (DAYS <= "2021-12-31"); CONF = (DAYS >= "2022-01-03") & (DAYS <= "2024-12-31"); TEST = DAYS >= "2025-01-02"
TT = np.arange(600, 901); NT = len(TT)                                   # decision minutes 10:00-15:00
print(N, "days |", "FIND", FIND.sum(), "CONFIRM", CONF.sum(), "TEST", TEST.sum())

# %% 2. Timeframe series and per-minute state (numpy)
def tf_series(w):
    nb = math.ceil(390 / w); rows = []
    for b in range(nb):
        s, e = b * w, min((b + 1) * w, 390); seg = B1[:, s:e]
        rows.append(np.stack([seg[:, 0, 0], seg[:, :, 1].max(1), seg[:, :, 2].min(1), seg[:, -1, 3]], 1))
    return nb, np.stack(rows, 1).reshape(-1, 4)


def roll(x, n, f):
    out = np.full(len(x), np.nan); out[n - 1:] = f(swv(x, n), axis=1); return out


def band(c):
    s = pd.Series(c); return s.rolling(20).mean().values, s.rolling(20).std(ddof=0).values


def cs(x, n): return pd.Series(x).ewm(alpha=1 / n, adjust=False).mean().values


def new0(h, l, c):
    def rsv(k):
        hh, ll = pd.Series(h).rolling(k).max().values, pd.Series(l).rolling(k).min().values
        return np.where(hh > ll, (c - ll) / np.where(hh > ll, hh - ll, 1) * 100, 50.0)
    return cs(cs(rsv(8), 3), 3), cs(rsv(21), 5), cs(rsv(55), 5)


S = {}
for tf, w in (("1m", 1), ("5m", 5), ("15m", 15), ("1h", 60), ("4h", 240), ("D", 390)):
    nb, A = tf_series(w); mid, sd = band(A[:, 3]); S[tf] = dict(nb=nb, w=w, A=A, mid=mid, sd=sd)
K = np.arange(N)[:, None]; T_ = TT[None, :]
J1 = K * 390 + (T_ - 570) - 1                                            # last finished 1m bar for (day, minute)
o1, h1, l1, c1 = (S["1m"]["A"][:, i] for i in range(4)); P = c1[J1]


def fin_idx(tf): s = S[tf]; return np.maximum(K * s["nb"] + (T_ - 570) // s["w"] - 1, 0)


def pos_fin(tf): s = S[tf]; ix = fin_idx(tf); return (s["A"][ix, 3] - s["mid"][ix]) / np.maximum(2 * s["sd"][ix], 1e-9)


def pos_forming(tf):                                                     # 19 finished closes + the forming close
    s = S[tf]; c = s["A"][:, 3]; cs1, cs2 = np.r_[0, np.cumsum(c)], np.r_[0, np.cumsum(c * c)]
    last = np.maximum(K * s["nb"] + (T_ - 570 - 1) // s["w"] - 1, 19)
    s19, q19 = cs1[last + 1] - cs1[last - 18], cs2[last + 1] - cs2[last - 18]
    mid = (s19 + P) / 20; var = np.maximum((q19 + P * P) / 20 - mid ** 2, 1e-12); return (P - mid) / (2 * np.sqrt(var))


POS = {tf: pos_fin(tf) for tf in ("5m", "15m", "1h")}; POS["4h"], POS["D"] = pos_forming("4h"), pos_forming("D")
POS["1m"] = (P - S["1m"]["mid"][J1]) / np.maximum(2 * S["1m"]["sd"][J1], 1e-9)
mid1 = S["1m"]["mid"]; below = (c1 < mid1).astype(float); above = (c1 > mid1).astype(float)
cb, ca = np.r_[0, np.cumsum(below)], np.r_[0, np.cumsum(above)]
body = c1 - o1; ab = np.abs(body); rg = np.maximum(h1 - l1, 1e-9)
med20 = np.r_[np.nan, roll(ab, 20, np.median)[:-1]]                       # median body of the 20 bars before
rmin = {L: roll(l1, L, np.min) for L in (5, 10)}; rmax = {L: roll(h1, L, np.max) for L in (5, 10)}
nw = {}
for tf in ("1h", "4h"):
    s = S[tf]; a, b_, c_ = new0(s["A"][:, 1], s["A"][:, 2], s["A"][:, 3]); ix = np.maximum(K * s["nb"] + (T_ - 570) // s["w"] - 1, 0)
    nw[tf] = (np.maximum(np.maximum(a, b_), c_)[ix] < 15, np.minimum(np.minimum(a, b_), c_)[ix] > 85)
cD = S["D"]["A"][:, 3]; E = np.stack([pd.Series(cD).ewm(span=s_, adjust=False).mean().values for s_ in (8, 20, 60, 120, 250)], 1)
stackD = np.sign(np.diff(-E, axis=1)).sum(1)[np.maximum(K[:, 0] - 1, 0)][:, None] * np.ones((1, NT))   # yesterday's finished daily stack
s5 = S["5m"]; p5ser = (s5["A"][:, 3] - s5["mid"]) / np.maximum(2 * s5["sd"], 1e-9); p5min12 = roll(np.nan_to_num(p5ser, nan=0.0), 12, np.min)[fin_idx("5m")]
gap = np.abs(B1[:, 0, 0] / np.r_[B1[0, -1, 3], B1[:-1, -1, 3]] - 1) * 100
# significant 15m swing lows / highs of YESTERDAY, and whether today has closed beyond the nearest one
s15 = S["15m"]; A15 = s15["A"]; nb15 = s15["nb"]; LV_L = np.ones((N, NT), bool); LV_S = np.ones((N, NT), bool)
runmin = np.minimum.accumulate(B1[:, :, 3], 1)[:, TT - 571]; runmax = np.maximum.accumulate(B1[:, :, 3], 1)[:, TT - 571]
for k in range(2, N):
    W = A15[(k - 2) * nb15:k * nb15]; o_, h_, l_, c_ = W.T; atr = max(np.mean(h_ - l_), 1e-9); lows, highs = [], []
    for i in range(nb15 + 0, 2 * nb15):
        a0, a1 = max(i - 5, 0), min(i + 6, 2 * nb15); r_ = max(h_[i] - l_[i], 1e-9)
        if l_[i] == l_[a0:a1].min(): lows.append((l_[i], (min(o_[i], c_[i]) - l_[i]) / r_ >= 0.4))
        if h_[i] == h_[a0:a1].max(): highs.append((h_[i], (h_[i] - max(o_[i], c_[i])) / r_ >= 0.4))
    sl = [v for v, t in lows if t or sum(abs(v - u) <= 0.25 * atr for u, _ in lows) >= 2]; sh = [v for v, t in highs if t or sum(abs(v - u) <= 0.25 * atr for u, _ in highs) >= 2]
    p = P[k]
    if sl:
        lv = np.array(sl); nb_ = np.where(lv[None, :] < p[:, None], lv[None, :], -np.inf).max(1); LV_L[k] = np.isfinite(nb_) & (runmin[k] >= nb_)
    if sh:
        hv = np.array(sh); na_ = np.where(hv[None, :] > p[:, None], hv[None, :], np.inf).min(1); LV_S[k] = np.isfinite(na_) & (runmax[k] <= na_)
print("state ready")

# %% 3. Exits (E2-60, REV-60 / 120 / close) and the move of every (day, minute, side, exit)
s1h = S["1h"]; H1 = s1h["A"]; nbh = s1h["nb"]; hh19 = pd.Series(H1[:, 1]).rolling(19).max().shift(1).values; ll19 = pd.Series(H1[:, 2]).rolling(19).min().shift(1).values
M = np.arange(390); BK = M // 60; BO = np.zeros((N, 390)); RH = np.zeros((N, 390)); RL = np.zeros((N, 390))
for q in range(7):
    s_, e_ = q * 60, min((q + 1) * 60, 390); BO[:, s_:e_] = B1[:, s_:s_ + 1, 0]
    RH[:, s_:e_] = np.maximum.accumulate(B1[:, s_:e_, 1], 1); RL[:, s_:e_] = np.minimum.accumulate(B1[:, s_:e_, 2], 1)
HHq = hh19[(np.arange(N)[:, None] * nbh + BK[None, :])]; LLq = ll19[(np.arange(N)[:, None] * nbh + BK[None, :])]
PHq = H1[np.maximum(np.arange(N)[:, None] * nbh + BK[None, :] - 1, 0), 1]; PLq = H1[np.maximum(np.arange(N)[:, None] * nbh + BK[None, :] - 1, 0), 2]
C1 = B1[:, :, 3]; MID1 = mid1.reshape(N, 390)
c5s, m5s = s5["A"][:, 3], s5["mid"]
TRIG = {}
for sg in (1, -1):
    hour = (C1 < BO) & (RH >= HHq) if sg > 0 else (C1 > BO) & (RL <= LLq)            # E2 1h rejection at minute j (bars up to j)
    five = np.zeros((N, 390), bool)
    for j in range(4, 389, 5):                                                       # a 5m bar finishes at j + 1
        i5 = np.arange(N) * 78 + (j + 1) // 5 - 1; ok = i5 >= 22
        five[:, j] = ok & (sg * (c5s[i5 - 2] - m5s[i5 - 2]) > 0) & (sg * (c5s[i5 - 1] - m5s[i5 - 1]) < 0) & (sg * (c5s[i5] - m5s[i5]) < 0)
    lost = (sg * (C1 - MID1) < 0); rev = lost & np.roll(lost, 1, 1); rev[:, 0] = False
    flip = ((RH > PHq) & (C1 < BO)) if sg > 0 else ((RL < PLq) & (C1 > BO))
    TRIG[("E2", sg)] = hour | five; TRIG[("REV", sg)] = rev | flip


def next_true(B):
    out = np.full(B.shape, 10 ** 6); nxt = np.full(B.shape[0], 10 ** 6)
    for j in range(B.shape[1] - 1, -1, -1): nxt = np.where(B[:, j], j, nxt); out[:, j] = nxt
    return out


NX = {k: next_true(v) for k, v in TRIG.items()}
EXITS = ["E2-60", "REV-60", "REV-120", "REV-close"]; RET = np.zeros((4, 2, N, NT), np.float32); EXM = np.zeros((4, 2, N, NT), np.int16)
t0 = TT - 570; rows = np.arange(N)[:, None]
for si, sg in enumerate((1, -1)):
    p0 = C1[:, t0 - 1]
    end = np.minimum(TT + 61, 959) - 570; js = NX[("E2", sg)][:, t0 + 1]                # E2: j in [t+1, end-2] -> exit minute min(max(t+2, j+2), end)
    X = np.where(js <= end - 2, np.minimum(np.maximum(t0 + 2, js + 2), end), end); EXM[0, si] = X + 570; RET[0, si] = sg * (C1[rows, X - 1] / p0 - 1) * 100
    nr = NX[("REV", sg)][:, t0 + 1]
    for ei, cap in ((1, t0 + 59), (2, np.minimum(t0 + 119, 384)), (3, np.full(NT, 384))):
        m_ = np.minimum(nr, cap); EXM[ei, si] = m_ + 571; RET[ei, si] = sg * (C1[rows, m_] / p0 - 1) * 100
print("exits ready; mean |move| by exit:", {e: float(np.abs(RET[i]).mean()) for i, e in enumerate(EXITS)})

# %% 4. Rule pieces (boolean (day, minute) masks, long and short) and the grid
def turn(n, sg):
    j = J1; cnt = (cb if sg > 0 else ca)[j] - (cb if sg > 0 else ca)[j - n]; now = (c1[j] > mid1[j]) if sg > 0 else (c1[j] < mid1[j]); return now & (cnt > 0)


def solid(beta, gamma, sg): j = J1; return (sg * body[j] > 0) & (ab[j] / rg[j] >= beta) & (ab[j] >= gamma * med20[j])


def lowerlows(L, sg):
    if L == 0: return np.ones((N, NT), bool)
    j = J1; return (rmin[L][j] > rmin[L][j - L]) if sg > 0 else (rmax[L][j] < rmax[L][j - L])


def stretch(k, th, nm, sg):
    cnt = sum(((sg * POS[tf]) <= -th) for tf in ("15m", "1h", "4h", "D")); m = cnt >= k
    if nm != "off": m = m | nw[nm][0 if sg > 0 else 1]
    return m


G = dict(setup=["rev", "pull", "both"], th1=[0.6, 0.8, 1.0], k=[1, 2, 3], new0=["off", "1h", "4h"], n=[3, 5, 10], beta=[0.5, 0.6, 0.7],
         L=[0, 5, 10], th2=[0.8, 1.0, 99.0], g=[0.5, 1.0, 99.0], gamma=[1.0, 1.5], lvl=[0, 1], th3=[0.5, 0.8])
PCS = {}
for si, sg in enumerate((1, -1)):
    PCS[("stretch", si)] = np.stack([stretch(k, th, nm, sg) for th in G["th1"] for k in G["k"] for nm in G["new0"]])
    PCS[("turn", si)] = np.stack([turn(n, sg) for n in G["n"]]); PCS[("solid", si)] = np.stack([solid(b, g_, sg) for b in G["beta"] for g_ in G["gamma"]])
    PCS[("ll", si)] = np.stack([lowerlows(L, sg) for L in G["L"]]); PCS[("lvl", si)] = np.stack([np.ones((N, NT), bool), LV_L if sg > 0 else LV_S])
    PCS[("dip", si)] = np.stack([(p5min12 * sg) <= -th for th in G["th3"]]) & ((sg * POS["D"] > 0) & (sg * stackD >= 2))[None]
    PCS[("chase", si)] = np.stack([~(((sg * POS["1m"]) >= th) | ((sg * POS["5m"]) >= th)) for th in G["th2"]])
    allst = np.all(np.stack([(sg * POS[tf]) >= 0.8 for tf in ("15m", "1h", "4h", "D")]), 0)
    PCS[("gap", si)] = np.stack([~((gap[:, None] > g_) & (TT[None, :] < 630)) for g_ in G["g"]]) & ~allst[None]
PCS = {k: torch.tensor(np.nan_to_num(v, nan=0).astype(bool), device=DEV) for k, v in PCS.items()}
RETT = torch.tensor(np.nan_to_num(RET), device=DEV)
COMBOS = list(itertools.product(*[range(len(G[x])) for x in G])); print(len(COMBOS), "entry rule sets x", len(EXITS), "exits =", len(COMBOS) * len(EXITS))

# %% 5. Evaluate every rule set: per-day sums of trade moves and counts for each exit
KEYS = list(G); CI = torch.tensor(COMBOS, device=DEV)
def masks(ci, si):
    c = {k: ci[:, i] for i, k in enumerate(KEYS)}
    st = PCS[("stretch", si)][c["th1"] * 9 + c["k"] * 3 + c["new0"]]; tu = PCS[("turn", si)][c["n"]]; so = PCS[("solid", si)][c["beta"] * 2 + c["gamma"]]
    rev = st & tu & so & PCS[("ll", si)][c["L"]] & PCS[("lvl", si)][c["lvl"]]; pull = PCS[("dip", si)][c["th3"]] & tu & so
    use_r = (c["setup"] != 1)[:, None, None]; use_p = (c["setup"] != 0)[:, None, None]
    m = ((rev & use_r) | (pull & use_p)) & PCS[("chase", si)][c["th2"]] & PCS[("gap", si)][c["g"]]
    return m & ~torch.nn.functional.pad(m[:, :, :-1], (1, 0))          # first minute of each run of signal minutes


BS = 256 if DEV == "cuda" else 8; DS = torch.zeros((len(COMBOS), 4, N), device=DEV, dtype=torch.float32); DC = torch.zeros((len(COMBOS), N), device=DEV)
t0_ = time.time()
for b0 in range(0, len(COMBOS), BS):
    ci = CI[b0:b0 + BS]
    for si in (0, 1):
        m = masks(ci, si).float(); DC[b0:b0 + BS] += m.sum(2)
        DS[b0:b0 + BS] += torch.einsum("bdt,edt->bed", m, RETT[:, si])
    if b0 % (BS * 200) == 0: print(f"  {b0}/{len(COMBOS)}  {time.time() - t0_:.0f}s", flush=True)
DS, DC = DS.cpu().numpy(), DC.cpu().numpy(); print("evaluated in", round(time.time() - t0_), "s")

# %% 6. FIND: >= 150 trades, rank by day-clustered t; top 50 -> CONFIRM (Holm, random timing); the one rule
def stats(sel):
    S_, C_ = DS[:, :, sel], DC[:, None, sel].repeat(4, 1); n = C_.sum(2); mu = S_.sum(2) / np.maximum(n, 1)
    D = sel.sum(); var = ((S_ - mu[:, :, None] * C_) ** 2).sum(2) * D / max(D - 1, 1); se = np.sqrt(var) / np.maximum(n, 1)
    return n, mu, mu / np.maximum(se, 1e-12)


nF, muF, tF = stats(FIND); tF = np.where(nF >= 150, tF, -np.inf); flat = np.argsort(-tF.ravel())[:50]; top = [(i // 4, i % 4) for i in flat]
nC, muC, tC = stats(CONF)


def episodes(ci, sel):
    out = []
    for si in (0, 1):
        m = masks(CI[ci:ci + 1], si)[0].cpu().numpy() & sel[:, None]; k_, t_ = np.nonzero(m); out += [(a, b, si) for a, b in zip(k_, t_)]
    return out


def rand_timing(ci, e, sel, draws=2000, seed=29):
    ep = episodes(ci, sel); rg = np.random.default_rng(seed); k_ = np.array([a for a, _, _ in ep]); s_ = np.array([c for _, _, c in ep])
    real = np.mean([RET[e, c, a, b] for a, b, c in ep]); rt = RET[e, s_[None, :], k_[None, :], rg.integers(0, NT, (draws, len(ep)))].mean(1)
    return float(real), float(np.mean(real > rt)), len(ep), float(rt.mean())


from math import erf, sqrt
rows_ = []
for r, (ci, e) in enumerate(top):
    mu, beat, n_, rmu = rand_timing(ci, e, CONF); p = 0.5 * (1 - erf(tC[ci, e] / sqrt(2)))
    rows_.append(dict(rank=r + 1, **{k: G[k][COMBOS[ci][i]] for i, k in enumerate(KEYS)}, exit=EXITS[e], find_n=int(nF[ci, e]), find_mean=round(float(muF[ci, e]), 4),
                      find_t=round(float(tF[ci, e]), 2), conf_n=n_, conf_mean=round(mu, 4), conf_t=round(float(tC[ci, e]), 2), conf_p=p, random_mean=round(rmu, 4), beats_random=beat, ci=ci, e=e))
CT = pd.DataFrame(rows_).sort_values("conf_p").reset_index(drop=True); m_ = len(CT)
CT["holm_ok"] = [all(CT.conf_p.iloc[j] <= 0.05 / (m_ - j) for j in range(i + 1)) for i in range(m_)]
CT["pass"] = (CT.conf_mean > 0) & (CT.conf_t >= 2) & (CT.beats_random >= 0.95) & CT.holm_ok
pd.set_option("display.width", 250); print(CT.drop(columns=["ci", "e"]).head(50).to_string()); CT.to_csv("mb1_find_confirm.csv", index=False)
WIN = CT[CT["pass"]].sort_values("conf_t", ascending=False).head(1)
print("\nCONFIRM passers:", int(CT["pass"].sum()), "->", "THE RULE: " + WIN.drop(columns=["ci", "e"]).to_dict("records")[0].__repr__() if len(WIN) else "none: MB1 stops, TEST stays closed")

# %% 7. TEST, once (only if a rule passed CONFIRM); export its trades for the laptop option check
if len(WIN):
    ci, e = int(WIN.ci.iloc[0]), int(WIN.e.iloc[0]); nT, muT, tT = stats(TEST); mu, beat, n_, rmu = rand_timing(ci, e, TEST)
    ok = mu > 0 and tT[ci, e] >= 1.65 and beat >= 0.95
    print(f"TEST: {n_} trades, mean {mu:+.4f}% , day-clustered t {tT[ci, e]:.2f}, beats random timing {beat:.1%} (random mean {rmu:+.4f}%) -> {'PASS' if ok else 'FAIL'}")
    ep = episodes(ci, TEST)
    pd.DataFrame([dict(date=DAYS[a], t=int(TT[b]), side=1 if c == 0 else -1, exit_minute=int(EXM[e, c, a, b]), spy_move=float(RET[e, c, a, b])) for a, b, c in ep]).to_csv("mb1_test_trades.csv", index=False)
    import zipfile
    with zipfile.ZipFile("mb1_results.zip", "w") as zf:
        for f in ("mb1_find_confirm.csv", "mb1_test_trades.csv"): zf.write(f)
else:
    import zipfile
    with zipfile.ZipFile("mb1_results.zip", "w") as zf: zf.write("mb1_find_confirm.csv")

# %% 8. Download
from google.colab import files; files.download("mb1_results.zip")
