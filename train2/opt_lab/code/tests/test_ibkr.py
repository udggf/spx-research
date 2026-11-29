import math
from datetime import datetime, timezone

import pytest
from ib_async import Contract, Ticker

from adapters import ibkr
from adapters.broker import BrokerDisconnected
from core import config

GATEWAY = config.Gateway(host="gateway.test", port=40404, engine_client_id=7, watchdog_client_id=8,
                         order_client_id=9, daily_restart=None)


class _Event:
    def __init__(self):
        self.handlers = []

    def __iadd__(self, handler):
        self.handlers.append(handler)
        return self

    def emit(self, *args):
        for handler in self.handlers:
            handler(*args)


class FakeIB:
    def __init__(self):
        self.errorEvent, self.pendingTickersEvent, self.disconnectedEvent = _Event(), _Event(), _Event()
        self.connect_args = None
        self.data_type = None
        self.connected = False

    def connect(self, host, port, clientId, readonly):
        self.connect_args = (host, port, clientId, readonly)
        self.connected = True

    def reqMarketDataType(self, kind):
        self.data_type = kind

    def isConnected(self):
        return self.connected

    def sleep(self, seconds):
        pass

    def disconnect(self):
        self.connected = False


def _adapter():
    fake = FakeIB()
    adapter = ibkr.IbkrMarketData(GATEWAY, client_id=7, data_type=ibkr.REAL_TIME, ib_factory=lambda: fake)
    adapter.connect()
    return adapter, fake


def test_connects_read_only_and_asks_for_real_time_data():
    _, fake = _adapter()
    assert fake.connect_args == ("gateway.test", 40404, 7, True)
    assert fake.data_type == 1


def _ticker(con_id, data_type, **prices):
    # ib_async clears prices when a Ticker is built; live tickers get theirs set afterwards, as here.
    ticker = Ticker(contract=Contract(conId=con_id), time=datetime(2026, 11, 2, 15, 0, tzinfo=timezone.utc),
                    marketDataType=data_type)
    for name, value in prices.items():
        setattr(ticker, name, value)
    return ticker


def test_wait_returns_what_arrived_then_starts_fresh():
    adapter, fake = _adapter()
    ticker = _ticker(5, 1, bid=1.2, ask=1.25)
    fake.pendingTickersEvent.emit({ticker})
    fake.errorEvent.emit(1, 354, "Requested market data is not subscribed.", None)
    batch = adapter.wait(1)
    assert [(q.con_id, q.bid, q.ask) for q in batch.quotes] == [(5, 1.2, 1.25)]
    assert batch.notices == ["354: Requested market data is not subscribed."]
    assert adapter.wait(1).quotes == []


def test_wait_raises_once_disconnected():
    adapter, fake = _adapter()
    fake.disconnectedEvent.emit()
    with pytest.raises(BrokerDisconnected):
        adapter.wait(1)


def test_missing_values_become_none():
    ticker = _ticker(5, 3, bid=math.nan, ask=1.25)
    q = ibkr.quote_from_ticker(ticker)
    assert q.bid is None and q.ask == 1.25 and q.last is None and q.data_type == 3


@pytest.mark.parametrize(
    ("accounts", "kind"), [(["DU1111111"], "paper"), (["U2222222"], "live"), (["DU1", "DU2"], "paper")]
)
def test_account_kind(accounts, kind):
    assert ibkr.account_kind(accounts) == kind


def test_mixed_or_missing_accounts_are_refused():
    with pytest.raises(RuntimeError, match="both paper and live"):
        ibkr.account_kind(["DU1", "U2"])
    with pytest.raises(BrokerDisconnected, match="no accounts"):
        ibkr.account_kind([])


def test_an_unreachable_gateway_is_a_clear_error():
    class Refusing(FakeIB):
        def connect(self, host, port, clientId, readonly):
            raise ConnectionRefusedError(111, "Connect call failed")

    adapter = ibkr.IbkrMarketData(GATEWAY, client_id=7, data_type=ibkr.REAL_TIME, ib_factory=Refusing)
    with pytest.raises(BrokerDisconnected, match="cannot reach IB Gateway at gateway.test:40404"):
        adapter.connect()


def test_asks_for_delayed_data_when_configured():
    fake = FakeIB()
    ibkr.IbkrMarketData(GATEWAY, client_id=7, data_type=ibkr.DELAYED, ib_factory=lambda: fake).connect()
    assert fake.data_type == 3 and fake.connect_args[3] is True  # still read-only


# M4: positions, open orders and the last trading time


from datetime import datetime as _dt
from types import SimpleNamespace

from core.clock import ET


