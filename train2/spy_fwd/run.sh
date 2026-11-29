#!/bin/bash
cd ~/spy_fwd && nice -n 5 ~/optvenv/bin/python spy_forward.py run >> run.log 2>&1 && ~/optvenv/bin/python spy_forward.py summary > /dev/null 2>&1
