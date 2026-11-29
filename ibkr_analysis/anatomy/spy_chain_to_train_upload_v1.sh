#!/usr/bin/env bash
# Sends the compact SPY option chain files to the training server as spy_chain_to_train_v1.py writes them.
# A file is deleted from the laptop staging folder only after the server reports the same size.
# The raw originals in D:\0dte\databento are never touched. Run in Git Bash; safe to run again after a stop.
STAGE="/d/0dte/databento/_to_train"
REMOTE=train2
RDIR="mm/in/owner_spy_chain_20251103_20261030"
SSHO="-o ConnectTimeout=30 -o ServerAliveInterval=30"

ssh $SSHO $REMOTE "mkdir -p ~/$RDIR/options" || { echo "cannot reach $REMOTE"; exit 1; }
fails=0
while true; do
  n=0
  for f in "$STAGE"/options/*.parquet; do
    [ -e "$f" ] || continue
    b=$(basename "$f"); sz=$(stat -c %s "$f")
    rs=""
    if scp -q $SSHO "$f" "$REMOTE:$RDIR/options/.$b.part"; then
      rs=$(ssh $SSHO $REMOTE "mv ~/$RDIR/options/.$b.part ~/$RDIR/options/$b && stat -c %s ~/$RDIR/options/$b")
    fi
    if [ "$rs" = "$sz" ]; then
      echo "$b $sz" >> "$STAGE/uploaded.txt"; rm -f "$f"; n=$((n+1)); fails=0
      echo "$(date +%H:%M) sent $b ($((sz / 1048576)) MB), $(wc -l < "$STAGE/uploaded.txt") sent in all"
    else
      fails=$((fails+1)); echo "$(date +%H:%M) FAILED $b (try $fails); will retry"
      [ $fails -ge 30 ] && { echo "STOP: 30 failures in a row"; exit 1; }
      sleep 30
    fi
  done
  if [ -e "$STAGE/CONVERT_DONE" ] && ! ls "$STAGE"/options/*.parquet >/dev/null 2>&1; then
    scp -q $SSHO "$STAGE/manifest.csv" "$REMOTE:$RDIR/manifest.csv" && echo "UPLOAD_DONE $(wc -l < "$STAGE/uploaded.txt") files"
    break
  fi
  [ $n = 0 ] && sleep 30
done
