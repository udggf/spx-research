You are an independent code auditor. Nothing below has been run on real outcomes yet; one real run follows if, and only if, the code is clean. The author of the code cannot audit it.

You get, in order: the pre-registration; an earlier independent audit of this code (findings F1-F8, "fix before run"); and the current code, in which the author says F1-F8 were fixed. Some code was added after that audit: in `lw_gates_train2_v1.py` the Gate 2 bootstrap and pass logic, gating of S-tree and Gate 2, and shuffled trade results in rehearsals; in `px_train2_v1.py` the fixed strata, the missing-minute filter, the noise mode and the last item of `shown`; and `lw_chain3_real.sh`, the script that performs the one real run.

Please:
1. Check each of F1-F8: is it really fixed, and did the fix introduce a new defect?
2. Read all of the code for new defects that could change a registered verdict (look-ahead, wrong sign, wrong population, wrong pairing, wrong bootstrap, a silently vacuous condition, a crash after outcomes have been read, a difference between the code and the pre-registration).
3. Check that `lw_chain3_real.sh` performs exactly the registered run, once, and cannot produce a pass it should not.

For each finding: file and line or function, what is wrong, a concrete case where it changes a result, and the exact fix. Separate blocking findings from minor ones. If a claim depends on something you cannot see, say so. Begin your answer with one line: either `CLEAN` or `FIX BEFORE RUN: <list>`.
