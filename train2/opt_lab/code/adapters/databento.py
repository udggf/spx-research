"""Databento files read into the bot's own form (owner, 2026-10-30: "build the databento importer for the free
sample").

Three kinds of file, as Databento's portal or API writes them, in CSV (readable prices and times, or raw integers;
the formats come from Databento's own library, `databento` 0.89 / `databento_dbn` 0.70):

- **definitions** (schema `definition`, dataset OPRA.PILLAR, parent symbol `SPY.OPT`): each option's symbol in the
  OCC/OSI form (`SPY   261001C00585000`), call or put, strike, `expiration` (Databento: "the last eligible trade
  time"), minimum price increment and contract multiplier. OPRA gives the expiry date only, so Databento writes
  `expiration` at UTC midnight (its OPRA notes): that is no last trading time, which the owner then supplies;
- **option quotes** (schemas `cbbo-1s` or `cbbo-1m`: the consolidated best bid and offer across all exchanges,
  sampled each second or minute; `cmbp-1` and `bbo-*` have the same columns): `bid_px_00`, `ask_px_00`, sizes;
- **SPY quotes** (any top-of-book schema from an equities dataset, such as `bbo-1s` or `mbp-1`).

In the sampled schemas `ts_recv` is the end of the second or minute (the moment the quote was known), `ts_event`
and `price`/`size` are the last trade's time, price and size (undefined when there was none), and a contract with
no change in an interval has no row. With symbols mapped, a `symbol` column is added: each record's raw symbol, or
for a request by parent (`SPY.OPT`) possibly the parent's name, so an option row is matched to its definition by
`instrument_id` when its symbol is not an OSI symbol. The regression files in `tests/data/databento/` are written by
Databento's own encoder (`databento-dbn` 0.73).

Every value comes from the files; a contract whose multiplier or last trading time the definitions do not give can be
supplied by the owner (`--multiplier`, `--last-trade`), never guessed. Prices: a readable CSV writes `0.410000000` and
leaves an empty field for no price; a raw CSV writes integers in billionths and 9223372036854775807 for no price.
Times: `2026-10-01T13:45:01.000000000Z`, or integer nanoseconds since 1970 (UTC).
"""
from __future__ import annotations

import csv
import functools
import hashlib
import io
import re
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from typing import Callable, Iterator

from core.clock import ET

UNDEF_PRICE = "9223372036854775807"
UNDEF_TIMESTAMP = "18446744073709551615"
UNDEF_INT32 = "2147483647"  # Databento writes this in integer fields it has no value for
SCALE = Decimal(1_000_000_000)
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
BATCH_EXTRAS = {"symbology", "condition", "metadata", "manifest"}  # what a batch download holds besides the data
OSI = re.compile(r"^(?P<root>[A-Z.]{1,6})\s*(?P<yymmdd>\d{6})(?P<right>[CP])(?P<strike>\d{8})$")


class DatabentoError(ValueError):
    """The file cannot be read as expected."""


@dataclass(frozen=True)
class Definition:
    symbol: str  # OSI, as Databento's raw_symbol
    underlying: str
    expiry: date
    right: str  # C or P
    strike: Decimal
    last_trade: datetime | None  # ET, from expiration
    min_tick: Decimal | None
    multiplier: int | None


@dataclass(frozen=True)
class TopOfBook:
    at: datetime  # ET: when Databento received it (ts_recv), the time the bot would have seen it
    trade_at: datetime | None  # ET: ts_event, the last trade's time in the sampled schemas
    key: str  # the symbol, "id:<instrument_id>" when the file has no symbol column, or what read_quotes's pick gave
    instrument_id: int
    bid: Decimal | None
    ask: Decimal | None
    bid_size: float | None
    ask_size: float | None
    last: Decimal | None  # the last trade's price (`price`), None when there was none
    last_size: float | None


def _open_text(path: Path) -> io.TextIOBase:
    path = Path(path)
    if path.suffix == ".dbn" or path.name.endswith(".dbn.zst"):
        raise DatabentoError(f"{path.name} is in Databento's binary form: download with Encoding: CSV")
    if path.suffix == ".zst":
        try:
            import zstandard  # pip install -e ".[databento]"
        except ImportError:
            raise DatabentoError(f"{path.name} is compressed: install the reader with  "
                                 'pip install -e ".[databento]"  or download with Compression: None') from None
        return io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(path.open("rb")), encoding="utf-8",
                                newline="")
    return path.open("r", encoding="utf-8", newline="")


def files(paths: list[Path]) -> list[Path]:
    """The CSV files named, with a folder standing for every CSV file in it (a download split by day), in name
    order: Databento names split files by date, so name order is time order."""
    out: list[Path] = []
    for path in map(Path, paths):
        if path.is_dir():
            inside = sorted(p for p in path.iterdir() if p.name.endswith((".csv", ".csv.zst"))
                            and p.name.split(".")[0] not in BATCH_EXTRAS)
            if not inside:
                raise DatabentoError(f"no .csv or .csv.zst file in {path}")
            out.extend(inside)
        elif path.exists():
            out.append(path)
        else:
            raise DatabentoError(f"no file {path}")
    return out


def _rows(path: Path, needed: set[str]) -> Iterator[dict[str, str]]:
    handle = _open_text(path)
    with handle:
        reader = csv.DictReader(handle)
        missing = needed - set(reader.fieldnames or [])
        if missing:
            raise DatabentoError(f"{Path(path).name}: no column {', '.join(sorted(missing))}; its columns are "
                                 f"{', '.join(reader.fieldnames or [])[:300]}")
        yield from reader


def first_row(path: Path) -> tuple[list[str], dict[str, str] | None]:
    """A file's columns and its first row (None if it has none), reading no further."""
    with _open_text(path) as handle:
        reader = csv.DictReader(handle)
        return list(reader.fieldnames or []), next(reader, None)


