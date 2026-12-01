"""Cycle 22 on Modal: the 20 remaining leave-one-month-out order-flow runs (December runs 5-8, January 1-8, February 1-8).
Same training script and settings as the laptop runs (cycle22_xfit_seeds.py; window 600 s, width 128, batch 2,048, 2 epochs x 500 steps).
Launched from train2; results are written to ./cycle22_xfit/fold_<month>/ next to this file. Market data only.
  modal run modal_cycle22.py                 all 20 runs
  modal run modal_cycle22.py --smoke         one very short run to check the image and GPU (QUICK=1)"""
import os
import modal

HERE = os.path.dirname(os.path.abspath(__file__))
GPU = os.environ.get("C22_GPU", "A100")
image = (modal.Image.debian_slim(python_version="3.12")
         .pip_install("torch", "numpy", "pandas")
         .add_local_file(os.path.join(HERE, "cycle22_xfit_seeds.py"), "/job/cycle22_xfit_seeds.py")
         .add_local_file(os.path.join(HERE, "cycle8_data.npz"), "/job/cycle8_data.npz"))
app = modal.App("cycle22-xfit", image=image)
JOBS = [("2025-12", 200 + j) for j in range(5, 9)] + [("2026-01", 300 + j) for j in range(1, 9)] + [("2026-02", 400 + j) for j in range(1, 9)]


@app.function(gpu=GPU, timeout=3600)
def train(month: str, seed: int, quick: bool = False) -> dict:
    import subprocess, glob, time
    out = f"/tmp/run_{seed}"; os.makedirs(out, exist_ok=True)
    env = dict(os.environ, C22_HOLD=month, C17_SEED=str(seed), C17_DATA="/job/cycle8_data.npz", C8_L="600", C8_D="128", C8_BS="2048",
               C8_EPOCHS="2", C8_SPE="500", QUICK="1" if quick else "0")
    t0 = time.time(); p = subprocess.run(["python", "-u", "/job/cycle22_xfit_seeds.py"], cwd=out, env=env, capture_output=True, text=True)
    files = {os.path.basename(f): open(f, "rb").read() for f in glob.glob(f"{out}/cycle17_*") if not f.endswith(".pt")}
    files[f"run_seed{seed}.out"] = (p.stdout + p.stderr).encode()
    return dict(month=month, seed=seed, rc=p.returncode, seconds=round(time.time() - t0), files=files)


@app.local_entrypoint()
def main(smoke: bool = False):
    jobs = [("2025-12", 9999)] if smoke else JOBS
    for r in train.starmap([(m, s, smoke) for m, s in jobs], return_exceptions=True):
        if isinstance(r, Exception):
            print("FAILED:", repr(r)[:300], flush=True); continue
        d = os.path.join(HERE, "cycle22_xfit" + ("_smoke" if smoke else ""), f"fold_{r['month']}"); os.makedirs(d, exist_ok=True)
        for name, data in r["files"].items():
            open(os.path.join(d, name), "wb").write(data)
        tail = r["files"].get(f"run_seed{r['seed']}.out", b"").decode(errors="replace").strip().splitlines()[-1:]
        print(f"{r['month']} seed {r['seed']}: exit {r['rc']}, {r['seconds']} s | {tail}", flush=True)
