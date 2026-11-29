#!/bin/bash
# Rerun the backtests that read 1-minute highs / lows, on hf_spy_stock_1m_clean.parquet (27 Nov 2026).
cd /d/0dte/ibkr_analysis/anatomy/rerun_clean_20261127
PY="py -3.14 -I -X utf8"
for ind in new0 vwap candles or5 or15; do $PY open30_screen_v1_clean.py $ind open30_${ind}_clean.json open > open30_${ind}.log 2>&1; done
for ind in new0 vwap candles rng30 dayrng; do $PY open30_screen_v1_clean.py $ind close30_${ind}_clean.json close > close30_${ind}.log 2>&1; done
(cd ../../paper_bots && $PY backtest_real_spx_v1_clean.py > ../anatomy/rerun_clean_20261127/backtest_real_spx_clean.log 2>&1)
(cd ../.. && $PY owner_trades_chart_tags_v1_clean.py > anatomy/rerun_clean_20261127/owner_trades_tags_clean.log 2>&1)
$PY ytc_beggs_backtest_v1.py > ytc.log 2>&1
$PY volman_5m_backtest_v1.py > volman.log 2>&1
echo ALL DONE > done.txt
