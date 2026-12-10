#!/usr/bin/env python3
"""Sealed read, step 1 (plan: PREREG_2026-12-02_sealed-read-may-oct-2026_v1.md): inputs for 2 Feb - 31 Oct 2026 through the UNCHANGED
A16 feature code, and the at-the-money option quotes of May - Oct 2026 from the caches already on train2.
Same method as `ag_a17_forward_prep_train2_v1.py`: read `ag_a16_prep_symbol_train2_v1.py`, apply the replacements below (each must match
exactly once), write the result to `sealed_read/_prep_sealed_generated.py` and run it. Only moomoo bars, months to 2026-10.
Rows are built for 2 Feb - 31 Oct 2026: February to April only warm the rolling threshold; the counted days are 1 May - 31 Oct.
Usage (train2, from ~/mm/ag_work/sealed_read):  python -I sealed_read_prep_train2_v1.py feats   |   ... quotes"""
import glob, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); AGW = os.path.dirname(HERE)
FIRST_ROW, FIRST_COUNTED, LAST = "2026-02-02", "2026-05-01", "2026-10-31"


def feats():
    src = open(os.path.join(AGW, "ag_a16_prep_symbol_train2_v1.py")).read()

    def rep(a, b):
        nonlocal src
        assert src.count(a) == 1, "replacement target not found exactly once: " + a
        src = src.replace(a, b)
    rep('CUTOFF_SEALED = "2026-05-01"', 'CUTOFF_SEALED = "2999-01-01"')
    rep('mfiles = [f for f in mfiles if "2018-11" <= os.path.basename(f)[:7] <= "2026-04"]', 'mfiles = [f for f in mfiles if "2018-11" <= os.path.basename(f)[:7] <= "2026-10"]')
    rep('target_days = [d for d in valid_dates if "2018-12-03" <= d < CUTOFF_SEALED]', 'target_days = [d for d in valid_dates if "%s" <= d <= "%s"]' % (FIRST_ROW, LAST))
    rep('chunks = [target_days[i::18] for i in range(18)]', 'chunks = [c for c in (target_days[i::18] for i in range(18)) if c]')
    rep('npz_p = os.path.join(OUT_DIR, f"ag_a16_{SYM}.npz")', 'npz_p = %r' % os.path.join(HERE, "sealed_SPY.npz"))
    gen = os.path.join(HERE, "_prep_sealed_generated.py"); open(gen, "w").write(src)
    os.execv(sys.executable, [sys.executable, "-I", gen, "SPY"])


def quotes():
    import importlib.util
    import pandas as pd
    sys.argv = [sys.argv[0], "SPY"]                                             # the A16 prep reads its symbol from argv at import
    spec = importlib.util.spec_from_file_location("a16prep", os.path.join(AGW, "ag_a16_prep_symbol_train2_v1.py")); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
    days = sorted(os.path.basename(x)[:-8] for x in glob.glob(os.path.join(P.D0_DIR, "*.parquet"))); days = [d for d in days if FIRST_COUNTED <= d <= LAST]
    parts = [q for d in days for (dte, folder) in ((0, P.D0_DIR), (1, P.D1_DIR)) for q in [P.extract_atm_day((d, dte, folder))] if len(q)]
    out = pd.concat(parts, ignore_index=True); out.to_parquet(os.path.join(HERE, "sealed_atm_quotes.parquet"), index=False, compression="zstd")
    print("[sealed quotes] days", len(days), days[0], days[-1], "| rows", len(out), "| days with 1DTE", out[out.dte == 1].date.nunique(), "| with 0DTE", out[out.dte == 0].date.nunique(), flush=True)


if __name__ == "__main__":
    {"feats": feats, "quotes": quotes}[sys.argv[1]]()
