"""The risk gate (SPEC §7): pure checks, with no I/O, no clock and no file reads.

Every entry the bot might place goes through every check; it is approved only if all of them pass, and every
check is reported, passed or not, so the event log records exactly why. A check that cannot run (missing or
mistyped input) fails, and so does the entry: the gate fails closed. Every limit comes from the owner's config.
The only other facts the gate uses are the contract multiplier and today's chain, quotes and last trading time,
which the caller reads from IBKR, and the current time, which the caller reads from the injected clock.

Closing orders are not gated here: they only reduce risk, and M6 checks that they do. Adjusting an exit plan is
(`evaluate_adjustment`): tightening is never blocked, loosening only within the max loss.

Bench-only structures (owner, 31 October: docs/decisions/DECISION_2026-10-31_bench-premium-selling.md): credit
spreads and iron condors, sold for a credit. Their price is the credit received per share; their stop and target are
costs to buy them back (the stop above the credit, the target below it); their worst case is the widest wing less the
credit. They pass only on a simulated book with the bench candidate's `bench_structures` naming them: whenever the
book is the order manager, `bench_only` refuses them, so no paper or live night can send one.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, time, timedelta
from decimal import Decimal
from typing import Callable, Mapping

from core.clock import at_et
from core.config import Config

REAL_TIME = 1  # IBKR's market-data type code for live data
QUANTITY_FIELDS = frozenset({"quantity", "qty", "size", "contracts", "lots", "units", "position_size"})

# Each structure in the SPEC §6 menu, as (right, side) legs. All are bought for a debit, so the most one can lose is
# the debit paid, provided it is closed before the bell (rule 7).
SHAPES: dict[str, tuple[tuple[str, str], ...]] = {
    "long_call": (("C", "buy"),),
    "long_put": (("P", "buy"),),
    "call_debit_spread": (("C", "buy"), ("C", "sell")),
    "put_debit_spread": (("P", "buy"), ("P", "sell")),
}
# Sold for a credit: the bench only. The most one can lose is the widest wing less the credit received.
BENCH_SHAPES: dict[str, tuple[tuple[str, str], ...]] = {
    "call_credit_spread": (("C", "sell"), ("C", "buy")),
    "put_credit_spread": (("P", "sell"), ("P", "buy")),
    "iron_condor": (("P", "buy"), ("P", "sell"), ("C", "sell"), ("C", "buy")),
}
ALL_SHAPES = {**SHAPES, **BENCH_SHAPES}
BENCH_LABEL = "bench only: not a structure the bot may trade"


def is_credit(structure: str) -> bool:
    return structure in BENCH_SHAPES

Key = tuple[str, Decimal]  # (right, strike)


@dataclass(frozen=True)
class Leg:
    right: str  # "C" or "P"
    strike: Decimal
    side: str  # "buy" or "sell"

    @property
    def key(self) -> Key:
        return (self.right, self.strike)


@dataclass(frozen=True)
class LegQuote:
    """One contract's live quote at the moment the gate runs."""
    bid: Decimal | None
    ask: Decimal | None
    data_type: int
    received_at: datetime  # ET, when the engine received it


@dataclass(frozen=True)
class ExitPlan:
    stop_premium: Decimal
    target_premium: Decimal
    time_exit: time  # ET
    invalidation_price: Decimal | None = None  # the underlying's price that ends the thesis; watched by core/exits.py


@dataclass(frozen=True)
class EntryIntent:
    """An entry as the order manager would send it: the agent's choices, code's size and price."""
    underlying: str
    structure: str
    legs: tuple[Leg, ...]
    max_entry_price: Decimal  # the agent's ceiling, per share
    limit_price: Decimal  # the price the order would be sent at, per share
    quantity: int  # from sizing, never from the agent
    multiplier: int  # from IBKR's contract details
    exit_plan: ExitPlan
    bracket_attached: bool  # the order carries a broker-held stop and target
    agent_keys: frozenset[str] = frozenset()  # every key in the agent's answer


