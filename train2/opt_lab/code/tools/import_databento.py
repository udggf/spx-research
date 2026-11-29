"""Import a Databento download as recorded nights, so replay and the bench can run on it.

    python tools/import_databento.py --definitions defs.csv --options spy-options.csv --underlying spy.csv

Each of the three can be several files, or a folder holding a download split by day (`.csv`, or `.csv.zst` after
`pip install -e ".[databento]"`).

It keeps the options that expire on the day they were quoted (0DTE) and SPY's own quotes on those days, and writes
them into their own event log (`--out`, default `replay/databento.db`), never into your recordings. Then:

    python replay.py --env preview --day 2026-10-01 --rule-only --log replay/databento.db
    python bench.py --spec config/bench.yaml --split          # with recorded_log: replay/databento.db

The files are CSV downloads from Databento (guide: docs/guides/DATABENTO_SAMPLE.md). If the definitions do not give
a contract's multiplier or its last trading time, pass them (`--multiplier`, `--last-trade HH:MM`): they are never
guessed (`--tick` likewise for a missing tick size). OPRA's definitions give the expiry date only, so for them
`--last-trade` is needed (SPY's options stop
trading at the 16:00 ET close on their expiry day: `--last-trade 16:00`); on a day the exchange closes earlier, its
close is used instead. Importing the same file twice is refused, so a night is never counted double.
"""
from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from datetime import date, datetime, time, timezone
from decimal import Decimal
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from adapters import databento as dbn  # noqa: E402
from adapters.broker import OptionContract  # noqa: E402
from core import config, eventlog  # noqa: E402
from core.clock import ET  # noqa: E402
from core.market_hours import Xnys  # noqa: E402

BATCH = 50_000  # quote rows written per transaction
REAL_TIME = 1  # historical quotes from the consolidated feed are real-time quality, not IBKR's delayed data


def _hh_mm(text: str) -> time:
    try:
        hh, mm = text.split(":")
        return time(int(hh), int(mm))
    except ValueError:
        raise argparse.ArgumentTypeError("must be HH:MM, ET") from None


def _float(value: Decimal | None) -> float | None:
    return None if value is None else float(value)