@pytest.mark.parametrize(
    ("expiry", "text", "zone", "expected"),
    [
        ("20261102", "16:00:00", "US/Eastern", _dt(2026, 11, 2, 16, 0, tzinfo=ET)),
        ("20261102", "16:00", "America/New_York", _dt(2026, 11, 2, 16, 0, tzinfo=ET)),
        ("20261102", "20261102 16:00:00 US/Eastern", "", _dt(2026, 11, 2, 16, 0, tzinfo=ET)),
        ("20261102", "20261102-15:00:00", "US/Central", _dt(2026, 11, 2, 16, 0, tzinfo=ET)),
        ("20261127", "13:00:00", "US/Eastern", _dt(2026, 11, 27, 13, 0, tzinfo=ET)),
    ],
)
def test_last_trade_time_is_read_in_et(expiry, text, zone, expected):
    assert ibkr.last_trade(expiry, text, zone) == expected


@pytest.mark.parametrize(("expiry", "text", "zone"), [
    ("20261102", "", "US/Eastern"), ("20261102", "4pm", "US/Eastern"), ("20261102", "16:00:00", "Nowhere/Zone"),
    ("2026-11-02", "16:00:00", "US/Eastern"), ("20261102", "25:00:00", "US/Eastern"),
])
def test_unreadable_last_trade_time_is_none(expiry, text, zone):
    assert ibkr.last_trade(expiry, text, zone) is None


def test_positions_and_open_orders_are_read():
    adapter, fake = _adapter()
    opt = Contract(conId=11, symbol="SPY", secType="OPT", right="C", strike=585.0,
                   lastTradeDateOrContractMonth="20261102")
    fake.positions = lambda: [SimpleNamespace(contract=opt, position=-2.0, avgCost=31.5)]
    order = SimpleNamespace(permId=991, parentPermId=0, action="SELL", totalQuantity=2.0, orderType="STP")
    fake.reqAllOpenOrders = lambda: [SimpleNamespace(order=order, contract=opt,
                                                     orderStatus=SimpleNamespace(status="PreSubmitted"))]
    [position] = adapter.positions()
    assert (position.con_id, position.quantity, position.right, position.strike) == (11, -2.0, "C", 585.0)
    [o] = adapter.open_orders()
    assert (o.broker_order_id, o.parent_broker_order_id, o.action, o.status) == ("991", None, "SELL", "PreSubmitted")


# --- the order connection (M6) ---

from decimal import Decimal as D  # noqa: E402
from types import SimpleNamespace  # noqa: E402

from adapters.broker import OrderLeg, Ticket  # noqa: E402
from core.clock import ET  # noqa: E402


class FakeOrderIB(FakeIB):
    def __init__(self):
        super().__init__()
        self.client = SimpleNamespace(getReqId=self._next_id)
        self._id = 100
        self.placed = []
        self.cancelled = []
        self.global_cancel = False

    def _next_id(self):
        self._id += 1
        return self._id

    def placeOrder(self, contract, order):
        self.placed.append((contract, order))
        status = SimpleNamespace(status="Submitted", filled=0.0, remaining=float(order.totalQuantity),
                                 avgFillPrice=0.0)
        return SimpleNamespace(contract=contract, order=order, orderStatus=status, fills=[])

    def cancelOrder(self, order):
        self.cancelled.append(order.orderRef)

    def reqGlobalCancel(self):
        self.global_cancel = True

    def managedAccounts(self):
        return ["DU123"]


SPREAD = (OrderLeg(5851, "buy"), OrderLeg(5861, "sell"))
FLATTEN = datetime(2026, 11, 2, 15, 23, tzinfo=ET)


def _bracket():
    return [
        Ticket("e1", SPREAD, "BUY", 3, "LMT", D("0.32"), None),
        Ticket("e1-t", SPREAD, "SELL", 3, "LMT", D("0.60"), None, "e1", "e1-exits"),
        Ticket("e1-s", SPREAD, "SELL", 3, "STP", None, D("0.16"), "e1", "e1-exits"),
        Ticket("e1-c", SPREAD, "SELL", 3, "LMT", D("0.01"), None, "e1", "e1-exits", good_after=FLATTEN),
    ]


def _orders():
    fake = FakeOrderIB()
    adapter = ibkr.IbkrOrders(GATEWAY, "SPY", ib_factory=lambda: fake)
    adapter.connect()
    return adapter, fake


def test_the_order_connection_has_its_own_client_id_and_can_trade():
    adapter, fake = _orders()
    assert fake.connect_args == ("gateway.test", 40404, 9, False)
    assert adapter.account_kind() == "paper"
    with pytest.raises(ValueError, match="order_client_id is not set"):
        ibkr.IbkrOrders(config.Gateway("h", 1, 7, 8, None, None), "SPY")


