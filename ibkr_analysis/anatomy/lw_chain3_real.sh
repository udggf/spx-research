#!/bin/bash
set -euo pipefail
# LW + PX. MODE=real: THE ONE REAL RUN (needs lw_out/REAL_RUN_ALLOWED; refuses to start twice). MODE=noise: rehearses this same script on scrambled
# outcomes (tree OOFs come from chain 1; nets 1 seed, 1 epoch; the closes-only and network walk-forward branches are forced so they have run before).
MODE=${1:?real or noise}; case $MODE in real|noise) ;; *) exit 1;; esac
cd ~/mm/ag_work; export MODE; PY="nice -n 10 $HOME/mm/venv/bin/python -W ignore"; L=lw_out/chain3_$MODE.log; NS=""
$PY lw_preflight_train2_v1.py $MODE
if [ $MODE = real ]; then
  [ -f lw_out/REAL_RUN_ALLOWED ]
  ( set -o noclobber; date -u > lw_out/REAL_RUN_STARTED )
  trap 'mv -f lw_out/REAL_RUN_ALLOWED lw_out/REAL_RUN_USED' EXIT
else export LW_MAXEP=1; NS="--seeds 1"; fi
echo "== start $MODE $(date -u)" > $L; sha256sum lw_*.py px_*.py wm_lib.py lw_chain3_real.sh >> $L
$PY px_train2_v1.py $MODE > lw_out/px_$MODE.log 2>&1; echo "== px done $(date -u)" >> $L
if [ $MODE = real ]; then for s in folds wf; do $PY lw_train_train2_v1.py real $s B0 B1 B2 >> $L 2>&1; echo "== trees $s done $(date -u)" >> $L; done; fi
for n in N0 N2; do $PY lw_net_train2_v1.py $MODE folds $n $NS >> $L 2>&1; echo "== $n folds done $(date -u)" >> $L; done
# closes-only retrain (trees, nets) and network walk-forward, only for pairs the registered conditions leave open; S-tree can open in a later pass
for i in 1 2 3 4; do
  $PY lw_gates_train2_v1.py $MODE > lw_out/gates_${MODE}_$i.log 2>&1
  $PY lw_need_train2_v1.py $MODE > lw_out/need_$MODE.txt; need=$(cat lw_out/need_$MODE.txt)
  echo "== gates pass $i, still to train: [$need] $(date -u)" >> $L
  [ -n "$need" ] || break
  for job in $need; do                                                                      # job = wf:N2 or co:B2
    k=${job%%:*}; r=${job##*:}; s=folds; x=""; if [ $k = wf ]; then s=wf; else x="--co"; fi
    case $r in B*) $PY lw_train_train2_v1.py $MODE $s $r $x >> $L 2>&1;; N*) $PY lw_net_train2_v1.py $MODE $s $r $NS $x >> $L 2>&1;; esac
    echo "== $job done $(date -u)" >> $L
  done
done
$PY lw_gates_train2_v1.py $MODE > lw_out/gates_${MODE}_final.log 2>&1
echo "CHAIN3_END $MODE $(date -u)" >> $L
