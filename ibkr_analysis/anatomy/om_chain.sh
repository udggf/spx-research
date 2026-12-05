#!/bin/bash
cd ~/mm/ag_work; PY=~/mm/venv/bin/python; rm -f om_out/chain.done
$PY -W ignore om_build_train2_v1.py > om_build.log 2>&1 && $PY -W ignore om_add_train2_v1.py > om_add.log 2>&1 && for k in noise planted; do nice -n 8 $PY -W ignore om_test_train2_v1.py $k > om_out/log_$k.txt 2>&1; done
echo OM_CHAIN_END > om_out/chain.done