def test_a_bracket_goes_out_as_one_combo_group():
    adapter, fake = _orders()
    adapter.place(_bracket())
    (contract, entry), (_, target), (_, stop), (_, closeout) = fake.placed
    assert contract.secType == "BAG" and contract.symbol == "SPY" and contract.exchange == "SMART"
    assert [(leg.conId, leg.ratio, leg.action) for leg in contract.comboLegs] == [(5851, 1, "BUY"), (5861, 1, "SELL")]
    assert (entry.action, entry.orderType, entry.lmtPrice, entry.totalQuantity, entry.orderRef, entry.tif) == (
        "BUY", "LMT", 0.32, 3, "e1", "DAY")
    assert [o.transmit for _, o in fake.placed] == [False, False, False, True]
    assert {o.parentId for o in (target, stop, closeout)} == {entry.orderId}
    assert {(o.ocaGroup, o.ocaType) for o in (target, stop, closeout)} == {("e1-exits", 2)}  # shrink, not cancel
    assert (stop.orderType, stop.auxPrice) == ("STP", 0.16)
    assert closeout.goodAfterTime == "20261102 15:23:00 US/Eastern" and closeout.lmtPrice == 0.01


def test_a_single_option_is_its_own_contract():
    adapter, fake = _orders()
    adapter.place([Ticket("e2", (OrderLeg(5851, "buy"),), "BUY", 1, "LMT", D("0.43"), None)])
    contract, _ = fake.placed[0]
    assert contract.conId == 5851 and contract.secType == "" and fake.placed[0][1].transmit is True


def test_modify_cancel_and_cancel_all():
    adapter, fake = _orders()
    adapter.place(_bracket())
    adapter.modify(Ticket("e1-t", SPREAD, "SELL", 2, "LMT", D("0.29"), None, "e1", "e1-exits"))
    contract, order = fake.placed[-1]
    assert order.orderRef == "e1-t" and order.lmtPrice == 0.29 and order.totalQuantity == 2 and order.transmit
    assert order.orderId == fake.placed[1][1].orderId  # the same order, changed
    adapter.cancel("e1")
    adapter.cancel_all()
    assert fake.cancelled == ["e1"] and fake.global_cancel


def test_states_and_executions_read_back():
    adapter, fake = _orders()
    adapter.place(_bracket()[:1])
    trade = adapter._trades["e1"]
    trade.order.permId = 987
    trade.orderStatus = SimpleNamespace(status="Filled", filled=3.0, remaining=0.0, avgFillPrice=0.32)
    execution = SimpleNamespace(execId="x1", permId=987, side="BOT", shares=3.0, price=0.43)
    report = SimpleNamespace(execId="x1", commission=1.95)
    trade.fills = [SimpleNamespace(execution=execution, commissionReport=report, contract=Contract(conId=5851),
                                   time=datetime(2026, 11, 2, 14, 41, 1, tzinfo=timezone.utc))]
    [state] = adapter.states()
    assert (state.ref, state.broker_order_id, state.status, state.filled, state.avg_fill_price) == (
        "e1", "987", "Filled", 3, D("0.32"))
    [x] = adapter.executions()
    assert (x.exec_id, x.ref, x.con_id, x.side, x.quantity, x.price, x.commission) == (
        "x1", "e1", 5851, "BOT", 3, D("0.43"), D("1.95"))
    assert x.at == datetime(2026, 11, 2, 9, 41, 1, tzinfo=ET)


def test_a_lost_order_connection_raises():
    adapter, fake = _orders()
    fake.disconnectedEvent.emit()
    with pytest.raises(BrokerDisconnected, match="order connection lost"):
        adapter.place(_bracket())


def _reconnecting(cls_fake, make):
    """An adapter over a factory that hands out a new fake IB for each connect, as ib_async does."""
    made = []

    def factory():
        made.append(cls_fake())
        return made[-1]
    return make(factory), made


@pytest.mark.parametrize("which", ["orders", "data"])
def test_a_reconnect_works_and_a_late_notice_from_the_old_socket_is_ignored(which):
    if which == "orders":
        adapter, made = _reconnecting(FakeOrderIB, lambda f: ibkr.IbkrOrders(GATEWAY, "SPY", ib_factory=f))
        use = adapter.cancel_all
    else:
        adapter, made = _reconnecting(FakeIB, lambda f: ibkr.IbkrMarketData(GATEWAY, 7, ibkr.REAL_TIME, f))
        use = lambda: adapter.wait(1.0)  # noqa: E731
    adapter.connect()
    made[0].connected = False
    made[0].disconnectedEvent.emit()  # the gateway restarts
    with pytest.raises(BrokerDisconnected):
        use()
    adapter.connect()  # a new socket, on the same client ID
    use()  # works again
    made[0].disconnectedEvent.emit()  # a late notice from the old socket
    use()
    assert len(made) == 2 and made[1].connect_args[2] == made[0].connect_args[2]