@dataclass(frozen=True)
class OpenPosition:
    structure: str
    legs: tuple[Leg, ...]
    entry_price: Decimal  # per share, as filled
    quantity: int
    multiplier: int
    exit_plan: ExitPlan


@dataclass(frozen=True)
class SessionState:
    now: datetime  # ET, from the injected clock
    armed: bool
    armed_config_sha256: str | None
    config_sha256: str  # of the config file as it is now
    entries_today: int
    open_positions: int
    realised_pnl: Decimal  # USD, losses negative
    open_pnl: Decimal  # USD, losses negative
    share_position: int  # shares of the underlying held
    underlying_data_type: int
    underlying_quote_at: datetime  # ET, when the underlying's latest quote arrived
    chain: frozenset[Key]  # today's expiry
    streamed: frozenset[Key]  # the contracts in the streamed band
    quotes: Mapping[Key, LegQuote]
    last_trade_time: datetime  # the options' last trading time today, ET
    event_blocks: tuple[str, ...] = ()  # why tonight's market events stop new entries now (core/events.py)
    simulated: bool = False  # the book is the simulator (shadow, replay, bench), not the order manager
    bench_structures: tuple[str, ...] = ()  # bench-only structures a bench candidate turned on


@dataclass(frozen=True)
class Check:
    name: str
    passed: bool
    reason: str = ""
    halts: bool = False


@dataclass(frozen=True)
class Decision:
    approved: bool
    halt: bool
    checks: tuple[Check, ...]

    @property
    def failures(self) -> tuple[Check, ...]:
        return tuple(c for c in self.checks if not c.passed)


def _ok(name: str) -> Check:
    return Check(name, True)


def _fail(name: str, reason: str, halts: bool = False) -> Check:
    return Check(name, False, reason, halts)


def _width(legs: tuple[Leg, ...]) -> Decimal | None:
    """A spread's width; an iron condor's widest wing (only one wing can finish in the money)."""
    if len(legs) == 2:
        return abs(legs[0].strike - legs[1].strike)
    if len(legs) == 4:
        wings = [[leg.strike for leg in legs if leg.right == right] for right in ("P", "C")]
        if all(len(w) == 2 for w in wings):
            return max(abs(w[0] - w[1]) for w in wings)
    return None


def risk_per_share(structure: str, legs: tuple[Leg, ...], price: Decimal) -> Decimal:
    """What one share's worth can lose at worst: the debit paid, or the widest wing less the credit received."""
    if is_credit(structure):
        width = _width(legs)
        if width is None:
            raise ValueError(f"a {structure} needs its wings to measure its risk")
        return width - price
    return price


def worst_case_loss(price: Decimal, multiplier: int, quantity: int, structure: str = "", legs: tuple = ()) -> Decimal:
    """The whole debit (what a menu structure loses if it ends worthless), or for a credit structure the widest wing
    less the credit."""
    return risk_per_share(structure, legs, price) * multiplier * quantity


# Entry checks, in the order of the SPEC §7 table, plus the SPY additions of §17.


def check_armed(i: EntryIntent, s: SessionState, c: Config) -> Check:
    return _ok("armed") if s.armed is True else _fail("armed", "tonight's session is not armed")


def check_config_integrity(i: EntryIntent, s: SessionState, c: Config) -> Check:
    if not s.armed_config_sha256:
        return _fail("config_integrity", "no config hash was locked at arming", halts=True)
    if s.config_sha256 != s.armed_config_sha256:
        return _fail("config_integrity", "the config has changed since arming", halts=True)
    return _ok("config_integrity")


def check_underlying_allowed(i: EntryIntent, s: SessionState, c: Config) -> Check:
    if i.underlying not in c.underlyings:
        return _fail("underlying_allowed", f"{i.underlying!r} is not in the allowed underlyings {list(c.underlyings)}")
    return _ok("underlying_allowed")


