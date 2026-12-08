#!/usr/bin/env python3
"""DIA forward days through the UNCHANGED A16 feature code (as ag_a17_forward_prep_train2_v1.py does for SPY; that file is not edited).
Reads ag_a16_prep_symbol_train2_v1.py, applies the replacements below (each must match exactly once), writes dia_fwd/_prep_forward_generated.py and runs it with DIA.
Bars: moomoo DIA to 25 Nov 2026, then the Yahoo DIA store. Rows are built for days from 2 Nov 2026 on; earlier months are price history only."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); DIR = os.path.join(HERE, "dia_fwd"); src = open(os.path.join(HERE, "ag_a16_prep_symbol_train2_v1.py")).read()


def rep(a, b):
    global src
    assert src.count(a) == 1, "replacement target not found exactly once: " + a
    src = src.replace(a, b)


rep('VIX_CSV = os.path.join(MM, "oos", "VIX_History_ext.csv")', 'FWD_DIR = os.path.join(MM, "ag_work", "a17_fwd")\nDIA_DIR = os.path.join(MM, "ag_work", "dia_fwd")\nVIX_CSV = os.path.join(FWD_DIR, "VIX_History_fwd.csv")')
rep('CUTOFF_SEALED = "2026-05-01"', 'CUTOFF_SEALED = "2999-01-01"')
rep('mfiles = [f for f in mfiles if "2018-11" <= os.path.basename(f)[:7] <= "2026-04"]', 'mfiles = [f for f in mfiles if "2018-11" <= os.path.basename(f)[:7] <= "2026-11"] + [os.path.join(DIA_DIR, "yahoo_DIA_1m.parquet")]')
rep('raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]) for f in mfiles], ignore_index=True)',
    'raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]).assign(_y=("yahoo_" in os.path.basename(f))) for f in mfiles], ignore_index=True)')
rep('    raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int16)\n', '    raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int16)\n    raw = raw[raw["_y"] | (raw["date"] <= "2026-11-25")].copy()\n')
rep('target_days = [d for d in valid_dates if "2018-12-03" <= d < CUTOFF_SEALED]', 'target_days = [d for d in valid_dates if d >= "2026-11-02"]')
rep('chunks = [target_days[i::18] for i in range(18)]', 'chunks = [c for c in (target_days[i::18] for i in range(18)) if c]')
rep('npz_p = os.path.join(OUT_DIR, f"ag_a16_{SYM}.npz")', 'npz_p = os.path.join(DIA_DIR, "fwd_DIA.npz")')
os.makedirs(DIR, exist_ok=True); gen = os.path.join(DIR, "_prep_forward_generated.py"); open(gen, "w").write(src)
os.execv(sys.executable, [sys.executable, "-I", gen, "DIA"])