def test_a_reconnect_closes_the_old_socket_and_forgets_its_orders():
    adapter, made = _reconnecting(FakeOrderIB, lambda f: ibkr.IbkrOrders(GATEWAY, "SPY", ib_factory=f))
    adapter.connect()
    adapter.place(_bracket())
    assert len(adapter.states()) == 4
    adapter.connect()
    assert not made[0].connected and adapter.states() == []  # the broker's positions and open orders decide now


def test_socket_errors_inside_ib_async_are_a_lost_connection():
    adapter, fake = _orders()

    def broken(*args):
        raise ConnectionError("Socket disconnect")
    fake.reqGlobalCancel = broken
    with pytest.raises(BrokerDisconnected, match="ConnectionError: Socket disconnect"):
        adapter.cancel_all()
    with pytest.raises(BrokerDisconnected):  # and stays lost until a reconnect
        adapter.positions()


@pytest.mark.parametrize("status", ["Filled", "Cancelled", "ApiCancelled", "Inactive"])
def test_a_finished_order_is_not_changed(status):
    """ib_async sends a change to a finished order, then raises (review R7): the adapter sends nothing and says so."""
    adapter, fake = _orders()
    adapter.place(_bracket())
    adapter._trades["e1-t"].orderStatus.status = status
    sent = len(fake.placed)
    assert adapter.modify(Ticket("e1-t", SPREAD, "SELL", 3, "LMT", D("0.29"), None, "e1", "e1-exits")) is False
    assert len(fake.placed) == sent
    assert adapter.modify(Ticket("e1-s", SPREAD, "SELL", 3, "STP", None, D("0.20"), "e1", "e1-exits")) is True


def test_the_exchange_time_of_the_last_trade_is_kept_real_time_or_delayed():
    """Owner, 30 October: a delayed quote arrives about 15 minutes late, but IBKR also sends when the trade happened."""
    traded = datetime(2026, 11, 2, 14, 45, 12, tzinfo=timezone.utc)
    assert ibkr.quote_from_ticker(_ticker(1, ibkr.REAL_TIME, lastTimestamp=traded)).trade_time == traded
    assert ibkr.quote_from_ticker(_ticker(1, ibkr.DELAYED, delayedLastTimestamp=traded)).trade_time == traded
    assert ibkr.quote_from_ticker(_ticker(1, ibkr.REAL_TIME)).trade_time is None


# Review R24: IBKR's codes acted on, not only stored

class FakeDataIB(FakeIB):
    def __init__(self):
        super().__init__()
        self.requests = []

    def reqMktData(self, contract):
        self.requests.append(("req", contract.conId))

    def cancelMktData(self, contract):
        self.requests.append(("cancel", contract.conId))


def test_every_line_is_subscribed_again_when_ibkr_drops_the_data_1101():
    fake = FakeDataIB()
    adapter = ibkr.IbkrMarketData(GATEWAY, client_id=7, data_type=ibkr.REAL_TIME, ib_factory=lambda: fake)
    adapter.connect()
    adapter._contracts = {1: Contract(conId=1), 2: Contract(conId=2), 3: Contract(conId=3)}
    for con_id in (1, 2, 3):
        adapter.subscribe(con_id)
    adapter.unsubscribe(3)
    fake.requests.clear()
    fake.errorEvent.emit(-1, 1101, "Connectivity between IBKR and TWS has been restored - data lost.", None)
    batch = adapter.wait(1.0)
    assert fake.requests == [("cancel", 1), ("req", 1), ("cancel", 2), ("req", 2)]  # not the one let go
    assert batch.notices[-1] == "1101: resubscribed 2 market-data lines"
    fake.requests.clear()
    fake.errorEvent.emit(-1, 1102, "Connectivity between IBKR and TWS has been restored - data maintained.", None)
    adapter.wait(1.0)
    assert fake.requests == []  # data maintained: nothing to ask again


def test_a_rejected_orders_reason_is_read_back():
    adapter, fake = _orders()
    adapter.place(_bracket()[:1])
    trade = adapter._trades["e1"]
    trade.orderStatus = SimpleNamespace(status="Inactive", filled=0.0, remaining=3.0, avgFillPrice=0.0)
    trade.log = [SimpleNamespace(status="PendingSubmit", message="", errorCode=0),
                 SimpleNamespace(status="Inactive", message="Order rejected - reason: price outside limits",
                                 errorCode=201)]
    [state] = adapter.states()
    assert state.status == "Inactive" and state.why == "201: Order rejected - reason: price outside limits"


def test_ib_asyncs_own_console_lines_are_kept_off_the_console():
    import logging
    assert any(isinstance(h, logging.NullHandler) for h in logging.getLogger("ib_async").handlers)