def check_allowed_structure(i: EntryIntent, s: SessionState, c: Config) -> Check:
    if is_credit(i.structure):
        if i.structure not in s.bench_structures:
            return _fail("allowed_structure", f"{i.structure!r} is bench only, and no bench candidate turned it on")
        return _ok("allowed_structure")
    if i.structure not in c.gate.allowed_structures:
        return _fail("allowed_structure", f"{i.structure!r} is not in the allowed menu {list(c.gate.allowed_structures)}")
    return _ok("allowed_structure")


def check_bench_only(i: EntryIntent, s: SessionState, c: Config) -> Check:
    """A structure sold for a credit is never sent: refused whenever the book is the order manager."""
    if is_credit(i.structure) and s.simulated is not True:
        return _fail("bench_only", f"{i.structure!r} is {BENCH_LABEL}; this book can send orders")
    return _ok("bench_only")


def check_defined_risk(i: EntryIntent, s: SessionState, c: Config) -> Check:
    name = "defined_risk"
    shape = ALL_SHAPES.get(i.structure)
    if shape is None:
        return _fail(name, f"{i.structure!r} is not a defined-risk structure")
    if sorted((leg.right, leg.side) for leg in i.legs) != sorted(shape):
        return _fail(name, f"the legs do not form a {i.structure}")
    if len({leg.key for leg in i.legs}) != len(i.legs):
        return _fail(name, "two legs are the same contract")
    if is_credit(i.structure):
        problem = _credit_shape(i.structure, i.legs, i.limit_price)
        return _fail(name, problem) if problem else _ok(name)
    if not i.limit_price > 0:
        return _fail(name, "the entry is not a debit")
    if len(i.legs) == 2:
        buy = next(leg for leg in i.legs if leg.side == "buy")
        sell = next(leg for leg in i.legs if leg.side == "sell")
        if i.structure == "call_debit_spread" and not buy.strike < sell.strike:
            return _fail(name, "a call debit spread buys the lower strike")
        if i.structure == "put_debit_spread" and not buy.strike > sell.strike:
            return _fail(name, "a put debit spread buys the higher strike")
        if not i.limit_price < _width(i.legs):
            return _fail(name, "the debit is not less than the spread's width")
    return _ok(name)


def _credit_shape(structure: str, legs: tuple[Leg, ...], credit: Decimal) -> str:
    """Why a credit structure's legs or credit are wrong, or "": each wing sells the strike nearer the money, an iron
    condor's put wing sits below its call wing, and the credit is above 0 and below the widest wing."""
    def wing(right: str) -> tuple[Decimal, Decimal]:
        sell = next(leg.strike for leg in legs if leg.right == right and leg.side == "sell")
        buy = next(leg.strike for leg in legs if leg.right == right and leg.side == "buy")
        return sell, buy
    if structure in ("put_credit_spread", "iron_condor"):
        sell, buy = wing("P")
        if not buy < sell:
            return "a put credit spread sells the higher strike"
    if structure in ("call_credit_spread", "iron_condor"):
        sell, buy = wing("C")
        if not sell < buy:
            return "a call credit spread sells the lower strike"
    if structure == "iron_condor" and not wing("P")[0] < wing("C")[0]:
        return "an iron condor's sold put must be below its sold call"
    if not credit > 0:
        return "the entry is not a credit"
    if not credit < _width(legs):
        return "the credit is not less than the widest wing"
    return ""


def check_max_loss_per_trade(i: EntryIntent, s: SessionState, c: Config) -> Check:
    name = "max_loss_per_trade"
    if not (isinstance(i.quantity, int) and i.quantity >= 1 and isinstance(i.multiplier, int) and i.multiplier >= 1):
        return _fail(name, "quantity and multiplier must be whole numbers of at least 1")
    loss = worst_case_loss(i.limit_price, i.multiplier, i.quantity, i.structure, i.legs)
    if loss > c.gate.max_loss_per_trade:
        return _fail(name, f"worst-case loss {loss} exceeds the max loss per trade {c.gate.max_loss_per_trade}")
    return _ok(name)


