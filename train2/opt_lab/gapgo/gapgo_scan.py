"""Per-ticker scan for PREREG_2026-11-20_smallcap-gap-and-go.md. Downloads one 1-minute file at a time, computes the
qualifying days and the mechanical trades, appends them to trades.csv, DELETES the file. Resumable (done.txt).
python -I gapgo_scan.py --list   (writes tickers.txt from the HF tree API)
python -I gapgo_scan.py --run    (processes tickers.txt; 4 parallel workers)"""
from __future__ import annotations

import csv
import json
import os
import sys
import time
import urllib.request
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import pandas as pd

BASE = "https://huggingface.co/datasets/syncster-data/historical-market-data/resolve/main/data/stocks/1m/"
TREE = "https://huggingface.co/api/datasets/syncster-data/historical-market-data/tree/main/data/stocks/1m/"
TMP = "tmp"; os.makedirs(TMP, exist_ok=True)
COLS = ["ticker", "day", "prev_close", "open", "gap", "rvol", "orh", "orl", "entry", "stop", "target", "exit", "how", "ret", "ehm"]


def get(url, timeout=120):
    for k in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client/1.0"}), timeout=timeout).read()
        except Exception:  # noqa: BLE001
            time.sleep(2 + 4 * k)
    return None


def list_tickers():
    letters = [chr(c) for c in range(65, 91)]
    out = []
    for L in letters:
        raw = get(TREE + L)
        if raw is None:
            print("tree failed", L); continue
        for it in json.loads(raw):
            if it.get("type") == "file" and it["path"].endswith(".parquet"):
                out.append(it["path"].split("/")[-1][:-8])
    open("tickers.txt", "w").write("\n".join(sorted(set(out))))
    print(len(out), "tickers")


def scan_one(t: str):
    path = os.path.join(TMP, t + ".parquet")
    raw = get(BASE + f"{t[0]}/{t}.parquet")
    if raw is None:
        return t, None, "download failed"
    try:
        open(path, "wb").write(raw)
        d = pd.read_parquet(path, columns=["ts", "open", "high", "low", "close", "volume"])
    except Exception as e:  # noqa: BLE001
        return t, None, f"read failed {e!r}"[:80]
    finally:
        if os.path.exists(path):
            os.remove(path)                                       # never keep the file
    d = d[d["ts"] < pd.Timestamp("2024-01-01", tz="UTC")]
    if d.empty:
        return t, [], "no pre-2024 rows"
    et = d["ts"].dt.tz_convert("America/New_York")
    d = d.assign(day=et.dt.date, hm=(et.dt.hour * 100 + et.dt.minute).values)
    d = d[(d["hm"] >= 930) & (d["hm"] <= 1559)]
    days = []
    for day, g in d.groupby("day", sort=True):
        g = g.sort_values("hm")
        o5 = g[g["hm"] <= 934]
        days.append(dict(day=day, open=g["open"].iloc[0] if g["hm"].iloc[0] == 930 else np.nan,
                         close=g["close"].iloc[-1], v5=o5["volume"].sum() if len(o5) and o5["hm"].iloc[0] == 930 else np.nan,
                         orh=o5["high"].max() if len(o5) else np.nan, orl=o5["low"].min() if len(o5) else np.nan, g=g))
    trades = []
    for i in range(21, len(days)):
        cur = days[i]; prev = days[i - 1]
        op = cur["open"]
        if np.isnan(op) or not (2 <= op <= 20) or prev["close"] <= 0:
            continue
        gap = op / prev["close"] - 1
        if gap < 0.10:
            continue
        hist = [x["v5"] for x in days[i - 20:i]]
        if any(np.isnan(h) for h in hist) or np.isnan(cur["v5"]):
            continue
        base = np.mean(hist)
        rvol = cur["v5"] / base if base > 0 else np.nan
        if not (rvol >= 5):
            continue
        orh, orl = cur["orh"], cur["orl"]
        g = cur["g"]; w = g[(g["hm"] >= 935) & (g["hm"] <= 1029)]
        trig = w[w["high"] >= orh + 0.01]
        row = dict(ticker=t, day=str(cur["day"]), prev_close=prev["close"], open=op, gap=round(gap, 4), rvol=round(rvol, 2),
                   orh=orh, orl=orl, entry="", stop="", target="", exit="", how="no_trigger", ret="", ehm="")
        if trig.empty:
            trades.append(row); continue
        b0 = trig.iloc[0]; entry = max(orh + 0.01, b0["open"]); stop = orl
        if entry - stop <= 0:
            row["how"] = "bad_range"; trades.append(row); continue
        target = entry + 2 * (entry - stop)
        how, ex = "time", None
        for _, b in g[(g["hm"] >= b0["hm"]) & (g["hm"] <= 1059)].iterrows():
            if b["low"] <= stop:
                how, ex = "stop", stop; break
            if b["high"] >= target:
                how, ex = "target", target; break
        if ex is None:
            last = g[g["hm"] <= 1059]
            ex = last["close"].iloc[-1]
        row.update(entry=round(entry, 4), stop=stop, target=round(target, 4), exit=round(ex, 4), how=how, ret=round(ex / entry - 1, 6), ehm=int(b0["hm"]))
        trades.append(row)
    return t, trades, "ok"


def run():
    tick = [x for x in open("tickers.txt").read().split() if x]
    done = set(open("done.txt").read().split()) if os.path.exists("done.txt") else set()
    todo = [t for t in tick if t not in done]
    new = not os.path.exists("trades.csv")
    with open("trades.csv", "a", newline="") as fh, open("done.txt", "a") as dn, open("scan.log", "a") as lg:
        w = csv.DictWriter(fh, fieldnames=COLS)
        if new:
            w.writeheader()
        with ProcessPoolExecutor(max_workers=14) as ex:
            futs = {ex.submit(scan_one, t): t for t in todo}
            for k, f in enumerate(as_completed(futs)):
                t, rows, msg = f.result()
                if rows:
                    w.writerows(rows); fh.flush()
                if msg == "ok" or msg == "no pre-2024 rows":
                    dn.write(t + "\n"); dn.flush()
                lg.write(f"{t} {msg} {len(rows) if rows else 0}\n")
                if k % 200 == 0:
                    lg.flush(); print(k, "of", len(todo), flush=True)


if __name__ == "__main__":
    list_tickers() if "--list" in sys.argv else run()
