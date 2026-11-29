"""The streamed strike band (SPEC §5): which of today's strikes to watch around spot, and when to move it.

Pure functions. The width, the re-centre move and the line limit are the owner's (config `data`).
"""
from __future__ import annotations

from decimal import Decimal
from typing import Iterable, Mapping, Sequence


def mid(bid: float | None, ask: float | None) -> float | None:
    """The midpoint of a usable quote, or None if either side is missing, not positive, or crossed."""
    if bid is None or ask is None or bid <= 0 or ask <= 0 or ask < bid:
        return None
    return (bid + ask) / 2


def band(spot: float, strikes: Iterable[float], half_width: Decimal) -> tuple[float, ...]:
    """Strikes within half_width of spot, either side, ascending."""
    reach = float(half_width)
    return tuple(sorted(s for s in set(strikes) if abs(s - spot) <= reach))


def needs_recentre(centre: float, spot: float, move: Decimal) -> bool:
    """True once spot has moved more than `move` from the band's centre."""
    return abs(spot - centre) > float(move)


def lines_for(option_contracts: int) -> int:
    """IBKR market-data lines: one for the underlying plus one per streamed option."""
    return 1 + option_contracts


class BandError(RuntimeError):
    """The band cannot be placed."""


class Tracker:
    """Which options to stream as spot moves: the recorder's band logic, shared with replay so both pick the same
    strikes from the same quotes.

    The options the bot holds or has working (`keep`) stay streamed wherever the band moves: their prices close
    them, re-price them, flatten them and count in the daily loss stop. If the band and those together need more
    market-data lines than the limit, band strikes are dropped from the far edge, never a held leg."""

    def __init__(self, by_strike: Mapping[float, Sequence[int]], half_width: Decimal, recentre_move: Decimal,
                 max_lines: int):
        self._by_strike = by_strike  # strike → option con_ids at that strike
        self._half_width = half_width
        self._recentre_move = recentre_move
        self._max_lines = max_lines
        self.centre: float | None = None
        self.streamed: frozenset[int] = frozenset()
        self.strikes: tuple[float, ...] = ()
        self.kept: frozenset[int] = frozenset()  # held or working options outside the band
        self.dropped: tuple[float, ...] = ()  # band strikes left out to make room for them

    def update(self, spot: float, keep: frozenset[int] = frozenset()) -> bool:
        """Move the band if spot calls for it, or if an option in use is not streamed; True when it moved (or was
        first placed)."""
        keep = frozenset(keep)
        if self.centre is not None and not needs_recentre(self.centre, spot, self._recentre_move) \
                and keep <= self.streamed:
            return False
        strikes = band(spot, self._by_strike, self._half_width)
        if not strikes:
            raise BandError(f"no strikes within the band around {spot:.2f}")  # the caller names the symbol
        lines = lines_for(len({c for s in strikes for c in self._by_strike[s]}))
        if lines > self._max_lines:
            raise BandError(f"the band needs {lines} market-data lines and the limit is {self._max_lines};"
                            " narrow data.strike_band_half_width or raise data.max_market_data_lines")
        room = self._max_lines - lines_for(len(keep))
        if room < 0:
            raise BandError(f"the options held or working need {lines_for(len(keep))} market-data lines and the "
                            f"limit is {self._max_lines}")
        chosen = []
        for s in sorted(strikes, key=lambda s: (abs(s - spot), s)):  # nearest first
            extra = [c for c in self._by_strike[s] if c not in keep]
            if len(extra) > room:
                break
            chosen.append(s)
            room -= len(extra)
        in_band = frozenset(c for s in chosen for c in self._by_strike[s])
        self.centre, self.streamed, self.strikes = spot, in_band | keep, tuple(sorted(chosen))
        self.kept, self.dropped = keep - in_band, tuple(s for s in strikes if s not in chosen)
        return True
