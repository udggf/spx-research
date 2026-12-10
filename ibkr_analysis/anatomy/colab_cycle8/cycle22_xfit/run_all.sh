#!/bin/sh
# cycle 22: four folds x 8 seeds on the laptop GPU; each fold in its own folder
B="/d/0dte/ibkr_analysis/anatomy/colab_cycle8"
k=1
for M in 2025-11 2025-12 2026-01 2026-02; do
  mkdir -p "$B/cycle22_xfit/fold_$M"; cd "$B/cycle22_xfit/fold_$M"
  for j in 1 2 3 4 5 6 7 8; do
    S=$((k*100+j))
    [ -f cycle17_preds_seed$S.csv ] || C22_HOLD=$M C17_SEED=$S C17_DATA="D:/0dte/ibkr_analysis/anatomy/colab_cycle8/cycle8_data.npz" C8_L=600 C8_D=128 C8_BS=2048 C8_EPOCHS=2 C8_SPE=500 "/d/0dte/torch_venv/Scripts/python.exe" -u ../../cycle22_xfit_seeds.py > run_seed$S.out 2>&1
  done
  k=$((k+1))
done
echo ALL DONE > "$B/cycle22_xfit/done22.flag"
