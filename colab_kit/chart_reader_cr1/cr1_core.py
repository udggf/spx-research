"""CR1 chart reader, A100 notebook source (cells split on '# %% ' markers by build_cr1_nb.py).
Market candles only: the owner's trades and answers never leave the laptop. Pre-registration: PREREG_2026-11-29_chart-reader-cr1_v1.md.
Fixes from Antigravity's review (owner, 29 Nov): aligned time blocks hidden across ALL timeframes and EMAs together (no interpolation from an
overlapping bar), windows scaled by ATR around the last close, no pre-training day on or after the test cutoff, and causal future-structure
targets (next 15 / 60 min move and range, return quintile, break of the last finished 1h / 4h high or low)."""
# %% 1. Setup and upload cr1_spy_bars.npz
CUTOFF = "2025-10-13"                     # first TEST day of the laptop yardstick (TP2); no pre-training on or after it
import math, os, time, zipfile
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from scipy.signal import lfilter
assert torch.cuda.is_available(), "Choose Runtime > Change runtime type > A100 GPU"
DEV = "cuda"; torch.manual_seed(20261129); np.random.seed(20261129)
if not os.path.exists("cr1_spy_bars.npz"):
    from google.colab import files; files.upload()
Z = np.load("cr1_spy_bars.npz"); DAYS = Z["days"].astype(str); B1 = Z["bars"].astype(np.float64)          # (N, 390, 5) o h l c v, minute 570..959
N = len(DAYS); NPRE = int(np.searchsorted(DAYS, CUTOFF)); print(N, "days", DAYS[0], "..", DAYS[-1], "| pre-training days before", CUTOFF, ":", NPRE, torch.cuda.get_device_name(0))

# %% 2. Timeframe bars, EMAs, ATRs (finished bars), running stats for forming 4h / D bars, token times
SP = np.array([8, 20, 60, 120, 250]); TFW = {"1m": 1, "5m": 5, "15m": 15, "1h": 60, "4h": 240, "D": 390}
LEN = {"1m": 120, "5m": 72, "15m": 52, "1h": 40, "4h": 30, "D": 60}; TFS = list(TFW)
T0, T1 = 575, 959                                                     # decision minutes covered (uses 1m bars that start before t)


def ema_all(c):
    out = np.zeros((len(c), 5))
    for k, s in enumerate(SP):
        a = 2 / (s + 1); out[:, k] = lfilter([a], [1, -(1 - a)], c, zi=[(1 - a) * c[0]])[0]
    return out


TF = {}
for tf, w in TFW.items():
    nb = math.ceil(390 / w); rows = []
    for b in range(nb):
        s, e = b * w, min((b + 1) * w, 390); seg = B1[:, s:e]
        rows.append(np.stack([seg[:, 0, 0], seg[:, :, 1].max(1), seg[:, :, 2].min(1), seg[:, -1, 3], seg[:, :, 4].sum(1), np.full(N, s), np.full(N, e)], 1))
    A = np.stack(rows, 1); dayoff = (np.arange(N) * 390)[:, None]
    ts = (A[:, :, 5] + dayoff).reshape(-1); te = (A[:, :, 6] + dayoff).reshape(-1); A = A.reshape(N * nb, 7)
    hl = A[:, 1] - A[:, 2]; atr = np.convolve(hl, np.ones(20) / 20, "full")[:len(hl)]; atr[:20] = hl[:20].mean()
    TF[tf] = dict(nb=nb, w=w, ohlcv=A[:, :5], ema=ema_all(A[:, 3]), atr=np.maximum(atr, 1e-6), ts=ts, te=te)
RUN = {}
for tf in ("4h", "D"):
    w = TFW[tf]; R = np.zeros((N, 390, 5))
    for b in range(math.ceil(390 / w)):
        s, e = b * w, min((b + 1) * w, 390); seg = B1[:, s:e]
        R[:, s:e, 0] = seg[:, :1, 0]; R[:, s:e, 1] = np.maximum.accumulate(seg[:, :, 1], 1); R[:, s:e, 2] = np.minimum.accumulate(seg[:, :, 2], 1)
        R[:, s:e, 3] = seg[:, :, 3]; R[:, s:e, 4] = np.cumsum(seg[:, :, 4], 1)
    RUN[tf] = R.reshape(N * 390, 5)
