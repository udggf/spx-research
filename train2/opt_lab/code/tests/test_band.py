from decimal import Decimal

import pytest

from core import band

STRIKES = [float(s) for s in range(580, 591)]


@pytest.mark.parametrize(
    ("bid", "ask", "expected"),
    [(585.0, 585.02, 585.01), (None, 585.0, None), (585.0, None, None), (0.0, 0.05, None),
     (-1.0, 585.0, None), (585.02, 585.0, None)],
)
def test_mid_needs_a_usable_quote(bid, ask, expected):
    assert band.mid(bid, ask) == (pytest.approx(expected) if expected else None)


def test_band_takes_strikes_within_the_half_width():
    assert band.band(585.01, STRIKES, Decimal("4.5")) == tuple(float(s) for s in range(581, 590))


def test_band_includes_a_strike_exactly_at_the_edge():
    assert band.band(585.0, STRIKES, Decimal("2")) == (583.0, 584.0, 585.0, 586.0, 587.0)


def test_band_can_be_empty():
    assert band.band(600.0, STRIKES, Decimal("1")) == ()


def test_recentre_only_past_the_move():
    assert not band.needs_recentre(585.0, 586.25, Decimal("1.25"))
    assert band.needs_recentre(585.0, 586.26, Decimal("1.25"))
    assert band.needs_recentre(585.0, 583.7, Decimal("1.25"))


def test_lines_count_the_underlying():
    assert band.lines_for(18) == 19


def test_the_tracker_moves_the_band_only_past_the_recentre_distance():
    from core.band import BandError, Tracker
    by_strike = {float(s): [s * 10 + 1, s * 10 + 2] for s in range(580, 591)}
    t = Tracker(by_strike, Decimal("2"), Decimal("1"), 11)
    assert t.update(585.2) and t.strikes == (584.0, 585.0, 586.0, 587.0) and len(t.streamed) == 8
    assert not t.update(586.2) and t.centre == 585.2  # moved 1.0: not past 1
    assert t.update(586.3) and t.strikes == (585.0, 586.0, 587.0, 588.0)
    with pytest.raises(BandError, match="no strikes within the band around 600.00"):
        t.update(600.0)
    with pytest.raises(BandError, match="needs 9 market-data lines and the limit is 8"):
        Tracker(by_strike, Decimal("2"), Decimal("1"), 8).update(585.2)


# review R6: the options in use stay streamed wherever the band moves
BY_STRIKE = {580.0 + k: (100 + 2 * k, 101 + 2 * k) for k in range(21)}  # 580..600, a call and a put each


def test_options_in_use_stay_streamed_when_the_band_moves():
    t = band.Tracker(BY_STRIKE, Decimal("2"), Decimal("1"), max_lines=20)
    t.update(585.0)
    held = frozenset({110, 111})  # the 585 call and put
    assert held <= t.streamed
    t.update(590.0, held)  # spot moves five dollars: 585 is out of the band
    assert held <= t.streamed and t.kept == held and t.strikes == (588.0, 589.0, 590.0, 591.0, 592.0)
    t.update(590.0, frozenset())  # the position closed: nothing to keep, and the band does not need to move
    assert held <= t.streamed  # released at the next move, not before


def test_the_line_limit_drops_far_band_strikes_never_a_held_leg():
    t = band.Tracker(BY_STRIKE, Decimal("2"), Decimal("1"), max_lines=11)  # the band alone needs 11 lines
    held = frozenset({110, 111})
    t.update(590.0, held)
    assert held <= t.streamed and band.lines_for(len(t.streamed)) <= 11
    assert t.dropped == (592.0,) and t.strikes == (588.0, 589.0, 590.0, 591.0)  # 588 and 592 tie: the lower stays


def test_options_in_use_beyond_the_line_limit_are_refused():
    t = band.Tracker(BY_STRIKE, Decimal("1"), Decimal("1"), max_lines=7)
    with pytest.raises(band.BandError, match="options held or working need 9 market-data lines"):
        t.update(590.0, frozenset(range(100, 108)))


def test_an_option_in_use_that_is_not_streamed_moves_the_band_at_once():
    t = band.Tracker(BY_STRIKE, Decimal("2"), Decimal("1"), max_lines=20)
    t.update(590.0)
    assert t.update(590.2, frozenset({110}))  # not past the recentre move, but 110 must stream
    assert 110 in t.streamed
