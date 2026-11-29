from datetime import datetime, timedelta
from decimal import Decimal as D

import pytest

from adapters.broker import OptionContract, Quote
from core.bars import BarBuilder
from core.clock import ET
from core.gate import Leg, LegQuote
from core.market import Market, MarketError

SPY = 756733
T0 = datetime(2026, 11, 2, 10, 0, 0, tzinfo=ET)


def contract(con_id, strike, right, multiplier="100", tick=0.01):
    return OptionContract(con_id, "SPY", "20261102", strike, right, "SPY", multiplier, "20261102:1615",
                          "US/Eastern", tick)


CONTRACTS = [contract(1, 585.0, "C"), contract(2, 586.0, "C"), contract(3, 585.0, "P"), contract(4, 584.0, "P")]


def q(con_id, bid, ask, data_type=1, last=None):
    return Quote(con_id, None, bid, ask, 10.0, 10.0, last, None, data_type)


def at(seconds):
    return T0 + timedelta(seconds=seconds)


def test_bars_cover_aligned_clock_time_and_complete_on_the_next_quote():
    b = BarBuilder(SPY, 60)
    assert b.add(at(5), D("585.10"), 1) == []
    assert b.add(at(30), D("585.30"), 1) == []
    assert b.add(at(59.9), D("585.00"), 1) == []
    [bar] = b.add(at(61), D("585.20"), 1)
    assert (bar.start, bar.open, bar.high, bar.low, bar.close, bar.quotes) == (
        T0, D("585.10"), D("585.30"), D("585.00"), D("585.00"), 3)


def test_a_bar_completes_when_the_clock_passes_its_end():
    b = BarBuilder(SPY, 60)
    b.add(at(5), D("585.10"), 1)
    assert b.close_through(at(59)) == []
    [bar] = b.close_through(at(60))
    assert bar.start == T0 and b.close_through(at(200)) == []


def test_a_gap_has_no_bar_and_mixed_data_marks_the_bar():
    b = BarBuilder(SPY, 60)
    b.add(at(5), D("585.10"), 1)
    b.add(at(6), D("585.20"), 3)
    [first] = b.add(at(250), D("586.00"), 1)  # three minutes with no quotes in between
    assert first.data_type == 3
    [second] = b.close_through(at(300))
    assert second.start == T0 + timedelta(minutes=4) and second.quotes == 1


def test_bar_seconds_must_be_whole():
    with pytest.raises(ValueError):
        BarBuilder(SPY, 0)


def market():
    m = Market(SPY, CONTRACTS, 60)
    m.streamed = frozenset({1, 2, 3})
    return m


def test_contracts_load_with_multiplier_and_tick():
    m = market()
    assert m.multiplier == 100 and m.min_tick == D("0.01")
    assert m.chain == {("C", D("585.0")), ("C", D("586.0")), ("P", D("585.0")), ("P", D("584.0"))}
    assert m.streamed_keys == {("C", D("585.0")), ("C", D("586.0")), ("P", D("585.0"))}


def test_mixed_multipliers_or_ticks_are_refused_or_unknown():
    with pytest.raises(MarketError, match="different multipliers"):
        Market(SPY, [contract(1, 585.0, "C"), contract(2, 586.0, "C", multiplier="10")], 60)
    with pytest.raises(MarketError, match="no option contracts"):
        Market(SPY, [], 60)
    assert Market(SPY, [contract(1, 585.0, "C"), contract(2, 586.0, "C", tick=0.05)], 60).min_tick is None
    assert Market(SPY, [contract(1, 585.0, "C", tick=None)], 60).min_tick is None


def test_quotes_update_the_book_and_build_underlying_bars_from_the_midpoint():
    m = market()
    m.update([q(SPY, 585.10, 585.12), q(1, 0.41, 0.43)], at(1))
    assert m.underlying_mid() == D("585.11")
    assert m.leg_quotes()[("C", D("585.0"))] == LegQuote(D("0.41"), D("0.43"), 1, at(1))
    done = m.update([q(SPY, 585.20, 585.22)], at(61))
    assert [b.close for b in done] == [D("585.11")] and m.completed == done
    assert m.close_bars_through(at(121))[0].close == D("585.21")


def test_one_sided_or_crossed_underlying_has_no_mid():
    m = market()
    m.update([q(SPY, None, 585.12)], at(1))
    assert m.underlying_mid() is None and m.bars.close_through(at(500)) == []
    m.update([q(SPY, 585.20, 585.10)], at(2))
    assert m.underlying_mid() is None


def test_unstreamed_contracts_are_not_offered_to_the_gate():
    m = market()
    m.update([q(4, 0.20, 0.22)], at(1))
    assert ("P", D("584.0")) not in m.leg_quotes()


SPREAD = (Leg("C", D("585"), "buy"), Leg("C", D("586"), "sell"))


def test_spread_values_at_mid_and_far_sides():
    m = market()
    m.update([q(1, 0.41, 0.43), q(2, 0.10, 0.12)], at(1))
    assert m.mid_value(SPREAD) == D("0.31")
    assert m.cost_to_open(SPREAD) == D("0.33")
    assert m.value_to_close(SPREAD) == D("0.29")


def test_a_worthless_long_leg_closes_for_zero_but_a_short_leg_needs_an_ask():
    m = market()
    m.update([q(1, None, 0.01), q(2, 0.0, 0.01)], at(1))
    assert m.value_to_close(SPREAD) == D("-0.01")
    m.update([q(2, 0.01, None)], at(2))
    assert m.value_to_close(SPREAD) is None and m.mid_value(SPREAD) is None
    m.update([q(2, 0.05, 0.04)], at(3))
    assert m.cost_to_open(SPREAD) is None  # crossed
