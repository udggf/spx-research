#!/bin/bash
cd $HOME/opt_lab/gapgo
exec nice -n 5 $HOME/optvenv/bin/python -I gapgo_scan.py --run >> run.out 2>&1 < /dev/null
