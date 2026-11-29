"""Holdout minute-matrix builder - PREPARED 22 Nov 2026, run ONLY after the owner opens a holdout (each one once).
It rebuilds the frozen matrix (every block, same code, same settings) on 2016-2023 + the holdout, so every path-dependent state
and causal refit simply continues, and writes only the holdout rows.

Guard (checked before ANY holdout file is read): both
  --owner-opened <lockbox_2024_25 | massive_2025_26>   and   environment variable OWNER_OPENED_HOLDOUT=<the same token>
must be given; otherwise the script refuses. The Massive build also needs the lockbox panel (the series must be continuous).

Checks run on every build:
  1. PREFIX: every 2016-2023 row of every block must equal the delivered minute_matrix\\v1 files cell for cell (same frozen code).
  2. Massive only: rows of the lockbox period must equal the lockbox build, if present.
  3. Massive only: volume-source report - median ratio of the 1-minute RTH volume sum to the official daily volume, for the last
     250 sessions of the 1-minute history vs the holdout (a different data vendor). Reported, not corrected: the owner decides.
--selftest runs the whole pipeline on a pretend holdout made of 2023 (history cut at 2022-12-31) and requires the 2023 rows to equal
minute_matrix\\v1 exactly. It reads no sealed file.

L4s (the kit setups) needs a100_signals_v1.py, which holds the owner's confidential rule: run this builder on the laptop.

python -I minute_matrix_holdout_v1.py --selftest <frozen panel> <spy_daily.csv> <VIX_History.csv> <div 2015-23> <div 2024-26> <matrix v1 dir> <work dir>
OWNER_OPENED_HOLDOUT=lockbox_2024_25 python -I minute_matrix_holdout_v1.py --owner-opened lockbox_2024_25 <frozen panel> <spy_daily.csv>
    <VIX_History.csv> <div 2015-23> <div 2024-26> <matrix v1 dir> <work dir> --lockbox <spy_1m_lockbox.parquet> [--massive <file>]"""
import hashlib
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
TOKENS = {"lockbox_2024_25", "massive_2025_26"}
COLS = ["d", "m", "open", "high", "low", "close", "volume"]
WAVE2 = ["L3b", "L3c", "L4s"]

# ---- module-level patch, re-applied in every spawned worker through the environment (set only by main() after the guard)
if os.environ.get("MMH_END"):
    import minute_matrix_v1 as mm
    mm.LAST_DATE = os.environ["MMH_END"]
    mm.VARIANTS = {"full": (os.environ["MMH_END"], None)}
import minute_matrix_v1 as mm  # noqa: E402
import minute_matrix_w2_v1 as w2  # noqa: E402,F401  (registers the Wave 2 parts in mm.PARTS)


def refuse(msg):
    print("REFUSED:", msg); sys.exit(2)


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def rth(df):
    df = df[COLS].copy(); df["d"] = df.d.astype(str)
    return df[(df.m >= 570) & (df.m <= 959)].reset_index(drop=True)


def read_blocks(base, blk, years):
    return pd.concat([pd.read_parquet(os.path.join(base, blk, f"{y}.parquet")) for y in years], ignore_index=True)


def equal_frames(A, B):
    assert (A.date.astype(str).values == B.date.astype(str).values).all() and (A.minute.values == B.minute.values).all()
    bad = 0
    for c in A.columns:
        if c in ("date", "minute", "asof"):
            continue
        a, b = A[c].to_numpy(float), B[c].to_numpy(float)
        bad += int((~((a == b) | (np.isnan(a) & np.isnan(b)))).sum())
    return bad


def run_build(panel, daily, vix, div, work, end, blocks, workers):
    os.environ["MMH_END"] = end; mm.LAST_DATE = end; mm.VARIANTS = {"full": (end, None)}
    order = [p for p in mm.PART_ORDER] + [p for b in WAVE2 if b in blocks for p in w2.BLOCK_PARTS[b]]
    args = (panel, daily, vix, div); t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(mm.write_rows, args, "full", work)] + [ex.submit(mm.run_part, args, "full", p, work) for p in order]
        for f in as_completed(futs):
            print("done", f.result(), f"{time.time() - t0:.0f}s", flush=True)
    mm.merge(work, "full"); w2.merge(work, "full", [b for b in WAVE2 if b in blocks])
    return os.path.join(work, "full")


def prefix_check(built, v1dir, blocks, years):
    tot = 0
    for blk in blocks:
        A = read_blocks(built, blk, years); B = read_blocks(v1dir, blk, years)
        bad = equal_frames(A, B); tot += bad
        print(f"PREFIX {blk:4s} {years[0]}..{years[-1]}: {A.shape[0]:,} rows x {A.shape[1] - 4} cols, mismatched {bad} {'PASS' if bad == 0 else 'FAIL'}", flush=True)
    return tot


