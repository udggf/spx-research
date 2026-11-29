"""The owner's Databento SPY option chain (1-minute quotes, 3 Nov 2025 - 30 Oct 2026): one compact parquet a day for the training server.

Reads   D:\\0dte\\databento\\{20251101\\options, options, extra}\\opra-pillar-YYYYMMDD.cbbo-1m.csv.zst   (never changed)
Writes  <stage>\\options\\YYYY-MM-DD.parquet   every row and all 16 columns, sorted by contract then minute, zstd 9
        <stage>\\manifest.csv                  date, rows, contracts, first and last stamp, bytes, sha256
        <stage>\\CONVERT_DONE                  when every day is written

No price is used for any test here: the script only copies and re-packs.
A day already in the manifest is skipped, so the script can be run again after a stop.

    py -3.14 -I -X utf8 spy_chain_to_train_v1.py --stage D:\\0dte\\databento\\_to_train
"""
import argparse
import csv
import ctypes
import glob
import hashlib
import os
import re
import sys
import time

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as pcsv
import pyarrow.parquet as pq

SRC = r"D:\0dte\databento"
FOLDERS = [r"20251101\options", "options", "extra"]
FIELDS = ["date", "rows", "contracts", "first_stamp_utc", "last_stamp_utc", "bytes", "sha256", "source"]


def days():
    out = {}
    for sub in FOLDERS:
        for f in glob.glob(os.path.join(SRC, sub, "opra-pillar-*.cbbo-1m.csv.zst")):
            m = re.search(r"opra-pillar-(\d{4})(\d{2})(\d{2})\.cbbo-1m\.csv\.zst$", f)
            if m:
                out["%s-%s-%s" % m.groups()] = f
    return dict(sorted(out.items()))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def convert(date, src, stage):
    tb = pcsv.read_csv(pa.CompressedInputStream(pa.OSFile(src), "zstd"))
    order = pc.sort_indices(tb, sort_keys=[("symbol", "ascending"), ("ts_recv", "ascending")])
    tb = tb.take(order)
    del order
    out = os.path.join(stage, "options", date + ".parquet")
    tmp = out + ".tmp"
    pq.write_table(tb, tmp, compression="zstd", compression_level=9, use_dictionary=["symbol", "side"], row_group_size=1_000_000)
    row = {
        "date": date,
        "rows": tb.num_rows,
        "contracts": pc.count_distinct(tb["symbol"]).as_py(),
        "first_stamp_utc": str(pc.min(tb["ts_recv"]).as_py()),
        "last_stamp_utc": str(pc.max(tb["ts_recv"]).as_py()),
        "bytes": os.path.getsize(tmp),
        "sha256": sha256(tmp),
        "source": os.path.relpath(src, SRC),
    }
    del tb
    os.replace(tmp, out)
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    try:  # below-normal priority: the laptop stays usable
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass
    pa.set_cpu_count(4)
    os.makedirs(os.path.join(a.stage, "options"), exist_ok=True)
    man = os.path.join(a.stage, "manifest.csv")
    done = set()
    if os.path.exists(man):
        with open(man, newline="") as fh:
            done = {r["date"] for r in csv.DictReader(fh)}
    else:
        with open(man, "w", newline="") as fh:
            csv.DictWriter(fh, FIELDS).writeheader()
    todo = [(d, f) for d, f in days().items() if d not in done]
    print("%d days in the source; %d already done; %d to do" % (len(days()), len(done), len(todo)), flush=True)
    if a.limit:
        todo = todo[: a.limit]
    t0 = time.time()
    for i, (d, f) in enumerate(todo, 1):
        try:
            row = convert(d, f, a.stage)
        except Exception as exc:  # keep going; the day stays out of the manifest and is retried on the next run
            print("%s: ERROR %r" % (d, exc), flush=True)
            continue
        with open(man, "a", newline="") as fh:
            csv.DictWriter(fh, FIELDS).writerow(row)
        print("%s: %s rows, %d contracts, %.1f MB (%d of %d, %.0f s a day)" % (d, format(row["rows"], ","), row["contracts"], row["bytes"] / 2 ** 20, i, len(todo), (time.time() - t0) / i), flush=True)
    with open(man, newline="") as fh:
        have = {r["date"] for r in csv.DictReader(fh)}
    if not a.limit and have >= set(days()):
        open(os.path.join(a.stage, "CONVERT_DONE"), "w").write(time.strftime("%Y-%m-%d %H:%M:%S") + "\n")
        print("done: all %d days written" % len(have), flush=True)
    else:
        print("stopped: %d of %d days in the manifest" % (len(have), len(days())), flush=True)
        sys.exit(1 if not a.limit else 0)


if __name__ == "__main__":
    main()
