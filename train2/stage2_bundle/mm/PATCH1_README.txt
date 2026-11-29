PATCH1 (Claude, 22 Nov 2026) - after the Colab run crashed at the path-0 journal parquet write (L1_regime mixed float / text).
Changed: antigravity_replay/engine.py (L1_regime always a text label, L1_vix_prev always float),
         antigravity_replay/a100_run_stage2_minute.py (parquet_safe before every parquet write; checkpoint of the 28 split
         predictions right after the fits + --resume-checkpoint; new self-check 7 = full-year journal + decisions parquet
         write/read), run_stage2_a100.sh (resume mode, output parent folder created), MANIFEST_SHA256.txt.
Not changed: the PREREG, every design constant, the data, the model, the gates.
Proof: self-check 7/7 PASS on train2 with the patch; check 7 FAILS against the old engine with exactly the Colab error.