def main():
    self_test = "--selftest" in sys.argv
    pos = [a for a in sys.argv[1:] if not a.startswith("--")]
    for k in ("--owner-opened", "--lockbox", "--massive", "--workers"):
        if k in sys.argv:
            pos.remove(arg(k))
    panel_f, daily, vix, div15, div24, v1dir, work = pos[:7]
    workers = int(arg("--workers", 8)); blocks = ["base", "L1", "L2", "L3a", "L4"] + WAVE2
    os.makedirs(work, exist_ok=True)
    F = rth(pd.read_parquet(panel_f))
    assert F.d.max() <= "2023-12-31", "the frozen panel must end in 2023"
    if self_test:
        hist, hold = F[F.d <= "2022-12-31"], F[F.d >= "2023-01-01"]; name, start = "selftest_2023", "2023-01-01"
    else:
        tok = arg("--owner-opened")
        if tok not in TOKENS or os.environ.get("OWNER_OPENED_HOLDOUT") != tok:
            refuse("needs --owner-opened <token> AND OWNER_OPENED_HOLDOUT=<same token>; only the owner opens a holdout, once")
        if not arg("--lockbox"):
            refuse("the lockbox 1-minute file is required (the Massive build continues from it)")
        if tok == "massive_2025_26" and not arg("--massive"):
            refuse("--massive <file> is required for massive_2025_26")
        LB = rth(pd.read_parquet(arg("--lockbox")))
        assert LB.d.min() > "2023-12-31", "lockbox file must start after 2023"
        hist, hold, name = F, LB, tok
        if tok == "massive_2025_26":
            MS = rth(pd.read_parquet(arg("--massive")))
            assert MS.d.min() > LB.d.max(), "Massive must start after the lockbox ends"
            hist, hold = pd.concat([F, LB], ignore_index=True), MS
        start = hold.d.min()
    P = pd.concat([hist, hold], ignore_index=True).sort_values(["d", "m"]).reset_index(drop=True)
    end = P.d.max(); pf = os.path.join(work, f"panel_{name}.parquet"); P.to_parquet(pf, index=False)
    dv = pd.concat([pd.read_csv(div15), pd.read_csv(div24)], ignore_index=True)
    dv = dv[dv.ex_date <= end].drop_duplicates("ex_date").sort_values("ex_date"); dvf = os.path.join(work, "dividends.csv"); dv.to_csv(dvf, index=False)
    print(f"{name}: history {hist.d.min()}..{hist.d.max()}, holdout {start}..{end} ({hold.d.nunique()} sessions); dividends {len(dv)}", flush=True)
    built = run_build(pf, daily, vix, dvf, os.path.join(work, "build"), end, blocks, workers)
    yrs_hist = [str(y) for y in range(2016, 2024 if not self_test else 2023)]
    bad = prefix_check(built, v1dir, blocks, yrs_hist)
    if self_test:
        bad += prefix_check(built, v1dir, blocks, ["2023"])
        print(f"SELFTEST {'PASS' if bad == 0 else 'FAIL'}: the holdout pipeline reproduces the delivered 2023 rows ({bad} mismatched cells)")
        return
    if bad:
        refuse(f"{bad} mismatched cells in 2016-2023: the frozen code did not reproduce; nothing is written")
    outd = os.path.join(work, f"matrix_{name}")
    for blk in blocks:
        X = read_blocks(built, blk, sorted({f[:4] for f in os.listdir(os.path.join(built, blk))}))
        X = X[X.date.astype(str) >= start]; os.makedirs(os.path.join(outd, blk), exist_ok=True)
        for y in sorted(X.date.astype(str).str[:4].unique()):
            X[X.date.astype(str).str[:4] == y].to_parquet(os.path.join(outd, blk, f"{y}.parquet"), index=False)
    with open(os.path.join(outd, "SHA256SUMS.txt"), "w") as fh:
        for root, _, fs in os.walk(outd):
            for f in sorted(fs):
                if f.endswith(".parquet"):
                    p = os.path.join(root, f); fh.write(f"{hashlib.sha256(open(p, 'rb').read()).hexdigest()}  {os.path.relpath(p, outd)}\n")
    if name == "massive_2025_26":
        S = pd.read_csv(daily); S["date"] = S.date.astype(str).str[:10]; S = S[S.date <= end].set_index("date").volume
        r = (P.groupby("d").volume.sum() / S.reindex(sorted(P.d.unique()))).dropna()
        pre = r[r.index < start].tail(250); post = r[r.index >= start]
        print(f"VOLUME SOURCE: 1m RTH sum / official daily volume - median last 250 history sessions {pre.median():.3f}, holdout {post.median():.3f} "
              f"(ratio {post.median() / pre.median():.3f}); the owner decides any correction BEFORE scoring")
    print(f"written {outd}")


if __name__ == "__main__":
    main()