def check_max_open_positions(i: EntryIntent, s: SessionState, c: Config) -> Check:
    if s.open_positions + 1 > c.gate.max_open_positions:
        return _fail("max_open_positions", f"{s.open_positions} open; the limit is {c.gate.max_open_positions}")
    return _ok("max_open_positions")


def check_max_trades_per_session(i: EntryIntent, s: SessionState, c: Config) -> Check:
    if s.entries_today >= c.gate.max_trades_per_session:
        return _fail("max_trades_per_session", f"{s.entries_today} entries today; the limit is {c.gate.max_trades_per_session}")
    return _ok("max_trades_per_session")


def check_daily_loss_stop(i: EntryIntent, s: SessionState, c: Config) -> Check:
    loss = -(s.realised_pnl + s.open_pnl)
    if loss >= c.gate.daily_loss_stop:
        return _fail("daily_loss_stop", f"today's loss {loss} has reached the daily loss stop {c.gate.daily_loss_stop}",
                     halts=True)
    return _ok("daily_loss_stop")


def check_time_window(i: EntryIntent, s: SessionState, c: Config) -> Check:
    day = s.now.date()
    start, cut = at_et(day, c.session.entry_start), at_et(day, c.session.no_new_entries)
    if not start <= s.now < cut:
        return _fail("time_window", f"{s.now:%H:%M} ET is outside the entry window {start:%H:%M}–{cut:%H:%M} ET")
    return _ok("time_window")


def check_no_share_position(i: EntryIntent, s: SessionState, c: Config) -> Check:
    if s.share_position != 0:
        return _fail("no_share_position", f"{s.share_position} shares of the underlying are held", halts=True)
    return _ok("no_share_position")


def check_market_data_real_time(i: EntryIntent, s: SessionState, c: Config) -> Check:
    name = "market_data_real_time"
    if s.underlying_data_type != REAL_TIME:
        return _fail(name, f"the underlying's data is type {s.underlying_data_type}, not real-time", halts=True)
    for leg in i.legs:
        quote = s.quotes.get(leg.key)
        if quote is None:
            return _fail(name, f"no quote for {leg.right} {leg.strike}")
        if quote.data_type != REAL_TIME:
            return _fail(name, f"{leg.right} {leg.strike} data is type {quote.data_type}, not real-time", halts=True)
    return _ok(name)


def check_quotes_fresh(i: EntryIntent, s: SessionState, c: Config) -> Check:
    name = "quotes_fresh"
    underlying_age = (s.now - s.underlying_quote_at).total_seconds()
    if underlying_age > c.gate.halt_quote_age_seconds:
        return _fail(name, f"the underlying's last quote is {underlying_age:.0f} s old", halts=True)
    if underlying_age > c.gate.max_quote_age_seconds:
        return _fail(name, f"the underlying's last quote is {underlying_age:.0f} s old")
    for leg in i.legs:
        quote = s.quotes.get(leg.key)
        if quote is None:
            return _fail(name, f"no quote for {leg.right} {leg.strike}")
        age = (s.now - quote.received_at).total_seconds()
        if age > c.gate.max_quote_age_seconds:
            return _fail(name, f"{leg.right} {leg.strike} last quote is {age:.0f} s old")
    return _ok(name)


def check_strikes_valid(i: EntryIntent, s: SessionState, c: Config) -> Check:
    for leg in i.legs:
        if leg.key not in s.chain:
            return _fail("strikes_valid", f"{leg.right} {leg.strike} is not in today's chain")
        if leg.key not in s.streamed:
            return _fail("strikes_valid", f"{leg.right} {leg.strike} is outside the streamed band")
    return _ok("strikes_valid")


