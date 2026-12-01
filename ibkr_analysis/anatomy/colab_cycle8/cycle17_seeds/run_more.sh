#!/bin/sh
# runs the four seeds one after another on the laptop GPU; outputs stay in this folder
cd "/d/0dte/ibkr_analysis/anatomy/colab_cycle8/cycle17_seeds"
for S in 15 16 17 18 19 20 21 22 23 24 25 26; do
  C17_SEED=$S C17_DATA="D:/0dte/ibkr_analysis/anatomy/colab_cycle8/cycle8_data.npz" C8_L=600 C8_D=128 C8_BS=2048 C8_EPOCHS=2 C8_SPE=500 "/d/0dte/torch_venv/Scripts/python.exe" -u ../cycle17_flow_seeds.py > run_seed$S.out 2>&1
done
echo ALL DONE > done19.flag
