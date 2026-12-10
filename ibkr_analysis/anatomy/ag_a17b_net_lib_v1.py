#!/usr/bin/env python3
"""Cycle A17b shared code (`ag_a17b_net_lib_v1.py`): the A16 network taken from `ag_a16_modal_moe_v1.py` AS TEXT, so the
training function and the model class are the A16 code, not a copy that could drift.
  - `train_fn()` returns the A16 training function (dataset path replaced; it also returns the best weights and the
    context mean / sd it standardised with).
  - `Net()` returns the model class; `score(F, models)` scores rows of a prep file the way the A16 trainer's own
    evaluation does (value output x 50, plus 25 x action probability, both stored as float16 as in the A16 files)."""
import os, textwrap
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F_

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "ag_a16_modal_moe_v1.py")).read()
MODEL_DIR = os.path.join(HERE, "a17_fwd", "model_s")
SEEDS = tuple(range(101, 113))


def train_fn():
    fn = SRC[SRC.index("def train_fold_seed("):SRC.index("@app.local_entrypoint()")]
    for a, b in (('np.load("/job/ag_a16_dataset.npz")', 'np.load(DATA_NPZ)'),
                 ('        "q_te": q_te, "p_te": p_te, "g_te": g_te,\n', '        "q_te": q_te, "p_te": p_te, "g_te": g_te,\n        "state": best_state, "mu_c": mu_c, "sd_c": sd_c,\n')):
        assert fn.count(a) == 1, a
        fn = fn.replace(a, b)
    ns = {"_CACHE": {}, "DATA_NPZ": os.path.join(HERE, "ag_a16_dataset.npz")}
    exec(compile(fn, "ag_a16_modal_moe_v1.py[train_fold_seed]", "exec"), ns)
    return ns["train_fold_seed"]


def Net():
    cls = textwrap.dedent(SRC[SRC.index("    class ContextSwitchMoE(nn.Module):"):SRC.index("    model = ContextSwitchMoE(")])
    ns = {"torch": torch, "nn": nn, "F": F_}
    exec(compile(cls, "ag_a16_modal_moe_v1.py[ContextSwitchMoE]", "exec"), ns)
    return ns["ContextSwitchMoE"]


def load_models():
    cls = Net(); out = []
    for s in SEEDS:
        ck = torch.load(os.path.join(MODEL_DIR, "S_s%d.pt" % s), weights_only=False)
        m = cls(d_1m=12, d_5m=10, d_ctx=48); m.load_state_dict(ck["state"]); m.eval()
        out.append((m, ck["mu_c"], ck["sd_c"]))
    return out


OFFS1 = np.arange(-23, 1, dtype=np.int64)[None, :]
OFFS5 = np.array([-35, -30, -25, -20, -15, -10, -5, 0], dtype=np.int64)[None, :]


def tensors(F, rows):
    """The network inputs of the given decision rows: (n, 24, 12), (n, 8, 10), (n, 48) raw context."""
    gk = F["dec_gk"].astype(np.int64)[rows]; ds = F["day_start_rth"].astype(np.int64)[gk][:, None]
    return (F["X1m"][np.maximum(gk[:, None] + OFFS1, ds)].astype(np.float32), F["X5m"][np.maximum(gk[:, None] + OFFS5, ds)].astype(np.float32),
            F["Xctx"][rows][:, :48].astype(np.float32))


@torch.no_grad()
def score(F, models, rows):
    """(seeds, n, 6) scores for the given rows."""
    s1, s5, ctx = tensors(F, rows); s1 = torch.from_numpy(s1); s5 = torch.from_numpy(s5); out = []
    for m, mu, sd in models:
        c = torch.from_numpy(np.clip((ctx - mu) / sd, -6.0, 6.0).astype(np.float32)); q, p = [], []
        for i in range(0, len(c), 4096):
            qp, lg7, _ = m(s1[i:i + 4096], s5[i:i + 4096], c[i:i + 4096])
            q.append((qp * 50.0).numpy().astype(np.float16)); p.append(F_.softmax(lg7, dim=-1)[:, 1:].numpy().astype(np.float16))
        out.append(np.concatenate(q).astype(np.float32) + 25.0 * np.concatenate(p).astype(np.float32))
    return np.stack(out)
