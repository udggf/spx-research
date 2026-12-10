#!/usr/bin/env python3
"""PREREG_2026-12-04_learned-wick-check-and-reentry_v1.md, section 3 (networks): N0 (MLP on B0) and N2 (conv encoders per timeframe on the
candle sequences + B0 context). Same labels / modes / folds as lw_train_train2_v1.py. Mirroring in the batch; 3 seeds; trains on 5m closes
at minutes ending in 0, scores all rows. Usage: lw_net_train2_v1.py <mode> <scheme> <N0|N2> [--seeds 3] [--time-epoch]
Writes lw_out/oof_<mode>_<scheme>_<net>.parquet (same layout as the trees)."""
import json, os, sys, time
import numpy as np, pandas as pd, torch, torch.nn as nn
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
torch.set_num_threads(7)
OUT = os.path.join(HERE, "lw_out"); SEED = 20261204
MODE, SCHEME, NET = sys.argv[1], sys.argv[2], sys.argv[3]; NSEED = int(sys.argv[sys.argv.index("--seeds") + 1]) if "--seeds" in sys.argv else 3
TIME_ONLY = "--time-epoch" in sys.argv
CO = "--co" in sys.argv
FD = os.path.join(HERE, "lw_out_co") if CO else OUT; TAG = "_co" if CO else ""
MAXEP = int(os.environ.get("LW_MAXEP", "12")); assert MODE != "real" or MAXEP == 12         # shorter only to rehearse the plumbing
if MODE == "real": assert os.path.exists(os.path.join(OUT, "REAL_RUN_ALLOWED"))
sys.argv = [sys.argv[0], MODE, SCHEME, "B0"] + (["--co"] if CO else [])                                                  # reuse the tree script's data / label / mode code without training
import importlib.util
spec = importlib.util.spec_from_file_location("lwt", os.path.join(HERE, "lw_train_train2_v1.py")); src = open(spec.origin).read()
src = src[: src.index("def mirror(X, cols):")]                                               # data + labels only
G = {"__file__": spec.origin, "__name__": "lwt"}; exec(compile(src, spec.origin, "exec"), G)
D, TRAIN, FOLDS, COLS, MIR, log = G["D"], G["TRAIN"], G["FOLDS"], G["COLS"], G["MIR"], G["log"]
B0 = COLS["B0"]; XB0 = D[B0].to_numpy(np.float32); PERM = np.array([B0.index(MIR[c][0]) for c in B0]); SGN = np.array([MIR[c][1] for c in B0], np.float32)
SEQ = np.concatenate([np.load(os.path.join(FD, f"seq_{s}.npy")) for s in D["sym"].unique()], 0) if NET == "N2" else None
if SEQ is not None: assert len(SEQ) == len(D)
if SEQ is not None and MODE == "planted_shuf":                                               # wick channels (uw, lw, close location) from another day, same symbol / era / clock
    rng3 = np.random.default_rng(SEED + 2); key = pd.Series(np.arange(len(D)), index=pd.MultiIndex.from_arrays([D["sym"], D["di"], D["m"]]))
    for (sy, e), g in D.groupby(["sym", "era"]):
        ds = np.array(sorted(g["di"].unique())); sh = ds.copy(); rng3.shuffle(sh)
        while np.any(sh == ds): rng3.shuffle(sh)
        mp = dict(zip(ds, sh))
        src = key.reindex(pd.MultiIndex.from_arrays([g["sym"], g["di"].map(mp), g["m"]])).to_numpy(); ok = np.isfinite(src)
        tgt = g.index.to_numpy()[ok]; SEQ[tgt, :, 2:5] = SEQ[src[ok].astype(int), :, 2:5]
SPL = [(0, 30), (30, 54), (54, 71), (71, 86), (86, 97)]                                      # 1m, 5m, 15m(+forming), 1h(+forming), daily(+forming)


def mirror_ctx(x): return x[:, PERM] * torch.from_numpy(SGN)


def mirror_seq(s):                                                                           # gap, body -> negated; uw <-> lw; clv -> -clv
    return torch.stack([-s[..., 0], -s[..., 1], s[..., 3], s[..., 2], -s[..., 4], s[..., 5], s[..., 6]], -1)


class N2(nn.Module):
    def __init__(self, nctx):
        super().__init__()
        self.enc = nn.ModuleList([nn.Sequential(nn.Conv1d(7, 16, 3, padding=1), nn.ReLU(), nn.Conv1d(16, 16, 3, padding=1), nn.ReLU(), nn.Conv1d(16, 16, 3, padding=1), nn.ReLU()) for _ in SPL])
        self.ctx = nn.Sequential(nn.Linear(nctx, 32), nn.ReLU()); self.head = nn.Sequential(nn.Linear(16 * 2 * len(SPL) + 32, 32), nn.ReLU(), nn.Dropout(0.1), nn.Linear(32, 1))
    def forward(self, s, c):
        h = []
        for (a, b), e in zip(SPL, self.enc):
            z = e(s[:, a:b, :].transpose(1, 2)); h += [z.mean(-1), z[..., -1]]
        return self.head(torch.cat(h + [self.ctx(c)], 1)).squeeze(-1)


class N0(nn.Module):
    def __init__(self, nctx):
        super().__init__(); self.m = nn.Sequential(nn.Linear(nctx, 64), nn.ReLU(), nn.Linear(64, 64), nn.ReLU(), nn.Dropout(0.1), nn.Linear(64, 1))
    def forward(self, s, c): return self.m(c).squeeze(-1)


