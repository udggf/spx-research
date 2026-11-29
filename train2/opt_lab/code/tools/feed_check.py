"""A quick look at the live feed, now: does market data flow for SPY and today's options, and is it real-time?

    python tools/feed_check.py --env preview --client-id 3 --seconds 30 --strikes 3

Read-only, on its own client ID (pick one the recorder is not using: the recorder uses `gateway.engine_client_id`),
and it writes nothing, so it can run beside a recording night. It subscribes SPY and the calls and puts at the
`--strikes` strikes nearest SPY's price that expire today, waits `--seconds`, prints what arrived for each, and
unsubscribes. It works at any hour: before the regular open it shows what quotes exist then (extended-hours trading
where an exchange offers it, IBKR's last known prices otherwise), and says so where nothing came.
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from adapters.broker import BrokerDisconnected, MarketData, Quote  # noqa: E402
from adapters.ibkr import IbkrMarketData  # noqa: E402
from core import config  # noqa: E402
from core.clock import BRISBANE, Clock, SystemClock  # noqa: E402

DATA_TYPES = {1: "real-time", 2: "frozen", 3: "delayed", 4: "delayed-frozen"}
PRICE_WAIT = 10  # at most this many one-second waits for SPY's first price before choosing strikes


@dataclass
class Seen:
    updates: int = 0
    bid: float | None = None
    ask: float | None = None
    last: float | None = None
    types: set[int] = field(default_factory=set)

    def add(self, q: Quote) -> None:
        self.updates += 1
        self.bid = q.bid if q.bid is not None else self.bid
        self.ask = q.ask if q.ask is not None else self.ask
        self.last = q.last if q.last is not None else self.last
        self.types.add(q.data_type)

    def line(self) -> str:
        if not self.updates:
            return "nothing arrived"
        kinds = ", ".join(DATA_TYPES.get(t, str(t)) for t in sorted(self.types))
        return (f"bid {_p(self.bid)}  ask {_p(self.ask)}  last {_p(self.last)}  "
                f"{self.updates} updates  {kinds}")


def _p(x: float | None) -> str:
    return "-" if x is None else f"{x:g}"


def _spot(seen: Seen) -> float | None:
    if seen.bid is not None and seen.ask is not None and 0 < seen.bid <= seen.ask:
        return (seen.bid + seen.ask) / 2
    return seen.last if seen.last is not None and seen.last > 0 else None


def _say(text: str) -> None:
    print(text, flush=True)  # each line as it happens: a quiet window looks stuck


def check(env: str, cfg: config.RecordingConfig, source: MarketData, clock: Clock, seconds: int, strikes: int,
          out=_say) -> int:
    symbol = cfg.underlyings[0]
    source.connect()
    try:
        kind = source.account_kind()
        if kind != config.ACCOUNT_FOR[env]:
            out(f"STOPPED: the {env} config reached a {kind} account; it must be {config.ACCOUNT_FOR[env]}")
            return 1
        now = clock.now()
        out(f"Connected to a {kind} account at {now:%H:%M} ET ({now.astimezone(BRISBANE):%H:%M} Brisbane); "
            f"{cfg.data.market_data_type} data asked for.")
        notices: list[str] = []
        out(f"Waiting up to {PRICE_WAIT} s for {symbol}'s price...")
        spy_id = source.underlying(symbol)
        source.subscribe(spy_id)
        seen: dict[int, Seen] = {spy_id: Seen()}

        def take(batch) -> None:
            notices.extend(batch.notices)
            for q in batch.quotes:
                seen.setdefault(q.con_id, Seen()).add(q)

        for _ in range(PRICE_WAIT):
            take(source.wait(1.0))
            if _spot(seen[spy_id]) is not None:
                break
        spot = _spot(seen[spy_id])
        names: dict[int, str] = {}
        if spot is None:
            out(f"{symbol}: no price arrived in {PRICE_WAIT} s, so no options were chosen.")
        else:
            day = clock.now().date()
            out(f"{symbol} at {spot:g}. Asking IBKR for every {symbol} option expiring today: hundreds of contracts, "
                "so this can take a minute or two...")
            contracts = source.options_expiring(symbol, day)
            nearest = sorted({c.strike for c in contracts}, key=lambda s: (abs(s - spot), s))[:strikes]
            chosen = sorted((c for c in contracts if c.strike in nearest), key=lambda c: (c.strike, c.right))
            if not chosen:
                out(f"No {symbol} options expire today ({day}).")
            for c in chosen:
                names[c.con_id] = f"{c.strike:g} {c.right}"
                source.subscribe(c.con_id)
            if chosen:
                out(f"Watching {len(chosen)} options for {seconds} s...")
            for _ in range(seconds):
                take(source.wait(1.0))
        out("")
        out(f"{symbol}:  {seen[spy_id].line()}")
        if names:
            out(f"Options expiring today, the {len(nearest)} strikes nearest {spot:g}:")
            for con_id, name in names.items():
                out(f"  {name:<8} {seen.get(con_id, Seen()).line()}")
        if notices:
            out("Notices from IBKR:")
            for n in dict.fromkeys(notices):
                out(f"  {n}")
        quiet = [name for con_id, name in names.items() if not seen.get(con_id, Seen()).updates]
        if names and len(quiet) == len(names):
            out("No option quote arrived: normal outside trading hours for these options.")
        out("Nothing was recorded; a recorder running beside this is unaffected.")
        for con_id in [spy_id, *names]:
            source.unsubscribe(con_id)
        return 0
    finally:
        source.close()


def main(argv: list[str] | None = None, source_for: Callable | None = None, clock: Clock | None = None) -> int:
    parser = argparse.ArgumentParser(description="A quick, read-only look at the live feed; writes nothing.")
    parser.add_argument("--env", required=True, choices=config.MODES)
    parser.add_argument("--config", type=Path, help="config file (default: config/<env>.yaml)")
    parser.add_argument("--client-id", type=int, required=True, help="an API client ID nothing else is using")
    parser.add_argument("--seconds", type=int, required=True, help="how long to watch the options")
    parser.add_argument("--strikes", type=int, required=True, help="how many strikes nearest SPY's price")
    args = parser.parse_args(argv)
    if args.seconds < 1 or args.strikes < 1:
        parser.error("--seconds and --strikes must be at least 1")
    try:
        cfg = config.load_for_recording(args.config or ROOT / "config" / f"{args.env}.yaml", args.env).config
        if args.client_id == cfg.gateway.engine_client_id:
            print(f"STOPPED: client ID {args.client_id} is the recorder's (gateway.engine_client_id): pick another")
            return 1
        source = (source_for or (lambda c: IbkrMarketData(c.gateway, args.client_id,
                                                          config.DATA_TYPE_CODES[c.data.market_data_type])))(cfg)
        return check(args.env, cfg, source, clock or SystemClock(), args.seconds, args.strikes)
    except (config.ConfigError, BrokerDisconnected) as exc:
        print(f"STOPPED: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
