"""The two reserved years (owner, 2 Dec 2026).
  1. Calendar 2021 ("B, no one year wait").
  2. The year back from today, 2 Dec 2025 to 2 Dec 2026 ("can we reserve 1 year from today as well", then, correcting my reading of it
     as the year ahead: "no not 2 dec, 2 dec 2025 to 2026 dec 2 reserved").
Both are held out for ONE read each of the next A-line design, as soon as that design is frozen. From 2 Dec 2026 no check,
description, feature study, fit or tuning may use a row dated in either. Every new A-line script imports this module and either drops
those rows (`keep`) or stops if one is present (`refuse`). The reads are the only scripts allowed to set `HOLDOUT_READ=1`, and only
after their plan is committed and the owner has said go.
Days after 2 Dec 2026 are new days. The owner did not reserve them, but `keep` drops them as well so that nothing is designed on
them and they stay available as a free third check. Rule file: PLAN_2026-12-02_next-design-mitigations_v1.md, section 2."""
import os
import numpy as np

FIRST, LAST = 20210101, 20211231
PURGE_FIRST, PURGE_LAST = 20201223, 20220107          # a few sessions either side are kept out of training too
Y2_FIRST, Y2_LAST = 20251202, 20261202                # the reserved year back from 2 Dec 2026
Y2_PURGE_FIRST = 20251120                             # sessions just before it are kept out of training too


def in_holdout(date_int):
    d = np.asarray(date_int).astype(np.int64)
    return ((d >= FIRST) & (d <= LAST)) | ((d >= Y2_FIRST) & (d <= Y2_LAST))


def keep(date_int):
    """Mask of rows a design, check or fit may use: both reserved years, their margins and all later days removed."""
    d = np.asarray(date_int).astype(np.int64)
    return ((d < PURGE_FIRST) | (d > PURGE_LAST)) & (d < Y2_PURGE_FIRST)


def refuse(date_int, what=""):
    """Stop unless this is an authorised read."""
    if os.environ.get("HOLDOUT_READ") == "1":
        return
    if in_holdout(date_int).any():
        raise SystemExit("STOP: rows from a reserved year (2021, or 2 Dec 2025 to 2 Dec 2026) reached %s. See holdout_2021.py." % (what or "this script"))
