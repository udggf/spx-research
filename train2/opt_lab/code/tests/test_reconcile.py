from adapters.broker import OpenOrder, Position
from core.reconcile import problems


def opt(con_id, qty, symbol="SPY"):
    return Position(con_id, symbol, "OPT", "C", 585.0, "20261102", float(qty), 0.0)


def test_agreement_has_no_problems():
    assert problems({1: 3, 2: -3}, [opt(1, 3), opt(2, -3), opt(9, 5, "QQQ")], "SPY") == []
    assert problems({}, [], "SPY", [], expected_orders=0) == []


def test_every_difference_is_named():
    out = problems({1: 3, 2: -3}, [opt(1, 2), opt(7, 1)], "SPY")
    assert out == ["contract 1: the broker holds 2, the book expects 3",
                   "contract 2: the broker holds 0, the book expects -3",
                   "contract 7: the broker holds 1, the book expects 0"]


def test_any_share_position_is_a_problem():
    shares = Position(756733, "SPY", "STK", None, None, None, 100.0, 585.0)
    assert problems({}, [shares], "SPY") == ["100 shares of SPY are held"]


def test_open_orders_can_be_counted():
    order = OpenOrder("1", None, 1, "SPY", "SELL", 3, "LMT", "Submitted")
    assert problems({}, [], "SPY", [order], expected_orders=0) == ["1 open orders at the broker, the book expects 0"]


def test_the_order_manager_reports_what_it_should_hold(tmp_path, write_config):
    from test_orders import BOOK, Desk, et
    from core import config
    from conftest import values
    cfg = config.load(write_config(values(tmp_path)), "preview").config
    d = Desk(cfg, tmp_path)
    d.quote(et(9, 41), BOOK)
    d.enter()
    d.quote(et(9, 41, 1), BOOK)
    expected = d.om.expected_holdings()
    assert expected == {5851: 3, 5861: -3}
    assert problems(expected, d.broker.positions(), "SPY") == []