G = {tf: {k: torch.tensor(v, dtype=torch.float32 if k not in ("ts", "te") else torch.long, device=DEV) for k, v in d.items() if k in ("ohlcv", "ema", "atr", "ts", "te")} for tf, d in TF.items()}
GR = {tf: torch.tensor(v, dtype=torch.float32, device=DEV) for tf, v in RUN.items()}
SPT = torch.tensor(SP, device=DEV, dtype=torch.float32)
print("timeframes ready:", {tf: len(d["atr"]) for tf, d in TF.items()})

# %% 3. Sample builder: tokens of every timeframe that end at or before t (4h / D: last token = the forming bar so far) + token times
NF = 10   # o h l c (4) + 5 EMAs, all as (x - price now) / ATR of that timeframe, + log-volume relative to the window


def build(k, t):
    """k: day indices, t: decision minutes (torch long). Returns tokens (n, 374, 10), token start / end times (absolute minutes), last 1m index."""
    j1 = k * 390 + (t - 570) - 1; P = G["1m"]["ohlcv"][j1, 3]; out, TS, TE = [], [], []
    for tf in TFS:
        L, w, nb = LEN[tf], TFW[tf], TF[tf]["nb"]; g = G[tf]
        if tf in ("4h", "D"):
            bcur = torch.div(t - 570 - 1, w, rounding_mode="floor"); last = (k * nb + bcur - 1).clamp(min=0)
            idx = (last[:, None] + torch.arange(-(L - 2), 1, device=DEV)[None, :]).clamp(min=0)
            f = GR[tf][j1]; fe = (2 / (SPT + 1))[None, :] * f[:, 3:4] + (1 - 2 / (SPT + 1))[None, :] * g["ema"][last]
            x = torch.cat([g["ohlcv"][idx], f[:, None, :]], 1); e = torch.cat([g["ema"][idx], fe[:, None, :]], 1); A = g["atr"][last]
            ts = torch.cat([g["ts"][idx], (k * 390 + bcur * w)[:, None]], 1); te = torch.cat([g["te"][idx], (j1 + 1)[:, None]], 1)
        else:
            last = (k * nb + torch.div(t - 570, w, rounding_mode="floor") - 1) if w > 1 else j1
            idx = (last[:, None] + torch.arange(-(L - 1), 1, device=DEV)[None, :]).clamp(min=0)
            x, e, A, ts, te = g["ohlcv"][idx], g["ema"][idx], g["atr"][last.clamp(min=0)], g["ts"][idx], g["te"][idx]
        A = A[:, None, None]; Pp = P[:, None, None]
        px = ((x[:, :, :4] - Pp) / A).clamp(-20, 20); pe = ((e - Pp) / A).clamp(-20, 20)
        lv = torch.log1p(x[:, :, 4:5]); lv = lv - lv.mean(1, keepdim=True)
        out.append(torch.cat([px, pe, lv], 2)); TS.append(ts); TE.append(te)
    return torch.cat(out, 1), torch.cat(TS, 1), torch.cat(TE, 1), j1


