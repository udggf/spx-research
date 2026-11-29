"""The bot's own fund, and each night's money limits drawn from it (owner, 31 October 2026).

The account holds more than the bot may use: the owner keeps US$500 there so IBKR keeps the real-time data, and
the bot treats only its own fund as money it can lose. The fund is the owner's starting amount
(`gate.trading_capital_usd`) plus what the bot's closed trades have made or lost since `gate.trading_capital_since`,
after their commissions, up to the night before tonight. A trading night counts the broker's trades and the
broker's commissions; a shadow night counts its own simulated trades, with commissions at the owner's rate.

Each night's max loss per trade and daily loss stop are the owner's shares of that fund, never above the owner's
USD ceilings (`gate.max_loss_per_trade`, `gate.daily_loss_stop`; `none` in the config: no ceiling, the share alone,
owner 2 November), rounded down to the cent. They are fixed for the
night when it starts; the locked config file is not changed (rule 8). A fund below the owner's floor
(`gate.trading_capital_floor_usd`, owner 31 October: stop and review after losing half), or too small to give both
limits a cent, is used up: the pre-open checks refuse the night (fail closed, rule 3), and the bench stops the
candidate there.
"""
from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass, replace
from datetime import date
from decimal import ROUND_DOWN, Decimal
from pathlib import Path

from core.config import Config, Gate

CENT = Decimal("0.01")


@dataclass(frozen=True)
class Fund:
    start: Decimal  # the owner's starting amount, USD
    since: date  # results count from this session date
    pnl: Decimal  # the closed trades' P&L before commissions
    commissions: Decimal
    trades: int
    estimated: int  # commissions with no broker figure, counted at the owner's rate per contract

    @property
    def balance(self) -> Decimal:
        return self.start + self.pnl - self.commissions


def _cents(amount: Decimal) -> Decimal:
    return amount.quantize(CENT, rounding=ROUND_DOWN)


def fund(conn: sqlite3.Connection | None, env: str, day: date, gate: Gate, simulated: bool) -> Fund:
    """The fund at the start of `day`: nights from `gate.trading_capital_since` up to the night before. `conn` None
    means no event log yet, so no trades."""
    since, rate = gate.trading_capital_since, gate.commission_per_contract
    pnl = commissions = Decimal(0)
    trades = estimated = 0
    if conn is not None:
        window = (env, int(simulated), since.isoformat(), day.isoformat())
        for legs, quantity, amount in conn.execute(
                "SELECT legs, quantity, pnl_usd FROM trades WHERE env = ? AND simulated = ? AND session_date >= ?"
                " AND session_date < ?", window):
            trades += 1
            pnl += Decimal(amount)
            if simulated:  # each leg bought and sold once
                commissions += 2 * len(json.loads(legs)) * quantity * rate
        if not simulated:
            for quantity, commission in conn.execute(
                    "SELECT quantity, commission FROM fills WHERE env = ? AND session_date >= ? AND session_date < ?",
                    window[:1] + window[2:]):
                if commission is None:
                    estimated += 1
                    commissions += quantity * rate
                else:
                    commissions += Decimal(commission)
    return Fund(gate.trading_capital_usd, since, pnl, commissions, trades, estimated)


def fund_at(path: Path, env: str, day: date, gate: Gate, simulated: bool) -> Fund:
    """As `fund`, read without writing anything: the log is opened read-only, and a log not created yet has no
    trades."""
    if not Path(path).exists():
        return fund(None, env, day, gate, simulated)
    conn = sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)
    try:
        return fund(conn, env, day, gate, simulated)
    finally:
        conn.close()


def limits(gate: Gate, balance: Decimal) -> tuple[Decimal, Decimal]:
    """(max loss per trade, daily loss stop) for a fund of `balance`: the owner's shares of it, capped by the
    owner's ceilings, rounded down to the cent; zero when the fund is used up."""
    if balance <= 0:
        return Decimal(0), Decimal(0)

    def capped(ceiling: Decimal | None, share: Decimal) -> Decimal:
        amount = _cents(balance * share)
        return amount if ceiling is None else min(ceiling, amount)
    return (capped(gate.max_loss_per_trade, gate.max_loss_per_trade_fraction),
            capped(gate.daily_loss_stop, gate.daily_loss_stop_fraction))


def usable(gate: Gate, balance: Decimal) -> bool:
    """The fund can start a night: not below the owner's floor, and both limits at least a cent."""
    return balance >= gate.trading_capital_floor_usd and all(limit > 0 for limit in limits(gate, balance))


def night_config(cfg: Config, balance: Decimal) -> Config:
    """The config with tonight's max loss per trade and daily loss stop in place of the ceilings, so every check,
    the sizing and the order manager use them."""
    max_loss, daily = limits(cfg.gate, balance)
    return replace(cfg, gate=replace(cfg.gate, max_loss_per_trade=max_loss, daily_loss_stop=daily))


def describe(f: Fund, night: Gate) -> str:
    """One line for the night's log: the fund and the limits it gives."""
    estimated = f" ({f.estimated} at your rate: no broker figure)" if f.estimated else ""
    text = (f"the bot's fund {f.balance} USD (start {f.start} from {f.since}, {f.trades} closed trades {f.pnl:+} "
            f"USD, commissions {f.commissions}{estimated}); tonight: max loss per trade {night.max_loss_per_trade} "
            f"USD, daily loss stop {night.daily_loss_stop} USD")
    if f.balance < night.trading_capital_floor_usd:
        text += f"; the fund is below your floor of {night.trading_capital_floor_usd} USD, so no session"
    elif not (night.max_loss_per_trade > 0 and night.daily_loss_stop > 0):
        text += "; the fund is used up, so no session"
    return text
