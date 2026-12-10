"""Cycle 3: transformer sequence model on the laptop GPU. Tokens = last 96 one-minute bars + 48 five-minute bars + 32 fifteen-minute bars (45 channels
each: TA, trend, candle shape, Nison formations, MA / EMA events) + one context token (daily / 4h trend, levels, daily book flags).
Targets: option-like outcome for call / put under the quick exit and the run exit, plus the size of the next hour's move. Fit 2017-2022, select on 2023,
predict 2023+ (TUNE and CONFIRM rows are predicted here but only scored later on real quotes).
  D:\\0dte\\torch_venv\\Scripts\\python.exe confluence_v3_train.py"""
import os, json, math, time, numpy as np, pandas as pd, torch, torch.nn as nn, torch.nn.functional as Fn
AN = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(AN, "conf_v3_seq"); dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
torch.manual_seed(7); np.random.seed(7)
meta = pd.read_parquet(os.path.join(D, "meta.parquet")); LAB = np.load(os.path.join(D, "labels.npy")); CTX = np.load(os.path.join(D, "ctx.npy"))
TF = [("1m", 96), ("5m", 48), ("15m", 32)]
X = {t: torch.from_numpy(np.load(os.path.join(D, f"X_{t}.npy"))).to(dev) for t, _ in TF}; IDX = {t: torch.from_numpy(np.load(os.path.join(D, f"idx_{t}.npy"))).to(dev) for t, _ in TF}
cmu, csd = CTX.mean(0), CTX.std(0) + 1e-6; CT = torch.from_numpy((CTX - cmu) / csd).float().to(dev); Y = torch.from_numpy(LAB).float().to(dev)
YS = torch.tensor([10.0, 10.0, 20.0, 20.0, 1.0], device=dev)
date = meta.date.values; tr = np.nonzero(date < "2023-01-01")[0]; va = np.nonzero((date >= "2023-01-01") & (date < "2024-01-01"))[0]; te = np.nonzero(date >= "2023-01-01")[0]
ok = lambda ix: ix[(IDX["15m"][torch.from_numpy(ix).to(dev)] >= 40).cpu().numpy() & (IDX["5m"][torch.from_numpy(ix).to(dev)] >= 60).cpu().numpy()]
tr, va, te = ok(tr), ok(va), ok(te); C = X["1m"].shape[1]
# channel scaling from the training period (price channels are made window-relative below)
with torch.no_grad():
    ch_sd = {t: X[t][: int(IDX[t][int(tr[-1])])].std(0).clamp_min(1e-3) for t, _ in TF}


def batch(ix):
    ix = torch.as_tensor(ix, device=dev); toks = []
    for t, L in TF:
        end = IDX[t][ix]; win = end[:, None] + torch.arange(-L + 1, 1, device=dev)[None, :]; x = X[t][win]          # (B, L, C)
        cl = x[:, -1:, 3:4]; atr = x[:, -1:, 4:5].clamp_min(1e-4)
        px = ((x[:, :, 0:4] - cl) / atr).clamp(-12, 12); rest = (x[:, :, 5:] / ch_sd[t][5:]).clamp(-8, 8)
        toks.append(torch.cat([px, rest], -1))
    return toks, CT[ix], Y[ix] / YS


class Net(nn.Module):
    def __init__(self, cin, cctx, d=128, layers=4, heads=4):
        super().__init__()
        self.emb = nn.ModuleList([nn.Linear(cin, d) for _ in TF]); self.ctx = nn.Sequential(nn.Linear(cctx, d), nn.GELU(), nn.Linear(d, d))
        self.tfe = nn.Parameter(torch.randn(len(TF) + 1, d) * 0.02); self.pos = nn.ParameterList([nn.Parameter(torch.randn(L, d) * 0.02) for _, L in TF])
        enc = nn.TransformerEncoderLayer(d, heads, d * 2, dropout=0.15, batch_first=True, norm_first=True, activation="gelu")
        self.enc = nn.TransformerEncoder(enc, layers); self.norm = nn.LayerNorm(d); self.head = nn.Sequential(nn.Linear(2 * d, d), nn.GELU(), nn.Dropout(0.1), nn.Linear(d, 5))

    def forward(self, toks, ctx):
        seq = [self.ctx(ctx)[:, None, :] + self.tfe[-1]]
        for i, x in enumerate(toks):
            seq.append(self.emb[i](x) + self.pos[i][None] + self.tfe[i])
        h = self.norm(self.enc(torch.cat(seq, 1))); return self.head(torch.cat([h[:, 0], h[:, 1:].mean(1)], -1))


net = Net(C - 1, CT.shape[1]).to(dev); EPOCHS, BS, SPE = 14, 768, 420
opt = torch.optim.AdamW(net.parameters(), lr=4e-4, weight_decay=0.05); sched = torch.optim.lr_scheduler.OneCycleLR(opt, 4e-4, total_steps=EPOCHS * SPE, pct_start=0.1)
print(f"device {dev} | params {sum(p.numel() for p in net.parameters()):,} | train {len(tr):,} val {len(va):,} predict {len(te):,}", flush=True)


@torch.no_grad()
def predict(ix):
    net.eval(); out = []
    for i in range(0, len(ix), 4096):
        t, c, _ = batch(ix[i:i + 4096])
        with torch.autocast("cuda", dtype=torch.bfloat16, enabled=dev.type == "cuda"):
            out.append((net(t, c).float() * YS).cpu().numpy())
    return np.concatenate(out)


best, bestp = 1e9, os.path.join(D, "net_v3.pt"); t0 = time.time()
for ep in range(EPOCHS):
    net.train(); tot = 0.0
    for _ in range(SPE):
        ix = np.random.choice(tr, BS, replace=False); t, c, y = batch(ix)
        with torch.autocast("cuda", dtype=torch.bfloat16, enabled=dev.type == "cuda"):
            p = net(t, c)
        loss = Fn.smooth_l1_loss(p.float(), y); opt.zero_grad(set_to_none=True); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step(); sched.step(); tot += loss.item()
    pv = predict(va); yv = LAB[va]; vl = float(np.mean(np.abs(pv / YS.cpu().numpy() - yv / YS.cpu().numpy())))
    msg = f"ep {ep + 1:2d} train {tot / SPE:.4f} val {vl:.4f}"
    for j, nm in enumerate(("call quick", "put quick", "call run", "put run")):
        top = pv[:, j] >= np.quantile(pv[:, j], 0.98); msg += f" | {nm}: base {yv[:, j].mean():+.2f} top2% {yv[top, j].mean():+.2f}"
    msg += f" | move corr {np.corrcoef(pv[:, 4], yv[:, 4])[0, 1]:+.2f} | {time.time() - t0:.0f}s"; print(msg, flush=True)
    if vl < best:
        best = vl; torch.save(net.state_dict(), bestp)
net.load_state_dict(torch.load(bestp)); P = predict(te)
O = meta.iloc[te][["date", "e"]].reset_index(drop=True)
for j, nm in enumerate(("cq", "pq", "cr", "pr", "mv")):
    O[f"s_{nm}"] = P[:, j].astype(np.float32)
O.to_parquet(os.path.join(AN, "confluence_v3_preds.parquet"), index=False); print("saved confluence_v3_preds.parquet", len(O), "| best val", round(best, 4))
