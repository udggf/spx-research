#!/bin/bash
set -euo pipefail
# LW + PX: THE ONE REAL RUN. Needs lw_out/REAL_RUN_ALLOWED (clean audit, passed rehearsals, prereg updated). Refuses to start twice.
cd ~/mm/ag_work; PY="nice -n 10 $HOME/mm/venv/bin/python -W ignore"; L=lw_out/chain3.log
[ -f lw_out/REAL_RUN_ALLOWED ] || { echo "not allowed"; exit 1; }
[ ! -f lw_out/REAL_RUN_STARTED ] || { echo "already started once"; exit 1; }
date -u > lw_out/REAL_RUN_STARTED; echo "== start $(date -u)" > $L
for s in folds wf; do $PY lw_train_train2_v1.py real $s B0 B1 B2 >> $L 2>&1; echo "== trees $s done $(date -u)" >> $L; done
for s in folds wf; do for n in N0 N2; do $PY lw_net_train2_v1.py real $s $n >> $L 2>&1; echo "== $n $s done $(date -u)" >> $L; done; done
# closes-only retrain, only for pairs that meet conditions 1, 2 and the rest of 3 (pass = null); repeated because S-tree opens only after C-tree / W-tree are decided
for i in 1 2 3; do
  $PY lw_gates_train2_v1.py real > lw_out/gates_real_$i.log 2>&1
  need=$($PY - <<'PY'
import json, os
g = json.load(open("lw_out/gates_real.json")); P = {"C-tree": ("B2", "B0"), "W-tree": ("B2", "B1"), "S-tree (gated)": ("B1", "B0"), "C-net": ("N2", g.get("c_net_small", "B0"))}
print(" ".join(sorted({r for n, t in g["tests"].items() if "pass" in t and t["pass"] is None for r in P[n] if not os.path.exists(f"lw_out/oof_real_co_folds_{r}.parquet")})))
PY
)
  echo "== gates pass $i, closes-only retrain needed: [$need] $(date -u)" >> $L
  [ -n "$need" ] || break
  for r in $need; do
    case $r in B*) $PY lw_train_train2_v1.py real folds $r --co >> $L 2>&1;; N*) $PY lw_net_train2_v1.py real folds $r --co >> $L 2>&1;; esac
  done
done
$PY lw_gates_train2_v1.py real > lw_out/gates_real_final.log 2>&1
$PY px_train2_v1.py real > lw_out/px_real.log 2>&1
echo "CHAIN3_END $(date -u)" >> $L