@functools.lru_cache(maxsize=1 << 16)  # the same few prices recur millions of times
def price(text: str | None) -> Decimal | None:
    if text is None or text == "" or text == UNDEF_PRICE or text.lower() == "nan":
        return None
    if "." in text:
        return Decimal(text).normalize()
    return (Decimal(text) / SCALE).normalize()  # a raw integer, in billionths


@functools.lru_cache(maxsize=1 << 14)  # a sampled file repeats each moment for every contract
def timestamp(text: str | None) -> datetime | None:
    if text is None or text == "" or text == UNDEF_TIMESTAMP:
        return None
    if text.isdigit():
        return (_EPOCH + timedelta(microseconds=int(text) // 1000)).astimezone(ET)
    match = re.fullmatch(r"(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2}:\d{2})(?:\.(\d+))?Z", text)
    if not match:
        raise DatabentoError(f"unreadable time {text!r}")
    micros = (match[3] or "0")[:6].ljust(6, "0")
    moment = datetime.fromisoformat(f"{match[1]}T{match[2]}.{micros}+00:00")
    return moment.astimezone(ET)


def _whole(text: str | None) -> int | None:
    if text is None or text == "" or text in (UNDEF_INT32, UNDEF_PRICE):
        return None
    return int(Decimal(text))


def read_definitions(path: Path, underlying: str) -> dict[str, Definition]:
    """Every option on `underlying` the file defines, by its OSI symbol; the latest row of each wins."""
    out: dict[str, Definition] = {}
    for row in _rows(path, {"raw_symbol", "instrument_class", "strike_price", "expiration"}):
        symbol = row["raw_symbol"]
        match = OSI.match(symbol)
        if not match or row["instrument_class"] not in ("C", "P"):
            continue
        root = (row.get("underlying") or match["root"]).strip()
        if root != underlying:
            continue
        expiry = datetime.strptime(match["yymmdd"], "%y%m%d").date()
        strike = price(row["strike_price"])
        if strike is None:  # the OSI symbol carries it too: thousandths of a dollar
            strike = (Decimal(match["strike"]) / 1000).normalize()
        multiplier = _whole(row.get("contract_multiplier"))
        if multiplier is None:
            units = price(row.get("unit_of_measure_qty"))
            multiplier = int(units) if units is not None and units == units.to_integral_value() else None
        expires = timestamp(row["expiration"])
        if expires is not None and expires.astimezone(timezone.utc).time() == time(0):
            expires = None  # OPRA's date only, written at UTC midnight: no last trading time
        out[symbol] = Definition(symbol, root, expiry, row["instrument_class"], strike, expires,
                                 price(row.get("min_price_increment")), multiplier)
    return out


def _key(at: datetime, instrument_id: int, symbol: str | None) -> str:
    return symbol or f"id:{instrument_id}"


def read_quotes(path: Path, pick: Callable[[datetime, int, str | None], str | None] = _key) -> Iterator[TopOfBook]:
    """The top-of-book rows in the file, in file order. `pick(at, instrument_id, symbol)` gives each row its key, or
    None to leave the row out before its prices are read; by default every row, keyed by its symbol (or
    "id:<instrument_id>" when the file has no symbol column)."""
    for row in _rows(path, {"instrument_id", "bid_px_00", "ask_px_00"}):
        at = timestamp(row.get("ts_recv")) or timestamp(row.get("ts_event"))
        if at is None:
            raise DatabentoError(f"{Path(path).name}: a row with neither ts_recv nor ts_event")
        instrument_id = int(row["instrument_id"])
        key = pick(at, instrument_id, (row.get("symbol") or "").strip() or None)
        if key is None:
            continue
        last = price(row.get("price"))
        yield TopOfBook(at, timestamp(row.get("ts_event")), key, instrument_id,
                        price(row["bid_px_00"]), price(row["ask_px_00"]), _size(row.get("bid_sz_00")),
                        _size(row.get("ask_sz_00")), last, _size(row.get("size")) if last is not None else None)


def _size(text: str | None) -> float | None:
    return float(text) if text not in (None, "") else None


def instrument_ids(path: Path, underlying: str) -> dict[int, list[tuple[date, str]]]:
    """instrument_id → [(UTC day its definition was published, OSI symbol)], for quote files without a symbol
    column. Databento's instrument IDs can be reused on later days, so the day decides."""
    out: dict[int, list[tuple[date, str]]] = {}
    for row in _rows(path, {"raw_symbol", "instrument_id"}):
        match = OSI.match(row["raw_symbol"])
        if not match or match["root"].strip() != underlying:
            continue
        seen = timestamp(row.get("ts_recv")) or timestamp(row.get("ts_event"))
        if seen is not None:
            out.setdefault(int(row["instrument_id"]), []).append((seen.astimezone(timezone.utc).date(),
                                                                   row["raw_symbol"]))
    for days in out.values():
        days.sort()
    return out


def symbol_on(ids: dict[int, list[tuple[date, str]]], instrument_id: int, at: datetime) -> str | None:
    """The symbol an instrument ID stood for at `at`: its latest definition published on or before that UTC day."""
    day = at.astimezone(timezone.utc).date()
    found = None
    for published, symbol in ids.get(instrument_id, []):
        if published <= day:
            found = symbol
    return found


def contract_id(symbol: str) -> int:
    """A stable whole-number ID for a contract (IBKR's own IDs are not in Databento's files)."""
    return int(hashlib.sha256(symbol.encode("utf-8")).hexdigest()[:12], 16)


def last_trade_text(moment: datetime) -> str:
    return f"{moment.astimezone(ET):%H:%M:%S}"


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()

