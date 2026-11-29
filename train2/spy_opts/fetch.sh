#!/bin/bash
# SPY 1-minute option trade bars, Hugging Face syncster-data/historical-market-data (licence "other"), files 2016-2021 only.
set -e
B=https://huggingface.co/datasets/syncster-data/historical-market-data/resolve/main/data/options/1m/SPY
for y in 2016 2017 2018 2019 2020 2021; do
  [ -s $y.parquet ] && { echo "$y already here"; continue; }
  nice -n 10 curl -sSfL --retry 3 -o $y.part "$B/$y.parquet" && mv $y.part $y.parquet && echo "$y $(stat -c %s $y.parquet) bytes"
done
echo DONE
