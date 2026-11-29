"""Step 1: owner's SPX 0DTE RTH trades before 2026-07-10 (with contract details) + same-day SPY 0DTE 1-minute bid/ask.
Never opens a quote file dated 2026-07-10 or later. Run with the 0dte-workbench venv (has zstandard):
python -I step1_trades_and_quotes.py <fills.jsonl> <databento_root> <out_dir> [workers]"""
import collections
import io
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime

import pandas as pd

SEAL = "2026-07-10"


def owner_trades(fills_path):
    rows = []
    for l in open(fills_path, encoding="utf-8"):
        if not l.strip():
            continue
        f = json.loads(l)["fill"]
        if f["underlying"] != "SPX" or f["asset_category"] != "OPT":
            continue
        t = pd.Timestamp(datetime.strptime(f["date_time"], "%Y%m%d;%H%M%S")).tz_localize("Australia/Brisbane").tz_convert("America/New_York")
        rows.append(dict(conid=f["conid"], t=t, qty=float(f["quantity"]), px=float(f["price"]), oc=f["open_close"],
                         right=f["put_call"], strike=float(f["strike"]), expiry=str(f["expiry"]), comm=float(f["commission"] or 0),
                         pnl=float(f["fifo_pnl_realized"] or 0), code=f["codes"] or ""))
    d = pd.DataFrame(rows).sort_values("t")
    lots = collections.defaultdict(collections.deque); out = []
    for _, x in d.iterrows():
        if x["oc"] == "O":
            lots[x["conid"]].append([x["qty"], x["t"], x["px"], x["comm"] / abs(x["qty"])]); continue
        rem = abs(x["qty"])
        while rem > 1e-9 and lots[x["conid"]]:
            lot = lots[x["conid"]][0]; take = min(rem, abs(lot[0])); sh = take / abs(x["qty"])
            out.append(dict(side=1 if lot[0] > 0 else -1, right=x["right"], strike=x["strike"], expiry=x["expiry"], qty=take,
                            t_in=lot[1], px_in=lot[2], t_out=x["t"], px_out=x["px"], pnl=x["pnl"] * sh,
                            comm=lot[3] * take + x["comm"] * sh, expired="Ep" in x["code"]))
            lot[0] -= (1 if lot[0] > 0 else -1) * take; rem -= take
            if abs(lot[0]) < 1e-9:
                lots[x["conid"]].popleft()
    T = pd.DataFrame(out)
    T["day"] = T["t_in"].dt.strftime("%Y-%m-%d")
    mi = T["t_in"].dt.hour * 60 + T["t_in"].dt.minute; mo = T["t_out"].dt.hour * 60 + T["t_out"].dt.minute
    T["zero_dte"] = T["expiry"] == T["t_in"].dt.strftime("%Y%m%d")
    T["rth"] = (mi >= 570) & (mi < 960) & ((mo < 960) | T["expired"]) & (T["t_out"].dt.strftime("%Y-%m-%d") == T["day"])
    return T


def day_quotes(args):
    path, day, out = args
    import zstandard
    if day >= SEAL:
        raise RuntimeError("sealed day requested")
    key = "SPY   " + day[2:4] + day[5:7] + day[8:10]
    keep = []
    with open(path, "rb") as fh:
        txt = io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(fh), encoding="utf-8")
        header = next(txt).rstrip().split(",")
        ib, ia, isym, its = header.index("bid_px_00"), header.index("ask_px_00"), header.index("symbol"), header.index("ts_recv")
        for line in txt:
            if key not in line:
                continue
            p = line.rstrip().split(",")
            if p[ib] == "" or p[ia] == "":
                continue
            sym = p[isym]
            keep.append((p[its][:16], sym[12], int(sym[13:]) / 1000.0, float(p[ib]), float(p[ia])))
    q = pd.DataFrame(keep, columns=["ts", "right", "strike", "bid", "ask"])
    q["ts"] = pd.to_datetime(q["ts"], utc=True).dt.tz_convert("America/New_York")
    q["minute"] = q["ts"].dt.hour * 60 + q["ts"].dt.minute
    q = q[(q["minute"] >= 570) & (q["minute"] <= 960) & (q["ask"] > 0)].drop(columns="ts")
    q.to_csv(os.path.join(out, f"spy0dte_{day}.csv.gz"), index=False)
    return day, len(q)


def main():
    fills, root, out = sys.argv[1], sys.argv[2], sys.argv[3]
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    os.makedirs(out, exist_ok=True)
    T = owner_trades(fills)
    T.to_csv(os.path.join(out, "owner_spx_trades_all.csv"), index=False)
    S = T[T["zero_dte"] & T["rth"] & (T["day"] < SEAL)]
    print(f"owner SPX pieces {len(T)}; 0DTE+RTH+pre-seal {len(S)} on {S['day'].nunique()} days; actual pnl {S['pnl'].sum():,.0f}")
    files = {}
    for sub in ("20251101/options", "options"):
        for fn in os.listdir(os.path.join(root, sub)):
            if fn.startswith("opra-pillar-") and fn.endswith(".csv.zst"):
                ds = fn[12:20]; day = f"{ds[:4]}-{ds[4:6]}-{ds[6:]}"
                if day < SEAL:
                    files[day] = os.path.join(root, sub, fn)
    days = sorted(set(S["day"]))
    missing = [d for d in days if d not in files]
    print("days without a quote file:", missing)
    jobs = [(files[d], d, out) for d in days if d in files and not os.path.exists(os.path.join(out, f"spy0dte_{d}.csv.gz"))]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for day, n in ex.map(day_quotes, jobs):
            print(f"  {day}: {n:,} quote rows", flush=True)


if __name__ == "__main__":
    main()