def targets(k, t, j1):
    """Causal future structure from minute t (same session only): 4 moves / ranges, return quintile, 4 break flags."""
    c, h, l = G["1m"]["ohlcv"][:, 3], G["1m"]["ohlcv"][:, 1], G["1m"]["ohlcv"][:, 2]; dend = k * 390 + 389; P = c[j1]
    out = []
    for H, tf in ((15, "15m"), (60, "1h")):
        jj = (j1[:, None] + 1 + torch.arange(H, device=DEV)[None, :]).minimum(dend[:, None]); A = G[tf]["atr"][(k * TF[tf]["nb"] + torch.div(t - 570, TFW[tf], rounding_mode="floor") - 1).clamp(min=0)]
        out += [((c[jj[:, -1]] - P) / A).clamp(-10, 10), ((h[jj].max(1).values - l[jj].min(1).values) / A).clamp(0, 20)]
    jj = (j1[:, None] + 1 + torch.arange(60, device=DEV)[None, :]).minimum(dend[:, None]); hi, lo = h[jj].max(1).values, l[jj].min(1).values
    brk = []
    for tf in ("1h", "4h"):
        nb, w = TF[tf]["nb"], TFW[tf]; last = (k * nb + torch.div(t - 570 - (1 if tf == "4h" else 0), w, rounding_mode="floor") - 1).clamp(min=0)
        brk += [(hi > G[tf]["ohlcv"][last, 1]).float(), (lo < G[tf]["ohlcv"][last, 2]).float()]
    return torch.stack(out, 1), torch.stack(brk, 1)


OFF = np.cumsum([0] + [LEN[tf] for tf in TFS]); NTOK = int(OFF[-1])
TFID = torch.tensor(np.concatenate([[i] * LEN[tf] for i, tf in enumerate(TFS)]), device=DEV)
POS = torch.tensor(np.concatenate([np.arange(LEN[tf]) for tf in TFS]), device=DEV)
x, ts, te, j1 = build(torch.tensor([300, 301], device=DEV), torch.tensor([700, 900], device=DEV))
print("tokens", tuple(x.shape), "finite", bool(torch.isfinite(x).all()), "| all tokens end by t:", bool((te <= (j1 + 1)[:, None]).all()))

# %% 4. Model and the aligned time-block mask
class CR1(nn.Module):
    def __init__(s, d=128, L=4, H=4):
        super().__init__(); s.inp = nn.Linear(NF, d); s.tf = nn.Embedding(len(TFS), d); s.pos = nn.Embedding(128, d)
        s.cls = nn.Parameter(torch.zeros(1, 1, d)); s.mask = nn.Parameter(torch.zeros(1, 1, d))
        s.enc = nn.TransformerEncoder(nn.TransformerEncoderLayer(d, H, 4 * d, 0.1, batch_first=True, norm_first=True), L)
        s.rec = nn.Linear(d, NF); s.fut = nn.Linear(d, 4); s.q5 = nn.Linear(d, 5); s.brk = nn.Linear(d, 4)
    def forward(s, x, m=None):
        h = s.inp(x)
        if m is not None: h = torch.where(m[:, :, None], s.mask.expand_as(h), h)
        h = s.enc(torch.cat([s.cls.expand(len(h), -1, -1), h + s.tf(TFID)[None] + s.pos(POS)[None]], 1)); c = h[:, 0]
        return c, s.rec(h[:, 1:]), s.fut(c), s.q5(c), s.brk(c)


def block_mask(ts, te, j1, nblk=2):
    """Hide every token, on every timeframe (EMA channels included), whose bar overlaps a random time block of 5, 15 or 60 minutes in the
    last two sessions, so no finer or coarser overlapping bar is left to copy from."""
    n = len(ts); m = torch.zeros_like(ts, dtype=torch.bool); now = (j1 + 1)[:, None]
    for _ in range(nblk):
        L = torch.tensor([5, 15, 60], device=DEV)[torch.randint(3, (n,), device=DEV)][:, None]
        a = now - L - torch.randint(0, 780, (n, 1), device=DEV)
        m |= (ts < a + L) & (te > a)
    return m


