1. **Yes.** My earlier blocking claim was incorrect on the actual call path. The proving line is `def load_cands(): return add_urel(pd.read_parquet(...))`; every `Jd` row therefore already has `u_rel`. The defensive `book_job` line also covers any rows lacking it.
2. **None.** `P0 = 1e7` is correctly scaled. The plant’s `1e-4` is a bp-to-fractional-return conversion, not an absolute price.
3. **No blocking issue.** Look-ahead and mirror checks are clean, both plants pass, and arm B is within the rate guard (2.57 versus 2.40, +7.1%). `AUDIT_OK` must contain `059c7ca342e2c470` for the existing real-mode gate.

RUN