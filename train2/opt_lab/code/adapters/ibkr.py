"""IBKR through IB Gateway, using ib_async (KICKOFF M4, M6).

`IbkrMarketData` always connects read-only, so nothing built on it can place an order: the recorder and shadow
nights use only this. `IbkrOrders` is the one order-capable connection, on its own client ID, used only by the
order manager (`core/orders.py`), which only sends what the gate approved.

A lost connection raises `BrokerDisconnected` from every call until `connect()` succeeds again, which starts afresh:
the old socket is closed first, a late disconnect notice from it is ignored, and ib_async's own socket errors
(`ConnectionError`, timeouts) are raised as `BrokerDisconnected` too, so callers handle one kind of loss.
"""
from __future__ import annotations

import functools
import logging
import math
import re
from datetime import date, datetime, time
from decimal import Decimal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from typing import Any, Callable, Sequence

from ib_async import IB, ComboLeg, Contract, Option, Order, OrderStatus, Stock

from adapters.broker import (Batch, BrokerDisconnected, Execution, OpenOrder, OptionContract, OrderState, Position,
                             Quote, Ticket)
from core import config
from core.clock import ET

# ib_async prints every IBKR notice to the console by itself (60 identical lines when 60 options subscribe, 30
# October); each one is kept in the event log instead, and the recorder prints one line per kind
logging.getLogger("ib_async").addHandler(logging.NullHandler())

IBKR_LOST, IBKR_BACK_DATA_LOST, IBKR_BACK, COMPETING_SESSION = 1100, 1101, 1102, 10197  # IBKR's codes (review R24)
REAL_TIME = 1  # IBKR's market-data type codes: 1 live, 2 frozen, 3 delayed, 4 delayed-frozen
DELAYED = 3


def account_kind(accounts: list[str]) -> str:
    """IBKR paper accounts start with "D" (e.g. DU…); live ones do not [verify on the first connection]."""
    if not accounts:
        raise BrokerDisconnected("the login reports no accounts")
    paper = [a.startswith("D") for a in accounts]
    if all(paper):
        return "paper"
    if not any(paper):
        return "live"
    raise RuntimeError("the login sees both paper and live accounts; use a login that sees one kind only")


_LAST_TRADE = re.compile(r"(?:(\d{8})[ -])?(\d{2}):(\d{2})(?::(\d{2}))?(?:\s+(\S+))?$")


def last_trade(expiry: str, last_trade_time: str, time_zone: str) -> datetime | None:
    """An option's last trading moment, in ET, from IBKR's contract details; None if it cannot be read.

    IBKR writes the time as "HH:MM[:SS]", or with the date, "YYYYMMDD HH:MM:SS", sometimes with its own zone; the
    zone otherwise comes from the details' timeZoneId. Anything else returns None, and the caller fails closed.
    """
    match = _LAST_TRADE.match(last_trade_time.strip())
    if not match or not re.fullmatch(r"\d{8}", expiry or ""):
        return None
    day_text, hh, mm, ss, zone_text = match.groups()
    try:
        zone = ZoneInfo(zone_text or time_zone)
        day = datetime.strptime(day_text or expiry, "%Y%m%d").date()
        moment = datetime.combine(day, time(int(hh), int(mm), int(ss or 0)), tzinfo=zone)
    except (ZoneInfoNotFoundError, ValueError):
        return None
    return moment.astimezone(ET)


def _lost_on_socket_errors(method):
    """ib_async raises ConnectionError (an OSError) or a timeout when the socket goes mid-call."""
    @functools.wraps(method)
    def wrapped(self, *args, **kwargs):
        try:
            return method(self, *args, **kwargs)
        except (OSError, TimeoutError) as exc:
            self._disconnected = True
            raise BrokerDisconnected(f"IB Gateway connection lost: {type(exc).__name__}: {exc}") from None
    return wrapped


def _value(x: Any) -> float | None:
    if x is None:
        return None
    x = float(x)
    return None if math.isnan(x) else x


def quote_from_ticker(ticker: Any) -> Quote:
    return Quote(
        con_id=ticker.contract.conId,
        broker_time=ticker.time,
        bid=_value(ticker.bid),
        ask=_value(ticker.ask),
        bid_size=_value(ticker.bidSize),
        ask_size=_value(ticker.askSize),
        last=_value(ticker.last),
        last_size=_value(ticker.lastSize),
        data_type=int(ticker.marketDataType),
        trade_time=getattr(ticker, "lastTimestamp", None) or getattr(ticker, "delayedLastTimestamp", None),
    )


