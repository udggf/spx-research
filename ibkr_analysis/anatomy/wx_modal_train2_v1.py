#!/usr/bin/env python3
"""Interaction test on Modal: one container per (label, arm, fold). Same fit as lw_train_train2_v1.py fit_predict (LightGBM 4.7.0, same parameters, seeds, purges, mirroring).
Run on train2:  modal_venv/bin/modal run wx_modal_train2_v1.py --jobs "noise:J noise:M ..."   Arms: J (free) M (wicks may not meet momentum) R (no wicks) JP MP (wicks from other days) B0 (parity check, baseline columns only)"""
import json, os, sys, time
import modal
app = modal.App("wx-interaction"); vol = modal.Volume.from_name("wx-pack", create_if_missing=True)
img = modal.Image.debian_slim(python_version="3.12").apt_install("libgomp1").pip_install("lightgbm==4.7.0", "numpy==2.5.5", "pandas==3.1.1")
SEED = 20261204
P = dict(objective="huber", alpha=2.0, num_leaves=31, max_depth=6, min_data_in_leaf=2000, learning_rate=0.03, feature_fraction=0.5, bagging_fraction=0.5, bagging_freq=1, deterministic=True, force_row_wise=True, verbose=-1)


@app.function(image=img, volumes={"/pk": vol}, cpu=8.0, memory=20480, timeout=5400, retries=2, max_containers=40)
def fit(lab: str, arm: str, fold: int):
    import lightgbm as lgb, numpy as np
    t0 = time.time(); vol.reload(); M = json.load(open("/pk/meta.json")); z = np.load("/pk/meta.npz"); sym, dpos, fo = z["sym"], z["dpos"], z["fold"]; names = list(z["names"]); y = np.load(f"/pk/y_{lab}.npy")
    X = np.load("/pk/X.npy", mmap_mode="r"); CS = M["CS"]; nR, nW = len(M["REST"]), len(M["WICK"]); use = list(range(len(CS))); p = dict(P, num_threads=8)
    if arm == "R": use = list(range(nR))
    if arm == "B0": use = [CS.index(c) for c in M["B0"]]
    perm, sgn = np.array(M["perm"]), np.array(M["sgn"], np.float32); pos = {c: i for i, c in enumerate(use)}; pm = np.array([pos[perm[c]] for c in use]); sg = sgn[use]
    if arm in ("M", "MP"):
        non = [CS.index(c) for c in M["NON"]]; p["interaction_constraints"] = [list(range(nR)), sorted(non + list(range(nR, nR + nW)))]
    def grab(ix):
        A = np.asarray(X[ix][:, use], dtype=np.float32)
        if arm in ("JP", "MP"): A[:, nR:] = np.load("/pk/XPL.npy", mmap_mode="r")[ix]
        return A
    def mirror(A): return A[:, pm] * sg
    te = np.where(fo == fold)[0]; lo, hi = dpos[te].min(), dpos[te].max(); tr = np.where((fo != fold) & ((dpos < lo - 20) | (dpos > hi + 20)))[0]
    tr = tr[np.isfinite(y[tr]) & np.isin(sym[tr], [names.index(s) for s in M["TRAIN"]])]; ud = np.unique(dpos[tr]); cut = ud[int(len(ud) * 0.85)]
    itr, iva = tr[dpos[tr] < cut - 20], tr[dpos[tr] >= cut]
    def mat(ix): A = grab(ix); return np.vstack([A, mirror(A)]), np.concatenate([y[ix], -y[ix]])
    Xt, yt = mat(itr); dt = lgb.Dataset(Xt, yt, free_raw_data=False); Xv, yv = mat(iva); dv = lgb.Dataset(Xv, yv, reference=dt, free_raw_data=False); Xe = grab(te); Xm = mirror(Xe); pe = np.zeros(len(te)); nt = []; mixed = 0; wick_only = 0
    mom = {CS.index(c) for c in M["MOM"]}; wk = set(range(nR, nR + nW))
    for k in range(5):
        b = lgb.train(dict(p, seed=SEED + k, bagging_seed=SEED + k, feature_fraction_seed=SEED + k), dt, num_boost_round=1500, valid_sets=[dv], callbacks=[lgb.early_stopping(100, verbose=False)])
        n = max(b.best_iteration or 1500, 100); nt.append(n); pe += (b.predict(Xe, num_iteration=n) - b.predict(Xm, num_iteration=n)) / 2 / 5
        if arm in ("J", "M"):                                                                # what the trees really combine: branches that use a wick and a momentum column together
            def walk(nd, s):
                nonlocal mixed
                if "split_feature" not in nd: mixed += bool(s & wk) and bool(s & mom); return
                s = s | {use[nd["split_feature"]]}; walk(nd["left_child"], s); walk(nd["right_child"], s)
            for tr_ in b.dump_model(num_iteration=n)["tree_info"]: walk(tr_["tree_structure"], frozenset())
    assert arm != "M" or mixed == 0, "constraint not respected"
    return dict(lab=lab, arm=arm, fold=fold, trees=nt, mixed_branches=int(mixed), secs=round(time.time() - t0), te=te.astype(np.int32).tobytes(), score=pe.astype(np.float32).tobytes())


@app.function(image=img, volumes={"/pk": vol}, cpu=2.0, timeout=900)
def hashes():
    import hashlib
    vol.reload(); return {f: hashlib.sha256(open(os.path.join("/pk", f), "rb").read()).hexdigest() for f in sorted(os.listdir("/pk")) if f != "manifest.json"}


@app.local_entrypoint()
def main(jobs: str, folds: str = "1 2 3 4 5 6"):
    H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "wxres"); os.makedirs(R, exist_ok=True); J = [tuple(j.split(":")) for j in jobs.split()]; F = [int(f) for f in folds.split()]; T0 = time.time(); sec = 0
    if any(l.startswith("real") for l, _ in J): assert os.path.exists(os.path.join(H, "lw_out", "WX_RUN_ALLOWED"))
    man = json.load(open(os.path.join(H, "wxpack", "manifest.json")))["files"]; vh = hashes.remote(); bad = [f for f, h in man.items() if vh.get(f) != h]; assert not bad, ("files on Modal differ from the local pack", bad)
    for l, a in J:
        for f in F:
            for e in (".te", ".sc", ".json"):
                q = os.path.join(R, f"{l}__{a}__{f}{e}"); os.path.exists(q) and os.remove(q)   # never reuse an older result
    for r in fit.starmap([(l, a, f) for l, a in J for f in F], order_outputs=False):
        b = os.path.join(R, f"{r['lab']}__{r['arm']}__{r['fold']}"); open(b + ".te", "wb").write(r["te"]); open(b + ".sc", "wb").write(r["score"]); sec += r["secs"]
        json.dump({k: r[k] for k in ("fold", "trees", "mixed_branches", "secs")}, open(b + ".json", "w")); print(r["lab"], r["arm"], "fold", r["fold"], r["trees"], "mixed", r["mixed_branches"], r["secs"], "s", flush=True)
    print("WX_MODAL_END", "container seconds", sec, "approx cost $%.2f" % (sec * (8 * 0.0000131 + 20 * 0.00000222)), "wall", round(time.time() - T0))
