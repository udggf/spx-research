You are an independent code and statistics auditor. No real outcome of this test has been read yet. One real run follows if, and only if, this is clean. The author of the code cannot audit it.

Below: the pre-registration, whose section 15 is an amendment written after the planted-effect rehearsal failed (section 12), then the code. Two independent designers proposed the amendment; one of them may be an earlier answer of yours. Judge the text and code on their merits, not by who proposed what.

Please check:
1. Is the new statistic valid, with the right sign, the right null, and no bias that could produce a false pass under "the extra columns add nothing"? Include the case where the smaller model is imperfectly fitted.
2. Does the code do exactly what section 15 says (`cvals`, `boot_c`, `test`, the gating of S-tree and Gate 2, the closes-only retrain, the trip-wires, the pass / information-only logic)?
3. Are the safety rehearsals (`lw_chain4.sh`, and the new modes in `lw_train_train2_v1.py`) the right controls, and are they coded correctly?
4. Can `lw_preflight_train2_v1.py` and `lw_chain3_real.sh` let a run start, or produce a pass, that they should not?
5. Is any conclusion in section 15 stronger than the test supports?

For each finding: function or statement, what is wrong, a concrete case where it changes a result, and the exact fix. Separate blocking from minor. Begin with one line: `CLEAN` or `FIX BEFORE RUN: <list>`.
