#!/bin/bash
set -euo pipefail
# LW, amended (prereg section 15): trees only. MODE=real: THE ONE REAL RUN (needs lw_out/REAL_RUN_ALLOWED; refuses to start twice).
# MODE=noise: rehearses this same script on scrambled outcomes (tree OOFs come from chain 1; the closes-only branch is forced once).
MODE=${1:?real or noise}; case $MODE in real|noise) ;; *) exit 1;; esac
unset LW_SMOKE; cd ~/mm/ag_work; PY="nice -n 10 $HOME/mm/venv/bin/python -W ignore"; L=lw_out/chain3_$MODE.log
$PY lw_preflight_train2_v1.py $MODE
if [ $MODE = real ]; then
  [ -f lw_out/REAL_RUN_ALLOWED ]
  ( set -o noclobber; date -u > lw_out/REAL_RUN_STARTED )
  trap 'mv -f lw_out/REAL_RUN_ALLOWED lw_out/REAL_RUN_USED' EXIT
fi
if [ $MODE = noise ]; then export LW_SMOKE=1; rm -f lw_out/oof_noise_co_* lw_out/oof_noise_pl*; fi                                           # rehearsal: one fold, one seed
echo "== start $MODE $(date -u)" > $L; sha256sum lw_*.py wm_lib.py lw_chain3_real.sh >> $L
if [ $MODE = real ]; then for s in folds wf; do $PY lw_train_train2_v1.py real $s B0 B1 B2 >> $L 2>&1; echo "== trees $s done $(date -u)" >> $L; done; fi
# closes-only retrain, only for pairs the registered conditions leave open; S-tree can open in a later pass
for i in 1 2 3 4; do
  $PY lw_gates_train2_v1.py $MODE > lw_out/gates_${MODE}_$i.log 2>&1
  $PY lw_need_train2_v1.py $MODE > lw_out/need_$MODE.txt; need=$(cat lw_out/need_$MODE.txt)
  echo "== gates pass $i, still to train: [$need] $(date -u)" >> $L
  [ -n "$need" ] || break
  for job in $need; do
    case $job in co:*) $PY lw_train_train2_v1.py $MODE folds ${job##*:} --co >> $L 2>&1;; pl:*) $PY lw_train_train2_v1.py $MODE folds B2 --placebo ${job##*:} >> $L 2>&1;; esac
    echo "== $job done $(date -u)" >> $L
  done
done
$PY lw_gates_train2_v1.py $MODE > lw_out/gates_${MODE}_final.log 2>&1
echo "CHAIN3_END $MODE $(date -u)" >> $L
