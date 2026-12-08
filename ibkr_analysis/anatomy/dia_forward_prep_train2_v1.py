#!/usr/bin/env python3
"""DIA forward days through the UNCHANGED A16 feature code (as ag_a17_forward_prep_train2_v1.py does for SPY; that file is not edited).
Reads ag_a16_prep_symbol_train2_v1.py, applies the replacements below (each must match exactly once), writes a generated file in dia_fwd/ and runs it with DIA.
Bars: moomoo DIA to 25 Nov 2026, then the Yahoo DIA store. Rows are built for days from 2 Nov 2026 on; earlier months are price history only.
Test modes (review of 8 Dec 2026), both write their own output file and never touch fwd_DIA.npz:
  DIA_FEED=moo                  : the feed check: dia_fwd/yahoo_DIAmoo_check.parquet (moomoo bars) in place of the Yahoo store
  DIA_FREEZE=YYYY-MM-DD,minute  : the no-hindsight check: later days dropped, every bar after that minute on that day flattened to that minute's close with
                                  zero volume, and the VIX file read from dia_fwd/VIX_freeze.csv (cut by the caller to end at the prior session)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); DIR = os.path.join(HERE, "dia_fwd"); src = open(os.path.join(HERE, "ag_a16_prep_symbol_train2_v1.py")).read()
feed = os.environ.get("DIA_FEED", ""); freeze = os.environ.get("DIA_FREEZE", ""); assert feed in ("", "moo") and not (feed and freeze)
store = "yahoo_DIAmoo_check.parquet" if feed else "yahoo_DIA_1m.parquet"; out = "feedmoo_DIA.npz" if feed else (("freeze_%s.npz" % freeze.replace(",", "_")) if freeze else "fwd_DIA.npz")
vix = 'os.path.join(DIA_DIR, "VIX_freeze.csv")' if freeze else 'os.path.join(FWD_DIR, "VIX_History_fwd.csv")'


def rep(a, b):
    global src
    assert src.count(a) == 1, "replacement target not found exactly once: " + a
    src = src.replace(a, b)


rep('VIX_CSV = os.path.join(MM, "oos", "VIX_History_ext.csv")', 'FWD_DIR = os.path.join(MM, "ag_work", "a17_fwd")\nDIA_DIR = os.path.join(MM, "ag_work", "dia_fwd")\nVIX_CSV = %s' % vix)
rep('CUTOFF_SEALED = "2026-05-01"', 'CUTOFF_SEALED = "2999-01-01"')
rep('mfiles = [f for f in mfiles if "2018-11" <= os.path.basename(f)[:7] <= "2026-04"]', 'mfiles = [f for f in mfiles if "2018-11" <= os.path.basename(f)[:7] <= "2026-11"] + [os.path.join(DIA_DIR, "%s")]' % store)
rep('raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]) for f in mfiles], ignore_index=True)',
    'raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]).assign(_y=("yahoo_" in os.path.basename(f))) for f in mfiles], ignore_index=True)')
rep('    raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int16)\n',
    '    raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int16)\n'
    '    raw = raw[raw["_y"] | (raw["date"] <= "2026-11-25")].copy()\n'
    '    if os.environ.get("DIA_FREEZE"):\n'
    '        _fd, _ft = os.environ["DIA_FREEZE"].split(","); _ft = int(_ft)\n'
    '        raw = raw[raw["date"] <= _fd].copy()\n'
    '        _lc = float(raw.loc[(raw["date"] == _fd) & (raw["m"] == _ft), "close"].iloc[0])\n'
    '        _late = (raw["date"] == _fd) & (raw["m"] > _ft)\n'
    '        raw.loc[_late, ["open", "high", "low", "close"]] = _lc; raw.loc[_late, "volume"] = 0.0\n')
rep('target_days = [d for d in valid_dates if "2018-12-03" <= d < CUTOFF_SEALED]', 'target_days = [d for d in valid_dates if d >= "%s"]' % (freeze.split(",")[0] if freeze else "2026-11-02"))
rep('chunks = [target_days[i::18] for i in range(18)]', 'chunks = [c for c in (target_days[i::18] for i in range(18)) if c]')
rep('npz_p = os.path.join(OUT_DIR, f"ag_a16_{SYM}.npz")', 'npz_p = os.path.join(DIA_DIR, "%s")' % out)
os.makedirs(DIR, exist_ok=True); gen = os.path.join(DIR, "_prep_%s_generated.py" % ("feed" if feed else "freeze" if freeze else "forward")); open(gen, "w").write(src)
os.execv(sys.executable, [sys.executable, "-I", gen, "DIA"])
