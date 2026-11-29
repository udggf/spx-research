"""Extract per day: SPY 0DTE option 1-minute bid/ask (09:30-16:00 NY) and SPY 1-minute mid, for days before 2026-07-10.
Run with the 0dte-workbench venv (zstandard): python -I extract.py <databento_root> <out_dir> [workers]"""
import io
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import pandas as pd

SEAL = "2026-07-10"


def read_zst(path):
    import zstandard
    fh = open(path, "rb")
    return fh, io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(fh), encoding="utf-8")


def one_day(args):
    day, opt_path, spy_path, out = args
    if day >= SEAL:
        raise RuntimeError("sealed day")
    key = "SPY   " + day[2:4] + day[5:7] + day[8:10]
    fh, txt = read_zst(opt_path)
    h = next(txt).rstrip().split(","); ib, ia, isym, its = h.index("bid_px_00"), h.index("ask_px_00"), h.index("symbol"), h.index("ts_recv")
    keep = []
    for line in txt:
        if key not in line:
            continue
        p = line.rstrip().split(",")
        if p[ib] and p[ia]:
            keep.append((p[its][:16], p[isym][12], int(p[isym][13:]) / 1000.0, float(p[ib]), float(p[ia])))
    fh.close()
    q = pd.DataFrame(keep, columns=["ts", "right", "strike", "bid", "ask"])
    q["ts"] = pd.to_datetime(q["ts"], utc=True).dt.tz_convert("America/New_York")
    q["minute"] = q["ts"].dt.hour * 60 + q["ts"].dt.minute
    q = q[(q["minute"] >= 570) & (q["minute"] <= 960) & (q["ask"] > 0)].drop(columns="ts")
    q.to_csv(os.path.join(out, f"opt_{day}.csv.gz"), index=False)
    fh, txt = read_zst(spy_path)
    h = next(txt).rstrip().split(","); ib, ia, its = h.index("bid_px_00"), h.index("ask_px_00"), h.index("ts_recv")
    s = []
    for line in txt:
        p = line.rstrip().split(",")
        if p[ib] and p[ia]:
            s.append((p[its][:19], float(p[ib]), float(p[ia])))
    fh.close()
    u = pd.DataFrame(s, columns=["ts", "bid", "ask"])
    u["ts"] = pd.to_datetime(u["ts"], utc=True).dt.tz_convert("America/New_York")
    u["minute"] = u["ts"].dt.hour * 60 + u["ts"].dt.minute
    u = u[(u["minute"] >= 570) & (u["minute"] <= 960) & (u["ask"] > u["bid"]) & (u["bid"] > 0)]
    u = u.groupby("minute").last()[["bid", "ask"]]          # last quote inside each minute
    u.to_csv(os.path.join(out, f"spy_{day}.csv"))
    return day, len(q), len(u)


def main():
    root, out = sys.argv[1], sys.argv[2]; workers = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    os.makedirs(out, exist_ok=True)
    jobs = []
    for sub in ("20251101", ""):
        od = os.path.join(root, sub, "options"); sd = os.path.join(root, sub, "spy")
        for fn in sorted(os.listdir(od)):
            if not (fn.startswith("opra-pillar-") and fn.endswith(".csv.zst")):
                continue
            ds = fn[12:20]; day = f"{ds[:4]}-{ds[4:6]}-{ds[6:]}"
            sp = os.path.join(sd, f"equs-mini-{ds}.bbo-1s.csv.zst")
            if day < SEAL and os.path.exists(sp) and not os.path.exists(os.path.join(out, f"spy_{day}.csv")):
                jobs.append((day, os.path.join(od, fn), sp, out))
    print(f"{len(jobs)} days to extract", flush=True)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for day, nq, nu in ex.map(one_day, jobs):
            print(f"  {day}: options {nq:,} rows, SPY minutes {nu}", flush=True)


if __name__ == "__main__":
    main()
