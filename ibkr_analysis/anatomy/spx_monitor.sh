#!/bin/bash
# train2 ~/spxopt/monitor.sh: prints the lines of the SPX pull logs worth acting on (used by Claude's Monitor over ssh).
cd ~/spxopt; mkdir -p data chain; touch watcher.log data/download.log chain/download.log
tail -n 0 -F watcher.log data/download.log chain/download.log 2>/dev/null \
  | grep --line-buffered -E 'key file|ended|gave up|estimate|STOP|ERROR|Traceback|rror|done:|days already|days on disk|above the cap|No key|readable by others|, (1|100|200|300|400|500|600|700) days\)|: [0-9,]+ contracts .*, (25|500|1000|1500|2000|2500|3000) days\)'
