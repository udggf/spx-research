# Cycle 8: second-by-second order flow + the confluence inputs -> forecast of SPY's next 1 / 5 / 15 minutes.
# Market data only. Three models: order flow only, chart inputs only, both. Train: 3 Nov 2025 - 28 Feb 2026; check: Mar - Apr 2026;
# May - Oct 2026 is predicted but NOT scored here (it is read once, later, on real option quotes).
import os, time, numpy as np, pandas as pd, torch, torch.nn as nn, torch.nn.functional as Fn
DATA = next(p for p in ("/content/cycle8_data.npz", "cycle8_data.npz", os.path.join("colab_cycle8", "cycle8_data.npz")) if os.path.exists(p))
QUICK = bool(int(os.environ.get("QUICK", "0"))); dev = torch.device("cuda" if torch.cuda.is_available() else "cpu"); torch.manual_seed(7); np.random.seed(7)
import hashlib, json, zipfile, platform
OUTD = "/content" if os.path.isdir("/content") else "."; LOGL = []
def say(*a):
    t = " ".join(str(x) for x in a); print(t, flush=True); LOGL.append(t)
say("device:", dev, torch.cuda.get_device_name(0) if dev.type == "cuda" else "", "| data:", DATA)
Z = np.load(DATA, allow_pickle=False); C = Z["C"].astype(np.float32); dates = Z["dates"].astype(str)
bid = np.cumsum(Z["dbid"].astype(np.int64), 1) / 100.0; ask = bid + Z["sprc"].astype(np.float64) / 100.0          # prices are stored as 1-second changes in cents
bs, az = np.maximum(Z["bs"].astype(np.float64), 1), np.maximum(Z["az"].astype(np.float64), 1); mid = (bid + ask) / 2; D, S = bid.shape
r1 = np.diff(mid, axis=1, prepend=mid[:, :1]); c1 = np.cumsum(r1, 1); c2 = np.cumsum(r1 ** 2, 1); W = 300
m1 = (c1 - np.pad(c1, ((0, 0), (W, 0)))[:, :S]) / W; m2 = (c2 - np.pad(c2, ((0, 0), (W, 0)))[:, :S]) / W
sig = np.sqrt(np.maximum(m2 - m1 ** 2, 0.0)); sig = np.maximum(sig, 0.004)                  # $ per second, causal 300-second window
spr = np.clip((ask - bid) * 100 / 5.0, 0, 6); imb = (bs - az) / (bs + az); mdev = np.clip(((ask * bs + bid * az) / (bs + az) - mid) / np.maximum(ask - bid, 0.01), -1, 1)
T = lambda a: torch.from_numpy(np.ascontiguousarray(a, dtype=np.float32)).to(dev)
G = dict(r1=T(r1), mid=T(mid - mid[:, :1]), sig=T(sig), spr=T(spr), imb=T(imb), mdev=T(mdev), lbs=T(np.log1p(bs) / 8), laz=T(np.log1p(az) / 8))
tr_d = np.nonzero(dates < "2026-03-01")[0]; va_d = np.nonzero((dates >= "2026-03-01") & (dates <= "2026-04-30"))[0]
cmu = C[tr_d].reshape(-1, C.shape[2]).mean(0); csd = C[tr_d].reshape(-1, C.shape[2]).std(0) + 1e-6; CT = T(np.clip((C - cmu) / csd, -8, 8))
L = int(os.environ.get("C8_L", "300")); DM = int(os.environ.get("C8_D", "96")); HS = (60, 300, 900); ar = torch.arange(-L + 1, 1, device=dev)
say(f"days {D} ({dates[0]}..{dates[-1]}) | train {len(tr_d)} | check {len(va_d)} | later (not scored here) {D - len(tr_d) - len(va_d)}")