class IbkrMarketData:
    def __init__(self, gateway: config.Gateway, client_id: int, data_type: int, ib_factory: Callable[[], Any] = IB):
        self._gateway = gateway
        self._client_id = client_id
        self._data_type = data_type
        self._ib_factory = ib_factory
        self._ib: Any = None
        self._contracts: dict[int, Any] = {}
        self._quotes: list[Quote] = []
        self._notices: list[str] = []
        self._disconnected = False
        self._subscribed: set[int] = set()
        self._resubscribe = False

    def connect(self) -> None:
        self.close()  # a reconnect starts afresh, on the same client ID
        self._subscribed, self._resubscribe = set(), False
        ib = self._ib_factory()
        ib.errorEvent += self._on_error
        ib.pendingTickersEvent += self._on_tickers
        ib.disconnectedEvent += lambda: self._on_disconnect(ib)
        try:
            ib.connect(self._gateway.host, self._gateway.port, clientId=self._client_id, readonly=True)
            ib.reqMarketDataType(self._data_type)
        except (OSError, TimeoutError) as exc:
            raise BrokerDisconnected(
                f"cannot reach IB Gateway at {self._gateway.host}:{self._gateway.port}: {exc}"
            ) from None
        self._ib, self._disconnected = ib, False

    @_lost_on_socket_errors
    def account_kind(self) -> str:
        return account_kind(list(self._ib.managedAccounts()))

    @_lost_on_socket_errors
    def underlying(self, symbol: str) -> int:
        contracts = self._ib.qualifyContracts(Stock(symbol, "SMART", "USD"))
        if len(contracts) != 1 or not contracts[0].conId:
            raise RuntimeError(f"IBKR did not return exactly one {symbol} stock contract")
        self._contracts[contracts[0].conId] = contracts[0]
        return contracts[0].conId

    @_lost_on_socket_errors
    def options_expiring(self, symbol: str, expiry: date) -> list[OptionContract]:
        out: list[OptionContract] = []
        for right in ("C", "P"):
            wanted = Option(symbol, expiry.strftime("%Y%m%d"), right=right, exchange="SMART", tradingClass=symbol)
            for details in self._ib.reqContractDetails(wanted):
                c = details.contract
                self._contracts[c.conId] = c
                out.append(OptionContract(
                    con_id=c.conId,
                    symbol=c.symbol,
                    expiry=c.lastTradeDateOrContractMonth,
                    strike=float(c.strike),
                    right=c.right,
                    trading_class=c.tradingClass,
                    multiplier=str(c.multiplier),
                    last_trade_time=str(details.lastTradeTime),
                    time_zone=str(details.timeZoneId),
                    min_tick=float(details.minTick) if details.minTick else None,
                ))
        return out

    @_lost_on_socket_errors
    def positions(self) -> list[Position]:
        return _positions(self._ib)

    @_lost_on_socket_errors
    def open_orders(self) -> list[OpenOrder]:
        return _open_orders(self._ib)

    @_lost_on_socket_errors
    def subscribe(self, con_id: int) -> None:
        self._ib.reqMktData(self._contracts[con_id])
        self._subscribed.add(con_id)

    @_lost_on_socket_errors
    def unsubscribe(self, con_id: int) -> None:
        self._ib.cancelMktData(self._contracts[con_id])
        self._subscribed.discard(con_id)

    @_lost_on_socket_errors
    def wait(self, seconds: float) -> Batch:
        if self._disconnected or not self._ib.isConnected():
            raise BrokerDisconnected("IB Gateway connection lost")
        self._ib.sleep(seconds)
        if self._disconnected:
            raise BrokerDisconnected("IB Gateway connection lost")
        if self._resubscribe:  # IB Gateway is back with IBKR but dropped every subscription (1101): ask again
            self._resubscribe = False
            for con_id in sorted(self._subscribed):
                self._ib.cancelMktData(self._contracts[con_id])
                self._ib.reqMktData(self._contracts[con_id])
            self._notices.append(f"{IBKR_BACK_DATA_LOST}: resubscribed {len(self._subscribed)} market-data lines")
        batch = Batch(quotes=self._quotes, notices=self._notices)
        self._quotes, self._notices = [], []
        return batch

    def close(self) -> None:
        if self._ib is not None:
            try:
                if self._ib.isConnected():
                    self._ib.disconnect()
            except (OSError, TimeoutError):
                pass  # already gone

    def _on_tickers(self, tickers: Any) -> None:
        self._quotes.extend(quote_from_ticker(t) for t in tickers)

    def _on_error(self, req_id: int, code: int, message: str, contract: Any = None) -> None:
        self._notices.append(f"{code}: {message}")
        if code == IBKR_BACK_DATA_LOST:
            self._resubscribe = True

    def _on_disconnect(self, ib: Any) -> None:
        if ib is self._ib:  # not a late notice from a connection already replaced
            self._disconnected = True


