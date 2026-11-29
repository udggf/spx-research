#!/usr/bin/env bash
# Stage 2 minute model on a CUDA GPU host (owner, 22 Nov 2026: --hardware a100_gpu; PREREG_STAGE2_DRAFT_v1.md approved as written).
# Bundle = audited 2016-2023 files only (lockbox / Massive holdout not included). Same versions as train2 (requirements_stage2.txt).
# PATCH1 (22 Nov 2026): type-safe journal / decision parquet writes, 7th self-check (full-size write), crash checkpoint + resume.
# usage:  bash run_stage2_a100.sh check                       -> checksums, CUDA, Python >= 3.11, install pinned libraries
#         bash run_stage2_a100.sh verify                      -> --verify-stage2 (must print 7/7 PASS with the CUDA GPU detected)
#         bash run_stage2_a100.sh run OUT_DIR                 -> the scored run (only after verify passes and the owner said launch)
#         bash run_stage2_a100.sh resume NEW_OUT_DIR CKPT     -> ONLY after a crash that came after "Saved crash-recovery checkpoint"
set -euo pipefail
cd "$(dirname "$0")"
MODE=${1:-check}; OUT=${2:-$PWD/stage2_minute_out}
ARGS=(--hardware a100_gpu --stage1-summary stage1_filter_out/stage1_filter_summary_v1.json
      --panel in/spy_1m_2016_2023_panel.parquet --daily in/spy_daily_to2023.csv --vix in/VIX_History_to2023.csv
      --dividends in/spy_dividends_to2023.csv --wave1a out/full --wave1b antigravity_replay/wave1b_v1
      --wave1b-extra antigravity_replay/wave1b_extra_v1 --exclude-csv LEARNER_EXCLUDE_LEVEL_COLUMNS_v1.csv)
case "$MODE" in
  check)
    sha256sum -c MANIFEST_SHA256.txt --quiet && echo "MANIFEST OK (all files match, PATCH1 included)"
    python -c "import sys; assert sys.version_info >= (3, 11), sys.version; print(\"python\", sys.version.split()[0])"
    python -c "import torch; assert torch.cuda.is_available(), \"NO CUDA GPU - stop\"; print(\"torch\", torch.__version__, \"| GPU:\", torch.cuda.get_device_name(0))"
    pip install -q -r requirements_stage2.txt
    python -c "import numpy, pandas, pyarrow, scipy, lightgbm, sklearn, torch; print(\"numpy\", numpy.__version__, \"pandas\", pandas.__version__, \"pyarrow\", pyarrow.__version__, \"scipy\", scipy.__version__, \"lightgbm\", lightgbm.__version__, \"sklearn\", sklearn.__version__, \"torch\", torch.__version__)" ;;
  verify)
    python antigravity_replay/a100_run_stage2_minute.py --verify-stage2 "${ARGS[@]}" 2>&1 | grep -v -i warning ;;
  run)
    if [ -e "$OUT" ]; then echo "REFUSED: $OUT already exists (one scored run per folder)"; exit 1; fi
    mkdir -p "$(dirname "$OUT")"
    python -u antigravity_replay/a100_run_stage2_minute.py --run "${ARGS[@]}" --out "$OUT" 2>&1 | tee "$(dirname "$OUT")/stage2_a100_run.log" ;;
  resume)
    CKPT=${3:?"usage: resume NEW_OUT_DIR CHECKPOINT_PKL"}
    if [ -e "$OUT" ]; then echo "REFUSED: $OUT already exists"; exit 1; fi
    test -f "$CKPT" || { echo "REFUSED: checkpoint $CKPT not found"; exit 1; }
    mkdir -p "$(dirname "$OUT")"
    python -u antigravity_replay/a100_run_stage2_minute.py --run "${ARGS[@]}" --out "$OUT" --resume-checkpoint "$CKPT" 2>&1 | tee "$(dirname "$OUT")/stage2_a100_resume.log" ;;
  *) echo "usage: $0 check|verify|run OUT_DIR|resume NEW_OUT_DIR CKPT"; exit 2 ;;
esac