def batch(d, s):
    d = torch.as_tensor(d, device=dev); s = torch.as_tensor(s, device=dev); win = s[:, None] + ar[None, :]; dd = d[:, None].expand_as(win)
    sg = G["sig"][d, s][:, None]; m0 = G["mid"][d, s][:, None]
    x = torch.stack([(G["r1"][dd, win] / sg).clamp(-8, 8), ((G["mid"][dd, win] - m0) / (sg * L ** 0.5)).clamp(-8, 8), G["spr"][dd, win], G["imb"][dd, win], G["mdev"][dd, win],
                     G["lbs"][dd, win], G["laz"][dd, win]], -1)
    ctx = CT[d, (s // 60 - 15).clamp(0, CT.shape[1] - 1)]
    y = torch.stack([((G["mid"][d, s + h] - G["mid"][d, s]) / (G["sig"][d, s] * h ** 0.5)).clamp(-6, 6) for h in HS], -1)
    return x, ctx, y


class Net(nn.Module):
    def __init__(self, use_flow, use_ctx, cctx, d=None):
        super().__init__(); d = d or DM; self.d = d; self.uf, self.uc = use_flow, use_ctx
        self.stem = nn.Sequential(nn.Conv1d(7, d, 5, stride=2, padding=2), nn.GELU(), nn.Conv1d(d, d, 5, stride=2, padding=2), nn.GELU())
        self.pos = nn.Parameter(torch.randn(1, L // 4, d) * 0.02)
        self.enc = nn.TransformerEncoder(nn.TransformerEncoderLayer(d, 4, d * 2, dropout=0.1, batch_first=True, norm_first=True, activation="gelu"), 3, enable_nested_tensor=False)
        self.ctx = nn.Sequential(nn.Linear(cctx, 128), nn.GELU(), nn.Dropout(0.2), nn.Linear(128, d), nn.GELU())
        self.head = nn.Sequential(nn.Linear(2 * d, d), nn.GELU(), nn.Dropout(0.1), nn.Linear(d, len(HS)))

    def forward(self, x, ctx):
        f = self.enc(self.stem(x.transpose(1, 2)).transpose(1, 2) + self.pos).mean(1) if self.uf else torch.zeros(x.shape[0], self.d, device=x.device)
        c = self.ctx(ctx) if self.uc else torch.zeros_like(f)
        return self.head(torch.cat([f, c], -1))


S_LO, S_HI = 900, 21600                                                                   # 09:45:00 .. 15:30:00
grid_s = np.arange(S_LO, S_HI + 1, 60)                                                    # minute boundaries = decision minutes 585..930


@torch.no_grad()
def predict(net, day_idx):
    net.eval(); out = []
    for d in day_idx:
        x, c, _ = batch(np.full(len(grid_s), d), grid_s)
        with torch.autocast("cuda", dtype=torch.bfloat16, enabled=dev.type == "cuda"):
            out.append(net(x, c).float().cpu().numpy())
    return np.stack(out)                                                                  # [days, 346, 3]


def truth(day_idx):
    return np.stack([np.stack([np.clip((mid[d, grid_s + h] - mid[d, grid_s]) / (sig[d, grid_s] * h ** 0.5), -6, 6) for h in HS], -1) for d in day_idx])


EPOCHS, SPE, BS = (1, 15, 256) if QUICK else (int(os.environ.get("C8_EPOCHS", "6")), int(os.environ.get("C8_SPE", "500")), int(os.environ.get("C8_BS", "1024"))); PRED = {}; Yv = truth(va_d)
for name, uf, uc in (("flow", True, False), ("chart", False, True), ("both", True, True)):
    net = Net(uf, uc, CT.shape[2]).to(dev); opt = torch.optim.AdamW(net.parameters(), lr=3e-4, weight_decay=0.05)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, 3e-4, total_steps=EPOCHS * SPE, pct_start=0.1); best, t0 = -9, time.time(); state = None
    for ep in range(EPOCHS):
        net.train(); tot = 0.0
        for _ in range(SPE):
            x, c, y = batch(np.random.choice(tr_d, BS), np.random.randint(S_LO, S_HI + 1, BS))
            with torch.autocast("cuda", dtype=torch.bfloat16, enabled=dev.type == "cuda"):
                p = net(x, c)
            loss = Fn.smooth_l1_loss(p.float(), y); opt.zero_grad(set_to_none=True); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step(); sched.step(); tot += loss.item()
        Pv = predict(net, va_d); cors = [float(np.corrcoef(Pv[:, :, j].ravel(), Yv[:, :, j].ravel())[0, 1]) for j in range(len(HS))]
        top = np.abs(Pv[:, :, 1]) >= np.quantile(np.abs(Pv[:, :, 1]), 0.9); hit = float((np.sign(Pv[:, :, 1][top]) == np.sign(Yv[:, :, 1][top])).mean())
        say(f"[{name:5s}] epoch {ep + 1}/{EPOCHS} loss {tot / SPE:.4f} | check-period correlation 1m {cors[0]:+.3f} 5m {cors[1]:+.3f} 15m {cors[2]:+.3f} | strongest tenth right way (5m) {hit:.1%} | {time.time() - t0:.0f}s | about {(time.time() - t0) / (ep + 1) * (EPOCHS - ep - 1) / 60:.0f} min left for this model ({["flow", "chart", "both"].index(name) + 1} of 3)")
        if np.mean(cors) > best:
            best = float(np.mean(cors)); state = {k: v.detach().clone() for k, v in net.state_dict().items()}
    net.load_state_dict(state); PRED[name] = predict(net, np.arange(D)); torch.save(state, os.path.join(OUTD, f"cycle8_model_{name}.pt")); say(f"[{name}] best check-period mean correlation {best:+.4f}; weights saved")
rows = {"date": np.repeat(dates, len(grid_s)), "e": np.tile(570 + grid_s // 60, D)}
for name, P in PRED.items():
    for j, h in enumerate(HS):
        rows[f"{name}_{h}"] = P[:, :, j].ravel().astype(np.float32)
OUT = os.path.join(OUTD, "cycle8_preds.csv"); pd.DataFrame(rows).round(5).to_csv(OUT, index=False); say("saved", OUT, len(rows["date"]), "rows")
# ---- everything needed to check and retrace this run later, in ONE zip
sha = hashlib.sha256(open(DATA, "rb").read()).hexdigest()
cfg = dict(run="cycle 8 order flow", data_file=os.path.basename(DATA), data_sha256=sha, days=int(D), first_day=str(dates[0]), last_day=str(dates[-1]), train_until="2026-02-28",
           check="2026-03-01..2026-04-30", not_scored_here="2026-05-01 onward", window_seconds=L, d_model=DM, epochs=EPOCHS, steps_per_epoch=SPE, batch=BS,
           horizons_seconds=list(HS), seed=7, quick=QUICK, torch=torch.__version__, gpu=(torch.cuda.get_device_name(0) if dev.type == "cuda" else "cpu"),
           python=platform.python_version(), n_context_inputs=int(C.shape[2]))
json.dump(cfg, open(os.path.join(OUTD, "cycle8_config.json"), "w"), indent=1)
open(os.path.join(OUTD, "cycle8_log.txt"), "w").write(chr(10).join(LOGL) + chr(10))
np.savez_compressed(os.path.join(OUTD, "cycle8_ctx_norm.npz"), mean=cmu, std=csd, feats=Z["feats"])
ZP = os.path.join(OUTD, "cycle8_results.zip")
with zipfile.ZipFile(ZP, "w", zipfile.ZIP_DEFLATED) as zf:
    for fn in ["cycle8_preds.csv", "cycle8_log.txt", "cycle8_config.json", "cycle8_ctx_norm.npz"] + [f"cycle8_model_{n}.pt" for n in PRED]:
        zf.write(os.path.join(OUTD, fn), fn)
print("ALL DONE - the download starts now. Keep this tab open until cycle8_results.zip is in your Downloads.")
print("saved", ZP, round(os.path.getsize(ZP) / 2**20, 1), "MB: forecasts + training log + settings + the three trained models")