rg = np.random.default_rng(20261129); pre = np.arange(260, NPRE); VAL = np.zeros(N, bool); VAL[rg.choice(pre, len(pre) // 10, replace=False)] = True
TRD = torch.tensor([i for i in pre if not VAL[i]], device=DEV); VLD = torch.tensor(np.where(VAL)[0], device=DEV)
model = CR1().to(DEV); print(sum(p.numel() for p in model.parameters()) / 1e6, "M parameters | train days", len(TRD), "validation days", len(VLD))

# %% 5. Pre-train (about 30-40 min on an A100); validation = 10% of the pre-cutoff days, never trained on
STEPS, BS = 30000, 512; opt = torch.optim.AdamW(model.parameters(), 3e-4, weight_decay=0.01)
sched = torch.optim.lr_scheduler.OneCycleLR(opt, 3e-4, total_steps=STEPS, pct_start=0.05)
with torch.no_grad():                                                # return-quintile edges from training days
    kq = TRD[torch.randint(len(TRD), (20000,), device=DEV)]; tq = torch.randint(T0, T1 - 59, (20000,), device=DEV)
    _, _, _, jq = build(kq, tq); QE = torch.quantile(targets(kq, tq, jq)[0][:, 2], torch.tensor([0.2, 0.4, 0.6, 0.8], device=DEV))


def step_loss(pool, n, train=True):
    k = pool[torch.randint(len(pool), (n,), device=DEV)]; t = torch.randint(T0, T1 + 1, (n,), device=DEV)
    x, ts, te, j1 = build(k, t); m = block_mask(ts, te, j1); fy, by = targets(k, t, j1); qy = torch.bucketize(fy[:, 2], QE)
    _, r, fp, qp, bp = model(x, m)
    lr_ = ((r - x) ** 2)[m].mean(); lf = F.smooth_l1_loss(fp, fy); lq = F.cross_entropy(qp, qy); lb = F.binary_cross_entropy_with_logits(bp, by)
    return lr_ + lf + lq + lb, (lr_.item(), ((x ** 2)[m]).mean().item(), lf.item(), lq.item(), lb.item(), fp[:, 2].detach(), fy[:, 2], bp.detach(), by)


t0 = time.time(); LOG = []
for step in range(1, STEPS + 1):
    model.train()
    with torch.autocast("cuda", dtype=torch.bfloat16): l, _ = step_loss(TRD, BS)
    opt.zero_grad(); l.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); sched.step()
    if step % 1000 == 0:
        model.eval()
        with torch.no_grad(), torch.autocast("cuda", dtype=torch.bfloat16):
            _, (lr_, z, lf, lq, lb, fp, fy, bp, by) = step_loss(VLD, 4096, False)
        cor = torch.corrcoef(torch.stack([fp.float(), fy.float()]))[0, 1].item()
        LOG.append((step, l.item(), lr_, z, lf, lq, lb, cor))
        print(f"step {step} | val: hidden-block {lr_:.3f} (zero-guess {z:.3f}) future {lf:.3f} quintile {lq:.3f} (chance 1.609) breaks {lb:.3f} | "
              f"60m move corr {cor:+.3f} | {time.time() - t0:.0f}s", flush=True)
torch.save(model.state_dict(), "cr1_model.pt")

# %% 6. Export the reading (128 numbers) at every minute 09:35-15:59 of every day (test days included: reading only, never trained on)
model.eval(); EMB = np.zeros((N, T1 - T0 + 1, 128), np.float16); tt = torch.arange(T0, T1 + 1, device=DEV)
with torch.no_grad(), torch.autocast("cuda", dtype=torch.bfloat16):
    for k0 in range(260, N, 4):
        ks = torch.arange(k0, min(k0 + 4, N), device=DEV); kk = ks[:, None].expand(-1, len(tt)).reshape(-1); t_ = tt[None, :].expand(len(ks), -1).reshape(-1)
        e = model(build(kk, t_)[0])[0]; EMB[k0:k0 + len(ks)] = e.float().reshape(len(ks), len(tt), -1).cpu().numpy().astype(np.float16)
np.savez("cr1_embeddings.npz", days=DAYS, t0=T0, emb=EMB, cutoff=CUTOFF, val_days=DAYS[VAL], log=np.array(LOG))
with zipfile.ZipFile("cr1_results.zip", "w", zipfile.ZIP_STORED) as zf:
    for f in ("cr1_embeddings.npz", "cr1_model.pt"): zf.write(f)
print("cr1_results.zip", os.path.getsize("cr1_results.zip") // 1e6, "MB; days before index 260 have no reading (EMA warm-up)")

# %% 7. Download
from google.colab import files; files.download("cr1_results.zip")