def check_entry_price_sane(i: EntryIntent, s: SessionState, c: Config) -> Check:
    name = "entry_price_sane"
    mid = Decimal(0)
    for leg in i.legs:
        q = s.quotes.get(leg.key)
        label = f"{leg.right} {leg.strike}"
        if q is None or q.bid is None or q.ask is None:
            return _fail(name, f"{label} has no complete quote")
        if not q.bid > 0:
            return _fail(name, f"{label} has no bid")
        if q.ask < q.bid:
            return _fail(name, f"{label} is crossed")
        if q.ask - q.bid > c.gate.max_quote_spread:
            return _fail(name, f"{label} spread {q.ask - q.bid} is wider than {c.gate.max_quote_spread}")
        leg_mid = (q.bid + q.ask) / 2
        mid += leg_mid if leg.side == "buy" else -leg_mid
    if is_credit(i.structure):  # a credit: the limit is the least accepted, so the checks turn round
        if i.limit_price < i.max_entry_price:
            return _fail(name, f"credit {i.limit_price} is below the decision's floor {i.max_entry_price}")
        if i.limit_price < -mid - c.gate.max_entry_above_mid:
            return _fail(name, f"credit {i.limit_price} is more than {c.gate.max_entry_above_mid} below the mid {-mid}")
        return _ok(name)
    if i.limit_price > i.max_entry_price:
        return _fail(name, f"limit {i.limit_price} is above the agent's ceiling {i.max_entry_price}")
    if c.orders.walk_fractions:  # the price walk (owner, 3 November 2026): never above the far side
        far = sum(((s.quotes[leg.key].ask if leg.side == "buy" else -s.quotes[leg.key].bid) for leg in i.legs),
                  Decimal(0))
        if i.limit_price > far:
            return _fail(name, f"limit {i.limit_price} is above the far side {far}")
        return _ok(name)
    if i.limit_price > mid + c.gate.max_entry_above_mid:
        return _fail(name, f"limit {i.limit_price} is more than {c.gate.max_entry_above_mid} above the mid {mid}")
    return _ok(name)


def check_friction_within_limit(i: EntryIntent, s: SessionState, c: Config) -> Check:
    """A round trip's friction, per contract: a commission on every leg each way, plus what the limit pays above the
    mid, paid again on the way out; refused above the owner's share of what the entry pays (owner, 31 October:
    docs/decisions/DECISION_2026-10-31_friction-floor.md)."""
    name = "friction_within_limit"
    mid = Decimal(0)
    for leg in i.legs:
        q = s.quotes.get(leg.key)
        if q is None or q.bid is None or q.ask is None:
            return _fail(name, f"{leg.right} {leg.strike} has no complete quote")
        leg_mid = (q.bid + q.ask) / 2
        mid += leg_mid if leg.side == "buy" else -leg_mid
    paid = i.limit_price * i.multiplier  # for a credit, what it is paid
    if not paid > 0:
        return _fail(name, "the entry pays nothing to measure friction against")
    given_up = (-mid - i.limit_price) if is_credit(i.structure) else (i.limit_price - mid)  # worse than the mid
    friction = 2 * len(i.legs) * c.gate.commission_per_contract + 2 * max(given_up, Decimal(0)) * i.multiplier
    share = friction / paid
    if share > c.gate.max_friction_fraction:
        return _fail(name, f"a round trip's friction ${friction:.2f} a contract is {share:.1%} of the ${paid:.2f} "
                           f"{'received' if is_credit(i.structure) else 'paid'}; the limit is "
                           f"{c.gate.max_friction_fraction:.0%}")
    return _ok(name)


def check_exit_plan_valid(i: EntryIntent, s: SessionState, c: Config) -> Check:
    return _plan_problems("exit_plan_valid", i.structure, i.legs, i.limit_price, i.quantity, i.multiplier,
                          i.exit_plan, s, c)


