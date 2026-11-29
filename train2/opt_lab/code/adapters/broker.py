"""What the engine needs from a broker, so IBKR, replay and tests are interchangeable (KICKOFF M4, M6).

Market data and the account's positions and open orders are read over a read-only connection (`MarketData`).
Orders go over a separate connection with its own client ID (`Orders`), used only by the order manager, which
only places what the gate approved.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Protocol, Sequence


class BrokerDisconnected(RuntimeError):
    """The connection to the broker is gone."""


@dataclass(frozen=True)
class OptionContract:
    con_id: int
    symbol: str
    expiry: str  # YYYYMMDD, as IBKR writes it
    strike: float
    right: str  # "C" or "P"
    trading_class: str
    multiplier: str
    last_trade_time: str  # as IBKR reports it; read by adapters.ibkr.last_trade
    time_zone: str
    min_tick: float | None = None  # the smallest price step, from contract details; None if IBKR sent none


@dataclass(frozen=True)
class Position:
    con_id: int
    symbol: str
    sec_type: str  # "OPT", "STK", ...
    right: str | None
    strike: float | None
    expiry: str | None
    quantity: float  # negative when short
    avg_cost: float


@dataclass(frozen=True)
class OpenOrder:
    broker_order_id: str  # IBKR's permanent ID
    parent_broker_order_id: str | None
    con_id: int
    symbol: str
    action: str  # BUY or SELL
    quantity: float
    order_type: str
    status: str


@dataclass(frozen=True)
class Quote:
    """One contract's latest top of book, as the broker sent it. None where the broker sent nothing."""
    con_id: int
    broker_time: datetime | None
    bid: float | None
    ask: float | None
    bid_size: float | None
    ask_size: float | None
    last: float | None
    last_size: float | None
    data_type: int  # IBKR: 1 real-time, 2 frozen, 3 delayed, 4 delayed-frozen
    # The exchange's time of the last trade, to the second, as IBKR reports it (real-time or delayed). The other
    # times are when the quote arrived, which for delayed data is about 15 minutes after the price was true.
    trade_time: datetime | None = None


@dataclass(frozen=True)
class Batch:
    quotes: list[Quote]
    notices: list[str]  # broker messages, e.g. "354: not subscribed"


class MarketData(Protocol):
    def connect(self) -> None: ...

    def account_kind(self) -> str:
        """'paper' or 'live', from the accounts the login can see."""
        ...

    def underlying(self, symbol: str) -> int:
        """The underlying's contract ID."""
        ...

    def options_expiring(self, symbol: str, expiry: date) -> list[OptionContract]: ...

    def positions(self) -> list[Position]: ...

    def open_orders(self) -> list[OpenOrder]:
        """Every open order on the account, whichever client placed it."""
        ...

    def subscribe(self, con_id: int) -> None: ...

    def unsubscribe(self, con_id: int) -> None: ...

    def wait(self, seconds: float) -> Batch:
        """Let the connection work for up to `seconds`; return what arrived. Raises BrokerDisconnected."""
        ...

    def close(self) -> None: ...


# --- orders (M6) ---


@dataclass(frozen=True)
class OrderLeg:
    con_id: int
    side: str  # "buy" or "sell", as the position opens; a closing order trades each leg the other way


@dataclass(frozen=True)
class Ticket:
    """One order as the order manager wants it held at the broker."""
    ref: str  # our reference, unique per night; IBKR's orderRef
    legs: tuple[OrderLeg, ...]  # one leg: the option itself; two: a combo traded as one order
    action: str  # BUY opens the legs as given; SELL closes them
    quantity: int
    order_type: str  # LMT or STP
    limit_price: Decimal | None  # per share; for a combo, the net debit (BUY) or credit (SELL)
    stop_price: Decimal | None
    parent_ref: str | None = None  # a child of this order: it works only once the parent fills
    oca_group: str | None = None  # one of a group: when one fills, the broker cancels the rest
    good_after: datetime | None = None  # held at the broker, inactive until this time (ET)


@dataclass(frozen=True)
class OrderState:
    ref: str
    broker_order_id: str | None  # IBKR's permanent ID, once assigned
    status: str  # IBKR's: PendingSubmit, PreSubmitted, Submitted, Filled, Cancelled, ApiCancelled, Inactive, ...
    filled: int
    remaining: int
    avg_fill_price: Decimal | None  # per share; for a combo, the net price
    why: str = ""  # IBKR's last error for the order, e.g. a rejection's reason ("201: Order rejected - ...")

    @property
    def done(self) -> bool:
        return self.status in DONE_STATES


DONE_STATES = frozenset({"Filled", "Cancelled", "ApiCancelled", "Inactive"})


@dataclass(frozen=True)
class Execution:
    exec_id: str
    ref: str
    broker_order_id: str
    con_id: int
    side: str  # BOT or SLD
    quantity: int
    price: Decimal
    at: datetime
    commission: Decimal | None


class Orders(Protocol):
    def connect(self) -> None: ...

    def account_kind(self) -> str: ...

    def place(self, tickets: Sequence[Ticket]) -> None:
        """Place orders together (a bracket): nothing works until the last one is sent."""
        ...

    def modify(self, ticket: Ticket) -> bool:
        """Change a working order's price or quantity; the ref names it. False, and nothing sent, when the broker
        has already finished the order (filled, cancelled, rejected): its own state then says what happened."""
        ...

    def cancel(self, ref: str) -> None: ...

    def cancel_all(self) -> None:
        """Every open order on the account, whichever client placed it."""
        ...

    def states(self) -> list[OrderState]:
        """The latest state of every order this connection placed."""
        ...

    def executions(self) -> list[Execution]:
        """Every execution of those orders so far."""
        ...

    def positions(self) -> list[Position]: ...

    def open_orders(self) -> list[OpenOrder]: ...

    def quotes(self, con_ids: Sequence[int]) -> dict[int, tuple[Decimal | None, Decimal | None]]:
        """(bid, ask) of each contract now: a snapshot, for the emergency flatten."""
        ...

    def wait(self, seconds: float) -> None:
        """Let the connection work for up to `seconds`. Raises BrokerDisconnected."""
        ...

    def close(self) -> None: ...