def _why(trade: Any) -> str:
    """IBKR's last error for an order (a rejection's reason), from ib_async's log of the trade; "" if none."""
    errors = [e for e in getattr(trade, "log", []) if getattr(e, "errorCode", 0)]
    return f"{errors[-1].errorCode}: {errors[-1].message}" if errors else ""


def _positions(ib: Any) -> list[Position]:
    out = []
    for p in ib.positions():
        c = p.contract
        out.append(Position(
            con_id=c.conId, symbol=c.symbol, sec_type=c.secType, right=c.right or None,
            strike=float(c.strike) if c.strike else None, expiry=c.lastTradeDateOrContractMonth or None,
            quantity=float(p.position), avg_cost=float(p.avgCost),
        ))
    return out


def _open_orders(ib: Any) -> list[OpenOrder]:
    out = []
    for trade in ib.reqAllOpenOrders():
        o, c = trade.order, trade.contract
        out.append(OpenOrder(
            broker_order_id=str(o.permId), parent_broker_order_id=str(o.parentPermId) if o.parentPermId else None,
            con_id=c.conId, symbol=c.symbol, action=o.action, quantity=float(o.totalQuantity),
            order_type=o.orderType, status=trade.orderStatus.status,
        ))
    return out


def _price(value: float | None) -> Decimal | None:
    return None if value is None or math.isnan(value) or value == 0 else Decimal(repr(float(value)))


# IBKR ocaType 2: when an order of the group fills, in whole or in part, the others shrink by as much ("reduced in
# size, with block"). Type 1 would cancel them on any part-fill, leaving the rest of a position without its stop and
# close-out (review R5). [verify on paper: paper_check's partial exit]
OCA_REDUCE_WITH_BLOCK = 2


