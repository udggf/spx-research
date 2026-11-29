# Prompt for Antigravity: SPY direction rebuild, 15m + 60m (19 Nov 2026)

Paste the block below into Antigravity.

```text
Owner-approved task (19 Nov 2026): rebuild the SPY direction model for 15m and 60m with settings fixed in advance,
then test it ONCE on locked 2024-2025 SPY. The full plan is D:\0dte\two_tier\PREREG_2026-11-19_direction-rebuild-2024-25.md
- read it first and follow it exactly. Also read ml/diag_planted_signal.py and its .log (why the rebuild).

STAGE 1 ONLY for now (2018-2023; the 2024-2025 lock stays CLOSED):
1. Decide which feature sources cover 2024-2025 from file names / metadata only - never read 2024+ rows. Drop features
   whose sources do not. Write ml/rebuild_features.txt.
2. Build the 15m (21 decision times a day) and 60m (10:00, 11:00 ... 15:00, non-overlapping) datasets for 2018-2023.
3. Run the planted-signal selection over the 6-item menu (R1-R3, C1-C3), train 2018-2021, score 2022-2023, on planted
   targets only. Do NOT compute or print the real-direction IC of any menu item.
4. Retrain the winner per horizon on all of 2018-2023 (5 seeds). Save models. Write sha256 of the build script(s),
   rebuild_features.txt, the scoring script and the model files into the pre-registration.
5. Report to the owner: feature list size and what was dropped, the recovery table, the winner per horizon, the hashes.
   Then STOP.

Stage 2 (opening 2024-2025) starts only when the owner writes "open the lock" after reading your Stage 1 report.
Then: build 2024-2025 features with the frozen script, predict with the frozen models, score once with the PASS rules
in the pre-registration, append results (pass or fail) to it. No re-runs, no changed settings, no 2026+ data.

All earlier binding rules still apply (paper only, no secrets, git add specific files, times in AEST).
```
