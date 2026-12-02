"""The two reserved years (owner, 2 Dec 2026: "B, no one year wait", then "can we reserve 1 year from today as well").
  1. Calendar 2021: held out for ONE read of the next A-line design, as soon as that design is frozen.
  2. The year from 2 Dec 2026 to 1 Dec 2027: new days, held out for the same design, read as they accumulate after it is frozen.
From 2 Dec 2026 no check, description, feature study, fit or tuning may use a row dated in either. Every new A-line script imports
this module and either drops those rows (`keep`) or stops if one is present (`refuse`). The reads are the only scripts allowed to
set `HOLDOUT_READ=1`, and only after their plan is committed and the owner has said go. The nightly ledgers of the books already
running are not design work: they keep recording, and only their row counts and mismatch logs are looked at until the next design
is frozen. Rule file: PLAN_2026-12-02_next-design-mitigations_v1.md, section 2."""
import os
import numpy as np

FIRST, LAST = 20210101, 20211231
PURGE_FIRST, PURGE_LAST = 20201223, 20220107          # a few sessions either side are kept out of training too
FWD_FIRST, FWD_LAST = 20261202, 20271201              # the reserved year of new days


def in_holdout(date_int):
    d = np.asarray(date_int).astype(np.int64)
    return ((d >= FIRST) & (d <= LAST)) | (d >= FWD_FIRST)


def keep(date_int):
    """Mask of rows a design, check or fit may use (both reserved years and the 2021 purge margin removed)."""
    d = np.asarray(date_int).astype(np.int64)
    return ((d < PURGE_FIRST) | (d > PURGE_LAST)) & (d < FWD_FIRST)


def refuse(date_int, what=""):
    """Stop unless this is an authorised read."""
    if os.environ.get("HOLDOUT_READ") == "1":
        return
    if in_holdout(date_int).any():
        raise SystemExit("STOP: rows from a reserved year (2021, or 2 Dec 2026 onward) reached %s. See holdout_2021.py." % (what or "this script"))