def check_flat_before_bell(i: EntryIntent, s: SessionState, c: Config) -> Check:
    name = "flat_before_bell"
    margin = timedelta(minutes=c.session.flatten_margin_minutes)
    day = s.now.date()
    if at_et(day, c.session.flatten) + margin > s.last_trade_time:
        return _fail(name, f"flatten is not {c.session.flatten_margin_minutes} min before the options' last trade "
                           f"at {s.last_trade_time:%H:%M} ET")
    if at_et(day, i.exit_plan.time_exit) + margin > s.last_trade_time:
        return _fail(name, f"the time exit is not {c.session.flatten_margin_minutes} min before the options' last "
                           f"trade at {s.last_trade_time:%H:%M} ET")
    return _ok(name)


def check_no_agent_quantity(i: EntryIntent, s: SessionState, c: Config) -> Check:
    sent = sorted(QUANTITY_FIELDS & {key.lower() for key in i.agent_keys})
    if sent:
        return _fail("no_agent_quantity", f"the agent's answer contains a size field: {', '.join(sent)}")
    return _ok("no_agent_quantity")


def check_event_window(i: EntryIntent, s: SessionState, c: Config) -> Check:
    if s.event_blocks:
        return _fail("event_window", "; ".join(s.event_blocks))
    return _ok("event_window")


def check_bracket_attached(i: EntryIntent, s: SessionState, c: Config) -> Check:
    if i.bracket_attached is not True:
        return _fail("bracket_attached", "the entry has no broker-held stop and target")
    return _ok("bracket_attached")


ENTRY_CHECKS: tuple[tuple[str, Callable[[EntryIntent, SessionState, Config], Check]], ...] = (
    ("armed", check_armed),
    ("config_integrity", check_config_integrity),
    ("underlying_allowed", check_underlying_allowed),
    ("allowed_structure", check_allowed_structure),
    ("bench_only", check_bench_only),
    ("defined_risk", check_defined_risk),
    ("max_loss_per_trade", check_max_loss_per_trade),
    ("max_open_positions", check_max_open_positions),
    ("max_trades_per_session", check_max_trades_per_session),
    ("daily_loss_stop", check_daily_loss_stop),
    ("time_window", check_time_window),
    ("no_share_position", check_no_share_position),
    ("market_data_real_time", check_market_data_real_time),
    ("quotes_fresh", check_quotes_fresh),
    ("strikes_valid", check_strikes_valid),
    ("entry_price_sane", check_entry_price_sane),
    ("friction_within_limit", check_friction_within_limit),
    ("exit_plan_valid", check_exit_plan_valid),
    ("flat_before_bell", check_flat_before_bell),
    ("no_agent_quantity", check_no_agent_quantity),
    ("bracket_attached", check_bracket_attached),
    ("event_window", check_event_window),
)


def evaluate(intent: EntryIntent, state: SessionState, config: Config) -> Decision:
    """Run every entry check; approve only if all pass. A check that raises fails, with the error as its reason."""
    return _decide(ENTRY_CHECKS, lambda check: check(intent, state, config))


