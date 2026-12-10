#!/usr/bin/env python3
"""Plan N6 forward record, step 1 (`n6_fwd_prep_train2_v1.py SPY`): the forward days through the UNCHANGED N1 dataset code.
It reads `ag_n1_prep_symbol_train2_v1.py`, applies the replacements below (each must match exactly once), writes the result to
`_n6_fwd_prep_generated.py` beside it and runs it. So the context inputs and the outcome simulation are the development code.
  Forward mode (default): bars = the moomoo history (frozen at 25 Nov 2026) and then the nightly Yahoo store; where both have a
      bar, moomoo wins. Decision rows, inputs and outcomes are built ONLY for days from N6F_START (default 2026-12-03) on.
      Bars of 20 Nov 2025 - 2 Dec 2026 (the reserved period) are read as price history behind later days and for nothing else:
      no decision row, no input row and no outcome of that period is built or written (asserted twice below).
  Parity mode (N6F_PARITY=1): the same generated code on development bars only (cut 2025-11-20, moomoo only), rows for
      10 - 19 Nov 2025, to be compared with the development dataset. It must reproduce those rows exactly.
NOT TO BE RUN IN FORWARD MODE before it has been audited (it loads reserved-period bars)."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FWD = os.path.join(HERE, "n6_fwd"); os.makedirs(FWD, exist_ok=True)
src = open(os.path.join(HERE, "ag_n1_prep_symbol_train2_v1.py")).read()
parity = os.environ.get("N6F_PARITY") == "1"
start = "2025-11-10" if parity else os.environ.get("N6F_START", "2026-12-03")
assert parity or start >= "2026-12-03", "the forward record starts on 3 Dec 2026; an earlier start would build rows of the reserved period"
out_name = "parity_SPY_n1.npz" if parity else "fwd_SPY_n1.npz"


def rep(a, b):
    global src
    assert src.count(a) == 1, "replacement target not found exactly once: " + a
    src = src.replace(a, b)


if not parity:
    rep('VIX_CSV = os.path.join(MM, "oos", "VIX_History_ext.csv")', 'VIX_CSV = os.path.join(MM, "ag_work", "a17_fwd", "VIX_History_fwd.csv")')
    rep('CUTOFF_ALLOWED = "2025-11-20"  # strictly < 2025-11-20 => last bar read is <= 2025-11-19', 'CUTOFF_ALLOWED = "2999-01-01"  # forward mode: no upper cut; rows are limited by the start date below')
    rep('mfiles = [f for f in mfiles if "2018-11" <= os.path.basename(f)[:7] <= "2025-11"]',
        'mfiles = [f for f in mfiles if "2018-11" <= os.path.basename(f)[:7] <= "2026-11"] + [os.path.join(MM, "ag_work", "a17_fwd", "yahoo_SPY_1m.parquet")]')
    # the moomoo history is frozen at 25 Nov 2026: a later moomoo file must never replace Yahoo bars on days already scored
    rep('raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]) for f in mfiles], ignore_index=True)',
        'raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]).assign(_y=("yahoo_" in os.path.basename(f))) for f in mfiles], ignore_index=True)')
    rep('    raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int16)\n',
        '    raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int16)\n    raw = raw[(~raw[\"_y\"] & (raw[\"date\"] <= \"2026-11-25\")) | (raw[\"_y\"] & (raw[\"date\"] > \"2026-11-25\"))].copy()\n    raw = raw[~(raw[\"date\"].isin({\"2026-11-27\", \"2026-12-24\", \"2027-11-26\"}) & (raw[\"m\"] > 780))].copy()\n')
    rep('    assert len(rth) > 0 and rth["date"].max() <= "2025-11-19", f"Price bar past 2025-11-19: {rth[\'date\'].max()}"\n', '    assert len(rth) > 0\n')
rep('        if "2018-12-03" <= d < CUTOFF_ALLOWED and H.keep(int(d.replace("-", "")))\n', '        if "%s" <= d < CUTOFF_ALLOWED\n' % start)
lo = int(start.replace("-", ""))
if parity:
    guard = '    assert int(dec_dt.min()) >= %d and int(dec_dt.max()) <= 20251119, "parity rows outside 10 - 19 Nov 2025"\n' % lo
else:
    guard = ('    assert int(dec_dt.min()) >= %d, "a decision row before the forward start"\n'
             '    assert not ((dec_dt >= 20251120) & (dec_dt <= 20261202)).any() and not ((dec_dt >= 20210101) & (dec_dt <= 20211231)).any(), "a decision row of a reserved period"\n') % lo
rep('    H.refuse(dec_dt, f"ag_n1_prep_{SYM}")\n'
    '    assert not H.in_holdout(dec_dt).any(), f"{SYM}: holdout decision row leaked"\n'
    '    assert H.keep(dec_dt).all(), f"{SYM}: margin or post-cutoff decision row leaked"\n'
    '    assert int(dec_dt.max()) <= 20251119, f"{SYM}: decision date past 20251119 ({dec_dt.max()})"\n', guard)
# only the bars of the rows' own days are written to disk (no bar of any earlier day, so none of a reserved period)
rep('    keep_rth = H.keep(rth_dt_int)\n'
    '    H.refuse(rth_dt_int[keep_rth], f"ag_n1_prep_rth_{SYM}")\n'
    '    assert not H.in_holdout(rth_dt_int[keep_rth]).any() and H.keep(rth_dt_int[keep_rth]).all()\n',
    '    keep_rth = rth_dt_int >= %d\n' % lo + ('    assert int(rth_dt_int[keep_rth].max()) <= 20251119\n' if parity else
                                              '    assert not ((rth_dt_int[keep_rth] >= 20251120) & (rth_dt_int[keep_rth] <= 20261202)).any(), "a bar of the reserved period would be written"\n'))
rep('    npz_p = out_override if out_override else os.path.join(OUT_DIR, f"ag_n1_{SYM}.npz")', '    npz_p = os.path.join(MM, "ag_work", "n6_fwd", "%s")' % out_name)

gen = os.path.join(HERE, "_n6_fwd_prep_parity_generated.py" if parity else "_n6_fwd_prep_generated.py")
open(gen, "w").write(src)
os.execv(sys.executable, [sys.executable, gen] + sys.argv[1:])
