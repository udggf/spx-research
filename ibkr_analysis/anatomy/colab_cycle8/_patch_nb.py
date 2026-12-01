import json, re
s = open("cycle8_train.py", encoding="utf8").read()
TAIL = r'''OUT = os.path.join(OUTD, "cycle8_preds.csv"); pd.DataFrame(rows).round(5).to_csv(OUT, index=False); say("saved", OUT, len(rows["date"]), "rows")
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
print("saved", ZP, round(os.path.getsize(ZP) / 2**20, 1), "MB: forecasts + training log + settings + the three trained models")
'''
HEAD = r'''import hashlib, json, zipfile, platform
OUTD = "/content" if os.path.isdir("/content") else "."; LOGL = []
def say(*a):
    t = " ".join(str(x) for x in a); print(t, flush=True); LOGL.append(t)
say("device:", dev,'''
rep = [
    ('print("device:", dev,', HEAD),
    ('print(f"days {D} ({dates[0]}..{dates[-1]})', 'say(f"days {D} ({dates[0]}..{dates[-1]})'),
    ('        print(f"[{name:5s}] epoch', '        say(f"[{name:5s}] epoch'),
    ('s", flush=True)\n        if np.mean(cors) > best:', 's")\n        if np.mean(cors) > best:'),
    ('    net.load_state_dict(state); PRED[name] = predict(net, np.arange(D))',
     '    net.load_state_dict(state); PRED[name] = predict(net, np.arange(D)); torch.save(state, os.path.join(OUTD, f"cycle8_model_{name}.pt")); say(f"[{name}] best check-period mean correlation {best:+.4f}; weights saved")'),
]
for a, b in rep:
    assert s.count(a) == 1, a[:50]
    s = s.replace(a, b)
i = s.index('OUT = "/content/cycle8_preds.csv"'); s = s[:i] + TAIL
compile(s, "train", "exec"); open("cycle8_train_v2.py", "w", encoding="utf8").write(s)
nb = json.load(open("RUN_ME_cycle8.ipynb", encoding="utf8"))
nb["cells"][2]["source"] = s.splitlines(keepends=True)
nb["cells"][3]["source"] = ["from google.colab import files\n", 'files.download("/content/cycle8_results.zip")']
md = "".join(nb["cells"][0]["source"]); j = md.index("3. Wait about")
md = md[:j] + ("3. Wait about 15-25 minutes. The file **`cycle8_results.zip`** downloads by itself at the end: the forecasts, the full training log, the settings and the three trained models, "
               "so the run can be checked and retraced later. Attach it to the chat with Claude.\n\nNothing here contains your trades or your strategy.")
nb["cells"][0]["source"] = md.splitlines(keepends=True)
for k, c in enumerate(nb["cells"]):
    if c["cell_type"] == "code":
        compile("".join(c["source"]), f"cell{k}", "exec")
json.dump(nb, open("RUN_ME_cycle8.ipynb", "w", encoding="utf8"), indent=1); json.dump(nb, open("cycle8_orderflow.ipynb", "w", encoding="utf8"), indent=1)
print("notebook rebuilt; all code cells compile")