class IbkrOrders:
    """The order-capable connection: its own client ID, never read-only. Each order carries our reference in
    IBKR's orderRef. Its events are processed whenever the shared event loop runs (the market-data `wait`)."""

    def __init__(self, gateway: config.Gateway, symbol: str, ib_factory: Callable[[], Any] = IB,
                 client_id: int | None = None):
        """`client_id` defaults to the engine's order connection; the watchdog passes its own."""
        self._client_id = client_id if client_id is not None else gateway.order_client_id
        if self._client_id is None:
            raise ValueError("gateway.order_client_id is not set")
        self._gateway = gateway
        self._symbol = symbol
        self._ib_factory = ib_factory
        self._ib: Any = None
        self._trades: dict[str, Any] = {}  # our ref → ib_async Trade
        self.notices: list[str] = []
        self._disconnected = False

    def connect(self) -> None:
        self.close()  # a reconnect starts afresh, on the same client ID
        ib = self._ib_factory()
        ib.errorEvent += self._on_error
        ib.disconnectedEvent += lambda: self._on_disconnect(ib)
        try:
            ib.connect(self._gateway.host, self._gateway.port, clientId=self._client_id, readonly=False)
        except (OSError, TimeoutError) as exc:
            raise BrokerDisconnected(
                f"cannot reach IB Gateway at {self._gateway.host}:{self._gateway.port}: {exc}"
            ) from None
        # orders placed on the old connection are no longer tracked through it: after a reconnect only what the
        # broker reports (positions, open orders) is used, and new orders get new references
        self._ib, self._trades, self._disconnected = ib, {}, False

    def _live(self) -> Any:
        if self._disconnected or self._ib is None or not self._ib.isConnected():
            raise BrokerDisconnected("IB Gateway order connection lost")
        return self._ib

    @_lost_on_socket_errors
    def account_kind(self) -> str:
        return account_kind(list(self._live().managedAccounts()))

    def contract(self, t: Ticket) -> Any:
        if len(t.legs) == 1:
            return Contract(conId=t.legs[0].con_id, exchange="SMART")
        legs = [ComboLeg(conId=leg.con_id, ratio=1, action="BUY" if leg.side == "buy" else "SELL", exchange="SMART")
                for leg in t.legs]
        return Contract(secType="BAG", symbol=self._symbol, currency="USD", exchange="SMART", comboLegs=legs)

    def order(self, t: Ticket, ids: dict[str, int], transmit: bool) -> Any:
        ib = self._live()
        o = Order(orderId=ib.client.getReqId(), action=t.action, totalQuantity=t.quantity, orderType=t.order_type,
                  tif="DAY", orderRef=t.ref, transmit=transmit)
        if t.limit_price is not None:
            o.lmtPrice = float(t.limit_price)
        if t.stop_price is not None:
            o.auxPrice = float(t.stop_price)
        if t.parent_ref is not None:
            o.parentId = ids[t.parent_ref]
        if t.oca_group is not None:
            o.ocaGroup, o.ocaType = t.oca_group, OCA_REDUCE_WITH_BLOCK
        if t.good_after is not None:
            o.goodAfterTime = t.good_after.astimezone(ET).strftime("%Y%m%d %H:%M:%S US/Eastern")
        ids[t.ref] = o.orderId
        return o

    @_lost_on_socket_errors
    def place(self, tickets: Sequence[Ticket]) -> None:
        ib = self._live()
        ids: dict[str, int] = {}
        for n, t in enumerate(tickets):  # only the last transmits, so the bracket goes live as one
            order = self.order(t, ids, transmit=n == len(tickets) - 1)
            self._trades[t.ref] = ib.placeOrder(self.contract(t), order)

    @_lost_on_socket_errors
    def modify(self, t: Ticket) -> bool:
        ib = self._live()
        trade = self._trades[t.ref]
        if trade.orderStatus.status in OrderStatus.DoneStates:
            return False  # ib_async would send the change, then raise: a finished order cannot be changed
        o = trade.order
        o.totalQuantity = t.quantity
        if t.limit_price is not None:
            o.lmtPrice = float(t.limit_price)
        if t.stop_price is not None:
            o.auxPrice = float(t.stop_price)
        o.transmit = True
        self._trades[t.ref] = ib.placeOrder(trade.contract, o)
        return True

    @_lost_on_socket_errors
    def cancel(self, ref: str) -> None:
        self._live().cancelOrder(self._trades[ref].order)

    @_lost_on_socket_errors
    def cancel_all(self) -> None:
        self._live().reqGlobalCancel()

    @_lost_on_socket_errors
    def states(self) -> list[OrderState]:
        self._live()
        out = []
        for ref, trade in self._trades.items():
            s = trade.orderStatus
            out.append(OrderState(ref, str(trade.order.permId) if trade.order.permId else None, s.status,
                                  int(s.filled), int(s.remaining), _price(s.avgFillPrice), _why(trade)))
        return out

    @_lost_on_socket_errors
    def executions(self) -> list[Execution]:
        self._live()
        out = []
        for ref, trade in self._trades.items():
            for f in trade.fills:
                x, report = f.execution, f.commissionReport
                commission = _price(report.commission) if report is not None and report.execId else None
                out.append(Execution(x.execId, ref, str(x.permId), f.contract.conId, x.side, int(x.shares),
                                     Decimal(repr(float(x.price))), f.time.astimezone(ET), commission))
        return out

    @_lost_on_socket_errors
    def positions(self) -> list[Position]:
        return _positions(self._live())

    @_lost_on_socket_errors
    def open_orders(self) -> list[OpenOrder]:
        return _open_orders(self._live())

    @_lost_on_socket_errors
    def quotes(self, con_ids: Sequence[int]) -> dict[int, tuple[Decimal | None, Decimal | None]]:
        if not con_ids:
            return {}
        tickers = self._live().reqTickers(*[Contract(conId=c, exchange="SMART") for c in con_ids])
        return {t.contract.conId: (_price(t.bid), _price(t.ask)) for t in tickers}

    @_lost_on_socket_errors
    def wait(self, seconds: float) -> None:
        self._live().sleep(seconds)
        self._live()

    def close(self) -> None:
        if self._ib is not None:
            try:
                if self._ib.isConnected():
                    self._ib.disconnect()
            except (OSError, TimeoutError):
                pass  # already gone

    def _on_error(self, req_id: int, code: int, message: str, contract: Any = None) -> None:
        self.notices.append(f"{code}: {message} (order id {req_id})")

    def _on_disconnect(self, ib: Any) -> None:
        if ib is self._ib:  # not a late notice from a connection already replaced
            self._disconnected = True