def ctx_arrays(ix, mu, sd):
    X = XB0[ix]; miss = ~np.isfinite(X); Z = np.where(miss, 0.0, np.clip((X - mu) / sd, -6, 6)).astype(np.float32); return Z, miss.astype(np.float32)


def fit_predict(tr, te):
    tr = tr[np.isfinite(D["y"].to_numpy()[tr]) & np.isin(D["sym"].to_numpy()[tr], TRAIN) & (D["m"].to_numpy()[tr] % 10 == 0)]
    dp = D["dpos"].to_numpy(); ud = np.unique(dp[tr]); cut = ud[int(len(ud) * 0.85)]
    itr, iva = tr[dp[tr] < cut - 20], tr[dp[tr] >= cut]
    Xtr = XB0[itr]; Xs = np.vstack([Xtr, Xtr[:, PERM] * SGN]); mu = np.nan_to_num(np.nanmean(Xs, 0)); sd = np.nanstd(Xs, 0); sd = np.where(sd > 0, sd, 1.0); del Xs   # audit F2
    # mu / sd fitted on the training rows and their mirrors, so partners share mu (up to sign) and sd: mirroring is exact in z-space
    def batch(ix):
        Z, M = ctx_arrays(ix, mu, sd); c = torch.from_numpy(np.concatenate([Z, M], 1)); s = torch.from_numpy(SEQ[ix].astype(np.float32)) if SEQ is not None else None
        return s, c
    def mirror_c(c):
        n = len(B0); Z, M = c[:, :n], c[:, n:]; Zm = Z[:, PERM] * torch.from_numpy(SGN); Mm = M[:, PERM]; return torch.cat([Zm, Mm], 1)   # exact (audit F2)
    y = D["y"].to_numpy(np.float32); pe = np.zeros(len(te)); loss_fn = nn.HuberLoss(delta=2.0)
    for k in range(NSEED):
        torch.manual_seed(SEED + k); rng = np.random.default_rng(SEED + k)
        net = (N2 if NET == "N2" else N0)(2 * len(B0)); opt = torch.optim.AdamW(net.parameters(), lr=1e-3, weight_decay=1e-4)
        best, bad, best_state = np.inf, 0, None
        for ep in range(MAXEP):
            t0 = time.time(); net.train(); order = rng.permutation(itr)
            for i in range(0, len(order), 2048):
                ix = np.sort(order[i:i + 2048]); s, c = batch(ix); yy = torch.from_numpy(y[ix])
                sm = mirror_seq(s) if s is not None else None; cm = mirror_c(c)
                ss = torch.cat([s, sm]) if s is not None else None; cc = torch.cat([c, cm]); yb = torch.cat([yy, -yy])
                opt.zero_grad(); l_ = loss_fn(net(ss, cc), yb); l_.backward(); opt.step()
            net.eval(); vl = 0.0; nv = 0
            with torch.no_grad():
                for i in range(0, len(iva), 8192):
                    ix = iva[i:i + 8192]; s, c = batch(ix); yy = torch.from_numpy(y[ix])
                    ss = torch.cat([s, mirror_seq(s)]) if s is not None else None; vl += float(loss_fn(net(ss, torch.cat([c, mirror_c(c)])), torch.cat([yy, -yy]))) * len(ix); nv += len(ix)
            vl /= max(nv, 1); log(NET, "seed", k, "epoch", ep, "val", round(vl, 5), "secs", round(time.time() - t0))
            if TIME_ONLY: json.dump({"epoch_seconds": time.time() - t0, "train_rows": int(len(itr))}, open(os.path.join(OUT, f"net_epoch_time_{NET}.json"), "w")); sys.exit(0)
            if vl < best - 1e-6: best, bad, best_state = vl, 0, {k_: v.clone() for k_, v in net.state_dict().items()}
            else:
                bad += 1
                if bad >= 2: break
        net.load_state_dict(best_state); net.eval()
        with torch.no_grad():
            for i in range(0, len(te), 8192):
                ix = te[i:i + 8192]; s, c = batch(ix)
                pe[i:i + 8192] += ((net(s, c) - net(mirror_seq(s) if s is not None else None, mirror_c(c))) / 2).numpy() / NSEED
    return pe


scores = np.full(len(D), np.nan); fold_col = np.zeros(len(D), int); dp = D["dpos"].to_numpy()
plan = [(k, np.where((D["fold"].to_numpy() != k) & ((dp < dp[D["fold"].to_numpy() == k].min() - 20) | (dp > dp[D["fold"].to_numpy() == k].max() + 20)))[0]) for k, _, _ in FOLDS] if SCHEME == "folds" else \
       [(k, np.where((D["fold"].to_numpy() < k) & (D["fold"].to_numpy() > 0) & (dp < dp[D["fold"].to_numpy() == k].min() - 20))[0]) for k in (3, 4, 5, 6)]
for k, tr in plan:
    te = np.where(D["fold"].to_numpy() == k)[0]; scores[te] = fit_predict(tr, te); fold_col[te] = k; log(NET, "fold", k, "done")
o = D[["sym", "di", "m", "era"]].copy(); o["fold"] = fold_col; o["score"] = scores.astype(np.float32); o["y"] = D["y"]
o.to_parquet(os.path.join(OUT, f"oof_{MODE}{TAG}_{SCHEME}_{NET}.parquet"), index=False); log("LW_NET_END")
