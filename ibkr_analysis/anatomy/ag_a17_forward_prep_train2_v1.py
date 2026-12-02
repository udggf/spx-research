#!/usr/bin/env python3
"""Cycle A17 step 3 (`ag_a17_forward_prep_train2_v1.py SPY`): the forward days through the UNCHANGED A16 feature code.
It reads `ag_a16_prep_symbol_train2_v1.py`, applies the few replacements below (each must match exactly once), writes the
result to `a17_fwd/_prep_forward_generated.py` and runs it. So the features and the outcome simulation are the training code.
  - Bars: the moomoo history (to 25 Nov 2026) and then the Yahoo store. Where both have a bar, moomoo wins.
  - The months May-Oct 2026 are read ONLY as price history behind the features of later days: rows (inputs, scores,
    outcomes) are built only for days from 2 Nov 2026 on.
  - `A17_FREEZE=YYYY-MM-DD,minute` (the no-hindsight check): later days are dropped and every bar after that minute on that
    day is replaced by a flat bar at that minute's close with zero volume. Features of the decision at that minute must not change.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FWD = os.path.join(HERE, "a17_fwd")
src = open(os.path.join(HERE, "ag_a16_prep_symbol_train2_v1.py")).read()


def rep(a, b):
    global src
    assert src.count(a) == 1, "replacement target not found exactly once: " + a
    src = src.replace(a, b)


freeze = os.environ.get("A17_FREEZE", "")
parity = os.environ.get("A17_PARITY", "")  # "raw" or "clean": feed parity test, the Yahoo first fetch wins over moomoo on 20-25 Nov
out_name = ("freeze_%s.npz" % freeze.replace(",", "_")) if freeze else (("parity_%s.npz" % parity) if parity else "fwd_SPY.npz")
start = freeze.split(",")[0] if freeze else ("2026-11-20" if parity else "2026-11-02")
rep('VIX_CSV = os.path.join(MM, "oos", "VIX_History_ext.csv")', 'FWD_DIR = os.path.join(MM, "ag_work", "a17_fwd")\nVIX_CSV = os.path.join(FWD_DIR, "VIX_History_fwd.csv")')
rep('CUTOFF_SEALED = "2026-05-01"', 'CUTOFF_SEALED = "2999-01-01"')
rep('mfiles = [f for f in mfiles if "2018-11" <= os.path.basename(f)[:7] <= "2026-04"]',
    ('mfiles = [os.path.join(FWD_DIR, "yahoo_%s_first_fetch.parquet")] + [f for f in mfiles if "2018-11" <= os.path.basename(f)[:7]]' % parity) if parity else
    'mfiles = [f for f in mfiles if "2018-11" <= os.path.basename(f)[:7] <= "2026-11"] + [os.path.join(FWD_DIR, "yahoo_SPY_1m.parquet")]')
# the moomoo history is frozen at 25 Nov 2026 (audit of 2 Dec 2026): a later moomoo file or refresh must never replace Yahoo bars on days already scored
rep('raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]) for f in mfiles], ignore_index=True)',
    'raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]).assign(_y=("yahoo_" in os.path.basename(f))) for f in mfiles], ignore_index=True)')
rep('    raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int16)\n',
    '    raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int16)\n'
    '    raw = raw[raw["_y"] | (raw["date"] <= "2026-11-25")].copy()\n'
    '    if os.environ.get("A17_FREEZE"):\n'
    '        _fd, _ft = os.environ["A17_FREEZE"].split(","); _ft = int(_ft)\n'
    '        raw = raw[raw["date"] <= _fd].copy()\n'
    '        _lc = float(raw.loc[(raw["date"] == _fd) & (raw["m"] == _ft), "close"].iloc[0])\n'
    '        _late = (raw["date"] == _fd) & (raw["m"] > _ft)\n'
    '        raw.loc[_late, ["open", "high", "low", "close"]] = _lc; raw.loc[_late, "volume"] = 0.0\n')
rep('target_days = [d for d in valid_dates if "2018-12-03" <= d < CUTOFF_SEALED]', 'target_days = [d for d in valid_dates if d >= "%s"]' % start)
rep('chunks = [target_days[i::18] for i in range(18)]', 'chunks = [c for c in (target_days[i::18] for i in range(18)) if c]')
rep('npz_p = os.path.join(OUT_DIR, f"ag_a16_{SYM}.npz")', 'npz_p = os.path.join(FWD_DIR, "%s")' % out_name)

os.makedirs(FWD, exist_ok=True)
gen = os.path.join(FWD, "_prep_freeze_generated.py" if freeze else ("_prep_parity_%s_generated.py" % parity if parity else "_prep_forward_generated.py"))
open(gen, "w").write(src)
os.execv(sys.executable, [sys.executable, "-I", gen] + sys.argv[1:])
