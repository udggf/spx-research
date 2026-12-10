#!/usr/bin/env python3
"""PREREG K1 step 2 (`k1_kronos_modal_v1.py`): Kronos forecasts, as downloaded, inside a Modal container (third-party code never runs on train2).
  modal run k1_kronos_modal_v1.py --smoke     64 forecasts with Kronos-base, timed (for the cost gate)
  modal run k1_kronos_modal_v1.py --models base        (or base,small) the full run, 4 containers a model
Fixed by the plan: 400 one-minute bars in, 15 one-minute bars out, T=1.0, top_p=0.9, 5 sample paths averaged."""
import json, os
import modal

HERE = os.path.dirname(os.path.abspath(__file__))
K1 = os.path.join(HERE, "k1")
image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("git")
    .run_commands("git clone https://github.com/shiyu-coder/Kronos /kronos", "cd /kronos && git rev-parse HEAD > /kronos/COMMIT",
                  "pip install -r /kronos/requirements.txt", "pip install pyarrow huggingface_hub")
    .add_local_file(os.path.join(K1, "k1_bars.parquet"), "/job/k1_bars.parquet")
    .add_local_file(os.path.join(K1, "k1_decisions.parquet"), "/job/k1_decisions.parquet")
)
app = modal.App("k1-kronos-zero-shot", image=image)
_C = {}
IDS = {"base": "NeoQuasar/Kronos-base", "small": "NeoQuasar/Kronos-small"}


@app.function(gpu="A100", timeout=3300)  # owner 2 Dec: time it on a faster GPU, full run if the projection is under about US$2 (the L4 smoke projected about US$3.50)
def forecast(model_key: str, lo: int, hi: int, amp: bool = True) -> dict:
    import inspect, re, sys, time
    sys.path.insert(0, "/kronos")
    import numpy as np
    import pandas as pd
    import torch
    from model import Kronos, KronosTokenizer, KronosPredictor

    t0 = time.time()
    if model_key not in _C:
        tok = KronosTokenizer.from_pretrained("NeoQuasar/Kronos-Tokenizer-base"); mdl = Kronos.from_pretrained(IDS[model_key])
        kw = {"max_context": 512}
        if "device" in inspect.signature(KronosPredictor.__init__).parameters:
            kw["device"] = "cuda:0"
        _C[model_key] = KronosPredictor(mdl, tok, **kw)
    pred = _C[model_key]
    B = pd.read_parquet("/job/k1_bars.parquet"); D = pd.read_parquet("/job/k1_decisions.parquet").iloc[lo:hi]
    cols = ["open", "high", "low", "close", "volume", "amount"]
    Bv = B[cols]; ts = B["ts"]
    pb = inspect.signature(pred.predict_batch).parameters
    extra = {"verbose": False} if "verbose" in pb else {}
    torch.manual_seed(1000 + lo)
    # speed only (the weights are untouched): TF32 matmuls and, when amp is on, half-precision autocast
    torch.backends.cuda.matmul.allow_tf32 = True; torch.backends.cudnn.allow_tf32 = True
    pc, ph, pl = [], [], []
    t_pred = time.time(); CH = 96
    gs = D["g"].to_numpy()
    for i in range(0, len(gs), CH):
        dfs, xts, yts = [], [], []
        for g in gs[i:i + CH]:
            dfs.append(Bv.iloc[g - 399:g + 1].reset_index(drop=True))
            xts.append(ts.iloc[g - 399:g + 1].reset_index(drop=True))
            yts.append(pd.Series(pd.date_range(ts.iloc[g] + pd.Timedelta(minutes=1), periods=15, freq="1min")))
        with torch.autocast("cuda", dtype=torch.float16, enabled=amp):
            out = pred.predict_batch(df_list=dfs, x_timestamp_list=xts, y_timestamp_list=yts, pred_len=15, T=1.0, top_p=0.9, sample_count=5, **extra)
        for o in out:
            pc.append(float(o["close"].iloc[-1])); ph.append(float(o["high"].max())); pl.append(float(o["low"].min()))
    sec = time.time() - t_pred
    readme = open("/kronos/README.md", encoding="utf-8", errors="ignore").read()
    notes = [ln.strip()[:200] for ln in readme.splitlines() if re.search(r"20(24|25|26)|cut-?off|pre-?train", ln, re.I)][:12]
    return {"model": model_key, "lo": lo, "hi": hi, "pc": pc, "ph": ph, "pl": pl, "pred_seconds": round(sec, 1), "all_seconds": round(time.time() - t0, 1),
            "commit": open("/kronos/COMMIT").read().strip(), "torch": str(torch.__version__) + "", "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu",
            "readme_notes": notes}


@app.local_entrypoint()
def main(smoke: bool = False, models: str = "base", amp: bool = False):
    import numpy as np
    os.makedirs(os.path.join(K1, "preds"), exist_ok=True)
    n = json.load(open(os.path.join(K1, "k1_meta.json")))["n_decisions"]
    if smoke:
        r32 = forecast.remote("base", 0, 96, False)
        r = forecast.remote("base", 0, 96, True)
        import numpy as _np
        a = _np.array(r32["pc"]); b = _np.array(r["pc"])
        print("PARITY full precision vs half precision, same 96 decisions: full %.4f s a forecast, half %.4f s | forecast closes: correlation %.5f, mean |difference| %.3f dollars, non-finite in half %d" % (r32["pred_seconds"] / 96.0, r["pred_seconds"] / 96.0, float(_np.corrcoef(a, b)[0, 1]), float(_np.abs(a - b).mean()), int((~_np.isfinite(b)).sum())), flush=True)
        print("SMOKE: %d forecasts, prediction time %.1fs = %.4f s a forecast (whole call %.1fs) | gpu %s | torch %s | commit %s" % (
            len(r["pc"]), r["pred_seconds"], r["pred_seconds"] / len(r["pc"]), r["all_seconds"], r["gpu"], r["torch"], r["commit"]), flush=True)
        print("README lines with dates / pre-training:", r["readme_notes"], flush=True)
        print("first forecasts (close 15 minutes ahead):", [round(x, 2) for x in r["pc"][:5]], flush=True)
        return
    edges = [int(round(x)) for x in np.linspace(0, n, 5)]
    jobs = [(mk, edges[i], edges[i + 1], amp) for mk in models.split(",") for i in range(4)]  # full precision unless --amp
    print("[K1 Modal] launching %d jobs for %d decisions" % (len(jobs), n), flush=True)
    tot = 0.0
    for r in forecast.starmap(jobs, return_exceptions=True):
        if isinstance(r, Exception):
            print("JOB FAILED:", repr(r)[:300], flush=True); continue
        np.savez_compressed(os.path.join(K1, "preds", "%s_%d_%d.npz" % (r["model"], r["lo"], r["hi"])), pc=np.array(r["pc"]), ph=np.array(r["ph"]), pl=np.array(r["pl"]))
        tot += r["all_seconds"]
        print("  saved %s %d-%d: %d forecasts, %.0fs (commit %s)" % (r["model"], r["lo"], r["hi"], len(r["pc"]), r["all_seconds"], r["commit"][:10]), flush=True)
    print("[K1 Modal] DONE: GPU seconds in total %.0f" % tot, flush=True)
