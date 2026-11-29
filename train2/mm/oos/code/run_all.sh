set -e
PY="nice -n 10 /home/replay/mm/venv/bin/python -I -W ignore"
for v in main sens; do
  BD=/home/replay/mm/oos/build_$v; O=/home/replay/mm/oos/out_$v; mkdir -p $O
  $PY ta_time_rules_hist_v1.py $BD /home/replay/mm/oos/VIX_History_ext.csv $O/hist_v1.json > $O/log_r12.txt 2>&1
  $PY ta_time_r3_hist_v1.py $BD /home/replay/mm/oos/VIX_History_ext.csv $O/hist_r3_v1.json > $O/log_r3.txt 2>&1
  $PY specialist_book_r2_v1.py $BD $O/book_r2 > $O/log_r2.txt 2>&1
  $PY combo_lite_v1.py $BD /home/replay/mm/oos/VIX_History_ext.csv /home/replay/mm/oos/overnight_ext_v1.parquet $O/combo > $O/log_lite.txt 2>&1
  echo "$v done"
done
echo ALL_DONE
