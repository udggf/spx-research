#!/bin/bash
cd ~/mm/ag_work; PY=~/mm/venv/bin/python; rm -f om_out/chain.done om_out/om_*.json om_out/omap_*.json
$PY -W ignore om_add_train2_v1.py > om_add.log 2>&1 && OM_TRUNC=1 $PY -W ignore om_add_train2_v1.py > om_trunc.log 2>&1 && $PY -W ignore om_ap_train2_v1.py > om_ap.log 2>&1 && for k in noise planted; do nice -n 8 $PY -W ignore om_test_train2_v1.py $k > om_out/log_$k.txt 2>&1; OM_AP=1 nice -n 8 $PY -W ignore om_test_train2_v1.py $k > om_out/log_ap_$k.txt 2>&1; done
echo OM_CHAIN_END > om_out/chain.done
