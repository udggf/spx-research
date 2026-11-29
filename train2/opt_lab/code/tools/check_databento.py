"""Check Databento downloads before importing them: every trading day there, the columns the importer reads, and
the definitions, option quotes and SPY quotes covering the same days. Reads only the first line of each file.

    python tools/check_databento.py D:\\0dte\\databento\\definitions D:\\0dte\\databento\\options D:\\0dte\\databento\\spy

Give every folder you will import (the earlier sets too). Nothing is written.
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from adapters import databento as dbn  # noqa: E402
from core.market_hours import Xnys  # noqa: E402

NAME = re.compile(r"-(?P<day>\d{8})\.(?P<schema>[a-z0-9-]+)\.csv(\.zst)?$")
KIND = {"definition": "definitions", "cbbo-1m": "options", "cbbo-1s": "options", "cmbp-1": "options",
        "bbo-1s": "spy", "bbo-1m": "spy", "mbp-1": "spy"}
NEEDED = {
    "definitions": {"ts_recv", "instrument_id", "raw_symbol", "instrument_class", "strike_price", "expiration",
                    "min_price_increment", "unit_of_measure_qty"},
    "options": {"ts_recv", "instrument_id", "bid_px_00", "ask_px_00", "bid_sz_00", "ask_sz_00"},
    "spy": {"ts_recv", "instrument_id", "bid_px_00", "ask_px_00", "bid_sz_00", "ask_sz_00"},
}


def folder(path: Path, hours) -> tuple[str | None, set[date], list[str]]:
    """(kind, days, problems) for one folder, with a line printed for it."""
    problems: list[str] = []
    try:
        data = dbn.files([path])
    except dbn.DatabentoError as exc:
        print(f"{path}\n  {exc}")
        return None, set(), [f"{path}: {exc}"]
    others = sorted(p.name for p in path.iterdir() if p.is_file() and p not in data)
    days, schemas, odd = set(), set(), []
    for p in data:
        match = NAME.search(p.name)
        if match:
            days.add(datetime.strptime(match["day"], "%Y%m%d").date())
            schemas.add(match["schema"])
        else:
            odd.append(p.name)
    kinds = {KIND.get(s, s) for s in schemas}
    kind = kinds.pop() if len(kinds) == 1 else None
    print(f"{path}\n  {', '.join(sorted(schemas)) or 'no Databento day files'}: {len(days)} days"
          + (f", {min(days)} to {max(days)}" if days else ""))
    if kind is None:
        problems.append(f"{path}: holds {', '.join(sorted(schemas)) or 'nothing it can name'}; keep one kind of "
                        "download in each folder")
    if odd:
        problems.append(f"{path}: {len(odd)} files not named as Databento names them, e.g. {odd[0]}")
    if days:
        sessions = {d for d in _days(min(days), max(days)) if hours.hours(d) is not None}
        missing, closed = sorted(sessions - days), sorted(days - sessions)
        print(f"  trading days missing: {_list(missing)}")
        if closed:
            print(f"  files on days the exchange was closed: {_list(closed)} (left as they are; harmless)")
        if missing:
            problems.append(f"{path}: {len(missing)} trading days missing")
    if others:
        print(f"  other files, left alone: {', '.join(others)}")
    if kind in NEEDED and data:
        wrong, symbol, unreadable = [], None, None
        for i, p in enumerate(data):  # each file's first line: cheap, even compressed
            try:
                columns, row = dbn.first_row(p)
            except dbn.DatabentoError as exc:
                unreadable = str(exc)
                break
            lacking = NEEDED[kind] - set(columns)
            if lacking:
                wrong.append((p.name, lacking))
            if i == 0:
                symbol = (row or {}).get("symbol", "").strip() if "symbol" in columns else ""
        if unreadable:
            problems.append(f"{path}: {unreadable}")
            return kind, days, problems
        print(f"  columns: {'all the importer reads, in every file' if not wrong else f'MISSING in {len(wrong)} files'}"
              + (f"; first row's symbol: {symbol}" if symbol else "; no symbol column"))
        for name, lacking in wrong[:3]:
            problems.append(f"{path}: {name} has no column {', '.join(sorted(lacking))}; download with Encoding: CSV")
    if kind == "definitions" and data:
        _definition_values(data)
    return kind, days, problems


FLAGS: dict[str, str] = {}  # the importer flags the definitions make necessary, in the order found


def _definition_values(data: list[Path]) -> None:
    """The values the importer takes from the definitions, read with its own parser: which are in the files, and
    which the owner must pass."""
    found = {"multiplier": {}, "last trading time": {}, "tick size": {}}
    total = 0
    for path in data:
        for d in dbn.read_definitions(path, "SPY").values():
            total += 1
            for what, value in (("multiplier", d.multiplier), ("last trading time", d.last_trade and "given"),
                                ("tick size", d.min_tick)):
                found[what][value] = found[what].get(value, 0) + 1
    print(f"  {total:,} SPY option definitions, read as the importer reads them:")
    needs = {"multiplier": "--multiplier 100", "last trading time": "--last-trade 16:00", "tick size": "--tick 0.01"}
    for what, counts in found.items():
        missing = counts.pop(None, 0)
        given = ", ".join(f"{value} ({n:,})" for value, n in sorted(counts.items(), key=str))
        print(f"    {what}: " + (f"given: {given}" if given else "not given")
              + (f"; missing for {missing:,}: pass {needs[what]}" if missing else ""))
        if missing:
            FLAGS[needs[what]] = what
        if what == "tick size" and len(counts) > 1:
            print("    WARNING: more than one tick size: a night needs one; send this to Claude")


def _days(first: date, last: date):
    while first <= last:
        yield first
        first += timedelta(days=1)


def _list(days: list[date]) -> str:
    if not days:
        return "none"
    shown = ", ".join(f"{d}" for d in days[:8])
    return shown + (f" and {len(days) - 8} more" if len(days) > 8 else "")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check Databento downloads before importing them.")
    parser.add_argument("folders", type=Path, nargs="+", help="every folder you will import")
    args = parser.parse_args(argv)
    hours, problems = Xnys(), []
    FLAGS.clear()
    covered: dict[str, set[date]] = {"definitions": set(), "options": set(), "spy": set()}
    for path in args.folders:
        kind, days, found = folder(path, hours)
        problems += found
        if kind in covered:
            covered[kind] |= days
    print()
    for kind in covered:
        if not covered[kind]:
            problems.append(f"no {kind} folder given")
    options = covered["options"]
    for kind in ("definitions", "spy"):
        lacking = sorted(options - covered[kind])
        if covered[kind] and lacking:
            problems.append(f"{len(lacking)} days of option quotes have no {kind}: {_list(lacking)}")
    if problems:
        print("NOT READY TO IMPORT:\n  " + "\n  ".join(problems))
        return 1
    print(f"READY TO IMPORT: {len(options)} days, {min(options)} to {max(options)}, with definitions and SPY for each")
    if FLAGS:
        print(f"  pass these to the importer: {' '.join(FLAGS)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