class Importer:
    def __init__(self, conn, definitions: dict[str, dbn.Definition], ids, symbol: str, multiplier: int | None,
                 last_trade: time | None, close_on: Callable[[date], time | None], tick: Decimal | None = None):
        self.close_on = close_on  # the exchange's close that day (ET), which caps the owner's --last-trade
        self.tick = tick  # the owner's, only where the definitions give none
        self.conn = conn
        self.defs = definitions
        self.ids = ids
        self.symbol = symbol
        self.multiplier = multiplier
        self.last_trade = last_trade
        self.days: dict[date, set[str]] = defaultdict(set)  # day → option symbols quoted
        self.first: dict[date, datetime] = {}
        self.rows: dict[date, int] = defaultdict(int)
        self._buffer: list[tuple] = []
        self._seen: dict[tuple, str | None] = {}
        self.skipped_unknown = self.skipped_not_0dte = 0
        self.on_the_minute = True  # every option quote at hh:mm:00: a cbbo-1m file

    def _add(self, q: dbn.TopOfBook, con_id: int) -> None:
        # Databento's ts_event in these schemas is the last trade's time, so it goes with the last trade, not as the
        # quote's own time (the sampled quote is as of ts_recv)
        self._buffer.append((eventlog.micros(q.at), None, con_id, _float(q.bid), _float(q.ask), q.bid_size,
                             q.ask_size, _float(q.last), q.last_size, REAL_TIME,
                             eventlog.micros(q.trade_at) if q.trade_at else None))
        if len(self._buffer) >= BATCH:
            self.flush()

    def flush(self) -> None:
        if self._buffer:
            eventlog.append_quote_rows(self.conn, self._buffer)
            self._buffer = []

    def _zero_dte(self, at: datetime, instrument_id: int, symbol: str | None) -> str | None:
        """The quote's option symbol if the option expires the day it is quoted; None (and counted) otherwise.
        Decided once per contract and day, so the millions of other rows are passed over unread."""
        key = (instrument_id, symbol, at.date(), at.astimezone(timezone.utc).date())
        if key not in self._seen:
            # an OSI symbol names the option; anything else (no symbol column, or the parent's name, SPY.OPT, when
            # the download was requested by parent) is matched through the definitions' instrument IDs
            named = symbol if symbol and dbn.OSI.match(symbol) else None
            found = named or dbn.symbol_on(self.ids, instrument_id, at)
            d = self.defs.get(found) if found else None
            self._seen[key] = "unknown" if d is None else (found if d.expiry == at.date() else "later")
        result = self._seen[key]
        if result == "unknown":
            self.skipped_unknown += 1
        elif result == "later":
            self.skipped_not_0dte += 1
        else:
            return result
        return None

    def options(self, path: Path) -> None:
        for q in dbn.read_quotes(path, self._zero_dte):
            day = q.at.date()
            self.days[day].add(q.key)
            self.first[day] = min(self.first.get(day, q.at), q.at)
            self.rows[day] += 1
            self.on_the_minute = self.on_the_minute and q.at.second == 0 and q.at.microsecond == 0
            self._add(q, dbn.contract_id(q.key))
        self.flush()

    def _spy(self, at: datetime, instrument_id: int, symbol: str | None) -> str | None:
        if symbol not in (None, self.symbol) or at.date() not in self.days:
            return None  # another stock, or a day the options do not cover
        return self.symbol

    def underlying(self, path: Path) -> int:
        con_id, count = dbn.contract_id(f"{self.symbol} stock"), 0
        for q in dbn.read_quotes(path, self._spy):
            self._add(q, con_id)
            count += 1
        self.flush()
        return count

    def contracts(self) -> None:
        """Each night's options, written only when every one has its multiplier and last trading time."""
        problems, nights = [], []
        for day in sorted(self.days):
            todays = [d for d in self.defs.values() if d.expiry == day and d.underlying == self.symbol]
            close = self.close_on(day)
            out = []
            for d in todays:
                multiplier = d.multiplier or self.multiplier
                last = d.last_trade.astimezone(ET).time() if d.last_trade else self.last_trade
                if last is not None and d.last_trade is None and close is not None:
                    last = min(last, close)  # an early close ends the options' trading too
                if multiplier is None or last is None:
                    missing = "multiplier" if multiplier is None else "last trading time"
                    problems.append(f"{d.symbol}: the definitions give no {missing}")
                    continue
                out.append(OptionContract(dbn.contract_id(d.symbol), self.symbol, day.strftime("%Y%m%d"),
                                          float(d.strike), d.right, self.symbol, str(multiplier), f"{last:%H:%M:%S}",
                                          "US/Eastern", _float(d.min_tick or self.tick)))
            nights.append((day, out))
        if problems:
            raise dbn.DatabentoError("; ".join(problems[:5]) + (f" and {len(problems) - 5} more" if len(problems) > 5
                                                                else "") + ": pass --multiplier or --last-trade"
                                     " (OPRA's definitions give the expiry date only; SPY's options stop trading at"
                                     " the 16:00 ET close on their expiry day: --last-trade 16:00)")
        for day, out in nights:
            eventlog.append_contracts(self.conn, out, self.first[day], commit=False)
            eventlog.append_recorder_event(self.conn, self.first[day], "contracts",
                                           f"{len(out)} {self.symbol} options expiring {day} (imported from Databento)",
                                           commit=False)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Import a Databento download as recorded nights.")
    parser.add_argument("--definitions", type=Path, nargs="+", required=True, help="OPRA definitions (CSV files or "
                                                                                   "a folder)")
    parser.add_argument("--options", type=Path, nargs="+", required=True, help="OPRA option quotes: cbbo-1s or "
                                                                               "cbbo-1m (CSV files or a folder)")
    parser.add_argument("--underlying", type=Path, nargs="+", required=True, help="SPY quotes from an equities "
                                                                                  "dataset (CSV files or a folder)")
    parser.add_argument("--out", type=Path, default=ROOT / "replay" / "databento.db", help="the event log to write")
    parser.add_argument("--multiplier", type=int, help="only if the definitions give none")
    parser.add_argument("--last-trade", type=_hh_mm, help="the options' last trading time, ET, only if the "
                                                          "definitions give none")
    parser.add_argument("--tick", type=Decimal, help="the options' minimum price step, only if the definitions give "
                                                     "none")
    parser.add_argument("--again", action="store_true", help="import files already imported (counts them twice)")
    args = parser.parse_args(argv)
    symbol = config.SUPPORTED_UNDERLYINGS[0]
    conn = None
    try:
        def_files, option_files, spy_files = (dbn.files(p) for p in (args.definitions, args.options, args.underlying))
        shas = {path.name: dbn.file_sha256(path) for path in option_files + spy_files}
        args.out.parent.mkdir(parents=True, exist_ok=True)
        conn = eventlog.open_log(args.out)  # closed without a commit if the import stops: nothing is kept
        done = [d for _, k, d in eventlog.recorder_events(conn) if k == "imported"]
        repeat = [name for name, sha in shas.items() if any(sha in d for d in done)]
        if repeat and not args.again:
            raise dbn.DatabentoError(f"already imported into {args.out}: {', '.join(repeat)} (--again to repeat)")
        definitions, ids = {}, {}
        for path in def_files:
            definitions.update(dbn.read_definitions(path, symbol))
            for iid, seen in dbn.instrument_ids(path, symbol).items():
                ids.setdefault(iid, []).extend(seen)
        for seen in ids.values():
            seen.sort()
        if not definitions:
            raise dbn.DatabentoError(f"{', '.join(p.name for p in def_files)[:300]} define no {symbol} options")
        lacking = [f"{sum(1 for d in definitions.values() if missing(d)):,} have no {what}: pass {flag}"
                   for what, flag, missing in (
                       ("multiplier", "--multiplier (SPY's options are 100 shares a contract: --multiplier 100)",
                        lambda d: d.multiplier is None and args.multiplier is None),
                       ("last trading time", "--last-trade (OPRA's definitions give the expiry date only; SPY's "
                        "options stop trading at the 16:00 ET close on their expiry day: --last-trade 16:00)",
                        lambda d: d.last_trade is None and args.last_trade is None),
                       ("tick size", "--tick (SPY's options trade in steps of 0.01: --tick 0.01)",
                        lambda d: d.min_tick is None and args.tick is None))
                   if any(missing(d) for d in definitions.values())]
        if lacking:  # said before the long read of the quotes, not after it
            raise dbn.DatabentoError(f"of {len(definitions):,} {symbol} option definitions, " + "; ".join(lacking))
        hours = Xnys()

        def close_on(day: date) -> time | None:
            today = hours.hours(day)
            return today.close.astimezone(ET).time() if today else None
        importer = Importer(conn, definitions, ids, symbol, args.multiplier, args.last_trade, close_on, args.tick)
        print(f"{len(definitions):,} {symbol} option definitions read; importing option quotes…")
        for path in option_files:
            print(f"  {path.name}")
            importer.options(path)
        if not importer.days:
            raise dbn.DatabentoError("no quote is for an option expiring the day it was quoted: check the files cover "
                                     "the same dates")
        print(f"importing {symbol} quotes…")
        spy_rows = sum(importer.underlying(path) for path in spy_files)
        if not spy_rows:
            raise dbn.DatabentoError(f"{', '.join(p.name for p in spy_files)[:300]} have no {symbol} quotes on "
                                     "those days")
        importer.contracts()
        first = min(importer.first.values())
        eventlog.append_recorder_event(conn, first, "imported", "Databento: " + ", ".join(
            f"{name} sha256 {sha}" for name, sha in shas.items()) + f"; {len(importer.days)} nights", commit=False)
        conn.commit()  # quotes, contracts and the record of this import, all at once
        conn.close()
    except dbn.DatabentoError as exc:
        if conn is not None:
            conn.rollback()
            conn.close()
        print(f"IMPORT STOPPED: {exc}" + ("; nothing was written" if conn is not None else ""), file=sys.stderr)
        return 1
    print(f"\nImported into {args.out}:")
    for day in sorted(importer.days):
        print(f"  {day}: {importer.rows[day]:,} option quotes from {len(importer.days[day])} 0DTE options")
    print(f"  {spy_rows:,} {symbol} quotes. Skipped: {importer.skipped_not_0dte:,} quotes of later expiries, "
          f"{importer.skipped_unknown:,} with no definition.")
    if importer.on_the_minute:
        print("\nThe option quotes are one a minute (cbbo-1m). Use an agent.decision_interval_seconds that is a\n"
              "multiple of 60, or most decisions see quotes older than gate.max_quote_age_seconds and stand aside.\n"
              "Stops and targets are checked once a minute, coarser than live.")
    first_day = min(importer.days)
    print(f"\nNext: python replay.py --env preview --day {first_day} --rule-only --log {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
