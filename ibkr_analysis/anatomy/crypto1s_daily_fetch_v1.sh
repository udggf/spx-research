#!/bin/bash
# train2, daily (owner 8 Dec 2026 "Sure"): fetch Binance 1-second files for BTC / ETH / SOL / XRP from the day after the newest file to yesterday (UTC).
# Binance publishes a day's file with a lag, so a missing day is simply tried again the next run. Read-only to anything live.
cd ~/mm/crypto1s || exit 1
y=$(date -u -d yesterday +%F)
for c in BTC ETH SOL XRP; do
  last=$(ls "$c" | tail -1 | sed 's/.parquet//')
  start=$(date -u -d "$last + 1 day" +%F)
  [[ "$start" > "$y" ]] && continue
  nice -n 15 ~/mm/venv/bin/python crypto_fetch_bulk_coin_v1.py "$c" "$start" "$y" "to${y//-/}" >> ~/mm/crypto1s/daily_fetch.log 2>&1
  echo "$(date -u +%FT%TZ) $c $start..$y newest now $(ls "$c" | tail -1)" >> ~/mm/crypto1s/daily_fetch.log
done