def evaluate_adjustment(position: OpenPosition, plan: ExitPlan, state: SessionState, config: Config) -> Decision:
    """A new exit plan for an open position. Tightening is never blocked; loosening only within the max loss.
    A bench-only credit structure keeps the plan it opened with."""
    old = position.exit_plan
    if is_credit(position.structure):
        return Decision(False, False, (_fail("bench_only", f"a {position.structure} ({BENCH_LABEL}) keeps its first "
                                                           "exit plan"),))

    def stop(p: OpenPosition, n: ExitPlan, s: SessionState, c: Config) -> Check:
        if n.stop_premium <= 0:  # it would leave the position without its broker-held stop (rule 6; review R16)
            return _fail("stop", "every position keeps a broker-held stop: the stop must stay above 0")
        if n.stop_premium >= old.stop_premium:
            return _ok("stop")  # tighter or unchanged
        loss = (p.entry_price - n.stop_premium) * p.multiplier * p.quantity
        if loss > c.gate.max_loss_per_trade:
            return _fail("stop", f"the looser stop implies a loss of {loss}, above the max loss per trade "
                                 f"{c.gate.max_loss_per_trade}")
        return _ok("stop")

    def target(p: OpenPosition, n: ExitPlan, s: SessionState, c: Config) -> Check:
        if not n.target_premium > n.stop_premium:
            return _fail("target", "the target must be above the stop")
        width = _width(p.legs)
        if width is not None and n.target_premium > width:
            return _fail("target", f"the target is above the spread's width {width}")
        return _ok("target")

    def time_exit(p: OpenPosition, n: ExitPlan, s: SessionState, c: Config) -> Check:
        day = s.now.date()
        if not at_et(day, n.time_exit) > s.now:
            return _fail("time_exit", "the new time exit has already passed")
        if n.time_exit <= old.time_exit:
            return _ok("time_exit")  # earlier or unchanged
        if n.time_exit > c.session.flatten:
            return _fail("time_exit", "the time exit is after the flatten time")
        margin = timedelta(minutes=c.session.flatten_margin_minutes)
        if at_et(day, n.time_exit) + margin > s.last_trade_time:
            return _fail("time_exit", "the time exit is too close to the options' last trade")
        return _ok("time_exit")

    checks = (("stop", stop), ("target", target), ("time_exit", time_exit))
    return _decide(checks, lambda check: check(position, plan, state, config))


def _plan_problems(name: str, structure: str, legs: tuple[Leg, ...], price: Decimal, quantity: int,
                   multiplier: int, plan: ExitPlan, s: SessionState, c: Config) -> Check:
    if is_credit(structure):  # costs to buy it back: the target below the credit, the stop above it
        width = _width(legs)
        if not 0 <= plan.target_premium < price:
            return _fail(name, f"the target {plan.target_premium} must be at least 0 and below the credit {price}")
        if not price < plan.stop_premium <= width:
            return _fail(name, f"the stop {plan.stop_premium} must be above the credit {price} and not above the "
                               f"widest wing {width}")
        loss_at_stop = (plan.stop_premium - price) * multiplier * quantity
    else:
        problem = _debit_plan(legs, price, plan)
        if problem:
            return _fail(name, problem)
        loss_at_stop = (price - plan.stop_premium) * multiplier * quantity
    if loss_at_stop > c.gate.max_loss_per_trade:
        return _fail(name, f"the stop implies a loss of {loss_at_stop}, above the max loss per trade "
                           f"{c.gate.max_loss_per_trade}")
    day = s.now.date()
    if not at_et(day, plan.time_exit) > s.now:
        return _fail(name, "the time exit has already passed")
    if plan.time_exit > c.session.flatten:
        return _fail(name, "the time exit is after the flatten time")
    return _ok(name)


def _debit_plan(legs: tuple[Leg, ...], price: Decimal, plan: ExitPlan) -> str:
    if not 0 <= plan.stop_premium < price:
        return f"the stop {plan.stop_premium} must be at least 0 and below the entry {price}"
    if not plan.target_premium > price:
        return f"the target {plan.target_premium} must be above the entry {price}"
    width = _width(legs)
    if width is not None and plan.target_premium > width:
        return f"the target {plan.target_premium} is above the spread's width {width}"
    return ""


def _decide(checks: tuple, run: Callable) -> Decision:
    results: list[Check] = []
    for name, check in checks:
        try:
            result = run(check)
        except Exception as exc:  # fail closed: a check that cannot run rejects the order
            result = _fail(name, f"could not be checked: {type(exc).__name__}: {exc}")
        results.append(result)
    return Decision(
        approved=all(r.passed for r in results),
        halt=any(r.halts for r in results),
        checks=tuple(results),
    )
