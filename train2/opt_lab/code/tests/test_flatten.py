from decimal import Decimal as D

from adapters.broker import Position
from core.flatten import next_wave

TICK = D("0.01")


def pos(con_id, qty, kind="OPT", symbol="SPY"):
    return Position(con_id, symbol, kind, None, None, None, float(qty), 0.0)


QUOTES = {1: (D("0.41"), D("0.43")), 2: (D("0.11"), D("0.12")), 9: (D("585.11"), D("585.13"))}


def test_short_legs_are_bought_back_before_any_long_leg_is_sold():
    wave = next_wave([pos(1, 3), pos(2, -3)], "SPY", QUOTES, TICK, "f")
    assert [(t.action, t.legs[0].con_id, t.quantity, t.limit_price) for t in wave.tickets] == [("BUY", 2, 3, D("0.12"))]
    wave = next_wave([pos(1, 3)], "SPY", QUOTES, TICK, "f")
    assert [(t.action, t.legs[0].con_id, t.quantity, t.limit_price) for t in wave.tickets] == [("SELL", 1, 3, D("0.41"))]


def test_shares_go_in_the_first_wave():
    wave = next_wave([pos(1, 3), pos(9, 100, "STK")], "SPY", QUOTES, TICK, "f")
    assert [(t.action, t.legs[0].con_id, t.quantity) for t in wave.tickets] == [("SELL", 9, 100)]
    short_shares = next_wave([pos(9, -100, "STK")], "SPY", QUOTES, TICK, "f")
    assert short_shares.tickets[0].action == "BUY" and short_shares.tickets[0].limit_price == D("585.13")


def test_with_nobody_bidding_a_sale_is_offered_at_one_tick():
    wave = next_wave([pos(1, 3)], "SPY", {1: (None, D("0.05"))}, TICK, "f")
    assert wave.tickets[0].limit_price == TICK


def test_a_short_leg_with_no_ask_is_reported_not_guessed():
    wave = next_wave([pos(1, 3), pos(2, -3)], "SPY", {1: QUOTES[1]}, TICK, "f")
    assert wave.tickets == [] and wave.unpriced == ["3 short OPT 2: no ask to buy back at"]


def test_prices_stay_on_the_tick_and_marketable():
    wave = next_wave([pos(1, 1), pos(2, -1)], "SPY", {2: (D("0.10"), D("0.123"))}, D("0.05"), "f")
    assert wave.tickets[0].limit_price == D("0.15")  # a buy rounds up
    wave = next_wave([pos(1, 1)], "SPY", {1: (D("0.43"), D("0.45"))}, D("0.05"), "f")
    assert wave.tickets[0].limit_price == D("0.40")  # a sale rounds down


def test_nothing_held_means_nothing_to_send_and_other_symbols_are_left_alone():
    assert next_wave([pos(5, 10, symbol="QQQ")], "SPY", {}, TICK, "f").tickets == []
